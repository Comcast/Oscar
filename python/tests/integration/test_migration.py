# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Migration parity against immutable values verified through the original subprocess wheel."""
import base64
import hashlib
import json
import os
from pathlib import Path
import unittest

from oscar import ConfigType, OscarCodec


class MigrationTest(unittest.TestCase):
    def test_all_original_subprocess_binary_and_text_snapshots(self) -> None:
        tests = Path(__file__).resolve().parents[1]
        baseline = json.loads((tests / "fixtures/subprocess-baseline.json").read_text())
        vector_path = Path(
            os.environ.get(
                "OSCAR_TEST_VECTORS", tests.parents[1] / "target/python-reference/vectors.json"
            )
        )
        vectors = json.loads(vector_path.read_text())
        self.assertEqual(98, len(baseline["cases"]))
        for row in baseline["cases"]:
            with self.subTest(category=row["category"], label=row["label"]):
                source = next(
                    item for item in vectors[row["category"]] if item["label"] == row["label"]
                )
                self.assertEqual(
                    row["text_sha256"], hashlib.sha256(source["text"].encode()).hexdigest()
                )
                codec = OscarCodec(ConfigType(row["type"]))
                binary = codec.encode(
                    source["text"], shared_secret=vectors["key"] if row["finalized"] else None
                )
                self.assertEqual(row["binary_sha256"], hashlib.sha256(binary).hexdigest())
                self.assertEqual(base64.b64decode(source["binary"]), binary)
                text = codec.decode(binary)
                self.assertEqual(row["decoded_sha256"], hashlib.sha256(text.encode()).hexdigest())
