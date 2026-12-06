#!/usr/bin/env python3
# SPDX-License-Identifier: NOASSERTION
"""Validate an isolated exact Git candidate without modifying the real index."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def git(root: Path, *arguments: str, environment: dict[str, str] | None = None) -> str:
    """Run a checked Git operation and return its trimmed textual result."""
    return subprocess.check_output(["git", *arguments], cwd=root, env=environment, text=True).strip()


def main() -> int:
    """Print only the tested tree on stdout; send QA summaries to stderr.

    Save previews selected paths atop the existing index. Push uses HEAD. The
    temporary checkout retains symlinks, and managed tools come from the original
    environment. Snapshot tools must not depend on ignored build artifacts.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("save", "push"))
    parser.add_argument("--skip-qa", action="store_true")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_intermixed_args()
    root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel"))
    git_directory = Path(git(root, "rev-parse", "--absolute-git-dir"))
    with tempfile.TemporaryDirectory(prefix="pde-qa-") as temporary:
        work = Path(temporary)
        index = work / "index"
        env = dict(os.environ, GIT_INDEX_FILE=str(index))
        if args.operation == "save":
            original = Path(git(root, "rev-parse", "--git-path", "index"))
            if not original.is_absolute():
                original = root / original
            if original.exists():
                shutil.copy2(original, index)
            else:
                git(root, "read-tree", "--empty", environment=env)
            if args.paths:
                git(root, "--literal-pathspecs", "add", "--", *args.paths, environment=env)
        else:
            git(root, "read-tree", "HEAD", environment=env)
        tree = git(root, "write-tree", environment=env)
        snapshot = work / "source"
        snapshot.mkdir()
        git(root, "checkout-index", "--all", f"--prefix={snapshot}{os.sep}", environment=env)
        evidence = git_directory / "python-qa" / f"{args.operation}-{time.time_ns()}.json"
        runner = Path(__file__).with_name("runner.py")
        command = [
            sys.executable,
            "-B",
            str(runner),
            "--root",
            str(snapshot),
            "--environment-root",
            str(root),
            "--source-tree",
            tree,
            "--evidence",
            str(evidence),
        ]
        if args.skip_qa:
            command.append("--skip")
        result = subprocess.run(command, stdout=sys.stderr, check=False)
        if result.returncode:
            return result.returncode
        print(tree)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
