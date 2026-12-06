# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Regression checks for the actual adopted governance and Python boundaries."""
from pathlib import Path
import subprocess
import json
import unittest

import check_governance

ROOT = Path(__file__).resolve().parents[2]
ARC = ROOT / "tools/dev-scripts/arc/arc.py"


class LocalEvidencePolicyTest(unittest.TestCase):
    """Validate an exported checkout with no generated ARC files or Git history."""

    def setUp(self) -> None:
        """Export source independently of local evidence and active task progress."""
        import os
        import shutil
        import subprocess
        import tempfile

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project: Path = Path(directory.name)
        names = (
            subprocess.check_output(
                ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                cwd=ROOT,
            )
            .decode()
            .split("\0")
        )
        for name in sorted(set(filter(None, names))):
            if Path(name).parts[0] == ".arc":
                continue
            source = ROOT / name
            destination = self.project / name
            if not source.exists() and not source.is_symlink():
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            if source.is_symlink():
                destination.symlink_to(
                    os.readlink(source), target_is_directory=source.is_dir()
                )
            else:
                shutil.copy2(source, destination)
        self.config: Path = self.project / ".foundation.json"
        config = json.loads(self.config.read_text())
        config["arc"]["evidence_storage"] = "local"
        self.config.write_text(json.dumps(config))

        # Receipt-policy probes need a finished fixture task independently of
        # whether the real checkout has reopened delivery for another change.
        import re

        checklist = self.project / "docs/development/checklist.md"

        def finish_probe_task(match: re.Match[str]) -> str:
            """Select a finished fixture task without asserting product acceptance."""
            entries = json.loads(match[1])
            for entry in entries:
                if entry["id"] == "JP-T1":
                    entry["state"] = "Complete"
                    entry["evidence"] = [".arc/fixture-required-receipt.json"]
            return "```arc\n" + json.dumps(entries, indent=2) + "\n```"

        checklist.write_text(
            re.sub(
                r"```arc\n(.*?)\n```",
                finish_probe_task,
                checklist.read_text(),
                flags=re.S,
            )
        )

    def _check(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        import subprocess
        import sys

        script = (
            "tools/dev-scripts/arc/arc.py"
            if arguments
            else "tools/quality/check_governance.py"
        )
        return subprocess.run(
            [sys.executable, str(self.project / script), *arguments],
            cwd=self.project,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_checkout_without_local_state_passes_document_checks(self) -> None:
        result = self._check()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertFalse((self.project / ".arc").exists())

    def test_invalid_local_snapshot_does_not_affect_ci_document_checks(self) -> None:
        directory = self.project / ".arc"
        directory.mkdir()
        (directory / "baseline.json").write_text("invalid generated JSON")
        result = self._check()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_topic_guide_links_and_fragments_are_checked(self) -> None:
        guide = self.project / "docs/user/python.md"
        original = guide.read_text()
        for target in ("missing-guide.md", "../architecture.md#missing-section"):
            with self.subTest(target=target):
                guide.write_text(original + f"\n[Broken reference]({target})\n")
                result = self._check()
                self.assertNotEqual(0, result.returncode)
                self.assertIn(target, result.stderr)

    def test_scattered_root_guide_is_rejected(self) -> None:
        (self.project / "docs/another-guide.md").write_text("# Stray guide\n")
        result = self._check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("place guides in a topic folder", result.stderr)

    def test_real_source_and_reverse_links_remain_required(self) -> None:
        source = self.project / "python/src/oscar/codec.py"
        saved = source.read_bytes()
        source.unlink()
        result = self._check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("python/src/oscar/codec.py", result.stdout)
        source.write_bytes(saved)
        requirements = self.project / "docs/wiki/Requirements.md"
        import re

        def remove_return_link(match: re.Match[str]) -> str:
            entries = json.loads(match[1])
            for entry in entries:
                if entry["id"] == "JP-R1":
                    entry["tasks"].remove("JP-T1")
            return "```arc\n" + json.dumps(entries, indent=2) + "\n```"

        requirements.write_text(
            re.sub(
                r"```arc\n(.*?)\n```",
                remove_return_link,
                requirements.read_text(),
                flags=re.S,
            )
        )
        result = self._check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("missing reverse", result.stdout)

    def test_explicit_completion_requires_the_selected_local_receipt(self) -> None:
        result = self._check(
            "check", "--gate", "complete", "--task", "JP-T1", "--allow-staged"
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn("JP-T1: evidence", result.stdout)

    def test_valid_local_receipt_is_verified_without_historical_archives(self) -> None:
        import re
        import sys

        checklist = self.project / "docs/development/checklist.md"

        def select_probe_receipt(match: re.Match[str]) -> str:
            entries = json.loads(match[1])
            for entry in entries:
                if entry["id"] == "JP-T1":
                    entry["evidence"] = [".arc/probe.json"]
            return "```arc\n" + json.dumps(entries, indent=2) + "\n```"

        checklist.write_text(
            re.sub(
                r"```arc\n(.*?)\n```",
                select_probe_receipt,
                checklist.read_text(),
                flags=re.S,
            )
        )

        # Receipt mechanics in an isolated fixture, not codec acceptance.
        result = self._check(
            "run",
            "--task",
            "JP-T1",
            "--output",
            ".arc/probe.json",
            "--timeout",
            "30",
            "--",
            sys.executable,
            "-c",
            "print('receipt execution probe')",
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        arguments = ("check", "--gate", "complete", "--task", "JP-T1", "--allow-staged")
        result = self._check(*arguments)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        (self.project / ".arc/probe.json.log").write_text("tampered output")
        result = self._check(*arguments)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("output digest differs", result.stdout)

    def test_generated_records_are_ignored_but_marker_is_not(self) -> None:
        records = [".arc/baseline.json", ".arc/evidence/new.json.log"]
        result = subprocess.run(
            ["git", "check-ignore", "--no-index", *records],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(records, result.stdout.splitlines())
        marker = subprocess.run(
            ["git", "check-ignore", "--no-index", ".arc/README.md"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(1, marker.returncode)

    def test_tracked_storage_still_requires_its_baseline(self) -> None:
        config = json.loads(self.config.read_text())
        config["arc"]["evidence_storage"] = "tracked"
        self.config.write_text(json.dumps(config))
        result = self._check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("accepted baseline", result.stdout)

    def test_unknown_storage_policy_fails_explicitly(self) -> None:
        config = json.loads(self.config.read_text())
        config["arc"]["evidence_storage"] = "typo"
        self.config.write_text(json.dumps(config))
        result = self._check()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("evidence_storage", result.stdout)


class RelocatedToolsTest(unittest.TestCase):
    """Exercise real relocated commands and prevent root helper recreation."""

    def test_arc_status_works_outside_the_checkout(self) -> None:
        import subprocess
        import sys
        import tempfile

        self.assertFalse((ROOT / "dev-scripts").exists())
        self.assertFalse((ROOT / "dev-scripts").is_symlink())
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(ARC), "--root", str(ROOT), "status"],
                cwd=directory,
                capture_output=True,
                text=True,
                timeout=30,
            )
        self.assertEqual(0, result.returncode, result.stderr)

    def test_initialization_and_adoption_keep_helpers_under_tools(self) -> None:
        import subprocess
        import sys
        import tempfile

        for operation in ("init", "adopt"):
            with self.subTest(
                operation=operation
            ), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                paths = {
                    "architecture": "docs/architecture.md",
                    "requirements": "docs/requirements.md",
                    "checklist": "docs/checklist.md",
                }
                if operation == "adopt":
                    for path in paths.values():
                        target = project / path
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_text("# Original authority\n")
                command = [sys.executable, str(ARC), "--root", str(project), operation]
                for kind, path in paths.items():
                    command.extend(["--" + kind, path])
                command.extend(["--lead", "integration-lead"])
                result = subprocess.run(
                    command, capture_output=True, text=True, timeout=30
                )
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertFalse((project / "dev-scripts").exists())
                self.assertTrue((project / "tools/dev-scripts/arc/arc.py").is_file())
                config = json.loads((project / ".foundation.json").read_text())
                self.assertEqual(paths, config["arc"]["documents"])
                self.assertEqual(
                    ["python3", "tools/dev-scripts/arc/arc.py", "check"],
                    config["validation"],
                )
                self.assertIn(
                    "tools/dev-scripts/arc/workflow.md",
                    (project / "AGENTS.md").read_text(),
                )
                if operation == "adopt":
                    for path in paths.values():
                        self.assertEqual(
                            "# Original authority\n", (project / path).read_text()
                        )

    def test_local_provenance_hashes_match_adapted_files(self) -> None:
        import hashlib

        manifest = json.loads(
            (ROOT / "skills/pde-reference/provenance.json").read_text()
        )
        for path, expected in manifest["local_files"].items():
            with self.subTest(path=path):
                self.assertEqual(
                    expected, hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                )


class GovernanceTest(unittest.TestCase):
    """Keep canonical authorities and copied standards discoverable."""

    def test_original_authorities_and_local_resources(self) -> None:
        root = Path(__file__).resolve().parents[2]
        config = json.loads((root / ".foundation.json").read_text())
        self.assertEqual(
            config["arc"]["documents"],
            {
                "architecture": "docs/architecture.md",
                "requirements": "docs/wiki/Requirements.md",
                "checklist": "docs/development/checklist.md",
            },
        )
        self.assertEqual([], check_governance.problems(root))

    def test_python_skill_contains_operative_standards(self) -> None:
        """Resolve complete copied Python rules without requiring another checkout."""
        root = Path(__file__).resolve().parents[2]
        text = (root / "skills/python-coding-style/SKILL.md").read_text()
        self.assertIn("../coding-style/references/python.md", text)
        standards = (root / "skills/coding-style/references/python.md").read_text()
        for number in range(1, 14):
            self.assertIn(f"PY-STYLE-{number:02}", standards)
        for required in (
            "ClassVar",
            "NewType",
            "TypeAlias",
            "Enum",
            "private helpers",
        ):
            self.assertIn(required, standards)
        self.assertNotIn("/home/dev01", text + standards)

    def test_execution_evidence_bytes_are_not_rewritten_by_git(self) -> None:
        import subprocess

        root = Path(__file__).resolve().parents[2]
        result = (
            subprocess.check_output(
                [
                    "git",
                    "check-attr",
                    "-z",
                    "text",
                    "whitespace",
                    "--",
                    ".arc/evidence/example.json.log",
                ],
                cwd=root,
            )
            .decode()
            .split("\0")
        )
        attributes = {
            result[index + 1]: result[index + 2]
            for index in range(0, len(result) - 1, 3)
        }
        self.assertEqual("unset", attributes["text"])
        self.assertIn("-blank-at-eol", attributes["whitespace"])


class GovernedSourceLineEndingTest(unittest.TestCase):
    def test_governed_runtime_and_reference_inputs_have_explicit_lf(self) -> None:
        import subprocess

        root = Path(__file__).resolve().parents[2]
        files = [
            "python/src/oscar/runtime.py",
            "python/tests/fixtures/subprocess-baseline.json",
            ".foundation.json",
            "src/com/comcast/oscar/python/EmbeddedCodec.java",
            "docs/user/python.md",
        ]
        output = (
            subprocess.check_output(
                ["git", "check-attr", "-z", "eol", "--", *files], cwd=root
            )
            .decode()
            .split("\0")
        )
        self.assertEqual(
            ["lf"] * len(files),
            [output[index + 2] for index in range(0, len(output) - 1, 3)],
        )
