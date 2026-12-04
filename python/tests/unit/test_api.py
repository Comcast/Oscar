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
    ConfigurationError,
    DecodeError,
    EncodeError,
    FileOperationError,
    decode,
    decode_file,
    encode,
    encode_file,
)


class ApiTest(unittest.TestCase):
    def test_rejects_primitive_editions_and_wrong_payload_types(self) -> None:
        for value in (4, "docsis-3.1", True, object()):
            with self.subTest(value=type(value).__name__):
                with self.assertRaises(ConfigurationError):
                    encode("Docsis {}", config_type=value)
        for value in (b"text", None, 1):
            with self.assertRaises(ConfigurationError):
                encode(value, config_type=ConfigType.DOCSIS_3_1)
        for value in (bytearray(b"x"), "x", None):
            with self.assertRaises(ConfigurationError):
                decode(value, config_type=ConfigType.DOCSIS_3_1)
        with self.assertRaises(ConfigurationError):
            decode(b"x")
        with self.assertRaises(ConfigurationError):
            encode("Docsis {}", config_type=ConfigType.DOCSIS_3_1, shared_secret=1)

    def test_empty_oversized_and_invalid_unicode_are_rejected_before_java(self) -> None:
        for text in ("", "\ud800", "x" * (4 * 1024 * 1024 + 1)):
            with self.assertRaises(EncodeError):
                encode(text, config_type=ConfigType.DOCSIS_3_1)
        with self.assertRaises(DecodeError):
            decode(b"", config_type=ConfigType.DOCSIS_3_1)

    def test_memory_apis_delegate_without_files_or_input_changes(self) -> None:
        original = bytes(range(256))
        with patch("oscar.codec.exchange", return_value=original) as exchange:
            self.assertEqual(original, encode("Docsis {}", config_type=ConfigType.DOCSIS_3_1))
            self.assertTrue(exchange.called)
        with patch("oscar.codec.exchange", return_value=b"Docsis {}"):
            self.assertEqual("Docsis {}", decode(original, config_type=ConfigType.DOCSIS_3_1))
        self.assertEqual(bytes(range(256)), original)

    def test_atomic_files_unicode_paths_and_overwrite_authorization(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source ü space.txt"
            target = root / "output ü space.bin"
            source.write_text("Docsis {}", encoding="utf-8")
            with patch("oscar.codec.exchange", return_value=b"\x00\xffbinary"):
                self.assertEqual(
                    target,
                    encode_file(source, target, config_type=ConfigType.DOCSIS_3_1),
                )
                self.assertEqual(b"\x00\xffbinary", target.read_bytes())
                with self.assertRaises(FileOperationError):
                    encode_file(source, target, config_type=ConfigType.DOCSIS_3_1)
                encode_file(source, target, config_type=ConfigType.DOCSIS_3_1, overwrite=True)
            with patch("oscar.codec.exchange", return_value=b"Docsis {}"):
                restored = root / "restored.txt"
                decode_file(target, restored, config_type=ConfigType.DOCSIS_3_1)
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
            with patch("oscar.codec.exchange", side_effect=EncodeError("redacted")):
                with self.assertRaises(EncodeError):
                    encode_file(
                        source,
                        target,
                        overwrite=True,
                        config_type=ConfigType.DOCSIS_3_1,
                    )
            with (
                patch("oscar.codec.exchange", return_value=b"new"),
                patch("oscar.codec.os.replace", side_effect=OSError("disk failure")),
            ):
                with self.assertRaises(FileOperationError):
                    encode_file(
                        source,
                        target,
                        overwrite=True,
                        config_type=ConfigType.DOCSIS_3_1,
                    )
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
                    encode_file(source, target, overwrite=True)
            with self.assertRaises(FileOperationError):
                encode_file(root / "missing", root / "output")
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
                patch("oscar.codec.exchange", return_value=b"our output"),
                patch("oscar.codec.os.link", side_effect=race),
            ):
                with self.assertRaises(FileOperationError):
                    encode_file(source, target, config_type=ConfigType.DOCSIS_3_1)
            self.assertEqual(b"another writer", target.read_bytes())
            self.assertFalse(list(root.glob(".oscar-*")))

    def test_invalid_utf8_does_not_publish(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            target = Path(directory) / "target"
            source.write_bytes(b"\xff")
            with self.assertRaises(EncodeError):
                encode_file(source, target)
            self.assertFalse(target.exists())

    def test_invalid_unicode_secret_is_rejected_before_java(self) -> None:
        with patch("oscar.codec.exchange", return_value=b"encoded") as exchange:
            with self.assertRaises(ConfigurationError):
                encode("Docsis {}", config_type=ConfigType.DOCSIS_3_1, shared_secret="\ud800")
            exchange.assert_not_called()
