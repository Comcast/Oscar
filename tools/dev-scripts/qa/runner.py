#!/usr/bin/env python3
# SPDX-License-Identifier: NOASSERTION
"""Execute repository-owned multi-language QA policy without any Git mutation."""

from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import NoReturn

from components import discover_components
from contracts import (
    PolicyError,
    State,
    Tool,
    baseline_counts,
    diagnostic_counts,
    fingerprint,
    git_identity,
    load_policy,
    local,
)

# Retain bounded diagnostics; overflow is a blocked check, never truncated PASS.
MAX_OUTPUT_BYTES = 8 * 1024 * 1024


class Arguments(argparse.ArgumentParser):
    """Report CLI misuse using the documented exit code three."""

    def error(self, message: str) -> NoReturn:
        """Exit without executing tools when arguments are invalid."""
        self.exit(3, f"Invalid arguments: {message}\n")


def discover(start: Path) -> Path:
    """Find nearest foundation policy or Git root, supporting standalone bundles."""
    for path in (start, *start.parents):
        if (path / ".foundation.json").exists() or (path / ".git").exists():
            return path
    return start


def execute(
    command: list[str], root: Path, timeout: int, environment: dict[str, str] | None = None
) -> tuple[int, str]:
    """Run argv without a shell, bounding output and terminating the process group.

    Args:
        command: Trusted configured executable and literal arguments.
        root: Checkout used as the command working directory.
        timeout: Maximum execution duration in seconds.
    Returns:
        Actual exit code and combined diagnostic output.
    Raises:
        OSError: If the process cannot start.
        PolicyError: If runtime or diagnostic output exceeds its budget.
    """
    with tempfile.TemporaryFile() as output:
        process = subprocess.Popen(
            command,
            cwd=root,
            env=environment,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        deadline = time.monotonic() + timeout
        while process.poll() is None:
            if time.monotonic() > deadline or os.fstat(output.fileno()).st_size > MAX_OUTPUT_BYTES:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                raise PolicyError("Command exceeded timeout or output budget")
            time.sleep(0.02)
        if os.fstat(output.fileno()).st_size > MAX_OUTPUT_BYTES:
            raise PolicyError("Command exceeded output budget")
        output.seek(0)
        return process.returncode, output.read().decode(errors="replace")


def expand(
    command: tuple[str, ...], python: Path, root: Path, environment_root: Path | None = None
) -> list[str]:
    """Expand documented root/environment placeholders without shell evaluation."""
    return [
        arg.replace("{python}", str(python))
        .replace("{root}", str(root))
        .replace("{environment}", str(environment_root or root))
        .replace("{path}", os.environ.get("PATH", ""))
        for arg in command
    ]


def tool_environment(tool: Tool, python: Path, root: Path, environment_root: Path) -> dict[str, str]:
    """Apply explicit component environment without changing the user's shell."""
    return dict(
        os.environ,
        **{key: expand((value,), python, root, environment_root)[0] for key, value in tool.environment},
    )


def run_tool(
    tool: Tool, root: Path, python: Path, check_only: bool, environment_root: Path | None = None
) -> dict[str, object]:
    """Execute one applicable tool and retain failures alongside other tool results."""
    result: dict[str, object] = {
        "name": tool.name,
        "state": State.SKIPPED.value,
        "reason": tool.reason,
        "scope": tool.scope,
        "language": tool.language,
        "component": tool.component,
    }
    if not tool.enabled:
        result["state"] = State.NOT_APPLICABLE.value
        return result
    try:
        cwd = local(root, tool.directory)
        environment = tool_environment(tool, python, root, environment_root or root)
        for name in (*tool.scope, *tool.configs):
            if not local(root, name).exists():
                raise PolicyError(f"Required scope/configuration missing: {name}")
        accepted = baseline_counts(root, tool.baseline, tool.name) if tool.baseline else None
        version_command = expand(tool.version, python, root, environment_root)
        version_code, version = execute(version_command, cwd, min(tool.timeout, 30), environment)
        result.update(version=version.strip(), version_command=version_command)
        if version_code:
            raise PolicyError(f"Version/availability probe failed ({version_code}): {version.strip()}")
        if tool.version_pattern and not re.search(tool.version_pattern, version):
            raise PolicyError(
                f"Incompatible version: expected {tool.version_pattern!r}; got {version.strip()}"
            )
        if check_only:
            result["reason"] = "Configuration and version probe checked; QA not executed"
            return result
        command = expand(tool.command, python, root, environment_root)
        result.update(command=command, started=datetime.now(timezone.utc).isoformat())
        code, output = execute(command, cwd, tool.timeout, environment)
        result.update(exit_code=code, output=output, finished=datetime.now(timezone.utc).isoformat())
        passed = code == 0
        if tool.diagnostics != "exit-code":
            # Native Ruff paths are normalized before baseline comparison.
            output = output.replace(str(root) + os.sep, "")
            findings = diagnostic_counts(output, tool.diagnostics, tool.name)
            if accepted is not None:
                new = findings - accepted
                result.update(
                    historical=dict(findings & accepted), new=dict(new), resolved=dict(accepted - findings)
                )
                passed = code in (0, 1) and not new and (code == 0 or bool(findings))
            else:
                passed = code == 0 and not findings
        result["state"] = State.PASS.value if passed else State.FAIL.value
    except (OSError, ValueError, KeyError) as error:
        result.update(state=State.BLOCKED.value, reason=str(error))
    return result


def main() -> int:
    """Run all configured checks; return 0 success, 1 failure, 2 blocked, 3 CLI error.

    List/check-only do not write evidence or claim QA PASS. Execution writes fresh
    evidence with tested source hashes; prior receipts are never used as a cache.
    """
    parser = Arguments(description=__doc__)
    parser.add_argument(
        "--language",
        action="append",
        choices=("python", "java", "rust"),
        help="Explicit limited scope; repeat to select multiple languages",
    )
    parser.add_argument("--root", type=Path, help="Explicit target; otherwise discover from cwd")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--check-only", action="store_true")
    mode.add_argument("--skip", action="store_true", help="Record authorized SKIPPED QA only")
    parser.add_argument("--evidence", type=Path, help="New evidence file; refuses overwrite")
    parser.add_argument(
        "--environment-root", type=Path, help="Managed environment owner for an isolated Git snapshot"
    )
    parser.add_argument("--source-tree", help="Git helper's candidate tree identifier")
    args = parser.parse_args()
    root = (args.root or discover(Path.cwd())).resolve()
    report: dict[str, object] = {
        "state": State.BLOCKED.value,
        "root": str(root),
        "head": git_identity(root),
        "source_tree": args.source_tree,
        "started": datetime.now(timezone.utc).isoformat(),
        "checks": [],
        "requested_languages": args.language or ["all"],
        "comprehensive": not bool(args.language),
    }
    code = 2
    try:
        before = fingerprint(root)
        report["source_hashes"] = before
        report["discovered_components"] = discover_components(root)
        if args.skip:
            report.update(state=State.SKIPPED.value, reason="Explicit invocation-only software QA bypass")
            print("WARNING: Software QA SKIPPED for this invocation", file=sys.stderr)
            code = 0
        else:
            policy = load_policy(root)
            if args.list:
                for tool in policy.tools if policy else ():
                    print(
                        f"{tool.name}: {'enabled' if tool.enabled else 'disabled'}; {tool.reason}; {tool.language.value} {tool.directory}"
                    )
                print("Discovered (not automatically enabled):", json.dumps(report["discovered_components"]))
                return 0
            elif policy is None:
                report.update(state=State.NOT_APPLICABLE.value, reason="No QA policy adopted")
                code = 0
            else:
                environment = (args.environment_root or root).resolve()
                python = local(environment, str(Path(policy.python).parent)) / Path(policy.python).name
                results: list[dict[str, object]] = []
                verified: set[str] = set()
                result: dict[str, object]
                for tool in policy.tools:
                    if args.language and tool.language not in args.language:
                        result = {
                            "name": tool.name,
                            "language": tool.language,
                            "component": tool.component,
                            "state": State.SKIPPED.value,
                            "reason": "Outside explicit language scope",
                        }
                    elif tool.enabled and not set(tool.dependencies).issubset(verified):
                        result = {
                            "name": tool.name,
                            "language": tool.language,
                            "component": tool.component,
                            "state": State.BLOCKED.value,
                            "reason": "Required prerequisite did not pass",
                        }
                    else:
                        result = run_tool(tool, root, python, args.check_only, environment)
                        if result["state"] == State.PASS.value or (
                            args.check_only and result["state"] == State.SKIPPED.value
                        ):
                            verified.add(tool.name)
                    results.append(result)
                report["checks"] = results
                states = {result["state"] for result in results}
                code = 2 if State.BLOCKED.value in states else 1 if State.FAIL.value in states else 0
                overall = (
                    State.BLOCKED
                    if code == 2
                    else State.FAIL
                    if code == 1
                    else State.SKIPPED
                    if args.check_only
                    else State.PASS
                    if State.PASS.value in states
                    else State.NOT_APPLICABLE
                )
                report["state"] = overall.value
                for result in results:
                    print(f"{result['name']}: {result['state']} ({result['reason']})")
                    if result["state"] in (State.FAIL.value, State.BLOCKED.value):
                        print(result.get("output", ""))
        if before != fingerprint(root):
            report.update(state=State.BLOCKED.value, reason="Source changed during QA")
            code = 2
    except (OSError, ValueError) as error:
        report.update(state=State.BLOCKED.value, reason=str(error))
        code = 2
    report["finished"] = datetime.now(timezone.utc).isoformat()
    if not args.list and not args.check_only:
        stamp = time.time_ns()
        destination = args.evidence or root / "build/python-qa" / f"{stamp}.json"
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("x") as stream:
                json.dump(report, stream, indent=2)
                stream.write("\n")
            print(f"Evidence: {destination}")
        except OSError as error:
            print(f"BLOCKED: Cannot create fresh evidence: {error}", file=sys.stderr)
            return 2
    print(f"Software QA: {report['state']} {report.get('reason', '')}".rstrip())
    return code


if __name__ == "__main__":
    raise SystemExit(main())
