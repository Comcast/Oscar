#!/usr/bin/env python3
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Set up optional Python dependencies locally; inspection modes never install or start Java."""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import venv
from enum import Enum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class SetupMode(Enum):
    """Explicit installation or strictly read-only inspection intent."""

    INSTALL = "install"
    CHECK = "check"
    DRY_RUN = "dry-run"


def setup(
    root: Path,
    mode: SetupMode,
    development: bool = False,
    wheelhouse: Path | None = None,
    offline: bool = False,
) -> int:
    """Resolve and optionally install pinned binary Python dependencies in the checkout.

    Args:
        root: Physical OSCAR checkout; no other repository or user environment is edited.
        mode: Install, readiness check or dry-run. Inspection never creates a venv/cache.
        development: Include pinned wheel-build, Black and mypy tools as well as JPype.
        wheelhouse: Optional local directory used as a pip binary dependency source.
        offline: Disable indexes; requires an existing wheelhouse directory.
    Returns:
        Zero when ready or a valid dry-run; one when check finds missing packages.
    Raises:
        ValueError/RuntimeError: Unsupported interpreter, destination or offline inputs.
        CalledProcessError: Explicit dependency installation or pip validation failed.
    Java discovery and engine acceptance occur separately; this helper never starts Java.
    """
    if not isinstance(mode, SetupMode):
        raise ValueError("A typed setup mode is required")
    if sys.version_info < (3, 10) or platform.python_implementation() != "CPython":
        raise RuntimeError("Python setup requires CPython 3.10 or newer")
    root = root.resolve(strict=True)
    if wheelhouse is not None:
        wheelhouse = wheelhouse.resolve(strict=True)
        if not wheelhouse.is_dir():
            raise ValueError("Wheelhouse must be an existing directory")
    if offline and wheelhouse is None:
        raise ValueError("Offline setup requires --wheelhouse DIRECTORY")
    environment = root / ".venv-python-build"
    if environment.is_symlink() or not environment.resolve().is_relative_to(root):
        raise ValueError("Python environment must stay inside this checkout")
    if environment.exists() and not (environment / "pyvenv.cfg").is_file():
        raise ValueError("Existing destination is not a virtual environment")
    requirements = [root / "python/runtime-requirements.txt"]
    if development:
        requirements.append(root / "python/build-requirements.txt")
    pins: dict[str, str] = {}
    for requirement in requirements:
        for line in requirement.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            name, version = line.split("==")
            if name in pins and pins[name] != version:
                raise ValueError("Conflicting dependency pins")
            pins[name] = version
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    installed = {}
    if python.is_file():
        # Isolated -B metadata lookup is passive: no pip, JPype import or JVM startup.
        probe = subprocess.run(
            [
                str(python),
                "-I",
                "-B",
                "-c",
                "import importlib.metadata as m,json; print(json.dumps({d.metadata['Name'].lower(): d.version for d in m.distributions()}))",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        installed = json.loads(probe.stdout)
    missing = [
        f"{name}=={version}"
        for name, version in pins.items()
        if installed.get(name.lower()) != version
    ]
    print("Python environment: " + str(environment))
    print("Missing or different pins: " + (", ".join(missing) if missing else "none"))
    if mode is SetupMode.CHECK:
        return int(bool(missing))
    if mode is SetupMode.DRY_RUN:
        print(
            "Plan: project-local venv; pip --only-binary=:all:; "
            + (
                "offline wheelhouse"
                if offline
                else "package index / optional wheelhouse"
            )
        )
        return 0
    if not python.is_file():
        venv.EnvBuilder(with_pip=True).create(environment)
    if missing:
        command = [
            str(python),
            "-I",
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--only-binary=:all:",
        ]
        if offline:
            command.append("--no-index")
        if wheelhouse is not None:
            command.extend(["--find-links", str(wheelhouse)])
        for requirement in requirements:
            command.extend(["--requirement", str(requirement)])
        subprocess.run(command, check=True, cwd=root)
    subprocess.run(
        [str(python), "-I", "-m", "pip", "check", "--disable-pip-version-check"],
        check=True,
        cwd=root,
    )
    print("Optional Python dependencies ready. Java/Maven remain separately installed.")
    return 0


def main() -> int:
    """Dispatch explicit setup and return actionable failures without modifying host packages."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--dry-run", action="store_true")
    parser.add_argument("--wheelhouse", type=Path)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    mode = (
        SetupMode.CHECK
        if args.check
        else SetupMode.DRY_RUN if args.dry_run else SetupMode.INSTALL
    )
    try:
        return setup(ROOT, mode, args.development, args.wheelhouse, args.offline)
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as error:
        print("Python setup failed: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
