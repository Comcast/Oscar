# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Installed artifact, inventory, licensing and RECORD integrity checks."""
import ast
import base64
import csv
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path
import unittest
import zipfile

from packaging.requirements import Requirement
from oscar import OscarCodec

import oscar


class WheelTest(unittest.TestCase):
    def test_installed_package_declares_only_the_reviewed_jpype_dependency(self) -> None:
        requirements = [Requirement(value) for value in importlib.metadata.requires("oscar") or []]
        self.assertEqual(1, len(requirements))
        self.assertEqual("jpype1", requirements[0].name.lower())
        self.assertEqual("<1.8,>=1.7.1", str(requirements[0].specifier))
        package = Path(oscar.__file__).parent
        self.assertNotIn("/python/src/", str(package).replace(os.sep, "/") + "/")
        self.assertTrue((package / "_java/oscar-all.jar").is_file())
        self.assertTrue((package / "py.typed").is_file())
        dependencies = json.loads((package / "_java/dependencies.json").read_text())
        self.assertGreater(len(dependencies), 0)
        for dependency in dependencies:
            self.assertEqual(64, len(dependency["sha256"]))
            self.assertTrue(dependency["notices"], dependency["artifact"])
            for relative in dependency["notices"]:
                self.assertTrue((package / "_java" / relative).is_file(), relative)

    def test_wheel_record_and_engine_are_complete(self) -> None:
        wheel = Path(os.environ["OSCAR_TEST_WHEEL"])
        self.assertEqual(
            f"oscar-{importlib.metadata.version('oscar')}-py3-none-any.whl", wheel.name
        )
        with zipfile.ZipFile(wheel) as archive:
            names = archive.namelist()
            record = next(name for name in names if name.endswith(".dist-info/RECORD"))
            for name, digest, size in csv.reader(io.StringIO(archive.read(record).decode())):
                if digest:
                    data = archive.read(name)
                    self.assertEqual(int(size), len(data))
                    algorithm, encoded = digest.split("=", 1)
                    self.assertEqual("sha256", algorithm)
                    self.assertEqual(
                        encoded,
                        base64.urlsafe_b64encode(hashlib.sha256(data).digest())
                        .decode()
                        .rstrip("="),
                    )
            for required in ("LICENSE", "NOTICE", "THIRD-PARTY-NOTICES.txt"):
                self.assertTrue(any(name.endswith(".dist-info/" + required) for name in names))
            self.assertFalse(
                any(
                    "packetcable-public" in name or "dev-scripts" in name or "tests/" in name
                    for name in names
                )
            )
            with zipfile.ZipFile(io.BytesIO(archive.read("oscar/_java/oscar-all.jar"))) as jar:
                self.assertIn("com/comcast/oscar/python/EmbeddedCodec.class", jar.namelist())
                self.assertFalse(
                    any(
                        name.startswith(
                            ("com/comcast/oscar/python/Bridge", "com/comcast/oscar/python/Protocol")
                        )
                        for name in jar.namelist()
                    )
                )
                self.assertFalse(
                    any(name.endswith((".dll", ".so", ".dylib", ".exe")) for name in jar.namelist())
                )

    def test_public_functions_have_annotations_and_contract_docs(self) -> None:
        for function in (
            OscarCodec.encode,
            OscarCodec.decode,
            OscarCodec.encode_file,
            OscarCodec.decode_file,
            oscar.encode,
            oscar.decode,
            oscar.encode_file,
            oscar.decode_file,
        ):
            self.assertTrue(function.__annotations__)
            self.assertIn("return", function.__annotations__)
            for label in ("Args:", "Returns:", "Raises:"):
                self.assertIn(label, function.__doc__)
        package = Path(oscar.__file__).parent
        for source in package.glob("*.py"):
            syntax = ast.parse(source.read_text())
            for node in ast.walk(syntax):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    self.assertIsNotNone(node.returns, f"{source.name}:{node.name}")
                    for argument in node.args.args + node.args.kwonlyargs:
                        if argument.arg not in ("self", "cls"):
                            self.assertIsNotNone(
                                argument.annotation,
                                f"{source.name}:{node.name}.{argument.arg}",
                            )

    def test_secure_prompt_example_uses_installed_codec_and_getpass(self) -> None:
        from contextlib import redirect_stdout
        import importlib.util
        import sys
        import tempfile
        from unittest.mock import patch

        examples = Path(__file__).resolve().parents[2] / "examples"
        spec = importlib.util.spec_from_file_location(
            "oscar_encode_example", examples / "encode_file.py"
        )
        module = importlib.util.module_from_spec(spec)
        with patch.object(sys, "path", [str(examples), *sys.path]):
            spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with (
                patch.object(
                    sys, "argv", ["encode_file.py", "--output-dir", directory, "--prompt-secret"]
                ),
                patch("getpass.getpass", return_value="public-example-key") as prompt,
                redirect_stdout(output),
            ):
                self.assertEqual(0, module.main())
            prompt.assert_called_once()
            self.assertTrue((Path(directory) / "modem.cm").is_file())
            self.assertNotIn("public-example-key", output.getvalue())
