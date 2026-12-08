# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Binary-first public parity and optional private fixture checks with payload-free failures."""
from __future__ import annotations

import contextlib
import io
import os
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import NewType, TypeAlias
from unittest.mock import patch

from oscar import ConfigType, OscarCodec
from oscar.exceptions import OscarError
from oscar.runtime import MAX_PAYLOAD_BYTES

# Private/test wire bytes; static identity does not validate their framing.
FixtureBytes = NewType("FixtureBytes", bytes)
# Ordered encoded parameter records, retaining exact nested bytes and boundaries.
ParameterRecords: TypeAlias = tuple[FixtureBytes, ...]


@dataclass(frozen=True)
class WireDocument:
    """Independent root framing observations; payloads never appear in failure messages."""

    parameters: ParameterRecords
    end_seen: bool
    integrity_count: int
    padding_count: int


@dataclass(frozen=True)
class PrivateFixture:
    """Local immutable binary paired with a deliberately selected DOCSIS profile."""

    binary: FixtureBytes
    edition: ConfigType


def _inspect(binary: bytes) -> WireDocument:
    """Bound root records and compare their original bytes without decoding private values."""
    parameters: list[FixtureBytes] = []
    integrity_count = 0
    offset = 0
    while offset < len(binary):
        type_id = binary[offset]
        if type_id == 255:
            padding = binary[offset + 1 :]
            if any(padding):
                raise AssertionError("wire framing: nonzero bytes after end marker")
            return WireDocument(tuple(parameters), True, integrity_count, len(padding))
        if type_id == 0:
            raise AssertionError(f"wire framing: unexpected padding at offset {offset}")
        if offset + 2 > len(binary):
            raise AssertionError(f"wire framing: truncated header at offset {offset}")
        end = offset + 2 + binary[offset + 1]
        if end > len(binary):
            raise AssertionError(f"wire framing: truncated type {type_id} at offset {offset}")
        if type_id in (6, 7):
            if binary[offset + 1] != 16:
                raise AssertionError(f"wire framing: invalid MIC length for type {type_id}")
            integrity_count += 1
        else:
            parameters.append(FixtureBytes(binary[offset:end]))
        offset = end
    return WireDocument(tuple(parameters), False, integrity_count, 0)


def _same_parameters(expected: WireDocument, actual: WireDocument, operation: str) -> None:
    """Reject any parameter drift using occurrence/type/length diagnostics, never byte diffs."""
    if len(expected.parameters) != len(actual.parameters):
        raise AssertionError(f"{operation}: parameter occurrence count changed")
    for occurrence, (before, after) in enumerate(
        zip(expected.parameters, actual.parameters, strict=False)
    ):
        if before != after:
            raise AssertionError(
                f"{operation}: type {before[0]}, occurrence {occurrence}, "
                f"length {len(before) - 2}: encoded record changed"
            )


def _private_fixture() -> PrivateFixture | None:
    """Read configured private input without emitting paths, original MICs or source values."""
    configured = os.environ.get("OSCAR_PRIVATE_DOCSIS_FIXTURE")
    if not configured:
        return None
    selected = os.environ.get("OSCAR_PRIVATE_DOCSIS_CONFIG_TYPE")
    try:
        edition = ConfigType(selected)
    except ValueError:
        raise AssertionError("private fixture: explicit DOCSIS ConfigType is required") from None
    if not edition.name.startswith("DOCSIS_"):
        raise AssertionError("private fixture: selected ConfigType must be DOCSIS")
    try:
        with Path(configured).open("rb") as stream:
            binary = stream.read(MAX_PAYLOAD_BYTES + 1)
    except OSError:
        raise AssertionError("private fixture: input is missing or unreadable") from None
    if not binary or len(binary) > MAX_PAYLOAD_BYTES:
        raise AssertionError("private fixture: input size is outside adapter limits")
    return PrivateFixture(FixtureBytes(binary), edition)


