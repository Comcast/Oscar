# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Failure, privacy and protocol regressions at the subprocess boundary."""
from pathlib import Path
import base64
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from oscar import (
    ConfigType,
    ConfigurationError,
    DecodeError,
    EncodeError,
    OscarRuntimeError,
)
from oscar.runtime import RuntimeOptions, _frame, _response, exchange
from oscar.types import Operation


class RuntimeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        jar = self.root / "engine ü space.jar"
        jar.write_bytes(b"placeholder")
        self.options = RuntimeOptions(Path(sys.executable), jar, 1.0, self.root)
        self.discovery = patch(
            "oscar.runtime.RuntimeOptions.discover", return_value=self.options
        )
        self.discovery.start()
        self.addCleanup(self.discovery.stop)

    def version(
        self, banner: bytes = b'openjdk version "21.0.1"'
    ) -> subprocess.CompletedProcess:
        return subprocess.CompletedProcess([], 0, b"", banner)

    def test_binary_safe_request_no_argv_secret_and_resource_cleanup(self) -> None:
        expected = bytes(range(256))
        response = subprocess.CompletedProcess(
            [],
            0,
            _frame({"status": "ok", "data": base64.b64encode(expected).decode()}),
            b"",
        )
        with patch(
            "oscar.runtime.subprocess.run", side_effect=[self.version(), response]
        ) as run:
            self.assertEqual(
                expected,
                exchange(
                    Operation.ENCODE, expected, ConfigType.DOCSIS_3_1, "PRIVATE-LAB-KEY"
                ),
            )
        call = run.call_args
        self.assertNotIn("PRIVATE-LAB-KEY", repr(call.args))
        self.assertIn(b"PRIVATE-LAB-KEY", call.kwargs["input"])
        self.assertIsInstance(call.args[0], list)
        self.assertNotIn("shell", call.kwargs)
        self.assertEqual([self.options.jar_path], list(self.root.iterdir()))

    def test_incompatible_java_and_nonzero_version(self) -> None:
        for version in (
            self.version(b'openjdk version "17.0.1"'),
            subprocess.CompletedProcess([], 1, b"", b"sensitive"),
        ):
            with patch("oscar.runtime.subprocess.run", return_value=version):
                with self.assertRaises(OscarRuntimeError) as error:
                    exchange(Operation.ENCODE, b"x", ConfigType.DOCSIS_3_1)
                self.assertNotIn("sensitive", str(error.exception))

    def test_timeout_and_launch_failure_are_typed_and_redacted(self) -> None:
        for failure in (
            subprocess.TimeoutExpired(["java"], 1, output=b"private"),
            OSError("private"),
        ):
            with patch("oscar.runtime.subprocess.run", side_effect=failure):
                with self.assertRaises(OscarRuntimeError) as error:
                    exchange(Operation.ENCODE, b"private", ConfigType.DOCSIS_3_1)
                self.assertNotIn("private", str(error.exception))

    def test_child_failure_discards_raw_diagnostics(self) -> None:
        bad = subprocess.CompletedProcess(
            [], 99, b"private configuration", b"secret key"
        )
        with patch("oscar.runtime.subprocess.run", side_effect=[self.version(), bad]):
            with self.assertRaises(OscarRuntimeError) as error:
                exchange(Operation.DECODE, b"x", ConfigType.DOCSIS_3_1)
            self.assertNotIn("private", str(error.exception))
            self.assertNotIn("secret", str(error.exception))

    def test_structured_error_categories_not_messages(self) -> None:
        for category, failure in (
            ("configuration", ConfigurationError),
            ("encode", EncodeError),
            ("decode", DecodeError),
            ("protocol", OscarRuntimeError),
        ):
            response = subprocess.CompletedProcess(
                [],
                1,
                _frame({"status": "error", "category": category, "message": "private"}),
                b"",
            )
            with patch(
                "oscar.runtime.subprocess.run", side_effect=[self.version(), response]
            ):
                with self.assertRaises(failure) as error:
                    exchange(Operation.DECODE, b"x", ConfigType.DOCSIS_3_1)
                self.assertNotIn("private", str(error.exception))

    def test_malformed_frames_and_duplicate_json_fields(self) -> None:
        duplicate = b'{"status":"ok","status":"error"}'
        cases = [
            b"",
            b"NOPE" + b"\0" * 8,
            _frame({"status": "ok"}) + b"extra",
            b"OSC1" + struct.pack(">I", 9 * 1024 * 1024),
            b"OSC1" + struct.pack(">I", len(duplicate)) + duplicate,
        ]
        for frame in cases:
            with self.assertRaises(OscarRuntimeError):
                _response(frame)

    def test_invalid_base64_status_and_category_are_rejected(self) -> None:
        cases = [
            {"status": "ok", "data": "not base64!"},
            {"status": "ok", "data": 10},
            {"status": "unknown"},
            {"status": "error", "category": "unknown"},
        ]
        for document in cases:
            response = subprocess.CompletedProcess([], 0, _frame(document), b"")
            with patch(
                "oscar.runtime.subprocess.run", side_effect=[self.version(), response]
            ):
                with self.assertRaises(OscarRuntimeError):
                    exchange(Operation.DECODE, b"x", ConfigType.DOCSIS_3_1)

    def test_runtime_options_reject_invalid_quantities(self) -> None:
        for timeout in (-1, 0, float("inf"), float("nan"), True):
            with self.assertRaises(OscarRuntimeError):
                RuntimeOptions(
                    self.options.java_executable, self.options.jar_path, timeout
                )

    def test_discovery_uses_java_home_and_explicit_overrides(self) -> None:
        self.discovery.stop()
        home = self.root / "Java Home ü"
        (home / "bin").mkdir(parents=True)
        executable = home / "bin" / ("java.exe" if os.name == "nt" else "java")
        executable.write_bytes(b"placeholder")
        environment = {"JAVA_HOME": str(home), "OSCAR_JAR": str(self.options.jar_path)}
        with patch.dict(os.environ, environment, clear=True):
            self.assertEqual(
                executable.resolve(), RuntimeOptions.discover().java_executable
            )
        with patch.dict(
            os.environ, {"OSCAR_JAR": str(self.options.jar_path)}, clear=True
        ), patch("oscar.runtime.shutil.which", return_value=None):
            with self.assertRaises(OscarRuntimeError):
                RuntimeOptions.discover()
        with patch.dict(
            os.environ, {**environment, "OSCAR_TIMEOUT_SECONDS": "invalid"}, clear=True
        ):
            with self.assertRaises(OscarRuntimeError):
                RuntimeOptions.discover()
