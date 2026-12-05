# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Actual Java adapter errors, explicit types, cache isolation and numeric SNMP handling."""
import hashlib
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from oscar import (
    ConfigType,
    OscarCodec,
    ConfigurationError,
    DecodeError,
    EncodeError,
)
from oscar.runtime import JavaRuntime


class EngineTest(unittest.TestCase):
    def test_type_manifest_matches_all_twelve_existing_constants(self) -> None:
        expected = dict(
            zip(
                [member.value for member in ConfigType],
                [0, 1, 2, 3, 4, 5, 200, 201, 300, 100, 101, 102],
            )
        )
        self.assertEqual(expected, JavaRuntime.configuration_types())

    def test_ambiguous_headers_fail_and_unique_headers_detect(self) -> None:
        for text in ("Docsis { NetworkAccess 1; }", "DPoE { NetworkAccess 1; }"):
            with self.assertRaises(ConfigurationError):
                OscarCodec(None).encode(text)
        self.assertEqual(
            bytes.fromhex("030101"), OscarCodec(None).encode("DPoG { NetworkAccess 1; }")
        )
        self.assertEqual(
            bytes.fromhex("030101"), OscarCodec(None).encode("Docsis-4.0 { NetworkAccess 1; }")
        )
        self.assertEqual(
            bytes.fromhex("fe0101fe01ff"),
            OscarCodec(None).encode(
                "PacketCable-1.5 { TelephonyConfigFileBeginEnd 1; TelephonyConfigFileBeginEnd 255; }"
            ),
        )
        with self.assertRaises(ConfigurationError):
            OscarCodec(ConfigType.DPOG_1_0).encode("Docsis { NetworkAccess 1; }")

    def test_errors_never_echo_secret_or_sensitive_config(self) -> None:
        for text in (
            'Docsis { UnknownPRIVATEVALUE "PRIVATECONFIG"; }',
            "Docsis { NetworkAccess PRIVATECONFIG; }",
        ):
            with self.assertRaises(EncodeError) as error:
                OscarCodec(ConfigType.DOCSIS_3_1).encode(text, shared_secret="PRIVATEKEY")
            for sensitive in ("PRIVATEKEY", "PRIVATECONFIG", "UnknownPRIVATEVALUE"):
                self.assertNotIn(sensitive, str(error.exception))
            self.assertIsNone(error.exception.__context__)

    def test_invalid_binary_and_malformed_unknowns_are_rejected(self) -> None:
        for binary in (
            b"\x03",
            b"\x03\x02\x01",
            bytes.fromhex("f202ab"),
            bytes.fromhex("2b0808030005caf202ab"),
        ):
            with self.subTest(binary=binary.hex()):
                with self.assertRaises(DecodeError):
                    OscarCodec(ConfigType.DOCSIS_3_1).decode(binary)
        for body in (
            'UnknownTLV 242 "xyz";',
            'UnknownTLV 3 "01";',
            "NetworkAccess 1; Garbage",
        ):
            with self.assertRaises(EncodeError):
                OscarCodec(ConfigType.DOCSIS_3_1).encode("Docsis { " + body + " }")

    def test_signed_incomplete_and_empty_key_requests_fail(self) -> None:
        text = "Docsis { NetworkAccess 1; }"
        for key in ("", "public-test-key"):
            with self.assertRaises(EncodeError):
                OscarCodec(ConfigType.DOCSIS_3_1).encode(text, shared_secret=key)

    def test_cache_is_ephemeral_and_tracked_resources_unchanged(self) -> None:
        resource = Path(__file__).resolve().parents[3] / "res/DottedTextualNetSNMPMap.json"
        before = hashlib.sha256(resource.read_bytes()).hexdigest() if resource.exists() else None
        codec = OscarCodec(ConfigType.DOCSIS_3_1)
        text = 'Docsis { NetworkAccess 1; Snmp11 1.3.6.1.2.1.1.5.0 OctetString "synthetic-lab"; }'
        binary = codec.encode(text)
        self.assertIn("synthetic-lab", codec.decode(binary))
        cache = JavaRuntime._cache_directory
        self.assertIsNotNone(cache)
        self.assertTrue((cache / "oid-cache.json").is_file())
        self.assertNotEqual(resource.parent, cache)
        if os.name != "nt":
            self.assertEqual(0, cache.stat().st_mode & 0o077)
        if before:
            self.assertEqual(before, hashlib.sha256(resource.read_bytes()).hexdigest())

    def test_dpoe_padding_is_preserved_without_accepting_unknown_fields(self) -> None:
        text = """DPoE { NetworkAccess 1;
        UpstreamServiceFlow { ServiceFlowReference 1; QualityOfServiceParameterSetType 07; }
        DownstreamServiceFlow { ServiceFlowReference 2; QualityOfServiceParameterSetType 07; }
        }"""
        expected = OscarCodec(ConfigType.DPOE_2_0).encode(text, shared_secret="public-example-key")
        restored = OscarCodec(ConfigType.DPOE_2_0).decode(expected)
        self.assertEqual(
            expected,
            OscarCodec(ConfigType.DPOE_2_0).encode(restored, shared_secret="public-example-key"),
        )
        with self.assertRaises(DecodeError):
            OscarCodec(ConfigType.DPOE_2_0).decode(bytes.fromhex("f201ab030101"))


