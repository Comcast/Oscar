#!/usr/bin/env python3
#
# Copyright 2026 MERLIN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Register one development checkout for future Bash sessions; no dependencies."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shlex
import stat
import sys
import tempfile

DEFAULT_FILE_MODE = 0o600  # New environment files/backups are private user data.
CONFIG_DIRECTORY_MODE = 0o700
LOGIN_FILES = ('.bash_profile', '.bash_login', '.profile')  # Bash precedence.
MAX_CONFIG_BYTES = 1024 * 1024  # User configuration policy; refuse oversized files.

# Full identifier validation: widget-ui and WIDGET_UI_PROJECT_ROOT are accepted;
# paths, shell expressions and unrelated process variables such as PATH are not.
PROJECT_ID = re.compile(r'[a-z][a-z0-9-]*\Z', re.ASCII)
VARIABLE_NAME = re.compile(r'[A-Z][A-Z0-9_]*_PROJECT_ROOT\Z', re.ASCII)


def _safe(path: Path) -> None:
    """Refuse redirected, foreign-owned or nonregular configuration targets."""
    for entry in (path, *path.parents):
        if entry.is_symlink():
            raise ValueError(f'Redirected configuration path: {entry}')
    existing = path
    while not existing.exists():
        existing = existing.parent
    if existing.stat().st_uid != os.getuid():
        raise ValueError(f'Configuration is not owned by this user: {existing}')
    if path.exists() and not path.is_file():
        raise ValueError(f'Configuration target is not a regular file: {path}')
    if existing != path and not existing.is_dir():
        raise ValueError(f'Configuration parent is not a directory: {existing}')


def _read(path: Path) -> bytes | None:
    _safe(path)
    if path.exists():
        if path.stat().st_size > MAX_CONFIG_BYTES:
            raise ValueError(f'Configuration exceeds the size policy: {path}')
        return path.read_bytes()
    return None


def _hook(previous: bytes | None, project: str, destination: Path) -> bytes:
    """Replace only this project's marked block, preserving all other bytes."""
    start = f'# >>> project-env:{project} >>>'.encode()
    end = f'# <<< project-env:{project} <<<'.encode()
    quoted = shlex.quote(str(destination))
    block = os.fsencode(f'{start.decode()}\nif [ -r {quoted} ]; then\n    . {quoted}\nfi\n{end.decode()}\n')
    original = previous or b''
    if start not in original and end not in original:
        separator = b'' if not original or original.endswith(b'\n') else b'\n'
        return original + separator + block
    lines = original.splitlines(keepends=True)
    starts = [index for index, line in enumerate(lines) if line.rstrip(b'\r\n') == start]
    ends = [index for index, line in enumerate(lines) if line.rstrip(b'\r\n') == end]
    if (original.count(start) != 1 or original.count(end) != 1
            or len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]):
        raise ValueError(f'Ambiguous managed startup block: {project}')
    return b''.join(lines[:starts[0]]) + block + b''.join(lines[ends[0] + 1:])


def _environment(root: Path, project: str, variable: str) -> bytes:
    return os.fsencode(f'# Managed project environment: {project}\nexport {variable}={shlex.quote(str(root))}\n')


def _previous_root(content: bytes, project: str, variable: str) -> str:
    """Parse our exact generated export as data, never source existing content."""
    lines = os.fsdecode(content).splitlines()
    if len(lines) != 2 or lines[0] != f'# Managed project environment: {project}':
        raise ValueError('Existing environment file is not an unchanged managed export')
    tokens = shlex.split(lines[1])
    if len(tokens) != 2 or tokens[0] != 'export' or not tokens[1].startswith(variable + '='):
        raise ValueError('Existing environment file has an unexpected variable')
    value = tokens[1].removeprefix(variable + '=')
    if _environment(Path(value), project, variable) != content:
        raise ValueError('Existing managed environment file contains user changes')
    return value


