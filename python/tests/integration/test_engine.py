# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Actual Java adapter errors, explicit types, cache isolation and numeric SNMP handling."""
import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from oscar import (
    ConfigType,
    ConfigurationError,
    DecodeError,
    EncodeError,
    decode,
    encode,
)
from oscar.runtime import exchange
from oscar.types import Operation


class EngineTest(unittest.TestCase):
    def test_type_manifest_matches_all_twelve_existing_constants(self) -> None:
        expected = dict(
            zip(
                [member.value for member in ConfigType],
                [0, 1, 2, 3, 4, 5, 200, 201, 300, 100, 101, 102],
            )
        )
        self.assertEqual(expected, exchange(Operation.TYPES, b"", None))

    def test_ambiguous_headers_fail_and_unique_headers_detect(self) -> None:
        for text in ("Docsis { NetworkAccess 1; }", "DPoE { NetworkAccess 1; }"):
            with self.assertRaises(ConfigurationError):
                encode(text)
        self.assertEqual(bytes.fromhex("030101"), encode("DPoG { NetworkAccess 1; }"))
        self.assertEqual(bytes.fromhex("030101"), encode("Docsis-4.0 { NetworkAccess 1; }"))
        self.assertEqual(
            bytes.fromhex("fe0101fe01ff"),
            encode(
                "PacketCable-1.5 { TelephonyConfigFileBeginEnd 1; TelephonyConfigFileBeginEnd 255; }"
            ),
        )
        with self.assertRaises(ConfigurationError):
            encode("Docsis { NetworkAccess 1; }", config_type=ConfigType.DPOG_1_0)

    def test_errors_never_echo_secret_or_sensitive_config(self) -> None:
        for text in (
            'Docsis { UnknownPRIVATEVALUE "PRIVATECONFIG"; }',
            "Docsis { NetworkAccess PRIVATECONFIG; }",
        ):
            with self.assertRaises(EncodeError) as error:
                encode(text, config_type=ConfigType.DOCSIS_3_1, shared_secret="PRIVATEKEY")
            for sensitive in ("PRIVATEKEY", "PRIVATECONFIG", "UnknownPRIVATEVALUE"):
                self.assertNotIn(sensitive, str(error.exception))

    def test_invalid_binary_and_malformed_unknowns_are_rejected(self) -> None:
        for binary in (
            b"\x03",
            b"\x03\x02\x01",
            bytes.fromhex("f202ab"),
            bytes.fromhex("2b0808030005caf202ab"),
        ):
            with self.subTest(binary=binary.hex()):
                with self.assertRaises(DecodeError):
                    decode(binary, config_type=ConfigType.DOCSIS_3_1)
        for body in (
            'UnknownTLV 242 "xyz";',
            'UnknownTLV 3 "01";',
            "NetworkAccess 1; Garbage",
        ):
            with self.assertRaises(EncodeError):
                encode("Docsis { " + body + " }", config_type=ConfigType.DOCSIS_3_1)

    def test_signed_incomplete_and_empty_key_requests_fail(self) -> None:
        text = "Docsis { NetworkAccess 1; }"
        for key in ("", "public-test-key"):
            with self.assertRaises(EncodeError):
                encode(text, config_type=ConfigType.DOCSIS_3_1, shared_secret=key)

    def test_cache_is_ephemeral_and_tracked_resources_unchanged(self) -> None:
        resource = Path(__file__).resolve().parents[3] / "res/DottedTextualNetSNMPMap.json"
        before = hashlib.sha256(resource.read_bytes()).hexdigest() if resource.exists() else None
        with tempfile.TemporaryDirectory(prefix="oscar ü space-") as directory:
            with patch.dict(os.environ, {"OSCAR_CACHE_DIR": directory}):
                text = 'Docsis { NetworkAccess 1; Snmp11 1.3.6.1.2.1.1.5.0 OctetString "synthetic-lab"; }'
                binary = encode(text, config_type=ConfigType.DOCSIS_3_1)
                self.assertIn("synthetic-lab", decode(binary, config_type=ConfigType.DOCSIS_3_1))
            self.assertEqual([], list(Path(directory).iterdir()))
        if before:
            self.assertEqual(before, hashlib.sha256(resource.read_bytes()).hexdigest())

    def test_dpoe_padding_is_preserved_without_accepting_unknown_fields(self) -> None:
        text = """DPoE { NetworkAccess 1;
        UpstreamServiceFlow { ServiceFlowReference 1; QualityOfServiceParameterSetType 07; }
        DownstreamServiceFlow { ServiceFlowReference 2; QualityOfServiceParameterSetType 07; }
        }"""
        expected = encode(text, config_type=ConfigType.DPOE_2_0, shared_secret="public-example-key")
        restored = decode(expected, config_type=ConfigType.DPOE_2_0)
        self.assertEqual(
            expected,
            encode(restored, config_type=ConfigType.DPOE_2_0, shared_secret="public-example-key"),
        )
        with self.assertRaises(DecodeError):
            decode(bytes.fromhex("f201ab030101"), config_type=ConfigType.DPOE_2_0)
