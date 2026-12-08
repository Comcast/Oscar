# DOCSIS 4.0 TLV 41 examples

All values are synthetic lab data. Every file here is a **fragment**, not a
complete provisioning profile. [Numeric syntax and source constraints](../../../../docs/user/text-export.md#numeric-tlv-41-input-and-output).
No customer identifiers, credentials or binary data are included.

| Decimal input | Equivalent hex | Coverage |
| --- | --- | --- |
| [single-decimal.txt](single-decimal.txt) | [single-hex.txt](single-hex.txt) | One channel; optional timeout omitted |
| [multiple-decimal.txt](multiple-decimal.txt) | [multiple-hex.txt](multiple-hex.txt) | Two roots, ascending/descending ranges, repeated child containers across roots |
| [repeated-defaults-decimal.txt](repeated-defaults-decimal.txt) | [repeated-defaults-hex.txt](repeated-defaults-hex.txt) | Repeated default scans within one root |

**Descending is an OSCAR extension.** Pinned MULPI requires start < end. The
requested 550→450 MHz example is deliberately accepted as an extension; this
makes no modem-support or normative-conformance claim. Equal endpoints are invalid.
Decimal samples use ordinary integers; hex samples use explicit brackets. The
`decimal:` input alias remains accepted. Default export is decimal.

Frequency granularity, numeric storage width and device minimum capabilities are
separate. Smaller-than-6-MHz steps are not universally prohibited.

From the repository root, with the optional Python package or source environment
configured, run this fragment-only memory example:

```python
from pathlib import Path
from oscar import ConfigType, NumericRepresentation, OscarCodec

codec = OscarCodec(ConfigType.DOCSIS_4_0)
root = Path("examples/docsis/4.0/tlv41")
encoded = codec.encode((root / "multiple-decimal.txt").read_text())
assert encoded == codec.encode((root / "multiple-hex.txt").read_text())
decimal = codec.decode(encoded)
hexadecimal = codec.decode(encoded, numeric_representation=NumericRepresentation.HEXADECIMAL)
assert decimal.count("DownstreamChannelList {") == 2
assert codec.encode(decimal) == encoded == codec.encode(hexadecimal)
print(decimal)
```

To use the CLI compiler, insert a fragment's content into the complete lab profile
in the parent directory; use that directory's public lab key and compile command.
Then decode with `java -jar oscar.jar -d decimal s -s d 4.0 -i output/lab.bin`.
The CLI compiler requires complete service flows; raw memory encode above does not.
No fragment here fabricates missing defaults or bypasses complete-file validation.

The multiple fixtures are exact published copies of the permanent regression
fixtures under `src/test/resources/tlv41/`, with only the explicit 4.0 header
changed. Tests verify those copies, every pair's byte identity and reimport.
The independent [binary-first source](../../../../src/test/resources/tlv41/binary-first.txt)
is a complete synthetic 3.1 profile; its reference/JCA and Python tests also verify
MICs and EOF. See [validation](../../../../docs/development/tlv41/validation.md).
