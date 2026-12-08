# Binary-first Python codec fixtures

[BF-A1](../../architecture.md#bf-a1), [BF-R1](../../wiki/Requirements.md#bf-r1),
[BF-T1](../checklist.md#bf-t1) extend the already delivered
[JPype migration](jpype-review.md). Existing OscarCodec, typed ConfigType,
atomic file adapters, lazy serialized JVM, sanitized Java safety facade, wheel
packaging and runtime dependency remain the owners. The original subprocess
bridge is already retired; its immutable 98-case baseline and measured 1/10/100/1000
benchmarks remain historical comparison evidence, not newly executed performance
claims. Do not restore a production subprocess path or delete that archive.

## Plan and baseline

Starting clean checkpoint: `faeb161377bfc729045b355d6152ceb7301bd5bc`, branch
`tlv41-decimal-values`, Java 21 with managed Python/JPype development environment.
The full existing gate was run before further production changes: 822 Java
cases, 12 failures (the exhaustive DOCSIS 4.0 sample provider lacked the newly
added 12 type-41 definitions), zero errors, two existing optional benchmark skips.
The 26 Python unit tests and native QA passed. Add a complete lab sample to the
existing provider, preserving all assertions and generated path coverage; rerun
at acceptance. The baseline failure belongs to this branch's catalog addition,
not an unexplained legacy failure. Existing source integration is checked separately. Prior
migration assessment, class diagram, lifecycle/platform limitations and benchmark
procedure remain in their original records. Current work adds fixture coverage.

Use an independent Java API/reference test to reproduce committed synthetic input
and binary (hex text storage, decoded to bytes before testing). Invent every value.
Cover upstream/downstream nested service flows, repeated SNMP coexistence records,
opaque preservation, the type-41 25-octet range structure, CM/CMTS MICs and EOF.
Require two full binary-equal JPype decode/encode cycles with the public lab key.
Keep all existing 12-family and ancillary regression cases unchanged.

The customer original is local and ignored. A tracked fixture includes only
explicitly synthetic fields; no decoded customer text, original MICs, payload
comparisons, source hashes or customer configuration values enter logs/reports.
Failures in private assertions use operation/type/offset/length/occurrence only.
An independent bounded verifier compares ordered raw parameter records, excluding
only documented encoder-generated integrity/end/padding fields. No text repair
between decode and encode. The unknown provisioning key prevents authenticating
or regenerating the original CMTS MIC; report full-file equality inapplicable
for that run rather than inventing a key or ignoring unrelated differences.

## Private test configuration

Set `OSCAR_PRIVATE_DOCSIS_FIXTURE` to an existing local binary path. Set
`OSCAR_PRIVATE_DOCSIS_CONFIG_TYPE=docsis-3.1` for the primary explicit selection;
the variable accepts DOCSIS ConfigType wire values only. No configured path means
an explicitly skipped optional test. A configured missing/unreadable/invalid input
fails with sanitized diagnostics. The primary profile is a deliberate test
selection, not inference from a filename or proof of provisioning intent. Check
other DOCSIS selections separately and distinguish compatibility from conformance.
Type 41 dates to 2.0 and the channel type selector to 3.1.

Use production OscarCodec in memory only. Do not create decoded files, regenerated
private binaries, payload-bearing assertion diffs, logs, build artifacts or uploads.
The original stays ignored. Standard public CI requires no customer file or secret.
Installed validation uses the same public fixture and API outside the source tree.

## Initial acceptance plan (historical)

Implementation and execution were pending at this checkpoint. Existing benchmark results
remain measured historical evidence; no new runtime optimization is proposed.
Full current Java/Python, lifecycle, packaging and source/installed gates remain
required. Repository-wide ARC adoption remains staged under the user's explicit
feature-scoped acceptance decision. No push or release is authorized.

### Initial executed fixture checks

The unchanged existing source integration suite passed 27 cases. New binary-first
checks passed all four cases with the private opt-in configured: public complete
binary equality on both passes, private exact parameter-record preservation on
both passes, and always-run invalid configuration/truncation/drift privacy checks.
A separate two-pass compatibility probe passed under all six DOCSIS selections.
That is raw codec compatibility, not a claim that later TLVs conform to 1.0/1.1.
Private full signed-file equality is inapplicable: no provisioning key is available
and raw import does not restore final EOF/padding. No secret is requested or invented.

The public synthetic binary is independently reproduced by BinaryFirstFixtureTest
through direct Java APIs. A separate one-octet fixture walk plus JCA MD5/HmacMD5
checks both original digest values, including CMTS input ordering independent of
production selectors. The catalog-based verifier conservatively returns
CANNOT_VERIFY for this fixture's deliberately unknown root 242; its length contract
is unknown to that verifier. Do not expand its scope or call that a verification
pass. TLV 41 signed fixtures without unknown roots separately pass that verifier.
The independent fixture/JCA checks and public full-byte equality remain mandatory.

## Current acceptance — 2026-12-08

Delivered: the full source gate passes, and the clean installed wheel passes all
165 cases with the private fixture explicitly configured. Both private parameter
preservation and public complete-file identity pass twice. The public fixture
also preserves repeated address rows and eRouter structure with invented data.
All three diagnostic/view tests pass; only redacted customer output is retained
locally for the user. The final [TLV 41 report](../tlv41/validation.md) records the
shared runtime regression and fix, source/installed counts, artifact hashes,
traceability and approved staged ARC limitation. No push or release was executed.
