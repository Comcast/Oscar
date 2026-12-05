#!/usr/bin/env python3
# SPDX-License-Identifier: NOASSERTION
"""Explicit ARC registration, immutable baselines, assignments and execution."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile
import uuid
from typing import Any, Iterator

from model import ArcError, KINDS, contract, digest, git_output, load_json, local, project, read, snapshot
from validation import validate

# Evidence commands are explicitly requested, with finite time and disk output.
MAX_RUN_SECONDS = 3600
MAX_OUTPUT_BYTES = 8 * 1024 * 1024


def write_json(path: Path, value: Any) -> None:
    """Atomically publish JSON in its target directory, without following symlinks."""
    if path.is_symlink():
        raise ArcError(f'{path}: refusing symlink output')
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix='.arc-')
    try:
        with os.fdopen(descriptor, 'w', encoding='utf-8') as stream:
            json.dump(value, stream, indent=2, ensure_ascii=False)
            stream.write('\n')
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


@contextmanager
def locked(root: Path) -> Iterator[None]:
    """Serialize local governance mutations; a stale lock needs explicit inspection.

    This lock is not a distributed scheduler or protection against raw file edits.
    """
    directory = local(root, '.arc')
    directory.mkdir(exist_ok=True)
    lock = directory / 'write.lock'
    try:
        descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise ArcError(f'{lock}: concurrent governance writer; inspect before retry') from exc
    try:
        os.write(descriptor, str(os.getpid()).encode())
        os.close(descriptor)
        yield
    finally:
        lock.unlink(missing_ok=True)


def install_workflow(root: Path, apply: bool) -> None:
    """Install standalone local tools and mandatory agent discovery without clobber.

    Preflight mode checks all generated targets before canonical records are created.
    Existing local skills remain owners; AGENTS routes them to the registered gate.
    """
    source = Path(__file__).resolve().parent
    files = {f'tools/dev-scripts/arc/{name}': (source / name).read_bytes()
             for name in ('arc.py', 'model.py', 'validation.py', 'operations.py', 'workflow.md')}
    skill = root / 'skills/development-workflow'
    if not skill.exists():
        files['skills/development-workflow/SKILL.md'] = (
            '---\nname: development-workflow\ndescription: Govern canonical ARC during initialization, development, validation and handoffs.\n---\n'
            '# Development workflow\n\n'
            'Apply the mandatory [procedure](references/procedure.md) to all project work.\n'
            'Discover original authorities from .foundation.json; preserve history and evidence.\n').encode()
        files['skills/development-workflow/references/procedure.md'] = (source / 'workflow.md').read_bytes()
    for name, content in files.items():
        path = local(root, name)
        if path.is_symlink() or (path.exists() and path.read_bytes() != content):
            raise ArcError(f'{name}: existing tool differs; reconcile before adoption')
    agents = local(root, 'AGENTS.md')
    if agents.is_symlink():
        raise ArcError('AGENTS.md: refusing redirected instruction edits')
    for directory in ('.agents', '.claude'):
        link = local(root, f'{directory}/skills/development-workflow')
        if link.exists() or link.is_symlink():
            if not link.is_symlink() or link.resolve() != skill.resolve():
                raise ArcError(f'{link}: existing conflicting skill discovery')
    if not apply:
        return
    for name, content in files.items():
        path = local(root, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            with path.open('xb') as stream:
                stream.write(content)
    marker = '<!-- pde-arc-governance -->'
    text = agents.read_text() if agents.exists() else '# Project agent instructions\n'
    if marker not in text:
        text += ('\n' + marker + '\n## Mandatory ARC governance\n\n'
                 'Apply skills/development-workflow/SKILL.md and tools/dev-scripts/arc/workflow.md.\n'
                 'Use the original authorities in .foundation.json arc.documents for every task.\n'
                 'Run the ARC prepare, completion and milestone gates; preserve history.\n'
                 'The integration lead serializes canonical edits and accepts evidence.\n'
                 'Specialists use scoped claims and handoffs; no competing ARC documents.\n')
        agents.write_text(text)
    for directory in ('.agents', '.claude'):
        link = root / directory / 'skills/development-workflow'
        link.parent.mkdir(parents=True, exist_ok=True)
        if not link.is_symlink():
            link.symlink_to('../../skills/development-workflow', target_is_directory=True)


def initialize(root: Path, documents: dict[str, str], lead: str, adopt: bool,
               reason: str = '') -> None:
    """Register existing authorities or create minimal new-project ARC documents.

    Preflight all destinations before writing. Adoption never alters original prose;
    it starts explicitly staged until the lead annotates and reconciles the records.
    """
    root.mkdir(parents=True, exist_ok=True)
    with locked(root):
        config_path = root / '.foundation.json'
        config = load_json(config_path) if config_path.exists() else {}
        if 'arc' in config:
            raise ArcError('ARC already registered; extend its original records')
        if len(set(documents.values())) != 3 or set(documents) != set(KINDS) or not lead:
            raise ArcError('register three distinct canonical paths and a lead')
        names = list(documents.values())
        if any(name in {'.foundation.json', 'AGENTS.md', 'tools/dev-scripts', 'tools/dev-scripts/arc', 'skills', '.agents', '.claude'} or '.arc' in Path(name).parts or name.startswith(('tools/dev-scripts/arc/', 'skills/', '.agents/', '.claude/')) for name in names):
            raise ArcError('canonical documents cannot use reserved metadata paths')
        if any(Path(a) in Path(b).parents for a in names for b in names if a != b):
            raise ArcError('canonical document paths overlap as parent and child')
        for name in documents.values():
            path = local(root, name)
            if path.is_symlink() or (adopt and not path.is_file()) or (not adopt and path.exists()):
                raise ArcError(f'{name}: expected {"existing original" if adopt else "unused"} document')
        install_workflow(root, apply=False)
        if not adopt:
            # Initialization deliberately creates no fictional feature requirement.
            # The first governed obligation is preserving the chosen ARC itself.
            entries = {
                'architecture': {'id': 'A1', 'kind': 'architecture', 'anchor': 'a1',
                                 'title': 'Project governance', 'owner': lead, 'state': 'Active',
                                 'requirements': ['R1']},
                'requirements': {'id': 'R1', 'kind': 'requirements', 'anchor': 'r1',
                                 'title': 'Preserve canonical engineering records', 'owner': lead,
                                 'state': 'Active', 'architecture': ['A1'], 'tasks': ['T1'],
                                 'approved': False, 'acceptance': 'Original authorities and stable IDs remain traceable.'},
                'checklist': {'id': 'T1', 'kind': 'checklist', 'anchor': 't1',
                              'title': 'Review initial project governance', 'owner': lead,
                              'state': 'Proposed', 'requirements': ['R1'], 'dependencies': [],
                              'source': ['tools/dev-scripts/arc/model.py', 'tools/dev-scripts/arc/validation.py'],
                              'tests': ['tools/dev-scripts/arc/arc.py'],
                              'acceptance': 'Lead approves the initial registration and records a validation run.',
                              'evidence': []}}
            for kind, name in documents.items():
                path = local(root, name)
                path.parent.mkdir(parents=True, exist_ok=True)
                entry = entries[kind]
                path.write_text(f'# {kind.title()}\n\n## {entry["anchor"]}\n\n'
                                + '```arc\n' + json.dumps([entry], indent=2) + '\n```\n')
        install_workflow(root, apply=True)
        config.setdefault('validation', ['python3', 'tools/dev-scripts/arc/arc.py', 'check'])
        config['arc'] = {'version': 1, 'documents': documents, 'lead': lead,
                         'mode': 'staged' if adopt else 'strict',
                         'baseline': '.arc/baseline.json', 'status_map': {},
                         'subordinate': [], 'scan_roots': sorted({'docs'} | {str(Path(name).parent) for name in documents.values() if str(Path(name).parent) != '.'}),
                         'legacy': ([{'path': name, 'reason': reason or 'Unmapped legacy coverage; lead review required'}
                                     for name in documents.values()] if adopt else [])}
        write_json(config_path, config)
        if not adopt:
            current = snapshot(root)
            current.update(actor=lead, reference='Explicit project initialization; initial governance only')
            write_json(root / '.arc/baseline.json', {'snapshots': [current]})


def accept_baseline(root: Path, actor: str, reference: str) -> None:
    """Append a reviewed snapshot; never replace existing accepted history.

    First legacy adoption captures what exists now, without inventing older facts.
    Later snapshots must pass existing history and graph checks first.
    """
    with locked(root):
        config, _, _ = project(root)
        if actor != config['lead'] or not reference.strip():
            raise ArcError('only the integration lead may baseline with an acceptance reference')
        path = local(root, config.get('baseline', '.arc/baseline.json'))
        errors = validate(root, baseline=path.exists())
        blocking = [e for e in errors if not e.startswith('ADOPTION:')]
        if blocking:
            raise ArcError('\n'.join(blocking))
        baseline = load_json(path) if path.exists() else {'snapshots': []}
        current = snapshot(root)
        current.update(actor=actor, reference=reference)
        baseline['snapshots'].append(current)
        write_json(path, baseline)


def scope_files(root: Path) -> dict[str, str]:
    """Fingerprint project-owned files for assignment boundaries.

    Git respects ignored caches; unversioned projects exclude only governance state
    and common cache directories. Large source files are hashed as streams.
    """
    listing = git_output(root, ['ls-files', '-co', '--exclude-standard', '-z'], text=False)
    if listing.returncode == 0:
        names = {item.decode() for item in listing.stdout.split(b'\0') if item}
    else:
        names = {str(path.relative_to(root)) for path in root.rglob('*') if path.is_file()}
    result: dict[str, str] = {}
    for name in names:
        if any(part in {'.arc', '.git', '__pycache__', '.pytest_cache'} for part in Path(name).parts):
            continue
        path = local(root, name)
        if path.is_file():
            hasher = hashlib.sha256()
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    hasher.update(chunk)
            result[name] = hasher.hexdigest()
    return result


def claim(root: Path, actor: str, task: str) -> dict[str, Any]:
    """Issue a scoped handoff and reject concurrent overlapping source ownership.

    Specialists receive canonical identities, requirements, dependencies, files and
    acceptance. Canonical document hashes detect stale or conflicting handoffs.
    """
    with locked(root):
        errors = validate(root, gate='prepare', task=task)
        if errors:
            raise ArcError('\n'.join(errors))
        config, texts, entries = project(root)
        entry = entries[task]
        if actor != entry['owner'] and actor != config['lead']:
            raise ArcError(f'{task}: actor does not own assigned task')
        path = root / '.arc/assignments.json'
        assignments = load_json(path) if path.exists() else {}
        for assignment in assignments.values():
            if assignment['task'] == task or set(assignment['source'] + assignment['tests']) & set(entry['source'] + entry['tests']):
                raise ArcError(f'{task}: concurrent overlapping assignment {assignment["token"]}')
        token = uuid.uuid4().hex
        architecture = sorted({a for r in entry['requirements'] for a in entries[r]['architecture']})
        assignment = {'token': token, 'task': task, 'actor': actor,
                      'architecture': architecture, 'requirements': entry['requirements'],
                      'dependencies': entry['dependencies'], 'acceptance': entry['acceptance'],
                      'source': entry['source'], 'tests': entry['tests'],
                      'documents': config['documents'], 'fingerprint': digest(texts),
                      'config_fingerprint': digest(config), 'files': scope_files(root), 'expected_evidence': 'Successful bounded execution receipt'}
        assignments[token] = assignment
        write_json(path, assignments)
        return assignment


def handoff(root: Path, token: str, actor: str) -> None:
    """Release an assignment only after unchanged ARC authority and scope checks.

    Specialists propose status changes to the lead; handoff itself never marks a
    task complete. Changed ARC requires a new reconciled assignment, not blind retry.
    """
    with locked(root):
        path = root / '.arc/assignments.json'
        assignments = load_json(path)
        assignment = assignments.get(token)
        if assignment is None or assignment['actor'] != actor:
            raise ArcError('unknown assignment or actor mismatch')
        config, texts, _ = project(root)
        if digest(texts) != assignment['fingerprint'] or digest(config) != assignment['config_fingerprint']:
            raise ArcError('conflicting/stale ARC changes: integration lead must reconcile and reassign')
        current_files = scope_files(root)
        changed = {name for name in current_files.keys() | assignment['files'].keys()
                   if current_files.get(name) != assignment['files'].get(name)}
        allowed = set(assignment['source'] + assignment['tests'])
        # Disjoint concurrent agents may change their own declared files.
        for other in assignments.values():
            allowed.update(other['source'] + other['tests'])
        outside = changed - allowed
        if outside:
            raise ArcError('assignment scope changed outside owned files: ' + ', '.join(sorted(outside)))
        errors = validate(root)
        if errors:
            raise ArcError('\n'.join(errors))
        completed_paths = set(assignment['source'] + assignment['tests'])
        for other_token, other in assignments.items():
            if other_token == token:
                continue
            for name in completed_paths:
                if name in current_files:
                    other['files'][name] = current_files[name]
                else:
                    other['files'].pop(name, None)
        audit_path = root / '.arc/handoffs.json'
        audit = load_json(audit_path) if audit_path.exists() else []
        audit.append(dict(assignment, disposition='handed-off', changed=sorted(changed & completed_paths)))
        write_json(audit_path, audit)
        del assignments[token]
        write_json(path, assignments)


def cancel_claim(root: Path, token: str, actor: str, reason: str) -> None:
    """Let the lead explicitly retire a stale assignment with an audit reason."""
    with locked(root):
        config, _, _ = project(root)
        if actor != config['lead'] or not reason.strip():
            raise ArcError('assignment reconciliation requires lead and reason')
        path = root / '.arc/assignments.json'
        assignments = load_json(path)
        if token not in assignments:
            raise ArcError('unknown assignment')
        audit_path = root / '.arc/handoffs.json'
        audit = load_json(audit_path) if audit_path.exists() else []
        audit.append(dict(assignments[token], disposition='reconciled', reason=reason, lead=actor))
        write_json(audit_path, audit)
        del assignments[token]
        write_json(path, assignments)


def run_evidence(root: Path, task: str, command: list[str], output: str,
                 timeout: int, also_tasks: list[str] | None = None) -> int:
    """Execute an explicitly supplied command and write immutable bounded receipts.

    Commands are argument arrays, never evaluated shell configuration. A failed,
    timed-out, oversized or source-mutating run cannot provide passing acceptance.
    """
    config, _, entries = project(root)
    errors = validate(root)
    if any(not error.startswith('ADOPTION:') for error in errors):
        raise ArcError('Resolve ARC errors before execution: ' + '\n'.join(errors))
    task_ids = list(dict.fromkeys([task] + (also_tasks or [])))
    selected = [entries.get(identifier) for identifier in task_ids]
    entry = entries.get(task)
    if any(item is None or item['kind'] != 'checklist' for item in selected) or not command:
        raise ArcError('select a known task and explicit command after --')
    if not 1 <= timeout <= MAX_RUN_SECONDS:
        raise ArcError(f'timeout must be 1..{MAX_RUN_SECONDS} seconds')
    receipt_path = local(root, output)
    log_path = local(root, output + '.log')
    if receipt_path.exists() or log_path.exists():
        raise ArcError('evidence destination already exists; use a new run identity')
    source_paths = sorted({name for item in selected for name in item.get('source', [])})
    test_paths = sorted({name for item in selected for name in item.get('tests', [])})
    files = source_paths + test_paths
    before = {name: hashlib.sha256(local(root, name).read_bytes()).hexdigest() for name in files}
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    revision = git_output(root, ['rev-parse', 'HEAD'])
    # Stream through a temporary output file with OS file-size limit on POSIX.
    # A reader thread alternative is unnecessary on PDE's Linux target.
    import resource
    def limits() -> None:
        resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_OUTPUT_BYTES, MAX_OUTPUT_BYTES))
    with log_path.open('xb') as stream:
        import signal
        process = None
        try:
            process = subprocess.Popen(command, cwd=root, stdout=stream, stderr=subprocess.STDOUT,
                                       start_new_session=True, preexec_fn=limits)
            result = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            result = 124
        except OSError as exc:
            stream.write(str(exc).encode())
            result = 127
        finally:
            if process is not None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
    after = {name: hashlib.sha256(local(root, name).read_bytes()).hexdigest() if local(root, name).is_file() else 'removed' for name in files}
    if before != after or log_path.stat().st_size >= MAX_OUTPUT_BYTES:
        result = 125
    receipt = {'executed': True, 'exit_code': result, 'tasks': task_ids,
               'command': command, 'environment': platform.platform(),
               'revision': revision.stdout.strip() or 'unversioned: explicit current baseline',
               'started': started, 'finished': datetime.now(timezone.utc).isoformat(),
               'source': source_paths, 'tests': test_paths, 'files': before,
               'task_scopes': {item['id']: {'source': item['source'], 'tests': item['tests'], 'contract': contract(item, entries)} for item in selected},
               'output': output + '.log', 'output_sha256': hashlib.sha256(log_path.read_bytes()).hexdigest()}
    # A unique destination, created with exclusive mode, cannot clobber another run.
    with receipt_path.open('x', encoding='utf-8') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    return result
