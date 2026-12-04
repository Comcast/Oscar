# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Decode the synthetic file created by encode_file.py with an explicit edition."""
import argparse
from pathlib import Path

from oscar import ConfigType, OscarError, decode_file


def main() -> int:
    """Decode without a secret or overwrite; the operation does not authenticate MICs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("oscar-example"))
    args = parser.parse_args()
    try:
        result = decode_file(
            args.output_dir / "modem.cm",
            args.output_dir / "modem-decoded.txt",
            config_type=ConfigType.DOCSIS_3_1,
        )
        print(f"Created {result.name}; source bytes are unchanged")
        return 0
    except OscarError as error:
        print(f"Example failed: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
