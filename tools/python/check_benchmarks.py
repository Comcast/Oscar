#!/usr/bin/env python3
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Verify preserved performance evidence; this does not execute the benchmark."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python/benchmarks"))
from compare import COUNTS, Workload, summary


def check(directory: Path) -> None:
    """Check hashes, complete sample counts and independently recomputed summaries.

    Args:
        directory: Committed benchmark archive with SHA256SUMS and raw JSON files.
    Raises:
        AssertionError/ValueError/OSError: Changed evidence, missing counts,
            invalid samples, different fixtures or inconsistent measurements.
    No timers or codec operations run; original execution remains in raw logs.
    """
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        assert Path(name).name == name
        assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == expected
    fixture = None
    for name in ("subprocess.json", "jpype-1.json", "jpype-2.json", "jpype-3.json"):
        result = json.loads((directory / name).read_text())
        assert result["concurrent_callers"] == 4
        assert result["fixture"]["binary_bytes"] == 132
        if fixture is None:
            fixture = result["fixture"]
        assert result["fixture"] == fixture
        assert set(result["workloads"]) == {choice.value for choice in Workload}
        for workload in Workload:
            batches = result["workloads"][workload.value]
            assert set(batches) == {str(count) for count in COUNTS}
            for count in COUNTS:
                batch = batches[str(count)]
                samples = batch["samples_seconds"]
                assert len(samples) == count
                assert all(math.isfinite(value) and value > 0 for value in samples)
                for metric, expected_metric in summary(
                    samples, batch["total_seconds"]
                ).items():
                    assert math.isclose(batch[metric], expected_metric, rel_tol=1e-12)
    for index in range(1, 4):
        cold = json.loads((directory / f"subprocess-cold-{index}.json").read_text())
        assert cold["fixture"] == fixture
        assert cold["workloads"] == {}
        assert cold["environment"]["legacy_wheel_sha256"] == (
            "a418f6bc80487f235172e99c00f02ac649fe7766bd43f6b5554a8e28ad3aa8e2"
        )
    executions = json.loads((directory / "final-executions.json").read_text())
    assert len(executions) == 3
    assert all(run["exit_code"] == 0 for run in executions)
    print(
        "Verified 48 complete batches, 13332 raw samples, cold probes and archive hashes"
    )


if __name__ == "__main__":
    check(ROOT / "docs/benchmarks/python-jpype")
