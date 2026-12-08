# Integer frequency codecs and read-only QA

FREQ-A1 / FREQ-R1 / FREQ-T1 in the original
[architecture](../architecture.md#freq-a1),
[requirements](../wiki/Requirements.md#freq-r1) and
[checklist](checklist.md#freq-t1) own current acceptance.
The completed TLV 41 implementation at c338ac3 remains a
[historical checkpoint](tlv41/validation.md); its ordering, metadata, public APIs,
MIC vectors and JPype lifecycle regression remain in use.

## Current contract and migration

Numeric frequency scalars use `integer`; declared payload width owns serialization.
The architecture also establishes integer ownership for numeric port numbers,
range bounds/steps and numeric type selectors. This change implements all
case-insensitive Freq/Frequency scalar leaves and TLV 41 numeric leaves; it does
not claim a complete audit of every port or selector elsewhere.

Both DOCSIS catalogs now use integer codecs for 41.1.1/2, 41.2.1/2/3/4 and 41.3.
Ten additional legacy definitions in DOCSIS/DPoE are converted: 46.8.5,
48.4.3.1/2, 48.4.4 and 49.5.4 in each catalog. The four-byte center-frequency
leaves and existing top-level DownstreamFrequency expose unsigned Hz metadata.
DOCSIS DownstreamFrequency's minimum payload width is corrected to four bytes.
Deprecated FrequencyOffset retains its deprecated status and two-byte integer
storage; no new physical unit or device-support claim is introduced.

Default Java, CLI and Python output is ordinary decimal. Explicit hexadecimal
uses full-width brackets; `decimal:` remains an input alias. Bare `0030` under
an integer codec means decimal 30; `[0030]` means 48. Legacy bare hex such as
`001E` needs brackets. Published samples demonstrate decimal and explicit hex.
No binary golden vectors were regenerated. See
[text syntax](../user/text-export.md#numeric-tlv-41-input-and-output) and
[Python metadata](../user/python.md#numeric-presentation-and-metadata-discovery).

The pinned DOCSIS 3.1 I25 / DOCSIS 4.0 I12 §C.1.1.22 width/cardinality review and
conditional SC-QAM alignment remain in the
[original source audit](tlv41/design.md). DOCSIS 3.1 §C.1.5.3.4–.5 supplies the
legacy receive-module/channel frequency fields; §C.1.1.1 defines top-level
DownstreamFrequency as a fixed four-octet value. Registry inheritance is not
proof that every legacy DPoE setting is operationally supported. Descending
ranges remain the explicitly approved OSCAR extension, not MULPI conformance.

## OSCAR-UI boundary

Read-only inspection of the local OSCAR-UI checkout found registry-driven integer
selection, a decimal editor, and BigInteger value parsing. No TLV 41 conversion
table is needed there. Its pom currently selects OSCAR 3.7.8; adopting this branch
requires updating that dependency. Codec round trips verify the shared binary/text
contract, not the UI editor lifecycle. No OSCAR-UI source was changed or UI tests
executed by this task.

## Standalone check

```bash
python3 tools/quality/check_frequency_codecs.py
bash tools/sw-qa.sh
```

`check_frequency_codecs.py` reads every catalog, matches `freq` without regard
to case, and reports each scalar whose codec is not exactly `integer`, including
catalog, numeric path, name and actual codec. It excludes containers by actual
child paths or references. Exit codes: 0 pass, 1 violations, 2 invalid/missing
catalogs. It never opens a catalog for writing or repairs one. `sw-qa` invokes
this separate script through the existing `.foundation.json` QA configuration.
There are no added dependencies or installer changes.

The checker reported 20 scalar violations before conversion and passes all seven
catalogs afterward. CLI regression tests exercise both spellings and case variants,
container/reference handling, invalid catalogs, exit codes, useful diagnostics,
and exact input-byte preservation after success and failure.

## Validation and limits

`FrequencyIntegerTest` checks every frequency leaf in the three affected families,
independent literal two/four-byte vectors (including uint32 maximum), and native
decimal binary/text/binary round trips. Existing TLV 41 tests retain independent
wire bytes, four-way presentation round trips, repeated instances and MIC checks.

The actual ignored customer file is decoded through production OscarCodec with
explicit DOCSIS 3.1 selection. Only its requested numeric TLV 41 block is shown
to the user; identifiers and MICs elsewhere remain private. The original input
is unchanged. Two private binary-first passes compare exact parameter bytes,
order and boundaries. Without the provisioning key they do not establish a
regenerated signed-file identity or MIC authentication.

Final execution results and the current local receipt are reconciled in
[FREQ-T1](checklist.md#freq-t1). Legacy ARC adoption remains staged by prior user
approval. Local validation does not establish modem or hosted-platform acceptance.