def _plan(root: Path, project: str, variable: str, replace: bool) -> tuple[Path, list[tuple[Path, bytes | None, bytes]]]:
    """Inspect the complete registration before creating files or backups."""
    if not PROJECT_ID.fullmatch(project) or not VARIABLE_NAME.fullmatch(variable):
        raise ValueError('Use a lowercase project ID and a namespaced *_PROJECT_ROOT variable')
    if not (root / 'install.sh').is_file():
        raise ValueError('Project root must contain install.sh')
    if any(ord(character) < ord(' ') for character in str(root)):
        raise ValueError('Project root contains a control character')
    home = Path.home().absolute()
    config = Path(os.environ.get('XDG_CONFIG_HOME') or home / '.config')
    if not config.is_absolute():
        raise ValueError('XDG_CONFIG_HOME must be absolute')
    directory = config / 'project-env'
    _safe(directory / 'backups' / '.registration-probe')
    destination = directory / f'{project}.sh'
    existing = _read(destination)
    if existing is not None:
        prior = _previous_root(existing, project, variable)
        if prior != str(root) and not replace:
            raise ValueError(f'{variable} already names {prior}; use --register-env --replace to select {root}')
    # The first existing Bash login file wins; .profile is the fresh-home fallback.
    login = next((home / name for name in LOGIN_FILES if (home / name).exists() or (home / name).is_symlink()), home / '.profile')
    changes = [(destination, existing, _environment(root, project, variable))]
    for startup in (home / '.bashrc', login):
        before = _read(startup)
        changes.append((startup, before, _hook(before, project, destination)))
    return directory, changes


def _write(path: Path, before: bytes | None, after: bytes, directory: Path) -> None:
    """Back up changed bytes and atomically replace one rechecked owned file."""
    if before == after:
        return
    if _read(path) != before:
        raise ValueError(f'Configuration changed since inspection: {path}')
    mode = stat.S_IMODE(path.stat().st_mode) if before is not None else DEFAULT_FILE_MODE
    if before is not None:
        backup_root = directory / 'backups'
        _safe(backup_root / 'probe')
        backup_root.mkdir(mode=CONFIG_DIRECTORY_MODE, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(prefix=path.name + '.', dir=backup_root, delete=False) as backup:
            backup.write(before)
        print(f'Backup: {backup.name}')
    path.parent.mkdir(mode=CONFIG_DIRECTORY_MODE, parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(prefix='.' + path.name + '.', dir=path.parent, delete=False) as output:
            temporary = Path(output.name)
            output.write(after)
            output.flush()
            os.fsync(output.fileno())
            os.fchmod(output.fileno(), mode)
        # Recheck after preparing the replacement as well as before backup.
        if _read(path) != before:
            raise ValueError(f'Configuration changed before replacement: {path}')
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


@contextmanager
def _registration_lock(directory: Path):
    """Serialize projects sharing user startup files without an unbounded wait."""
    import fcntl
    path = directory / '.registration.lock'
    _safe(path)
    directory.mkdir(mode=CONFIG_DIRECTORY_MODE, parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, DEFAULT_FILE_MODE)
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != os.getuid():
            raise ValueError('Environment registration lock is not an owned regular file')
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError('Another environment registration is active; retry after it finishes') from error
        yield
    finally:
        os.close(descriptor)


def main(arguments: list[str] | None = None) -> int:
    """Inspect or register a namespaced project-root export.

    Args:
        arguments: Optional CLI arguments; None reads sys.argv.
    Returns:
        Zero for a ready registration, successful apply or valid dry-run; one
        for incomplete check, two for usage/ownership/conflict/write failures.
    Side effects:
        Apply changes only managed user environment/startup files, backing up
        changed existing bytes. Inspection never writes. No shell content is
        evaluated, no dependencies are installed, and the parent shell is unchanged.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-id', required=True)
    parser.add_argument('--variable', required=True)
    parser.add_argument('--root', type=Path, required=True)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--check', action='store_true')
    modes.add_argument('--dry-run', action='store_true')
    parser.add_argument('--replace', action='store_true', help='Explicitly select another checkout')
    options = parser.parse_args(arguments)
    try:
        if os.name != 'posix':
            raise ValueError('Registration supports POSIX Bash sessions only')
        root = options.root.resolve(strict=True)
        directory, changes = _plan(root, options.project_id, options.variable, options.replace)
        missing = [path for path, before, after in changes if before != after]
        if options.check:
            for path in missing:
                print(f'Environment registration missing/stale: {path}')
            return int(bool(missing))
        if options.dry_run:
            for path in missing:
                print(f'Would register environment in: {path}')
            return 0
        if os.geteuid() == 0:
            raise ValueError('Register as the development user, without sudo')
        with _registration_lock(directory):
            # Another project may have registered after the initial inspection.
            directory, changes = _plan(root, options.project_id, options.variable, options.replace)
            for path, before, after in changes:
                _write(path, before, after, directory)
        print(f'Registered {options.variable}={root}')
        print('New Bash sessions load it automatically. For this terminal run:')
        print('. ' + shlex.quote(str(directory / (options.project_id + '.sh'))))
        return 0
    except (OSError, ValueError) as error:
        print(f'Environment registration failed: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
