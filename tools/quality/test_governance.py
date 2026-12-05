# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Regression checks for the actual adopted governance and Python boundaries."""
from pathlib import Path
import json
import unittest

import check_governance

ROOT = Path(__file__).resolve().parents[2]
ARC = ROOT / "tools/dev-scripts/arc/arc.py"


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
        root = Path(__file__).resolve().parents[2]
        text = (root / "skills/python-coding-style/SKILL.md").read_text()
        for required in (
            "Python conventions",
            "Python public contracts",
            "Python finite choices",
            "Enum",
            "Raises:",
        ):
            self.assertIn(required, text)
        self.assertNotIn("/home/dev01", text)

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
            "docs/python.md",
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
