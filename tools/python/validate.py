#!/usr/bin/env python3
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Install a wheel offline into a fresh environment and test from outside the checkout."""
from __future__ import annotations

import argparse
from enum import Enum
import os
from pathlib import Path
import subprocess
import tempfile
import venv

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
) -> None:
    """Validate an installed wheel, its direct Java references and executable examples.

    Args:
        wheel: Existing local wheel, installed with no index and no dependencies.
        category: Typed all/unit/integration/roundtrip/packaging validation scope.
        name_patterns: Optional unittest -k substrings, combined with OR. Empty selects
            all cases in the category. Use bounded groups for local receipt capture.
    Raises:
        CalledProcessError/OSError: Installation, tests or examples fail.
    The environment is deleted on success/failure; no tracked cache is written.
    """
    if not isinstance(category, TestCategory):
        raise ValueError("category must be a TestCategory member")
    wheel = wheel.resolve(strict=True)
    parent = ROOT / "local/python-validation"
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="installed ü-", dir=parent) as temporary:
        work = Path(temporary)
        environment_dir = work / "venv"
        venv.EnvBuilder(with_pip=True).create(environment_dir)
        python = environment_dir / (
            "Scripts/python.exe" if os.name == "nt" else "bin/python"
        )
        subprocess.run(
            [
                str(python),
                "-m",
                "pip",
                "install",
                "--no-index",
                "--no-deps",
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
        command = [str(python), "-m", "unittest", "discover", "-s", str(tests), "-v"]
        for pattern in name_patterns:
            command.extend(["-k", pattern])
        subprocess.run(
            command,
            check=True,
            cwd=work,
            env=environment,
        )
        subprocess.run(
            [str(python), "-m", "pip", "check"], check=True, cwd=work, env=environment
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
    args = parser.parse_args()
    validate(args.wheel, TestCategory(args.category), tuple(args.name_pattern))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