class EmbeddedBoundaryTest(unittest.TestCase):
    def test_complete_octet_domain_survives_public_encode_decode(self) -> None:
        # Two opaque 128-byte instances cover every unsigned byte and signed JByte value.
        left, right = bytes(range(128)), bytes(range(128, 256))
        text = f'Docsis {{ UnknownTLV 242 "{left.hex()}"; UnknownTLV 242 "{right.hex()}"; }}'
        expected = b"\xf2\x80" + left + b"\xf2\x80" + right
        codec = OscarCodec(ConfigType.DOCSIS_3_1)
        original = codec.encode(text)
        self.assertEqual(expected, original)
        for _ in range(2):
            self.assertEqual(expected, codec.encode(codec.decode(original)))
            self.assertEqual(expected, original)

    def test_unicode_strings_and_non_ascii_secret_match_existing_java_semantics(self) -> None:
        import base64
        import json

        fixtures = Path(__file__).resolve().parents[1] / "fixtures/subprocess-unicode.json"
        for row in json.loads(fixtures.read_text())["cases"]:
            with self.subTest(finalized=row["shared_secret"] is not None):
                codec = OscarCodec(ConfigType(row["type"]))
                expected = base64.b64decode(row["binary"], validate=True)
                binary = codec.encode(row["text"], shared_secret=row["shared_secret"])
                self.assertEqual(expected, binary)
                restored = codec.decode(binary)
                self.assertIs(type(restored), str)
                # Existing Java deliberately exports non-ASCII OctetString values as hex.
                self.assertEqual(row["decoded"], restored)
                self.assertEqual(
                    expected, codec.encode(restored, shared_secret=row["shared_secret"])
                )

    def test_embedded_calls_never_use_python_subprocess(self) -> None:
        codec = OscarCodec(ConfigType.DOCSIS_3_1)
        with patch("subprocess.run", side_effect=AssertionError("production subprocess")):
            binary = codec.encode("Docsis { NetworkAccess 1; }")
            self.assertEqual(binary, codec.encode(codec.decode(binary)))

    def test_concurrent_operations_keep_shared_secrets_isolated(self) -> None:
        from concurrent.futures import ThreadPoolExecutor
        import json

        vectors = json.loads(
            (
                Path(__file__).resolve().parents[3] / "target/python-reference/vectors.json"
            ).read_text()
        )
        text = next(row["text"] for row in vectors["configurations"] if row["type"] == "docsis-3.1")
        codec = OscarCodec(ConfigType.DOCSIS_3_1)
        secrets = ("public-first", "public-second", None)
        expected = [codec.encode(text, shared_secret=secret) for secret in secrets]
        self.assertEqual(3, len(set(expected)))

        def operation(index: int) -> bytes:
            result = codec.encode(text, shared_secret=secrets[index % len(secrets)])
            self.assertEqual(expected[index % len(secrets)], result)
            return result

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(24, len(list(pool.map(operation, range(24)))))
        self.assertEqual(("_config_type",), OscarCodec.__slots__)
