# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Production OscarCodec decimal/hex identity, immutable metadata and file adapter parity."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path
from unittest.mock import Mock, patch

import oscar
from oscar import (
    ConfigType,
    ConfigurationError,
    EncodeError,
    NumericByteOrder,
    NumericRepresentation,
    NumericSignedness,
    NumericUnit,
    OscarCodec,
    TlvCodec,
    TlvDefinitions,
)

# Independent literal headers/values, shared meaning with the Java customer regression.
CUSTOMER_HEX = (
    "2924010A02042114A0C00102001E02160102003C020420C8558003041AD274800404005B8D80"
    "2924010A0102000F02041AD27480021202041AD27480030420C855800404005B8D800302001E"
)


def _fixture(name: str, edition: ConfigType) -> str:
    """Read public invented input only; preserve the independently authored field order."""
    root = Path(__file__).resolve().parents[3]
    text = (root / "src/test/resources/tlv41" / (name + ".txt")).read_text(encoding="utf-8")
    if edition is ConfigType.DOCSIS_4_0:
        return text.replace("Docsis {", "Docsis-4.0 {")
    return text


def _leaf_text(definitions: TlvDefinitions, edition: ConfigType, index: int) -> str:
    """Build one field using discovered names/width/range; no consumer path or numeric tables."""
    numeric = tuple(
        entry for entry in definitions if entry.display_format is not None and entry.path[0] == 41
    )
    leaf = numeric[index]
    numeric_format = leaf.display_format
    if numeric_format is None:
        raise AssertionError("verified numeric metadata unexpectedly absent")
    contents = f"{leaf.name} decimal:{numeric_format.maximum};"
    path = leaf.path[:-1]
    while path:
        parent = next(entry for entry in definitions if entry.path == path)
        contents = f"{parent.name} {{ {contents} }}"
        path = parent.path[:-1]
    header = "Docsis-4.0" if edition is ConfigType.DOCSIS_4_0 else "Docsis"
    return f"{header} {{ {contents} }}"


