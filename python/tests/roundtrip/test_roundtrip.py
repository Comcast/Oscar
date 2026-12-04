# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Installed public API parity with direct Java vectors and unchanged offline fixtures."""
from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import re
import unittest

from oscar import ConfigType, decode, encode

VECTOR_FILE = Path(
    os.environ.get(
        "OSCAR_TEST_VECTORS",
        Path(__file__).resolve().parents[3] / "target/python-reference/vectors.json",
    )
)
# Missing vectors are a hard failure, never silently skipped integration coverage.
VECTORS = json.loads(VECTOR_FILE.read_text(encoding="utf-8"))


class RoundTripTest(unittest.TestCase):
    """Each generated named case makes five memory-only calls, with two exact iterations."""


def _case(row: dict[str, object], finalized: bool, representative: bool):
    def verify(self: RoundTripTest) -> None:
        config_type = ConfigType(row["type"])
        expected = base64.b64decode(row["binary"], validate=True)
        snapshot = bytes(expected)
        secret = VECTORS["key"] if finalized else None
        self.assertEqual(
            expected,
            encode(row["text"], config_type=config_type, shared_secret=secret),
            "Independent direct-Java encoding parity",
        )
        current = expected
        if "sha256" in row:
            self.assertEqual(row["sha256"], hashlib.sha256(expected).hexdigest())
        for iteration in range(2):
            with self.subTest(iteration=iteration + 1):
                text = decode(current, config_type=config_type)
                if "decoded" in row:
                    self.assertEqual(
                        row["decoded"], text, "Independent direct-Java text parity"
                    )
                else:
                    self.assertEqual(row["text"], text)
                if representative:
                    self.assertIn("synthetic-lab", text)
                    if config_type is not ConfigType.DOCSIS_4_0:
                        self.assertIn("test-location", text)
                    else:
                        self.assertIn("DataRateUnitSetting 3", text)
                        self.assertIn("AqmEncodings", text)
                self.assertIn(row["text"].split("{", 1)[0].strip() + " {", text)
                current = encode(text, config_type=config_type, shared_secret=secret)
                self.assertEqual(
                    snapshot,
                    current,
                    "Complete bytes, including integrity, delimiters and padding",
                )
                self.assertEqual(snapshot, expected, "Original input is unchanged")

    return verify


for category, finalized in (
    ("configurations", True),
    ("certificates", True),
    ("packetcable", False),
    ("vendor", False),
):
    for index, row in enumerate(VECTORS[category]):
        name = re.sub(r"[^a-zA-Z0-9]+", "_", row["label"])
        setattr(
            RoundTripTest,
            f"test_{category}_{index:02}_{name}",
            _case(row, finalized, category == "configurations"),
        )
