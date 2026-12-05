# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Native library/discovery and failed initialization boundaries without loading a JVM."""
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

import jpype

from oscar import JavaRuntimeError
from oscar.runtime import (
    CpuArchitecture,
    JavaRuntime,
    JvmState,
    RuntimeOptions,
    _library_architectures,
    _python_architecture,
)


class NativeLibraryTest(unittest.TestCase):
    def _header(self, data: bytes) -> set[CpuArchitecture]:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "jvm"
            library.write_bytes(data)
            return _library_architectures(library)

    def test_windows_emulation_uses_interpreter_pe_architecture(self) -> None:
        with (
            patch("oscar.runtime.sys.platform", "win32"),
            patch("oscar.runtime.platform.machine", return_value="ARM64"),
            patch("oscar.runtime._library_architectures", return_value={CpuArchitecture.X64}),
        ):
            self.assertIs(CpuArchitecture.X64, _python_architecture())

    def test_elf_x64_and_arm64_headers(self) -> None:
        for code, expected in ((62, CpuArchitecture.X64), (183, CpuArchitecture.ARM64)):
            data = bytearray(64)
            data[:6] = b"\x7fELF\x02\x01"
            struct.pack_into("<H", data, 18, code)
            self.assertEqual({expected}, self._header(data))

    def test_pe_x64_and_arm64_headers(self) -> None:
        for code, expected in ((0x8664, CpuArchitecture.X64), (0xAA64, CpuArchitecture.ARM64)):
            data = bytearray(128)
            data[:2] = b"MZ"
            struct.pack_into("<I", data, 0x3C, 64)
            data[64:68] = b"PE\x00\x00"
            struct.pack_into("<H", data, 68, code)
            self.assertEqual({expected}, self._header(data))

    def test_macho_thin_and_universal2_headers(self) -> None:
        for code, expected in (
            (0x01000007, CpuArchitecture.X64),
            (0x0100000C, CpuArchitecture.ARM64),
        ):
            self.assertEqual(
                {expected}, self._header(struct.pack("<II", 0xFEEDFACF, code) + bytes(24))
            )
        data = struct.pack(">II", 0xCAFEBABE, 2)
        for cpu in (0x01000007, 0x0100000C):
            data += struct.pack(">IIIII", cpu, 0, 0, 0, 0)
        self.assertEqual({CpuArchitecture.X64, CpuArchitecture.ARM64}, self._header(data))

    def test_invalid_and_unknown_native_headers_fail(self) -> None:
        for data in (
            b"",
            b"not-a-library",
            b"MZ" + b"\xff" * 80,
            struct.pack(">II", 0xCAFEBABE, 1000),
        ):
            with self.subTest(length=len(data)):
                with self.assertRaises(JavaRuntimeError):
                    self._header(data)

    def test_architecture_mismatch_fails_before_loading_native_code(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "jvm"
            jar = Path(temporary) / "engine.jar"
            library.write_bytes(b"test")
            jar.write_bytes(b"test")
            with (
                patch("oscar.runtime._library_architectures", return_value={CpuArchitecture.ARM64}),
                patch("oscar.runtime._python_architecture", return_value=CpuArchitecture.X64),
                patch.object(jpype, "startJVM") as startup,
            ):
                with self.assertRaises(JavaRuntimeError):
                    RuntimeOptions(library, jar)
                startup.assert_not_called()

    def test_missing_runtime_jar_and_invalid_cache_are_rejected(self) -> None:
        with (
            patch.dict(os.environ, {}, clear=True),
            patch.object(
                jpype, "getDefaultJVMPath", side_effect=jpype.JVMNotFoundException("PRIVATE")
            ),
        ):
            with self.assertRaises(JavaRuntimeError) as error:
                RuntimeOptions.discover()
            self.assertNotIn("PRIVATE", str(error.exception))
        with tempfile.TemporaryDirectory() as temporary:
            missing = Path(temporary) / "missing"
            with self.assertRaises(JavaRuntimeError):
                RuntimeOptions(missing, missing)

    def test_old_java_is_rejected_without_a_java_subprocess(self) -> None:
        with patch.object(jpype, "getJVMVersion", return_value=(17, 0, 1)):
            with self.assertRaises(JavaRuntimeError):
                JavaRuntime.validate_runtime()

    def test_startup_failure_is_redacted_and_not_retried(self) -> None:
        # This test runs before real integration; preserve all manager state for test isolation.
        saved = (JavaRuntime._pid, JavaRuntime._state)
        try:
            JavaRuntime._pid = None
            JavaRuntime._state = JvmState.NEW
            with (
                patch.object(jpype, "isJVMStarted", return_value=False),
                patch.object(RuntimeOptions, "discover"),
                patch.object(
                    JavaRuntime, "_initialize", side_effect=RuntimeError("PRIVATECONFIG PRIVATEKEY")
                ) as initialize,
            ):
                for _ in range(2):
                    with self.assertRaises(JavaRuntimeError) as error:
                        JavaRuntime.ensure_started()
                    self.assertNotIn("PRIVATE", str(error.exception))
                    self.assertIsNone(error.exception.__cause__)
                    self.assertIsNone(error.exception.__context__)
                self.assertEqual(1, initialize.call_count)
        finally:
            JavaRuntime._pid, JavaRuntime._state = saved


class RetiredRuntimeOptionTest(unittest.TestCase):
    def test_retired_process_options_fail_instead_of_silently_losing_timeouts(self) -> None:
        for name, value in (("OSCAR_JAVA", "/java"), ("OSCAR_TIMEOUT_SECONDS", "30")):
            with self.subTest(name=name), patch.dict(os.environ, {name: value}, clear=True):
                with self.assertRaises(JavaRuntimeError):
                    RuntimeOptions.discover()
