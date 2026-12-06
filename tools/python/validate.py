#!/usr/bin/env python3
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Install a wheel offline into a fresh environment and test from outside the checkout."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import venv
from enum import Enum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class TestCategory(Enum):
    """Explicit validation scopes; selectors are never inferred from wheel filenames."""

    ALL = "all"
    UNIT = "unit"
    INTEGRATION = "integration"
    ROUNDTRIP = "roundtrip"
    PACKAGING = "packaging"


def validate(
    wheel: Path,
    category: TestCategory = TestCategory.ALL,
    name_patterns: tuple[str, ...] = (),
    wheelhouse: Path | None = None,
    offline: bool = False,
) -> None:
    """Validate an installed wheel, its direct Java references and executable examples.

    Args:
        wheel: Existing local wheel, installed offline with its JPype binary dependencies.
        category: Typed all/unit/integration/roundtrip/packaging validation scope.
        name_patterns: Optional unittest -k substrings, combined with OR. Empty selects
            all cases in the category. Use bounded groups for local receipt capture.
        wheelhouse: Existing binary dependency source, or a checkout-local default cache.
        offline: Reuse wheelhouse only; do not fetch missing binary dependencies.
    Raises:
        ValueError: Invalid category, missing offline wheels or a non-ASCII Windows
            validation parent incompatible with the pinned JPype native loader.
        CalledProcessError/OSError: Installation, tests or examples fail.
    The environment is deleted on success/failure; no tracked cache is written.
    """
    if not isinstance(category, TestCategory):
        raise ValueError("category must be a TestCategory member")
    wheel = wheel.resolve(strict=True)
    parent = ROOT / "local/python-validation"
    if sys.platform == "win32" and not str(parent.resolve()).isascii():
        raise ValueError(
            "Windows validation with JPype1 1.7.1 requires an ASCII checkout path; "
            "non-ASCII native dependency installation remains unsupported"
        )
    wheelhouse = (wheelhouse or ROOT / "local/python-wheelhouse").resolve()
    if offline and not wheelhouse.is_dir():
        raise ValueError(
            "Offline validation requires an existing compatible wheelhouse"
        )
    if not offline:
        wheelhouse.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                sys.executable,
                "-I",
                "-m",
                "pip",
                "download",
                "--only-binary=:all:",
                "--dest",
                str(wheelhouse),
                "-r",
                str(ROOT / "python/runtime-requirements.txt"),
            ],
            check=True,
        )
    parent.mkdir(parents=True, exist_ok=True)
    # JPype's Windows native-extension loader can truncate non-ASCII installation
    # paths. Unicode payload, engine-JAR and cache probes remain in the test suite.
    prefix = "installed-" if sys.platform == "win32" else "installed ü-"
    with tempfile.TemporaryDirectory(prefix=prefix, dir=parent) as temporary:
        work = Path(temporary)
        environment_dir = work / "venv"
        venv.EnvBuilder(with_pip=True).create(environment_dir)
        python = environment_dir / (
            "Scripts/python.exe" if os.name == "nt" else "bin/python"
        )
        subprocess.run(
            [
                str(python),
                "-I",
                "-m",
                "pip",
                "install",
                "--no-index",
                "--only-binary=:all:",
                "--find-links",
                str(wheelhouse),
                "--constraint",
                str(ROOT / "python/runtime-requirements.txt"),
                str(wheel),
            ],
            check=True,
            cwd=work,
        )
        environment = os.environ.copy()
        environment.pop("PYTHONPATH", None)
        environment.pop("OSCAR_JAR", None)
        environment["OSCAR_TEST_VECTORS"] = str(
            ROOT / "target/python-reference/vectors.json"
        )
        environment["OSCAR_TEST_WHEEL"] = str(wheel)
        tests = ROOT / "python/tests"
        if category is not TestCategory.ALL:
            tests /= category.value
        # Import as tests.packaging, never top-level packaging: JPype depends on
        # the real packaging distribution during JVM startup.
        command = [
            str(python),
            "-m",
            "unittest",
            "discover",
            "-s",
            str(tests),
            "-t",
            str(ROOT / "python"),
            "-v",
        ]
        for pattern in name_patterns:
            command.extend(["-k", pattern])
        subprocess.run(
            command,
            check=True,
            cwd=work,
            env=environment,
        )
        subprocess.run(
            [str(python), "-I", "-m", "pip", "check"],
            check=True,
            cwd=work,
            env=environment,
        )
        if category is TestCategory.ALL:
            examples = ROOT / "python/examples"
            for name in (
                "roundtrip_memory.py",
                "encode_file.py",
                "decode_file.py",
                "families_memory.py",
            ):
                subprocess.run(
                    [str(python), str(examples / name)],
                    check=True,
                    cwd=work,
                    env=environment,
                )


def main() -> int:
    """Dispatch bounded installed-wheel validation without publication or system installation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument(
        "--category",
        choices=("all", "unit", "integration", "roundtrip", "packaging"),
        default="all",
    )
    parser.add_argument(
        "--name-pattern",
        action="append",
        default=[],
        help="Repeatable unittest -k substring filter; empty runs the full category",
    )
    parser.add_argument("--wheelhouse", type=Path)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    validate(
        args.wheel,
        TestCategory(args.category),
        tuple(args.name_pattern),
        args.wheelhouse,
        args.offline,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
