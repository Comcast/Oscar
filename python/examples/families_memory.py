# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Exercise complete DPoE, DPoG and PacketCable profiles with explicit typed editions."""
from dataclasses import dataclass

from oscar import ConfigType, decode, encode


@dataclass(frozen=True)
class ExampleCase:
    """Synthetic family sample; an empty secret requests unkeyed engine finalization."""

    config_type: ConfigType
    text: str
    shared_secret: str


FLOW_SETTINGS = """NetworkAccess 1;
UpstreamServiceFlow { ServiceFlowReference 1; QualityOfServiceParameterSetType 07; }
DownstreamServiceFlow { ServiceFlowReference 2; QualityOfServiceParameterSetType 07; }
"""
CASES = (
    ExampleCase(ConfigType.DPOE_2_0, "DPoE { " + FLOW_SETTINGS + " }", "public-example-key"),
    ExampleCase(ConfigType.DPOG_1_0, "DPoG { " + FLOW_SETTINGS + " }", ""),
    ExampleCase(
        ConfigType.PACKETCABLE_2_0,
        "PacketCable-2.0 { TelephonyConfigFileBeginEnd 1; "
        'Snmp64 1.3.6.1.2.1.1.4.0 OctetString "synthetic-contact"; '
        "TelephonyConfigFileBeginEnd 255; }",
        "",
    ),
)


def main() -> int:
    """Compare complete bytes across three families; these public samples are not deployment profiles."""
    for case in CASES:
        expected = encode(case.text, config_type=case.config_type, shared_secret=case.shared_secret)
        text = decode(expected, config_type=case.config_type)
        rebuilt = encode(text, config_type=case.config_type, shared_secret=case.shared_secret)
        if rebuilt != expected:
            raise RuntimeError(f"{case.config_type.name} complete bytes changed")
        print(f"{case.config_type.name}: preserved {len(expected)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
