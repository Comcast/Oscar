# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Run a complete synthetic signed round trip using the installed OSCAR wheel."""
from oscar import ConfigType, OscarCodec, OscarError

TEXT = """Docsis {
NetworkAccess 1;
UpstreamServiceFlow { ServiceFlowReference 1; QualityOfServiceParameterSetType 07; }
DownstreamServiceFlow { ServiceFlowReference 2; QualityOfServiceParameterSetType 07; }
}"""


def main() -> int:
    """Verify complete bytes with a public lab key; never print contents or key material."""
    codec = OscarCodec(ConfigType.DOCSIS_3_1)
    try:
        expected = codec.encode(TEXT, shared_secret="public-example-key")
        text = codec.decode(expected)
        rebuilt = codec.encode(text, shared_secret="public-example-key")
        if rebuilt != expected:
            raise RuntimeError("Complete encoded bytes changed")
        print(f"Round trip preserved {len(expected)} bytes")
        return 0
    except OscarError as error:
        print(f"OSCAR failed: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
