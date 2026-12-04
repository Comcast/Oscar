# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Run a complete synthetic signed round trip using the installed OSCAR wheel."""
from oscar import ConfigType, OscarError, decode, encode

TEXT = """Docsis {
NetworkAccess 1;
UpstreamServiceFlow { ServiceFlowReference 1; QualityOfServiceParameterSetType 07; }
DownstreamServiceFlow { ServiceFlowReference 2; QualityOfServiceParameterSetType 07; }
}"""


def main() -> int:
    """Verify complete bytes with a public lab key; never print contents or key material."""
    try:
        expected = encode(
            TEXT, config_type=ConfigType.DOCSIS_3_1, shared_secret="public-example-key"
        )
        text = decode(expected, config_type=ConfigType.DOCSIS_3_1)
        rebuilt = encode(
            text, config_type=ConfigType.DOCSIS_3_1, shared_secret="public-example-key"
        )
        if rebuilt != expected:
            raise RuntimeError("Complete encoded bytes changed")
        print(f"Round trip preserved {len(expected)} bytes")
        return 0
    except OscarError as error:
        print(f"OSCAR failed: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
