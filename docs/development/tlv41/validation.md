# TLV 41 validation and acceptance

Implementation pending. [Approved design](design.md). Original baseline: v3.8.3.
No acceptance criterion is complete until supported by executed evidence.

| Criteria | Requirement | Task | Planned evidence |
| --- | --- | --- | --- |
| AC-01,02,03,10 | N41-R2 | N41-T2 | Independent widths/vectors and malformed input tests |
| AC-04,05,06,07 | N41-R2 | N41-T2 | Ordered mixed/repeated instance bytes and extension tests |
| AC-08,09,11 | N41-R3 | N41-T3 | Java four-way public API and CLI roundtrips |
| AC-12 | N41-R4 | N41-T4 | Production OscarCodec source and installed-wheel tests |
| AC-13 | N41-R1,R4 | N41-T1,T4 | Strict catalog/schema, immutable typed Java/Python metadata |
| AC-14,15,16,17,18 | N41-R5 | N41-T5 | Customer/MIC, full suite, docs/examples and scoped ARC |

Known baseline limitation: repository milestone reports staged legacy ADOPTION.
Feature-scoped acceptance was explicitly approved; legacy history remains intact.

## Registry checkpoint

Before corrections, DownstreamChannelListRegistryTest ran 4 cases: 4 failed,
0 errors/skipped (incorrect 41.3 cardinality, container limits, absent 4.0 group).
After corrections the same regressions plus NumericMetadataTest,
EmbeddedServiceCatalogTest and TlvRegistryTest passed. Command:
`mvn -q -Dtest=DownstreamChannelListRegistryTest,NumericMetadataTest,EmbeddedServiceCatalogTest,TlvRegistryTest test`.
Local receipt: `.arc/evidence/tlv41-registry-2026-12-08.json`.

## Input checkpoint

Before parser fixes: DownstreamChannelListTest ran 3 cases, 2 failures and
1 error, no skips. It demonstrated duplicate singleton acceptance, acceptance of
incorrect numeric hex width, and rejection of valid repeated DOCSIS 4.0 parents.
After fixes: all 13 parameterized cases pass, including a loop across all seven
leaves and independent storage vectors, zero/max/overflow/negative/malformed/empty
values, leading zeros and digit-only hex, selector-order/parent-local alignment,
1/2/3/5 roots, 17 full entries (255 octets) and oversized payload rejection.
Valueless templates retain the preexisting null/empty-wire behavior.
Receipt `.arc/evidence/tlv41-input-2026-12-08.json` captures the focused suites.

The supplied customer binary was moved byte-identically from the root to ignored
`local/tlv41-customer/`. It remains private. Public regressions use an allowlisted
TLV 41 structure with every value replaced by lab values; no other customer TLVs
or identifying metadata are copied into tracked fixtures.

## Java export checkpoint

Tlv41ApiTest passes eight cases: both editions, all four in-memory presentation
combinations, two iterations, independent literal customer bytes, each numeric
leaf at its unsigned maximum, immutable metadata, opaque/enum preservation,
typed option/null contracts and complete signed decimal/hex equivalence.
CM and CMTS MICs match the independent verifier in both editions.
Direct TlvDisassemble's new repeated-root regression initially failed with
`Invalid container TLV length`; it now passes using per-occurrence bounded decode.
The exhaustive 4.0 sample provider retains all assertions and now covers every
new path. Type 41 root metadata now states its 255-octet wire bound instead of
legacy 0/0 container sentinel, allowing the existing 4.0 compiler to validate it.
Receipt: `.arc/evidence/tlv41-export-2026-12-08.json`.
