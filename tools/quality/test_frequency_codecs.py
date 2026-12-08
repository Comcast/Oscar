# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Exercise the standalone frequency gate's case handling, diagnostics and read-only contract."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_frequency_codecs.py")


class FrequencyCodecCheckTest(unittest.TestCase):
    """Use disposable catalogs; every run must leave the exact input bytes unchanged."""

    def _check(self, definitions: object, expected: int) -> str:
        """Execute the real CLI and verify its exit status plus byte-for-byte immutability."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            original = json.dumps({"definitions": definitions}).encode()
            path.write_bytes(original)
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), "--catalog-dir", directory],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            self.assertEqual(expected, completed.returncode, completed.stdout + completed.stderr)
            self.assertEqual(original, path.read_bytes())
            return completed.stdout

    def test_case_insensitive_scalar_names_and_exact_codec(self) -> None:
        """Catch both spelling variants in every capitalization without changing any source."""
        for name in ("Frequency", "frequency", "FREQUENCY", "CenterFreq", "centerfREQ"):
            with self.subTest(name=name):
                output = self._check([{"path": [41, 2], "name": name, "codec": "byte_array"}], 1)
                self.assertIn("TLV 41.2 " + name, output)
                self.assertIn("codec=byte_array; expected integer", output)
                self._check([{"path": [1], "name": name, "codec": "integer"}], 0)

    def test_containers_references_and_unrelated_values(self) -> None:
        """Determine containers from child paths/references instead of exempting names by guess."""
        self._check(
            [
                {"path": [41, 2], "name": "DownstreamFrequencyRange", "codec": "byte_array"},
                {"path": [41, 2, 2], "name": "FrequencyStart", "codec": "integer"},
                {
                    "path": [202],
                    "name": "FreqService",
                    "codec": "byte_array",
                    "reference": "service.json",
                },
                {"path": [242], "name": "OpaqueData", "codec": "byte_array"},
            ],
            0,
        )

    def test_malformed_catalogs_and_no_catalogs_fail(self) -> None:
        """A malformed definition or empty discovery cannot silently satisfy the gate."""
        self._check([{"path": [1], "name": "Frequency"}], 2)
        self._check([], 2)
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), "--catalog-dir", directory],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            self.assertEqual(2, completed.returncode)
