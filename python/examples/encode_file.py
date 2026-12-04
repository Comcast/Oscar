# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Create a synthetic profile and compile it without overwriting existing files."""
import argparse
import getpass
from pathlib import Path

from oscar import ConfigType, OscarError, encode_file
from roundtrip_memory import TEXT


def main() -> int:
    """Write a lab example; --prompt-secret reads an operator key without argv exposure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("oscar-example"))
    parser.add_argument("--prompt-secret", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    source = args.output_dir / "modem.txt"
    secret = (
        getpass.getpass("Shared secret: ")
        if args.prompt_secret
        else "public-example-key"
    )
    try:
        with source.open("x", encoding="utf-8") as stream:
            stream.write(TEXT)
        result = encode_file(
            source,
            args.output_dir / "modem.cm",
            config_type=ConfigType.DOCSIS_3_1,
            shared_secret=secret,
        )
        print(f"Created {result.name}; existing outputs are protected")
        return 0
    except (OscarError, OSError) as error:
        print(f"Example failed ({type(error).__name__}); no overwrite was requested")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
