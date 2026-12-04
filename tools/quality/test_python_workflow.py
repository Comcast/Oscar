# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Source-level CI/package boundary guards; hosted runtime behavior remains a separate gate."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]


class PythonWorkflowTest(unittest.TestCase):
    def test_one_candidate_and_all_platform_consumers_gate_release(self) -> None:
        workflow = (ROOT / ".github/workflows/ci.yml").read_text()
        self.assertEqual(1, workflow.count("name: Build complete wheel candidate once"))
        self.assertIn("needs: [codeql, python-wheel]", workflow)
        self.assertIn("needs: [codeql, python-wheel, os-checks]", workflow)
        for platform in (
            "ubuntu-22.04",
            "ubuntu-24.04",
            "ubuntu-26.04",
            "macos-15",
            "windows-11-arm",
        ):
            self.assertIn(platform, workflow)
        self.assertIn(
            "name: Validate same installed wheel and direct Java parity", workflow
        )
        for asset in (
            "oscar.jar",
            "oscar-all.jar",
            "oscar-thin.jar",
            "dist/python/*.whl",
            "dist/python/*.whl.sha256",
        ):
            self.assertIn(asset, workflow)
        self.assertIn("./mvnw -B clean verify", workflow)
        self.assertIn("github/codeql-action/analyze", workflow)
        self.assertNotIn("pypi", workflow.lower())

    def test_java_build_has_no_python_requirement_and_existing_coordinates(
        self,
    ) -> None:
        pom = ET.parse(ROOT / "pom.xml")
        self.assertEqual("com.comcast.oscar", pom.findtext("{*}groupId"))
        self.assertEqual("oscar", pom.findtext("{*}artifactId"))
        for name in ("python", "pip", "py4j", "jpype"):
            self.assertNotIn(name, (ROOT / "pom.xml").read_text().lower())
        sources = list((ROOT / "src/com/comcast/oscar/python").glob("*.java"))
        self.assertEqual(3, len(sources))
        main = (ROOT / "src/com/comcast/oscar/cli/Main.java").read_text()
        self.assertNotIn("oscar.python", main)

    def test_python_version_is_derived_from_maven(self) -> None:
        pyproject = (ROOT / "python/pyproject.toml").read_text()
        self.assertIn('dynamic = ["version"]', pyproject)
        self.assertNotRegex(
            pyproject, r'^version\s*=\s*"', msg="No competing Python release literal"
        )
        builder = (ROOT / "tools/python/build_wheel.py").read_text()
        self.assertIn('ET.parse(ROOT / "pom.xml")', builder)
        self.assertIn('"com/comcast/oscar/python/Bridge.class"', builder)
