# Python validation

> Historical subprocess delivery record. Preserve its original findings and counts.
> Current class-based JPype behavior and acceptance are in [the migration report](jpype-review.md)
> and the [canonical JP architecture](../../architecture.md#jp-a1).

The first sections are historical checkpoints. Current accepted delivery evidence
is recorded in the final acceptance section below.

Initial local implementation checkpoint, Linux x86_64, Python 3.10.12 and Java 21.
The checkout started at 1545307 (3.7.9). Direct Java reference/adapter checks: 4
passed. Full tools/run-all.sh: 774 Java passed, 2 benchmarks skipped; 35 Python helper tests passed. Python unit: 17 passed. Initial engine integration: 6 passed. Strict
mypy: 5 runtime modules passed. Local wheel build and dependency inventory checks
passed. Installed-wheel full parity is in progress, not accepted at this checkpoint.

All 56 CVC and the 12 edition cases have passed the first exploratory installed
run; the complete run, final artifact checks and examples still await acceptance.
Canonical task status remains in the official checklist. Historical governance
receipts are retained; final scoped receipts will be captured against reviewed
source. Windows, macOS, hosted CI and release publication have not been run.

## Boundary correction

The invalid-Unicode-secret regression was first added against the initial
implementation (7d9e68f) and failed with ConfigurationError not raised. The
retained test now passes; the original output is preserved in
.arc/evidence/unicode-secret-before-2026-12-04.log. Python rejects invalid Unicode
before subprocess execution; Java independently validates incoming secret text
and counts Unicode code points for the same allocation bound. All messages
remain fixed/redacted and no existing Java owner changed.

## Initial installed candidate

The first exploratory candidate passed all 124 tests and all three examples in
an isolated wheel-only environment. The final candidate, with the Unicode fix
and completed notices, is being independently revalidated; that first run is
not substituted for final artifact acceptance.

## Evidence capture boundary

The complete final candidate test output recorded 125 passing tests and three
examples. The surrounding execution supervisor returned status 143 before ARC
wrote a receipt, so that incomplete log is retained but not accepted as a receipt.
The identical wheel is revalidated in bounded groups: 56 CVC, 42 other round-trip
cases, and 27 API/integration/packaging cases. No assertions or binary comparisons
are removed. A separate current packaging/example receipt also exercises the
fourth, explicitly typed family example and the final formatted source.

## Final accepted local delivery

Linux x86_64, Python 3.10.12 and Java 21. The final wheel is
dist/python-accepted/oscar-3.7.9-py3-none-any.whl (6,811,198 bytes), SHA-256
a418f6bc80487f235172e99c00f02ac649fe7766bd43f6b5554a8e28ad3aa8e2.
It includes the corrected DPoE loss guard; no existing Java production owner changed.

Current immutable ARC receipts:

- .arc/evidence/governance-delivery-2026-12-04.json: original ARC, links and local skill discovery.
- .arc/evidence/python-boundary-accepted-2026-12-04.json: full Java/quality gate, 18 unit and 7 source integration tests.
- .arc/evidence/python-wheel-accepted-2026-12-04.json: versioned standalone artifact build and license/native-content inspection.
- .arc/evidence/python-accepted-cvc-2026-12-04.json: 56 CVC cases, two full iterations.
- .arc/evidence/python-accepted-other-2026-12-04.json: 12 edition, 4 public PacketCable and 26 vendor cases, two full iterations.
- .arc/evidence/python-accepted-api-examples-2026-12-04.json: 28 API/integration/package cases and all four installed-wheel examples.

The three installed groups cover 126 unique unittest cases without skipped Python
cases. They use the same final wheel, clean offline installations and unchanged
source/test hashes throughout capture. Direct Java binaries and exact export text
match; all complete-byte comparisons retain integrity fields, delimiters and padding.
The 774 Java cases passed; two opt-in scale benchmarks remain skipped. The quality
helper suite has 23 cases, release helpers 16 and Git helpers 18; all passed.
Black checks pass under their selected Python/tool scopes; strict mypy passes all
five runtime modules. Workflow YAML was parsed with the existing local PyYAML,
source-level gating/asset guards pass, and shell syntax is valid.

The additional family example initially exposed a padded DPoE profile that the
new loss guard incorrectly rejected. The retained dpoe_padding regression failed
before correction and passes afterward. Its full-byte equality assertion remains
unchanged; unsupported unknown DPoE content still fails explicitly. The existing
Java envelope operation is reused only for the guard comparison.

Incomplete, failed or source-stale captures remain retained but unaccepted; they
are never substituted for these current receipts. Initial passing build/API
receipts remain historical where their source scope was superseded. All original
protocol sources, resource hashes and external PacketCable provenance are unchanged.

Windows/macOS/hosted execution and tagged asset publication remain unverified
(PY-T5, explicitly deferred). Legacy ARC prose mapping remains staged. No global
milestone or whole-specification conformance is claimed. The original authority
paths, historical IDs/status and execution evidence are preserved.

- .arc/evidence/python-workflow-docs-2026-12-04.json: 22 quality/workflow/documentation guard cases passed.

All new local tasks GOV-T1 and PY-T1..PY-T4 pass their scoped completion gates.
PY-T5 remains deferred and legacy adoption staged. The final accepted groups
cover 126 distinct Python cases and all four installed-wheel examples. The
original Java regression suite remains 774 passing cases and two benchmark skips.


The final evidence-integrity amendment is validated by
.arc/evidence/governance-verbatim-2026-12-04.json (three governance cases).
The final quality/workflow/documentation suite has 23 passing cases. ARC data is
marked -text in Git, and raw command-log whitespace is exempted only within
.arc/evidence/, preserving output digests without weakening source hygiene.

## Current JPype successor

The [current migration report](jpype-review.md#validation-of-the-delivered-candidate)
records the class-based installed 149-test acceptance, complete Java regressions
and full performance archive. This section links the successor without rewriting
the historical subprocess evidence above. Canonical status remains the original
[delivery checklist](../checklist.md#current-jpype-migration).
