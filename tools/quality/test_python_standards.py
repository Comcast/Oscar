# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Exercise adopted QA and exact-tree Git guards with disposable source repositories."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class PythonStandardsTest(unittest.TestCase):
    """Initialize all required fixture attributes in setUp before each isolated check."""

    temporary: tempfile.TemporaryDirectory[str]
    root: Path
    environment: dict[str, str]

    def setUp(self) -> None:
        """Create a local-only Git repository with one controlled native QA check."""
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.environment = dict(
            os.environ,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL="/dev/null",
            GIT_TERMINAL_PROMPT="0",
        )
        self._git("init", "-b", "master")
        self._git("config", "user.name", "QA Fixture")
        self._git("config", "user.email", "qa@example.invalid")
        shutil.copytree(
            ROOT / "tools/dev-scripts/qa",
            self.root / "tools/dev-scripts/qa",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        helper = self.root / "tools/git/git-save.sh"
        helper.parent.mkdir()
        shutil.copy2(ROOT / "tools/git/git-save.sh", helper)
        interpreter = self.root / ".venv-python-build/bin/python"
        interpreter.parent.mkdir(parents=True)
        interpreter.symlink_to(sys.executable)
        (self.root / ".gitignore").write_text(
            ".venv-python-build/\nbuild/\n__pycache__/\n"
        )
        (self.root / "sample.py").write_text('"""Valid fixture source."""\n')
        (self.root / "check.py").write_text(
            "from pathlib import Path\n"
            "raise SystemExit(1 if 'BROKEN' in Path('sample.py').read_text() else 0)\n"
        )
        self._policy()
        self._git("add", ".")
        self._git("commit", "-m", "Initial fixture")

    def _run(self, *command: str) -> subprocess.CompletedProcess[str]:
        """Capture one bounded fixture command without external Git credentials."""
        return subprocess.run(
            command,
            cwd=self.root,
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    def _git(self, *arguments: str) -> str:
        """Require success when preparing or inspecting the isolated Git fixture."""
        completed = self._run("git", *arguments)
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        return completed.stdout.strip()

    def _policy(self, *, available: bool = True) -> None:
        """Write an owned versioned QA policy; availability failures are deliberate."""
        probe = "print('fixture 1.0')" if available else "raise SystemExit(2)"
        policy = {
            "python_qa": {
                "version": 1,
                "python": ".venv-python-build/bin/python",
                "tools": [
                    {
                        "name": "fixture",
                        "enabled": True,
                        "reason": "Controlled QA regression fixture",
                        "command": ["{python}", "-I", "check.py"],
                        "version": ["{python}", "-c", probe],
                        "scope": ["sample.py"],
                        "configs": [],
                        "timeout": 5,
                    }
                ],
            }
        }
        (self.root / ".foundation.json").write_text(json.dumps(policy))

    def test_passing_execution_records_source_and_never_reuses_evidence(self) -> None:
        """A passing command must create fresh source-bound evidence on every run."""
        for _ in range(2):
            completed = self._run(sys.executable, "tools/dev-scripts/qa/runner.py")
            self.assertEqual(
                0, completed.returncode, completed.stdout + completed.stderr
            )
            self.assertIn("Software QA: PASS", completed.stdout)
        reports = list((self.root / "build/python-qa").glob("*.json"))
        self.assertEqual(2, len(reports))
        report: object = json.loads(reports[0].read_text())
        self.assertIsInstance(report, dict)
        if isinstance(report, dict):
            self.assertEqual("PASS", report["state"])
            self.assertIn("sample.py", report["source_hashes"])

    def test_unix_ci_provisions_the_managed_environment_before_quality(self) -> None:
        """Every Unix matrix job must supply managed QA tools before source validation."""
        workflow = (ROOT / ".github/workflows/ci.yml").read_text()
        quality = workflow.split("- name: Unix quality and tooling checks", 1)[1]
        quality = quality.split("- name: Build JARs and run JUnit tests", 1)[0]
        setup = "./install.sh --python --development"
        self.assertIn(setup, quality)
        self.assertLess(quality.index(setup), quality.index("tools/run-all.sh"))

    def test_missing_enabled_tool_blocks_and_failed_check_fails(self) -> None:
        """Unavailable enabled tools and real diagnostics must both stop acceptance."""
        self._policy(available=False)
        blocked = self._run(sys.executable, "tools/dev-scripts/qa/runner.py")
        self.assertEqual(2, blocked.returncode)
        self.assertIn("Software QA: BLOCKED", blocked.stdout)
        self._policy()
        (self.root / "sample.py").write_text("BROKEN\n")
        failed = self._run(sys.executable, "tools/dev-scripts/qa/runner.py")
        self.assertEqual(1, failed.returncode)
        self.assertIn("Software QA: FAIL", failed.stdout)

    def test_exact_staged_tree_cannot_be_hidden_by_working_changes(self) -> None:
        """Validate staged bytes while preserving the real index and working tree."""
        source = self.root / "sample.py"
        source.write_text("BROKEN\n")
        self._git("add", "sample.py")
        source.write_text('"""Good unstaged source."""\n')
        staged_tree = self._git("write-tree")
        failed = self._run(
            sys.executable, "tools/dev-scripts/qa/git_candidate.py", "save"
        )
        self.assertEqual(1, failed.returncode, failed.stdout + failed.stderr)
        self.assertEqual(staged_tree, self._git("write-tree"))
        self.assertIn("Good unstaged", source.read_text())
        self._git("add", "sample.py")
        accepted_tree = self._git("write-tree")
        source.write_text("BROKEN unstaged source\n")
        passed = self._run(
            sys.executable, "tools/dev-scripts/qa/git_candidate.py", "save"
        )
        self.assertEqual(0, passed.returncode, passed.stdout + passed.stderr)
        self.assertEqual(accepted_tree, passed.stdout.strip())
        self.assertEqual(accepted_tree, self._git("write-tree"))
        self.assertIn("BROKEN unstaged", source.read_text())

    def test_save_helper_refuses_a_failing_candidate_without_committing(self) -> None:
        """The real OSCAR save entrypoint must stop before Git commit on QA failure."""
        original_head = self._git("rev-parse", "HEAD")
        (self.root / "sample.py").write_text("BROKEN\n")
        completed = self._run(
            "bash", "tools/git/git-save.sh", "--commit-msg", "Feature: QA fixture"
        )
        self.assertNotEqual(0, completed.returncode)
        self.assertEqual(original_head, self._git("rev-parse", "HEAD"))

    def test_strict_typing_rejects_primitive_public_edition_selectors(self) -> None:
        """A raw wire string must fail static checking at the public codec constructor."""
        invalid = self.root / "invalid_selector.py"
        invalid.write_text(
            "from oscar import OscarCodec\n"
            "from oscar.types import ConfigurationTypeManifest\n"
            'OscarCodec("docsis-3.1")\n'
            'manifest: ConfigurationTypeManifest = {"docsis-3.1": 4}\n'
        )
        completed = self._run(
            str(ROOT / ".venv-python-build/bin/python"),
            "-I",
            "-m",
            "mypy",
            "--config-file",
            str(ROOT / "python/pyproject.toml"),
            "--cache-dir=/dev/null",
            str(invalid),
        )
        self.assertEqual(1, completed.returncode, completed.stdout + completed.stderr)
        self.assertIn("arg-type", completed.stdout)
        self.assertIn("dict-item", completed.stdout)

    def test_inspection_modes_never_claim_pass_or_write_receipts(self) -> None:
        """Listing and version probes leave no execution evidence and cannot claim PASS."""
        for option in ("--list", "--check-only"):
            completed = self._run(
                sys.executable, "tools/dev-scripts/qa/runner.py", option
            )
            self.assertEqual(
                0, completed.returncode, completed.stdout + completed.stderr
            )
            self.assertNotIn("Software QA: PASS", completed.stdout)
        self.assertFalse((self.root / "build/python-qa").exists())

    def test_push_helper_blocks_failed_qa_before_touching_a_local_remote(self) -> None:
        """Exercise the real push gate against an empty disposable bare remote only."""
        shutil.copy2(
            ROOT / "tools/git/git-push.sh", self.root / "tools/git/git-push.sh"
        )
        (self.root / "tools/run-all.sh").write_text("#!/bin/sh\nexit 0\n")
        wrapper = self.root / "mvnw"
        wrapper.write_text("#!/bin/sh\nexit 0\n")
        wrapper.chmod(0o755)
        release = self.root / "tools/release"
        release.mkdir()
        # Newer unittest versions reject empty suites. Execute a real prerequisite
        # assertion in each helper stage before reaching deliberately failed QA.
        for suite in (self.root / "tools/git", release):
            (suite / "test_prerequisite.py").write_text(
                '"""Verify the disposable build prerequisite exists."""\n'
                "from pathlib import Path\n"
                "import unittest\n"
                "class PrerequisiteTest(unittest.TestCase):\n"
                "    def test_build_wrapper_exists(self):\n"
                '        """Require the fixture build entrypoint before candidate QA."""\n'
                "        self.assertTrue(Path('mvnw').is_file())\n"
            )
        (self.root / "sample.py").write_text("BROKEN\n")
        self._git("add", ".")
        self._git("commit", "-m", "Deliberately failing QA candidate")
        with tempfile.TemporaryDirectory() as remote:
            self._git("init", "--bare", remote)
            self._git("remote", "add", "origin", remote)
            completed = self._run("bash", "tools/git/git-push.sh", "--master")
            self.assertNotEqual(0, completed.returncode)
            self.assertIn("Software QA: FAIL", completed.stdout + completed.stderr)
            self.assertEqual(2, completed.stderr.count("Ran 1 test"))
            remote_head = self._run("git", "--git-dir", remote, "show-ref", "--heads")
            self.assertEqual(1, remote_head.returncode)

    def test_semantic_path_returns_reject_swapped_roles_and_anonymous_tuples(
        self,
    ) -> None:
        """Strict typing must preserve both the named result and its constituent roles."""
        source = self.root / "path_contract.py"
        prefix = (
            "from oscar.types import SourceConfigurationPath, DestinationConfigurationPath, ValidatedConfigurationPaths\n"
            "def paths(source: SourceConfigurationPath, destination: DestinationConfigurationPath) -> ValidatedConfigurationPaths:\n"
            '    """Pair already validated roles without changing their filesystem meaning."""\n'
        )
        command = (
            str(ROOT / ".venv-python-build/bin/python"),
            "-I",
            "-m",
            "mypy",
            "--config-file",
            str(ROOT / "python/pyproject.toml"),
            "--cache-dir=/dev/null",
            str(source),
        )
        source.write_text(
            prefix + "    return ValidatedConfigurationPaths(source, destination)\n"
        )
        passed = self._run(*command)
        self.assertEqual(0, passed.returncode, passed.stdout + passed.stderr)
        source.write_text(
            prefix + "    return ValidatedConfigurationPaths(destination, source)\n"
        )
        swapped = self._run(*command)
        self.assertEqual(1, swapped.returncode)
        self.assertIn("arg-type", swapped.stdout)
        source.write_text(prefix + "    return source, destination\n")
        anonymous = self._run(*command)
        self.assertEqual(1, anonymous.returncode)
        self.assertIn("return-value", anonymous.stdout)
