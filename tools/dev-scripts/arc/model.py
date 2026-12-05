#!/usr/bin/env python3
# SPDX-License-Identifier: NOASSERTION
"""Project-local ARC document model; no third-party packages or fixed ARC paths."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from enum import Enum
from pathlib import Path
from typing import Any

# Bound document intake independently of command runtime/output limits.
MAX_DOCUMENT_BYTES = 4 * 1024 * 1024
MAX_ENTRIES = 10000
KINDS = ('architecture', 'requirements', 'checklist')
STATES = {'Proposed', 'Active', 'In Progress', 'Implemented — Pending Validation',
          'Validated', 'Complete', 'Blocked', 'Deferred', 'Superseded', 'Deprecated'}
RETIRED = {'Deferred', 'Superseded', 'Deprecated'}
FINISHED = {'Validated', 'Complete'}


class ArcError(ValueError):
    """Report an actionable invalid project contract without changing its files."""


class EvidenceStorage(Enum):
    """Generated-record retention policy; canonical documents always remain tracked.

    TRACKED preserves the original helper behavior. LOCAL uses Git authority
    history and keeps execution records private to the development checkout.
    """

    TRACKED = 'tracked'
    LOCAL = 'local'


def digest(value: Any) -> str:
    """Hash normalized JSON for stable contract and snapshot identities.

    String inputs retain every source character, including historical whitespace.
    """
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def local(root: Path, name: str) -> Path:
    """Resolve a repository-relative file without traversal or symlink escape.

    Reject absolute paths and parent components even if they resolve inside root.
    """
    if not isinstance(name, str) or not name or Path(name).is_absolute() or '..' in Path(name).parts:
        raise ArcError(f'{name!r}: expected a repository-relative path')
    path = root / name
    if not path.resolve().is_relative_to(root.resolve()):
        raise ArcError(f'{name}: path escapes project')
    return path


def read(path: Path) -> str:
    """Read bounded UTF-8 text; diagnostics retain the failing path."""
    if path.stat().st_size > MAX_DOCUMENT_BYTES:
        raise ArcError(f'{path}: exceeds {MAX_DOCUMENT_BYTES} byte document limit')
    return path.read_text(encoding='utf-8')


def load_json(path: Path) -> Any:
    """Decode bounded JSON and reject repeated object keys rather than overwrite."""
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in items:
            if key in result:
                raise ArcError(f'{path}: duplicate JSON key {key}')
            result[key] = value
        return result
    return json.loads(read(path), object_pairs_hook=pairs)


def anchors(text: str) -> set[str]:
    """Extract plain Markdown headings and explicit HTML anchor identifiers.

    Fenced examples do not create anchors. Duplicate explicit anchors are rejected.
    """
    result: set[str] = set()
    counts: dict[str, int] = {}
    fence = False
    for line in text.splitlines():
        if line.startswith('```'):
            fence = not fence
            continue
        if fence:
            continue
        for anchor in re.findall(r'<a\s+(?:id|name)=[\"\']([^\"\']+)[\"\']', line):
            if anchor in result:
                raise ArcError(f'duplicate anchor {anchor}')
            result.add(anchor)
        if re.match(r'^#{1,6} ', line):
            slug = re.sub(r'[^\w\- ]', '', re.sub(r'^#+ ', '', line).strip().lower()).replace(' ', '-')
            count = counts.get(slug, 0)
            counts[slug] = count + 1
            result.add(slug + (f'-{count}' if count else ''))
    return result


def records(text: str, path: str) -> list[dict[str, Any]]:
    """Parse ARC JSON fences appended to an original canonical document.

    Multiple blocks support append-only additions; duplicate IDs are checked globally.
    """
    result: list[dict[str, Any]] = []
    for block in re.findall(r'^```arc\n(.*?)^```\s*$', text, re.M | re.S):
        def unique(items: list[tuple[str, Any]]) -> dict[str, Any]:
            values: dict[str, Any] = {}
            for key, value in items:
                if key in values:
                    raise ArcError(f'{path}: duplicate JSON key {key}')
                values[key] = value
            return values
        parsed = json.loads(block, object_pairs_hook=unique)
        if not isinstance(parsed, list) or not all(isinstance(item, dict) for item in parsed):
            raise ArcError(f'{path}: arc fence must contain an array of entry objects')
        result.extend(parsed)
    if len(result) > MAX_ENTRIES:
        raise ArcError(f'{path}: too many ARC entries')
    return result


def project(root: Path) -> tuple[dict[str, Any], dict[str, str], dict[str, dict[str, Any]]]:
    """Discover registered canonical paths and parse entries without modifying files.

    Metadata selects authorities; requirements remain in those documents themselves.
    """
    config = load_json(root / '.foundation.json').get('arc')
    if not isinstance(config, dict) or config.get('version') != 1:
        raise ArcError('.foundation.json: register ARC version 1 with init or adopt')
    try:
        EvidenceStorage(config.get('evidence_storage', EvidenceStorage.TRACKED.value))
    except (ValueError, TypeError):
        raise ArcError('.foundation.json: evidence_storage must be tracked or local') from None
    documents = config.get('documents', {})
    if not isinstance(documents, dict) or not all(isinstance(v, str) for v in documents.values()):
        raise ArcError('.foundation.json: documents must map roles to path strings')
    for field in ('legacy', 'subordinate', 'scan_roots', 'document_revisions', 'migrations'):
        if field in config and not isinstance(config[field], list):
            raise ArcError(f'.foundation.json: {field} must be a list')
    for field in ('legacy', 'document_revisions', 'migrations'):
        if not all(isinstance(value, dict) for value in config.get(field, [])):
            raise ArcError(f'.foundation.json: {field} must contain objects')
    for field in ('subordinate', 'scan_roots'):
        if not all(isinstance(value, str) for value in config.get(field, [])):
            raise ArcError(f'.foundation.json: {field} must contain path strings')
    if not isinstance(config.get('status_map', {}), dict):
        raise ArcError('.foundation.json: status_map must be a mapping')
    if not all(isinstance(k, str) and isinstance(v, str) for k, v in config.get('status_map', {}).items()):
        raise ArcError('.foundation.json: status_map labels must be strings')
    if set(documents) != set(KINDS) or len(set(documents.values())) != 3:
        raise ArcError('.foundation.json: designate exactly one distinct document per ARC role')
    if config.get('mode') not in {'strict', 'staged'} or not config.get('lead'):
        raise ArcError('.foundation.json: require strict/staged mode and integration lead')
    texts: dict[str, str] = {}
    entries: dict[str, dict[str, Any]] = {}
    for kind, name in documents.items():
        text = read(local(root, name))
        texts[name] = text
        for entry in records(text, name):
            identifier = entry.get('id')
            if not isinstance(identifier, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_.:-]*', identifier):
                raise ArcError(f'{name}: invalid stable ID {identifier!r}')
            if identifier in entries:
                raise ArcError(f'{name}: duplicate ID {identifier}')
            if entry.get('kind') != kind:
                raise ArcError(f'{name}: {identifier}: wrong authority for kind {entry.get("kind")}')
            for field in ('requirements', 'architecture', 'tasks', 'dependencies', 'source',
                          'tests', 'evidence', 'historical_evidence', 'planned', 'predecessors'):
                if field in entry and (not isinstance(entry[field], list) or not all(isinstance(value, str) for value in entry[field])):
                    raise ArcError(f'{name}: {identifier}: {field} must be a list of strings')
            for field in ('kind', 'anchor', 'title', 'owner', 'state', 'acceptance', 'reason', 'successor'):
                if field in entry and not isinstance(entry[field], str):
                    raise ArcError(f'{name}: {identifier}: {field} must be text')
            if 'revisions' in entry and (not isinstance(entry['revisions'], list) or not all(isinstance(value, dict) for value in entry['revisions'])):
                raise ArcError(f'{name}: {identifier}: revisions must be objects')
            entries[identifier] = dict(entry, document=name)
    return config, texts, entries


def state(entry: dict[str, Any], config: dict[str, Any]) -> str:
    """Map local labels to standard lifecycle states without rewriting local labels."""
    label = entry.get('state', '')
    return config.get('status_map', {}).get(label, label)


def snapshot(root: Path) -> dict[str, Any]:
    """Capture original documents and parsed contracts for attributable history."""
    config, texts, entries = project(root)
    files: dict[str, str] = {}
    evidence_files: dict[str, str] = {}
    for entry in entries.values():
        for name in entry.get('source', []) + entry.get('tests', []):
            path = local(root, name)
            if path.is_file():
                files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        for name in entry.get('evidence', []) + entry.get('historical_evidence', []):
            path = local(root, name)
            if path.is_file():
                evidence_files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
                receipt = load_json(path)
                output = local(root, receipt['output'])
                evidence_files[receipt['output']] = hashlib.sha256(output.read_bytes()).hexdigest()
    return {'documents': config['documents'], 'texts': texts, 'entries': entries,
            'files': files, 'evidence_files': evidence_files, 'status_map': config.get('status_map', {})}


def contract(entry: dict[str, Any], entries: dict[str, dict[str, Any]]) -> str:
    """Identify a task's validation scope independently of mutable completion state.

    Evidence becomes stale when acceptance, ownership, dependency or governing
    requirement meaning changes, even if the implementation bytes do not.
    """
    fields = ('id', 'title', 'owner', 'acceptance', 'requirements', 'dependencies', 'source', 'tests')
    requirements = {name: {key: entries[name].get(key) for key in
                          ('title', 'acceptance', 'approved', 'architecture')}
                    for name in entry.get('requirements', []) if name in entries}
    return digest({'task': {key: entry.get(key) for key in fields}, 'requirements': requirements})


def git_output(root: Path, arguments: list[str], text: bool = True) -> subprocess.CompletedProcess[Any]:
    """Read optional Git evidence, treating absent Git as an unversioned project."""
    try:
        return subprocess.run(['git', *arguments], cwd=root, capture_output=True, text=text)
    except FileNotFoundError:
        empty = '' if text else b''
        return subprocess.CompletedProcess(['git', *arguments], 1, empty, empty)


def git_snapshot(root: Path) -> dict[str, Any] | None:
    """Read the previous committed authorities, including IDs newer than baseline.

    A commit is historical evidence, not a claim of milestone approval. Reading its
    original paths prevents a new metadata baseline from erasing intervening IDs.
    """
    previous = git_output(root, ['show', 'HEAD:.foundation.json'])
    if previous.returncode:
        return None
    config = json.loads(previous.stdout).get('arc')
    if not config:
        return None
    texts: dict[str, str] = {}
    entries: dict[str, dict[str, Any]] = {}
    files: dict[str, str] = {}
    evidence_files: dict[str, str] = {}
    for kind, name in config['documents'].items():
        content = git_output(root, ['show', f'HEAD:{name}'])
        if content.returncode:
            raise ArcError(f'{name}: registered Git authority is absent from HEAD')
        texts[name] = content.stdout
        for entry in records(content.stdout, name):
            entries[entry['id']] = dict(entry, document=name)
            for filename in entry.get('source', []) + entry.get('tests', []):
                source = git_output(root, ['show', f'HEAD:{filename}'], text=False)
                if source.returncode == 0:
                    files[filename] = hashlib.sha256(source.stdout).hexdigest()
            for filename in entry.get('evidence', []) + entry.get('historical_evidence', []):
                evidence = git_output(root, ['show', f'HEAD:{filename}'], text=False)
                if evidence.returncode == 0:
                    evidence_files[filename] = hashlib.sha256(evidence.stdout).hexdigest()
                    output = json.loads(evidence.stdout)['output']
                    log = git_output(root, ['show', f'HEAD:{output}'], text=False)
                    if log.returncode == 0:
                        evidence_files[output] = hashlib.sha256(log.stdout).hexdigest()
    return {'documents': config['documents'], 'texts': texts, 'entries': entries,
            'files': files, 'evidence_files': evidence_files,
            'status_map': config.get('status_map', {}),
            'actor': 'Git history', 'reference': 'HEAD registered ARC checkpoint'}
