#!/usr/bin/env python3
# SPDX-License-Identifier: NOASSERTION
"""Read-only graph, lifecycle, execution-receipt and preservation checks."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from model import (ArcError, EvidenceStorage, FINISHED, RETIRED, STATES, anchors, contract, digest, git_output, git_snapshot, load_json,
                   local, project, read, state)


def validate(root: Path, gate: str = 'check', task: str | None = None,
             baseline: bool = True) -> list[str]:
    """Return all actionable diagnostics for a registered project and selected gate.

    No subprocess from project configuration or evidence is executed here.
    Staged adoption is always reported; execution gates require strict registration.
    """
    errors: list[str] = []
    config, texts, entries = project(root)
    storage = EvidenceStorage(config.get('evidence_storage', EvidenceStorage.TRACKED.value))
    baseline_path = local(root, config.get('baseline', '.arc/baseline.json'))
    accepted = (load_json(baseline_path).get('snapshots', [])
                if storage is EvidenceStorage.TRACKED and baseline_path.exists() else [])
    prior = git_snapshot(root) if baseline else None
    historical_files = {name for snap in accepted + ([prior] if prior else []) for name in snap.get('files', {})}

    def problem(entry: dict[str, Any], message: str) -> None:
        errors.append(f'{entry["document"]}: {entry["id"]}: {message}')

    def reference(name: str, origin: Path | None = None) -> None:
        target, _, fragment = unquote(name).partition('#')
        relative = str((origin / target) if origin else target)
        # Markdown-relative parents are allowed only after canonical normalization.
        if origin:
            resolved = (root / relative).resolve()
            if not resolved.is_relative_to(root.resolve()):
                raise ArcError(f'{name}: link escapes project')
            relative = str(resolved.relative_to(root.resolve()))
        path = local(root, relative)
        if storage is EvidenceStorage.LOCAL and Path(relative).parts[0] == '.arc':
            return  # Local records are citations, not checkout dependencies.
        if not path.is_file():
            raise ArcError(f'{name}: missing file')
        if fragment and fragment not in anchors(read(path)):
            raise ArcError(f'{name}: missing anchor {fragment}')

    if not entries:
        errors.append('.foundation.json: no structured ARC entries; adoption is incomplete')
    legacy = config.get('legacy', [])
    if config['mode'] == 'staged':
        errors.append('ADOPTION: staged registration is not fully compliant')
        if not legacy:
            errors.append('SCHEMA: staged adoption must identify legacy paths and missing coverage reasons')
    elif legacy:
        errors.append('SCHEMA: strict registration must reconcile remaining legacy gaps')
    for gap in legacy:
        if not isinstance(gap, dict) or not gap.get('reason'):
            errors.append('SCHEMA: legacy exception needs path and reason')
        else:
            try:
                reference(gap['path'])
            except (ArcError, OSError, KeyError) as exc:
                errors.append(f'SCHEMA: legacy {exc}')

    for name, text in texts.items():
        for link in re.findall(r'(?<!!)\[[^\]]*\]\(([^)]+)\)', text):
            if '://' in link or link.startswith('mailto:'):
                continue
            try:
                reference(link, Path(name).parent)
            except (ArcError, OSError) as exc:
                errors.append(f'{name}: {exc}')

    relations = {'architecture': ('requirements', 'requirements'),
                 'requirements': ('tasks', 'checklist'),
                 'checklist': ('requirements', 'requirements')}
    for entry in entries.values():
        lifecycle = state(entry, config)
        if lifecycle not in STATES:
            problem(entry, f'unknown lifecycle state {lifecycle!r}')
        if not entry.get('title') or not entry.get('owner'):
            problem(entry, 'require title and owner')
        if entry.get('anchor') not in anchors(texts[entry['document']]):
            problem(entry, 'stable anchor is missing from canonical document')
        if lifecycle in RETIRED and not entry.get('reason'):
            problem(entry, f'{lifecycle} requires an explicit reason')
        if lifecycle in {'Deprecated', 'Superseded'} and not entry.get('reference'):
            problem(entry, f'{lifecycle} requires a change reference')
        if lifecycle == 'Superseded':
            successor = entries.get(entry.get('successor', ''))
            if successor is None or successor['kind'] != entry['kind'] or successor['id'] == entry['id']:
                problem(entry, 'Superseded requires a valid same-kind successor')
            elif entry['id'] not in successor.get('predecessors', []):
                problem(entry, 'successor must retain predecessor return link')
        for predecessor in entry.get('predecessors', []):
            if predecessor not in entries or entries[predecessor].get('successor') != entry['id']:
                problem(entry, f'broken predecessor link {predecessor}')
        key, target_kind = relations[entry['kind']]
        targets = entry.get(key, [])
        if not isinstance(targets, list) or not all(isinstance(item, str) for item in targets):
            problem(entry, f'{key} must be a list of identifiers')
            continue
        if not targets and lifecycle not in RETIRED:
            problem(entry, f'missing {key} return links')
        for identifier in targets:
            other = entries.get(identifier)
            if other is None or other['kind'] != target_kind:
                problem(entry, f'{key}: unknown or wrong-kind ID {identifier}')
                continue
            reverse = 'architecture' if entry['kind'] == 'architecture' else (
                'requirements' if entry['kind'] == 'requirements' else 'tasks')
            if entry['id'] not in other.get(reverse, []):
                problem(entry, f'{identifier}: missing reverse {reverse} link')
            if entry['kind'] == 'checklist' and lifecycle not in RETIRED and state(other, config) in {'Deprecated', 'Superseded'}:
                problem(entry, f'active entry references retired contract {identifier}')
        if entry['kind'] == 'requirements':
            owners = entry.get('architecture', [])
            if not owners:
                problem(entry, 'require valid architecture basis')
            for owner in owners:
                other = entries.get(owner)
                if other is None or other['kind'] != 'architecture':
                    problem(entry, f'unknown architecture owner {owner}')
                elif entry['id'] not in other.get('requirements', []):
                    problem(entry, f'{owner}: missing requirement return link')
                elif lifecycle not in RETIRED and state(other, config) in {'Deprecated', 'Superseded'}:
                    problem(entry, f'active requirement references retired architecture {owner}')
            if lifecycle not in RETIRED and targets and not any(t in entries and state(entries[t], config) not in RETIRED for t in targets):
                problem(entry, 'active requirement has no active delivery task; record explicit disposition')
            if not entry.get('acceptance'):
                problem(entry, 'missing observable acceptance')
        if entry['kind'] != 'checklist':
            continue
        if not entry.get('acceptance') or 'dependencies' not in entry:
            problem(entry, 'require acceptance and explicit dependencies')
        if lifecycle not in {'Proposed', *RETIRED}:
            for requirement in targets:
                if requirement in entries and entries[requirement].get('approved') is not True:
                    problem(entry, f'{requirement}: governing requirement is not approved')
        for dependency in entry.get('dependencies', []):
            other = entries.get(dependency)
            if other is None or other['kind'] != 'checklist':
                problem(entry, f'unknown task dependency {dependency}')
            elif entry['kind'] == 'checklist' and lifecycle not in RETIRED and state(other, config) in {'Deprecated', 'Superseded'}:
                problem(entry, f'active task depends on retired task {dependency}')
        for field in ('source', 'tests'):
            paths = entry.get(field, [])
            if not paths:
                problem(entry, f'missing {field} ownership')
            for name in paths:
                try:
                    if (name in entry.get('planned', []) and lifecycle not in FINISHED) or (lifecycle in {'Deprecated', 'Superseded'} and (name in historical_files or storage is EvidenceStorage.LOCAL)):
                        local(root, name)
                    else:
                        reference(name)
                except (ArcError, OSError) as exc:
                    problem(entry, f'{field}: {exc}')
        evidence = entry.get('evidence', [])
        if set(evidence) & set(entry.get('historical_evidence', [])):
            problem(entry, 'current and historical evidence must not overlap')
        if lifecycle in FINISHED and not evidence:
            problem(entry, 'completed task lacks executed evidence')
        receipts = evidence + entry.get('historical_evidence', [])
        if storage is EvidenceStorage.LOCAL:
            # CI checks the tracked documents. Acceptance checks still verify
            # actual execution for the selected task, without requiring every
            # historical developer's private records in a fresh checkout.
            receipts = evidence if (gate == 'milestone' or (gate == 'complete' and entry['id'] == task)) else []
        for name in receipts:
            try:
                receipt = load_json(local(root, name))
                scope = receipt.get('task_scopes', {}).get(entry['id'], receipt)
                if (receipt.get('executed') is not True or receipt.get('exit_code') != 0
                        or entry['id'] not in receipt.get('tasks', [])
                        or (name in evidence and lifecycle not in {'Deprecated', 'Superseded'} and (scope.get('tests') != entry.get('tests') or scope.get('source') != entry.get('source') or scope.get('contract') != contract(entry, entries)))):
                    raise ArcError('receipt is failed, planned or lacks exact task/source/test linkage')
                for field in ('command', 'environment', 'revision', 'started', 'finished', 'output_sha256'):
                    if not receipt.get(field):
                        raise ArcError(f'receipt missing {field}')
                output = local(root, receipt['output'])
                import hashlib
                if hashlib.sha256(output.read_bytes()).hexdigest() != receipt['output_sha256']:
                    raise ArcError('execution output digest differs')
                for filename in ([] if name not in evidence or lifecycle in {'Deprecated', 'Superseded'} else entry.get('source', []) + entry.get('tests', [])):
                    current = hashlib.sha256(local(root, filename).read_bytes()).hexdigest()
                    if receipt.get('files', {}).get(filename) != current:
                        raise ArcError(f'{filename}: stale execution evidence')
            except (ArcError, OSError, ValueError, KeyError, TypeError) as exc:
                problem(entry, f'evidence {name}: {exc}')

    # Iterative depth-first traversal is linear in vertices plus edges and bounded
    # by the entry limit; no Python recursion limit for long project checklists.
    colors: dict[str, int] = {}
    for identifier, entry in entries.items():
        if entry['kind'] != 'checklist' or colors.get(identifier):
            continue
        stack = [(identifier, False)]
        while stack:
            current, leaving = stack.pop()
            if leaving:
                colors[current] = 2
                continue
            if colors.get(current) == 1:
                errors.append(f'{current}: dependency cycle')
                continue
            if colors.get(current) == 2:
                continue
            colors[current] = 1
            stack.append((current, True))
            for dependency in entries[current].get('dependencies', []):
                if dependency in entries:
                    stack.append((dependency, False))

    canonical = set(texts)
    subordinate = set(config.get('subordinate', []))
    candidates = set(root.glob('*.md'))
    for directory in config.get('scan_roots', ['docs']):
        candidates.update(local(root, directory).rglob('*.md'))
    for path in candidates:
        name = str(path.relative_to(root))
        if name in canonical or 'local' in path.parts:
            continue
        local(root, name)
        text = read(path)
        suspicious = re.search(r'(?:new|updated|replacement|feature)[-_](?:architecture|requirements|checklist|arc)|(?:architecture|requirements|checklist)[-_]v\d', path.stem)
        if ('```arc\n' in text or '<!-- arc:canonical -->' in text or suspicious) and name not in subordinate:
            errors.append(f'{name}: competing ARC authority; register subordinate evidence or reconcile original')
        if name in subordinate and '```arc\n' in text:
            errors.append(f'{name}: subordinate records may not declare authoritative arc entries')

    if baseline:
        errors.extend(history(root, config, texts, entries, prior))
    if gate != 'check':
        selected = [entries.get(task)] if task else []
        if gate == 'milestone':
            selected = [e for e in entries.values() if e['kind'] == 'checklist' and state(e, config) not in RETIRED]
        if not selected or any(e is None or e['kind'] != 'checklist' for e in selected):
            errors.append(f'{gate}: select a registered checklist task')
        for entry in (e for e in selected if e):
            lifecycle = state(entry, config)
            if gate == 'prepare' and lifecycle not in {'Active', 'In Progress'}:
                problem(entry, 'implementation gate requires Active or In Progress')
            if gate in {'complete', 'milestone'} and lifecycle not in FINISHED:
                problem(entry, 'acceptance gate requires Validated or Complete with evidence')
            for dependency in entry.get('dependencies', []):
                if dependency in entries and state(entries[dependency], config) not in FINISHED:
                    problem(entry, f'prerequisite {dependency} is not validated')
    return errors


def history(root: Path, config: dict[str, Any], texts: dict[str, str],
            entries: dict[str, dict[str, Any]], prior: dict[str, Any] | None = None) -> list[str]:
    """Compare immutable accepted snapshots, plus tracked baseline history.

    Explicit revision records authorize compatible edits; historical evidence and
    IDs remain retained. Tracked storage requires its accepted baseline; local
    storage checks available Git authority history without generated-file dependencies.
    """
    errors: list[str] = []
    storage = EvidenceStorage(config.get('evidence_storage', EvidenceStorage.TRACKED.value))
    name = config.get('baseline', '.arc/baseline.json')
    snapshots = []
    if storage is EvidenceStorage.TRACKED:
        path = local(root, name)
        if not path.exists():
            return [f'{name}: establish an explicit accepted baseline before compliance']
        baseline = load_json(path)
        snapshots = baseline.get('snapshots', [])
        if not snapshots:
            return [f'{name}: accepted baseline has no snapshots']
    registered = git_output(root, ['show', 'HEAD:.foundation.json'])
    if registered.returncode == 0:
        old_config = json.loads(registered.stdout).get('arc')
        if old_config:
            if old_config.get('baseline', '.arc/baseline.json') != name:
                errors.append(f'{name}: accepted baseline path cannot be replaced')
            for kind, old_path in old_config['documents'].items():
                new_path = config['documents'][kind]
                if new_path != old_path and not any(m.get('from') == old_path and m.get('to') == new_path and m.get('reason') and m.get('reference') for m in config.get('migrations', [])):
                    errors.append(f'{old_path}: unauthorized Git canonical replacement')
    if storage is EvidenceStorage.TRACKED:
        previous = git_output(root, ['show', f'HEAD:{name}'])
        if previous.returncode == 0:
            old = json.loads(previous.stdout).get('snapshots', [])
            if snapshots[:len(old)] != old:
                errors.append(f'{name}: accepted Git baseline was deleted or rewritten')
    for accepted in snapshots + ([prior] if prior else []):
        if not accepted.get('reference') or not accepted.get('actor'):
            errors.append(f'{name}: baseline lacks acceptance reference/actor')
        for kind, old_path in accepted['documents'].items():
            new_path = config['documents'][kind]
            if new_path != old_path:
                mappings = config.get('migrations', [])
                if not any(m.get('from') == old_path and m.get('to') == new_path
                           and m.get('reason') and m.get('reference') for m in mappings):
                    errors.append(f'{old_path}: unauthorized canonical replacement by {new_path}')
        for old_path, old_text in accepted['texts'].items():
            kind = next(k for k, v in accepted['documents'].items() if v == old_path)
            new_text = texts[config['documents'][kind]]
            if not new_text.startswith(old_text):
                revisions = config.get('document_revisions', [])
                if not any(r.get('previous') == digest(old_text) and r.get('path') == old_path
                           and r.get('reason') and r.get('reference') for r in revisions):
                    errors.append(f'{old_path}: historical document changed; record reviewed revision with previous digest')
        for evidence_path, expected in (accepted.get('evidence_files', {}).items()
                                        if storage is EvidenceStorage.TRACKED else []):
            import hashlib
            evidence_file = local(root, evidence_path)
            if not evidence_file.is_file() or hashlib.sha256(evidence_file.read_bytes()).hexdigest() != expected:
                errors.append(f'{evidence_path}: accepted evidence removed or rewritten')
        for identifier, old_entry in accepted['entries'].items():
            new_entry = entries.get(identifier)
            if new_entry is None:
                errors.append(f'{old_entry["document"]}: {identifier}: historical ID silently removed')
                continue
            # State, execution results and relationships can evolve, but contract
            # meaning requires an explicit compatible revision or successor.
            contract = ('title', 'acceptance', 'kind', 'owner', 'anchor')
            if any(old_entry.get(k) != new_entry.get(k) for k in contract):
                revisions = new_entry.get('revisions', [])
                if not any(r.get('previous') == digest(old_entry) and r.get('reason')
                           and r.get('reference') and r.get('compatible') is True for r in revisions):
                    errors.append(f'{identifier}: accepted meaning changed without compatible revision; use successor for incompatible change')
            for evidence in old_entry.get('evidence', []) + old_entry.get('historical_evidence', []):
                if evidence not in new_entry.get('evidence', []) + new_entry.get('historical_evidence', []):
                    errors.append(f'{identifier}: accepted evidence {evidence} lost attribution')
            if state(old_entry, {'status_map': accepted.get('status_map', {})}) in {'Deprecated', 'Superseded'}:
                if state(new_entry, config) != state(old_entry, {'status_map': accepted.get('status_map', {})}) or new_entry.get('reason') != old_entry.get('reason') or new_entry.get('successor') != old_entry.get('successor'):
                    errors.append(f'{identifier}: historical retirement disposition changed')
    return errors