class BinaryFirstTest(unittest.TestCase):
    """Exercise production OscarCodec twice from pre-existing binary, not its own text encoder."""

    def test_synthetic_binary_matches_direct_java_on_both_passes(self) -> None:
        """Require whole-file identity including MICs, opaque bytes, order, EOF and padding."""
        root = Path(__file__).resolve().parents[3]
        path = root / "src/test/resources/tlv41/binary-first.hex"
        original = bytes.fromhex(path.read_text(encoding="ascii"))
        snapshot = original[:]
        expected = _inspect(original)
        self.assertTrue(expected.end_seen)
        self.assertEqual(2, expected.integrity_count)
        self.assertEqual(2, sum(record[0] == 53 for record in expected.parameters))
        self.assertTrue(any(record[0] == 242 for record in expected.parameters))
        codec = OscarCodec(ConfigType.DOCSIS_3_1)
        current = original
        for iteration in range(2):
            decoded = codec.decode(current)
            current = codec.encode(decoded, shared_secret="public-lab-key")
            _same_parameters(expected, _inspect(current), f"synthetic pass {iteration + 1}")
            self.assertEqual(original, current)
        self.assertEqual(snapshot, original)

    def test_private_binary_roundtrip(self) -> None:
        """Compare private parameters exactly; unavailable provisioning key excludes finalization."""
        fixture = _private_fixture()
        if fixture is None:
            self.skipTest("OSCAR_PRIVATE_DOCSIS_FIXTURE is not configured")
        original = fixture.binary
        expected = _inspect(original)
        if not expected.end_seen or expected.integrity_count != 2:
            self.fail("private fixture: expected two MIC records and an end marker")
        codec = OscarCodec(fixture.edition)
        current = original
        for iteration in range(2):
            try:
                decoded = codec.decode(current)
                current = FixtureBytes(codec.encode(decoded))
            except OscarError:
                self.fail(
                    f"private fixture: conversion failed on pass {iteration + 1}; details withheld"
                )
            observed = _inspect(current)
            _same_parameters(expected, observed, f"private pass {iteration + 1}")
            if observed.integrity_count != expected.integrity_count:
                self.fail("private fixture: MIC occurrence count changed")
        if original != fixture.binary:
            self.fail("private fixture: original input was mutated")
        # No key is requested or fabricated. Raw import omits EOF/padding; no private
        # regenerated files or payload-bearing equality diffs are created.


class PrivateDiagnosticTest(unittest.TestCase):
    """Always-run confidential-input failure tests use invented sentinel payloads."""

    def test_absent_and_invalid_opt_in_configuration(self) -> None:
        """An absent path skips optionally; configured invalid paths and editions fail safely."""
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(_private_fixture())
        sentinel = "PRIVATE_PATH_SENTINEL"
        for edition in ("docsis-3.1", "invalid", "packetcable-2.0", ""):
            with patch.dict(
                os.environ,
                {
                    "OSCAR_PRIVATE_DOCSIS_FIXTURE": sentinel,
                    "OSCAR_PRIVATE_DOCSIS_CONFIG_TYPE": edition,
                },
                clear=True,
            ):
                with self.assertRaises(AssertionError) as error:
                    _private_fixture()
                self.assertNotIn(sentinel, str(error.exception))

    def test_parameter_drift_and_truncation_do_not_expose_bytes(self) -> None:
        """Failure captures contain framing context without raw payload or original MIC values."""
        sentinel = b"PRIVATE_PAYLOAD_SENTINEL"
        before = bytes((242, len(sentinel))) + sentinel
        after = bytes((242, len(sentinel))) + b"X" * len(sentinel)
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            with self.assertRaises(AssertionError) as error:
                _same_parameters(_inspect(before), _inspect(after), "private pass")
            message = str(error.exception)
            with self.assertRaises(AssertionError) as error:
                _inspect(before[:-1])
            message += str(error.exception)
        self.assertIn("type 242", message)
        self.assertNotIn(sentinel.decode(), message + output.getvalue())
        self.assertNotIn(sentinel.hex(), message + output.getvalue())
