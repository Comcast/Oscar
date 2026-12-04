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
