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
