#!/usr/bin/env python3
# SPDX-License-Identifier: NOASSERTION
"""Initialize, adopt, validate and govern a project's original ARC records."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

# Inspection must not create bytecode caches in a freshly copied project.
sys.dont_write_bytecode = True

from model import ArcError, KINDS, project
from operations import accept_baseline, cancel_claim, claim, handoff, initialize, run_evidence
from validation import validate


def main() -> int:
    """Dispatch explicit local operations; checks never execute configured commands."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest='action', required=True)
    for action in ('init', 'adopt'):
        child = commands.add_parser(action)
        for kind in KINDS:
            child.add_argument('--' + kind, required=True)
        child.add_argument('--lead', required=True)
        child.add_argument('--reason', default='')
    child = commands.add_parser('check')
    child.add_argument('--gate', choices=['check', 'prepare', 'complete', 'milestone'], default='check')
    child.add_argument('--task')
    child.add_argument('--allow-staged', action='store_true', help='report legacy gaps without claiming full compliance')
    child = commands.add_parser('baseline')
    child.add_argument('--actor', required=True)
    child.add_argument('--reference', required=True)
    child = commands.add_parser('claim')
    child.add_argument('--actor', required=True)
    child.add_argument('--task', required=True)
    for action in ('handoff', 'reconcile'):
        child = commands.add_parser(action)
        child.add_argument('--actor', required=True)
        child.add_argument('--token', required=True)
        if action == 'reconcile':
            child.add_argument('--reason', required=True)
    commands.add_parser('status')
    child = commands.add_parser('run')
    child.add_argument('--task', required=True)
    child.add_argument('--output', required=True)
    child.add_argument('--also-task', action='append', default=[])
    child.add_argument('--timeout', type=int, default=300)
    child.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if args.action in {'init', 'adopt'}:
            initialize(root, {kind: getattr(args, kind) for kind in KINDS}, args.lead,
                       args.action == 'adopt', args.reason)
        elif args.action == 'check':
            errors = validate(root, args.gate, args.task)
            for error in errors:
                print(error)
            allowed = args.allow_staged and args.gate != 'milestone'
            blocking = [e for e in errors if not (allowed and e.startswith('ADOPTION:'))]
            if blocking:
                return 1
            print('ARC: staged adoption; NOT fully compliant' if errors else 'ARC: traceability and history checks passed')
        elif args.action == 'baseline':
            accept_baseline(root, args.actor, args.reference)
        elif args.action == 'claim':
            print(json.dumps(claim(root, args.actor, args.task), indent=2))
        elif args.action == 'handoff':
            handoff(root, args.token, args.actor)
        elif args.action == 'reconcile':
            cancel_claim(root, args.token, args.actor, args.reason)
        elif args.action == 'status':
            config, _, entries = project(root)
            reverse = {key: {'document': value['document'], 'anchor': value['anchor'],
                             'state': value['state'], 'owner': value['owner'],
                             'requirements': value.get('requirements', []),
                             'architecture': value.get('architecture', []),
                             'tasks': value.get('tasks', []), 'source': value.get('source', []),
                             'tests': value.get('tests', []), 'evidence': value.get('evidence', [])}
                       for key, value in entries.items()}
            indexes = {field: {} for field in ('source', 'tests', 'evidence')}
            for identifier, entry in entries.items():
                for field, index in indexes.items():
                    for name in entry.get(field, []) + (entry.get('historical_evidence', []) if field == 'evidence' else []):
                        index.setdefault(name, []).append(identifier)
            print(json.dumps({'registration': config, 'entries': reverse, 'reverse_indexes': indexes}, indent=2))
        elif args.action == 'run':
            command = args.command[1:] if args.command[:1] == ['--'] else args.command
            return run_evidence(root, args.task, command, args.output, args.timeout, args.also_task)
    except (ArcError, OSError, ValueError, TypeError, KeyError) as exc:
        print(f'ARC ERROR: {exc}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
