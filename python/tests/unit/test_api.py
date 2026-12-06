# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Public type contracts and failure-safe atomic file behavior, without Java."""
from pathlib import Path
import os
import tempfile
import unittest
from unittest.mock import patch
from oscar import (
    ConfigType,
    OscarCodec,
    ConfigurationError,
    DecodeError,
    EncodeError,
    FileOperationError,
)


class ApiTest(unittest.TestCase):

    def test_rejects_primitive_editions_and_wrong_payload_types(self) -> None:
        for value in (4, "docsis-3.1", True, object()):
            with self.subTest(value=type(value).__name__):
                with self.assertRaises(ConfigurationError):
                    OscarCodec(value).encode("Docsis {}")
        for value in (b"text", None, 1):
            with self.assertRaises(ConfigurationError):
                OscarCodec(ConfigType.DOCSIS_3_1).encode(value)
        for value in (bytearray(b"x"), "x", None):
            with self.assertRaises(ConfigurationError):
                OscarCodec(ConfigType.DOCSIS_3_1).decode(value)
        with self.assertRaises(ConfigurationError):
            OscarCodec(None).decode(b"x")
        with self.assertRaises(ConfigurationError):
            OscarCodec(ConfigType.DOCSIS_3_1).encode("Docsis {}", shared_secret=1)

    def test_empty_oversized_and_invalid_unicode_are_rejected_before_java(self) -> None:
        for text in ("", "\ud800", "x" * (4 * 1024 * 1024 + 1)):
            with self.assertRaises(EncodeError):
                OscarCodec(ConfigType.DOCSIS_3_1).encode(text)
        with self.assertRaises(DecodeError):
            OscarCodec(ConfigType.DOCSIS_3_1).decode(b"")

    def test_memory_apis_delegate_without_files_or_input_changes(self) -> None:
        original = bytes(range(256))
        with patch("oscar.codec.JavaRuntime.encode", return_value=original) as invocation:
            self.assertEqual(original, OscarCodec(ConfigType.DOCSIS_3_1).encode("Docsis {}"))
            self.assertTrue(invocation.called)
        with patch("oscar.codec.JavaRuntime.decode", return_value="Docsis {}"):
            self.assertEqual("Docsis {}", OscarCodec(ConfigType.DOCSIS_3_1).decode(original))
        self.assertEqual(bytes(range(256)), original)

    def test_atomic_files_unicode_paths_and_overwrite_authorization(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source ü space.txt"
            target = root / "output ü space.bin"
            source.write_text("Docsis {}", encoding="utf-8")
            with patch("oscar.codec.JavaRuntime.encode", return_value=b"\x00\xffbinary"):
                self.assertEqual(
                    target, OscarCodec(ConfigType.DOCSIS_3_1).encode_file(source, target)
                )
                self.assertEqual(b"\x00\xffbinary", target.read_bytes())
                with self.assertRaises(FileOperationError):
                    OscarCodec(ConfigType.DOCSIS_3_1).encode_file(source, target)
                OscarCodec(ConfigType.DOCSIS_3_1).encode_file(source, target, overwrite=True)
            with patch("oscar.codec.JavaRuntime.decode", return_value="Docsis {}"):
                restored = root / "restored.txt"
                OscarCodec(ConfigType.DOCSIS_3_1).decode_file(target, restored)
                self.assertEqual("Docsis {}", restored.read_text())
            self.assertEqual("Docsis {}", source.read_text())
            self.assertFalse(list(root.glob(".oscar-*")))

    def test_processing_or_publication_failure_preserves_destination(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            target = root / "target"
            source.write_text("Docsis {}")
            target.write_bytes(b"accepted")
            with patch("oscar.codec.JavaRuntime.encode", side_effect=EncodeError("redacted")):
                with self.assertRaises(EncodeError):
                    OscarCodec(ConfigType.DOCSIS_3_1).encode_file(source, target, overwrite=True)
            with (
                patch("oscar.codec.JavaRuntime.encode", return_value=b"new"),
                patch("oscar.codec.os.replace", side_effect=OSError("disk failure")),
            ):
                with self.assertRaises(FileOperationError):
                    OscarCodec(ConfigType.DOCSIS_3_1).encode_file(source, target, overwrite=True)
            self.assertEqual(b"accepted", target.read_bytes())
            self.assertFalse(list(root.glob(".oscar-*")))

    def test_source_hardlink_alias_and_invalid_paths_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.write_text("source")
            alias = root / "alias"
            os.link(source, alias)
            for target in (source, alias):
                with self.assertRaises(FileOperationError):
                    OscarCodec(None).encode_file(source, target, overwrite=True)
            with self.assertRaises(FileOperationError):
                OscarCodec(None).encode_file(root / "missing", root / "output")
            self.assertEqual("source", source.read_text())

    def test_racing_destination_is_never_clobbered(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            target = root / "target"
            source.write_text("Docsis {}")

            def race(*arguments: object) -> None:
                target.write_bytes(b"another writer")
                raise FileExistsError()

            with (
                patch("oscar.codec.JavaRuntime.encode", return_value=b"our output"),
                patch("oscar.codec.os.link", side_effect=race),
            ):
                with self.assertRaises(FileOperationError):
                    OscarCodec(ConfigType.DOCSIS_3_1).encode_file(source, target)
            self.assertEqual(b"another writer", target.read_bytes())
            self.assertFalse(list(root.glob(".oscar-*")))

    def test_invalid_utf8_does_not_publish(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            target = Path(directory) / "target"
            source.write_bytes(b"\xff")
            with self.assertRaises(EncodeError):
                OscarCodec(None).encode_file(source, target)
            self.assertFalse(target.exists())

    def test_invalid_unicode_secret_is_rejected_before_java(self) -> None:
        with patch("oscar.codec.JavaRuntime.encode", return_value=b"encoded") as invocation:
            with self.assertRaises(ConfigurationError):
                OscarCodec(ConfigType.DOCSIS_3_1).encode("Docsis {}", shared_secret="\ud800")
            invocation.assert_not_called()


class CompatibilityTest(unittest.TestCase):
    def test_original_functions_delegate_to_one_class_owner(self) -> None:
        import oscar
        from oscar import JavaRuntimeError, OscarRuntimeError

        self.assertIs(JavaRuntimeError, OscarRuntimeError)
        with patch("oscar.codec.OscarCodec", autospec=True) as factory:
            oscar.encode("Docsis {}", config_type=ConfigType.DOCSIS_3_1, shared_secret="public")
            factory.assert_called_once_with(ConfigType.DOCSIS_3_1)
            factory.return_value.encode.assert_called_once_with("Docsis {}", shared_secret="public")
        with patch("oscar.codec.OscarCodec", autospec=True) as factory:
            oscar.decode(b"x", config_type=ConfigType.DPOG_1_0)
            factory.return_value.decode.assert_called_once_with(b"x")
        with patch("oscar.codec.OscarCodec", autospec=True) as factory:
            oscar.encode_file("input", "output", config_type=ConfigType.DPOE_2_0)
            factory.return_value.encode_file.assert_called_once_with(
                "input", "output", shared_secret=None, overwrite=False
            )
        with patch("oscar.codec.OscarCodec", autospec=True) as factory:
            oscar.decode_file(
                "input", "output", config_type=ConfigType.PACKETCABLE_2_0, overwrite=True
            )
            factory.return_value.decode_file.assert_called_once_with(
                "input", "output", overwrite=True
            )

    def test_instance_selection_and_secrets_remain_independent(self) -> None:
        first = OscarCodec(ConfigType.DOCSIS_3_1)
        second = OscarCodec(ConfigType.DOCSIS_4_0)
        with patch("oscar.codec.JavaRuntime.encode", return_value=b"test") as invocation:
            first.encode("Docsis {}", shared_secret="public-first")
            second.encode("Docsis-4.0 {}", shared_secret="public-second")
            first.encode("Docsis {}")
        self.assertEqual(
            [ConfigType.DOCSIS_3_1, ConfigType.DOCSIS_4_0, ConfigType.DOCSIS_3_1],
            [call.args[1] for call in invocation.call_args_list],
        )
        self.assertEqual(
            ["public-first", "public-second", None],
            [call.args[2] for call in invocation.call_args_list],
        )
        self.assertEqual(("_config_type",), OscarCodec.__slots__)


class ValidatedPathContractTest(unittest.TestCase):
    """Keep validated filesystem roles readable while preserving tuple compatibility."""

    def test_source_and_destination_roles_are_named_and_unpackable(self) -> None:
        """Validate actual file locations before exposing the named source/output pair."""
        from oscar.codec import _paths
        from oscar.types import ValidatedConfigurationPaths

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "output.cm"
            source.write_text("Docsis { NetworkAccess 1; }")
            paths = _paths(source, destination, False)
            self.assertIsInstance(paths, ValidatedConfigurationPaths)
            self.assertEqual(source.resolve(), paths.source)
            self.assertEqual(destination.absolute(), paths.destination)
            unpacked_source, unpacked_destination = paths
            self.assertEqual(paths.source, unpacked_source)
            self.assertEqual(paths.destination, unpacked_destination)
