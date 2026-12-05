# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Source-level CI/package boundary guards; hosted runtime behavior remains a separate gate."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]


class PythonWorkflowTest(unittest.TestCase):
    def test_plain_run_scalars_do_not_contain_yaml_mapping_tokens(self) -> None:
        workflow = (ROOT / ".github/workflows/ci.yml").read_text()

        # In a plain YAML scalar, colon-space starts a mapping even when it is
        # part of a shell argument such as --only-binary=:all: -r. Block/quoted
        # scalars are valid. This guards the exact hosted v3.8.0 rejection.
        for line_number, line in enumerate(workflow.splitlines(), start=1):
            match = re.match(r"\s*run:[ \t]+(.*)", line)
            if match is None:
                continue
            value = match.group(1)
            if value.startswith(("|", ">", '"', "'")):
                continue
            with self.subTest(line=line_number):
                self.assertNotIn(": ", value)

    def test_one_candidate_and_all_platform_consumers_gate_release(self) -> None:
        workflow = (ROOT / ".github/workflows/ci.yml").read_text()
        self.assertEqual(1, workflow.count("name: Build complete wheel candidate once"))
        self.assertIn("needs: [codeql, python-wheel]", workflow)
        self.assertIn("needs: [codeql, python-wheel, os-checks]", workflow)
        for platform in (
            "ubuntu-22.04",
            "ubuntu-24.04",
            "ubuntu-26.04",
            "ubuntu-24.04-arm",
            "macos-15",
            "macos-15-intel",
            "windows-2025",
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
        pairs = re.findall(
            r"- os: (\S+)\s+architecture: (\S+)\s+python-architecture: (\S+)",
            workflow,
        )
        self.assertEqual(8, len(pairs))
        for platform, java_cpu, python_cpu in pairs:
            with self.subTest(platform=platform):
                self.assertIn(
                    (java_cpu, python_cpu), (("x64", "x64"), ("aarch64", "arm64"))
                )
        self.assertIn("architecture: ${{ matrix.python-architecture }}", workflow)
        self.assertIn(
            "python -m pip install --only-binary=:all: -r python/runtime-requirements.txt",
            workflow,
        )
        self.assertIn("./install.sh --python --development", workflow)

    def test_java_build_has_no_python_requirement_and_existing_coordinates(
        self,
    ) -> None:
        pom = ET.parse(ROOT / "pom.xml")
        self.assertEqual("com.comcast.oscar", pom.findtext("{*}groupId"))
        self.assertEqual("oscar", pom.findtext("{*}artifactId"))
        for name in ("python", "pip", "py4j", "jpype"):
            self.assertNotIn(name, (ROOT / "pom.xml").read_text().lower())
        sources = list((ROOT / "src/com/comcast/oscar/python").glob("*.java"))
        self.assertEqual(
            {"EmbeddedCodec.java", "ConfigurationType.java"},
            {path.name for path in sources},
        )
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
        self.assertIn('"com/comcast/oscar/python/EmbeddedCodec.class"', builder)
