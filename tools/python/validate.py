#!/usr/bin/env python3
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Install a wheel offline into a fresh environment and test from outside the checkout."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import venv

ROOT = Path(__file__).resolve().parents[2]


def validate(wheel: Path, category: str = "all") -> None:
    """Validate an installed wheel, its direct Java references and executable examples.

    Args:
        wheel: Existing local wheel, installed with no index and no dependencies.
        category: all, unit, integration, roundtrip or packaging unittest category.
    Raises:
        CalledProcessError/OSError: Installation, tests or examples fail.
    The environment is deleted on success/failure; no tracked cache is written.
    """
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
        if category != "all":
            tests /= category
        subprocess.run(
            [str(python), "-m", "unittest", "discover", "-s", str(tests), "-v"],
            check=True,
            cwd=work,
            env=environment,
        )
        subprocess.run(
            [str(python), "-m", "pip", "check"], check=True, cwd=work, env=environment
        )
        if category == "all":
            examples = ROOT / "python/examples"
            for name in ("roundtrip_memory.py", "encode_file.py", "decode_file.py"):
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
    args = parser.parse_args()
    validate(args.wheel, args.category)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
