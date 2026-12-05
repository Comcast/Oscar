# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Regression checks for the actual adopted governance and Python boundaries."""
from pathlib import Path
import json
import unittest

import check_governance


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