class Tlv41Test(unittest.TestCase):
    """Run the same public API tests from the source tree and an installed wheel."""

    def test_numeric_workers_release_auto_attachments(self) -> None:
        """Fresh process verifies Java arguments die before JNI cleanup in both output modes."""
        worker = Path(__file__).with_name("tlv41_worker.py")
        completed = subprocess.run(
            [sys.executable, str(worker)],
            env=os.environ.copy(),
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)

    def test_customer_four_way_memory_roundtrips(self) -> None:
        """Require two identical binary cycles for both inputs and each output representation."""
        expected = bytes.fromhex(CUSTOMER_HEX)
        for edition in (ConfigType.DOCSIS_3_1, ConfigType.DOCSIS_4_0):
            codec = OscarCodec(edition)
            for input_name in ("customer-decimal", "customer-hex"):
                original = codec.encode(_fixture(input_name, edition))
                self.assertEqual(expected, original)
                for mode in NumericRepresentation:
                    with self.subTest(edition=edition.value, input=input_name, output=mode.value):
                        current = original
                        for _iteration in range(2):
                            text = codec.decode(current, numeric_representation=mode)
                            self.assertEqual(2, text.count("DownstreamChannelList {"))
                            self.assertEqual(
                                mode is NumericRepresentation.HEXADECIMAL,
                                "SingleDownstreamChannelFrequency [" in text,
                            )
                            current = codec.encode(text)
                            self.assertEqual(expected, current)
                        self.assertEqual(expected, original)
                self.assertEqual(
                    codec.decode(original),
                    codec.decode(original, numeric_representation=NumericRepresentation.DECIMAL),
                )

    def test_discovered_metadata_drives_all_seven_numeric_editors(self) -> None:
        """Native immutable metadata supplies each leaf's meaning without Python codec logic."""
        for edition in (ConfigType.DOCSIS_3_1, ConfigType.DOCSIS_4_0):
            codec = OscarCodec(edition)
            definitions = codec.tlv_definitions()
            self.assertIsInstance(definitions, tuple)
            numeric = tuple(
                entry
                for entry in definitions
                if entry.display_format is not None and entry.path[0] == 41
            )
            self.assertEqual(7, len(numeric))
            for index, leaf in enumerate(numeric):
                numeric_format = leaf.display_format
                self.assertIsNotNone(numeric_format)
                if numeric_format is None:
                    self.fail("numeric format is absent")
                self.assertIs(NumericSignedness.UNSIGNED, numeric_format.signedness)
                self.assertIs(NumericByteOrder.BIG_ENDIAN, numeric_format.byte_order)
                self.assertIs(TlvCodec.INTEGER, leaf.codec)
                self.assertEqual(leaf.length_min, numeric_format.width_bytes)
                self.assertEqual(leaf.length_max, numeric_format.width_bytes)
                self.assertEqual(tuple(NumericRepresentation), numeric_format.representations)
                if numeric_format.unit is NumericUnit.SECONDS:
                    self.assertEqual(65535, numeric_format.maximum)
                else:
                    self.assertEqual(4294967295, numeric_format.maximum)
                for snapshot, attribute in ((leaf, "max_instances"), (numeric_format, "maximum")):
                    with self.assertRaises(FrozenInstanceError):
                        setattr(snapshot, attribute, 1)
                encoded = codec.encode(_leaf_text(definitions, edition, index))
                text = codec.decode(encoded, numeric_representation=NumericRepresentation.DECIMAL)
                self.assertIn(f"{leaf.name} {numeric_format.maximum};", text)
                self.assertEqual(encoded, codec.encode(text))
            for entry in definitions:
                if entry.path[0] == 41 and len(entry.path) < 3:
                    if entry.path != (41, 3):
                        self.assertIsNone(entry.display_format)
                    self.assertEqual(-1, entry.max_instances)
            enum_fields = tuple(
                entry for entry in definitions if entry.path in ((41, 1, 3), (41, 2, 5))
            )
            self.assertEqual(2, len(enum_fields))
            self.assertTrue(
                all(
                    entry.codec is TlvCodec.INTEGER and entry.display_format is None
                    for entry in enum_fields
                )
            )
            conditional = tuple(
                entry.display_format.alignment
                for entry in numeric
                if entry.display_format is not None
                and entry.path[0] == 41
                and entry.display_format.alignment is not None
            )
            self.assertEqual(3, len(conditional))
            self.assertTrue(
                all(rule.multiple_of == 62500 and rule.selector_value == 1 for rule in conditional)
            )
        self.assertTrue(
            all(
                entry.display_format is None
                for entry in OscarCodec(ConfigType.PACKETCABLE_1_5).tlv_definitions()
            )
        )
        self.assertLess(
            len(OscarCodec(ConfigType.PACKETCABLE_1_5).tlv_definitions()),
            len(OscarCodec(ConfigType.PACKETCABLE_2_0).tlv_definitions()),
        )

    def test_file_and_module_delegates_reuse_java_representation(self) -> None:
        """Decimal selection reaches Java through class/files and compatible module functions."""
        codec = OscarCodec(ConfigType.DOCSIS_3_1)
        original = bytes.fromhex(CUSTOMER_HEX)
        mode = NumericRepresentation.DECIMAL
        text = oscar.decode(
            original, config_type=ConfigType.DOCSIS_3_1, numeric_representation=mode
        )
        self.assertIn("SingleDownstreamChannelFrequency 555000000", text)
        self.assertEqual(original, oscar.encode(text, config_type=ConfigType.DOCSIS_3_1))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, decoded, restored = root / "lab.bin", root / "lab.txt", root / "restored.bin"
            source.write_bytes(original)
            codec.decode_file(source, decoded, numeric_representation=mode)
            codec.encode_file(decoded, restored)
            self.assertEqual(original, restored.read_bytes())
            oscar.decode_file(
                source,
                decoded,
                config_type=ConfigType.DOCSIS_3_1,
                overwrite=True,
                numeric_representation=mode,
            )
            self.assertEqual(original, codec.encode(decoded.read_text(encoding="utf-8")))
            self.assertEqual(original, source.read_bytes())

    def test_invalid_selectors_fail_before_java_and_numeric_failures_are_redacted(self) -> None:
        """Untrusted callers cannot bypass typed selectors or leak values through Java errors."""
        codec = OscarCodec(ConfigType.DOCSIS_3_1)
        # Mock.wraps models an untyped external caller without hiding a static error
        # in the maintained API or weakening its annotations.
        untyped_decode = Mock(wraps=codec.decode)
        with patch("oscar.codec.JavaRuntime.decode") as java:
            for value in ("decimal", None, 1):
                with self.assertRaises(ConfigurationError):
                    untyped_decode(b"x", numeric_representation=value)
            java.assert_not_called()
        with patch("oscar.codec.JavaRuntime.tlv_definitions") as java:
            with self.assertRaises(ConfigurationError):
                OscarCodec().tlv_definitions()
            java.assert_not_called()
        for value in ("decimal:-1", "decimal:65536", "decimal:PRIVATE_SENTINEL", "[000001]"):
            with self.assertRaises(EncodeError) as failure:
                codec.encode("Docsis { DownstreamChannelList { DefaultScanning " + value + "; } }")
            self.assertNotIn("PRIVATE_SENTINEL", str(failure.exception))
            self.assertIsNone(failure.exception.__context__)
