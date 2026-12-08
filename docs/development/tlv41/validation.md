# TLV 41 validation and acceptance

Historical checkpoint at c338ac3. The user-directed
[integer codec migration](../frequency-integers.md) supersedes the byte-array,
bare-hex and default-hex decisions below. Original findings and executed evidence
are retained; ordering, metadata, MIC and JPype regressions remain active.

Initial planning checkpoint (historical). Implementation was pending here; the
completion report below records the delivered result. [Approved design](design.md).
Original baseline: v3.8.3.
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

## Completion report — 2026-12-08

### 1. Executive summary

The seven verified TLV 41 numeric leaves support explicit decimal input/output
through Java, CLI and the typed OscarCodec JPype API. Default hex remains intact.
Ordered repeated roots/children retain their wire boundaries. Java remains the
sole configuration encoder/decoder; no runtime dependency or installer change
was needed. Feature acceptance is scoped as explicitly approved; whole-project
ARC adoption remains staged.

### 2. Customer requirements

`decimal:30` encodes unsigned 16-bit `001E`; bare `0030` remains hex (48).
Widths stay two/four octets, including leading zeros and full uint32 storage.
Repeated 41/41.1/41.2/41.3 preserve order; singleton attributes are parent-local.
SC-QAM alignment is conditional on the actual sibling selector. Device minimum
step support is separate from storage validation. Omitted defaults stay omitted.
Descending ranges are an explicitly approved OSCAR extension; equal endpoints
are rejected. The original customer binary remains ignored, outside the root.
Only invented public data is committed; private values/MICs are never reported.

### 3. Specification references

See [the source audit](design.md#source-audit) for both independently reviewed
pinned issues: MULPI 3.1 I25 and MULPI 4.0 I12, §C.1 (network byte order),
§C.1.1.22.1–.3 (widths, units, ordering, repetition/defaults), configuration
applicability tables 108/117 and edition-introduction annexes. Both sources
require start < end; descending acceptance is an extension, not conformance.
The table omission of 9/21-octet optional-timeout combinations is recorded;
OSCAR follows the explicit omission/default prose and preserves legacy behavior.
Older shared-registry selectors retain compatibility without new 1.0/1.1 claims.

### 4. Defects and before/after evidence

| Regression | Before correction | Final outcome |
| --- | --- | --- |
| DownstreamChannelListRegistryTest | 4 failures: 41.3 limit, container maxima, missing 4.0 group | 4 pass |
| Initial DownstreamChannelListTest | 2 failures + 1 error: duplicate singleton, wrong width, repeated 4.0 parents | 15 pass with expanded vectors/constraints |
| Direct disassembly of two roots | 1 error, invalid concatenated container length | Independent roots preserved |
| Numeric metadata null/string coercion | 2 failing negative tests | Strict rejection; 20 metadata cases pass |
| Equal endpoints outside approved extension | 1 failing negative test | Rejected with path context |
| Expanded 4.0 catalog sample provider | 12 missing-sample failures, then root-length sentinel rejection | Full exhaustive provider passes; original assertions retained |
| Published fragments in complete-file audit | 1 error | Complete examples still validated; fragments explicitly must fail finalization |
| First installed wheel | 164 cases, 1 lifecycle failure | Final wheel: 165 pass |
| New numeric worker regression before fix | Default decode retained a JNI attachment | Both presentations and metadata detach correctly on reused workers |

The decode regression retained Java argument locals past `_operation` cleanup.
A focused private helper now releases those locals while the operation guard is
active; public returns remain native values. Existing host attachment ownership
and the original concurrent/lifecycle assertions remain intact.
Historical captures are local under `.arc/` or ignored `local/`; no failing
attempt was relabeled as passing. Original subprocess binary/text snapshots,
source manifests and scientific assets were not modified.

### 5. Architecture decisions

The unchanged nine-field TlvDefinition remains compatible. Optional displayFormat
belongs to the existing schema/catalog owner and immutable NumericFormat records.
TlvMetadata supplies the associated view. TlvAssembler reuses HexString.parseHex
for strict legacy hex; NumericTlvValue owns verified decimal/fixed-width behavior.
DownstreamChannelList owns parent-local counts, alignment and range constraints.
Exporter options change presentation only. Direct disassembly uses the existing
bounded decoder per actual type-41 root. Python types.py owns semantic scalar and
composite results; runtime.py is the narrow dynamic JPype boundary. No UI changes,
parallel registries, Python codec algorithms or new packages were introduced.

### 6. Modified files

The complete feature inventory is listed below. All were reviewed, including
untracked additions, before the local commit. Generated ANTLR sources were produced
by the pinned existing helper; no manual generated-source edits were made.
- `.foundation.json`
- `ANTLR/grammar/tlv.g4`
- `docs/architecture.md`
- `docs/development/README.md`
- `docs/development/checklist.md`
- `docs/development/python/binary-first.md`
- `docs/development/testing/api-roundtrip-tests.md`
- `docs/development/tlv41/design.md`
- `docs/development/tlv41/validation.md`
- `docs/references/tlv-registry-format.md`
- `docs/references/tlv-registry.schema.json`
- `docs/user/python.md`
- `docs/user/text-export.md`
- `docs/wiki/Requirements.md`
- `examples/README.md`
- `examples/docsis/3.1/README.md`
- `examples/docsis/3.1/tlv41/README.md`
- `examples/docsis/3.1/tlv41/multiple-decimal.txt`
- `examples/docsis/3.1/tlv41/multiple-hex.txt`
- `examples/docsis/3.1/tlv41/repeated-defaults-decimal.txt`
- `examples/docsis/3.1/tlv41/repeated-defaults-hex.txt`
- `examples/docsis/3.1/tlv41/single-decimal.txt`
- `examples/docsis/3.1/tlv41/single-hex.txt`
- `examples/docsis/4.0/README.md`
- `examples/docsis/4.0/tlv41/README.md`
- `examples/docsis/4.0/tlv41/multiple-decimal.txt`
- `examples/docsis/4.0/tlv41/multiple-hex.txt`
- `examples/docsis/4.0/tlv41/repeated-defaults-decimal.txt`
- `examples/docsis/4.0/tlv41/repeated-defaults-hex.txt`
- `examples/docsis/4.0/tlv41/single-decimal.txt`
- `examples/docsis/4.0/tlv41/single-hex.txt`
- `python/src/oscar/__init__.py`
- `python/src/oscar/codec.py`
- `python/src/oscar/runtime.py`
- `python/src/oscar/types.py`
- `python/tests/integration/test_binary_first.py`
- `python/tests/integration/test_tlv41.py`
- `python/tests/integration/tlv41_worker.py`
- `res/tlv-registry/docsis.json`
- `res/tlv-registry/docsis40.json`
- `src/com/comcast/oscar/cli/CommandRun.java`
- `src/com/comcast/oscar/cli/commands/Decompile.java`
- `src/com/comcast/oscar/configurationfile/ConfigurationFileExport.java`
- `src/com/comcast/oscar/datatype/NumericRepresentation.java`
- `src/com/comcast/oscar/datatype/NumericTlvValue.java`
- `src/com/comcast/oscar/dictionary/NumericFormat.java`
- `src/com/comcast/oscar/dictionary/TlvDictionary.java`
- `src/com/comcast/oscar/dictionary/TlvMetadata.java`
- `src/com/comcast/oscar/dictionary/TlvRegistry.java`
- `src/com/comcast/oscar/parser/TlvConfigurationFileParser.java`
- `src/com/comcast/oscar/parser/tlv.tokens`
- `src/com/comcast/oscar/parser/tlvLexer.java`
- `src/com/comcast/oscar/parser/tlvLexer.tokens`
- `src/com/comcast/oscar/parser/tlvParser.java`
- `src/com/comcast/oscar/python/EmbeddedCodec.java`
- `src/com/comcast/oscar/tlv/DownstreamChannelList.java`
- `src/com/comcast/oscar/tlv/TlvAssembler.java`
- `src/com/comcast/oscar/tlv/TlvDisassemble.java`
- `src/test/java/com/comcast/oscar/api/Tlv41ApiTest.java`
- `src/test/java/com/comcast/oscar/compiler/DocsisMinimumRequirementsTest.java`
- `src/test/java/com/comcast/oscar/configurationfile/BinaryFirstFixtureTest.java`
- `src/test/java/com/comcast/oscar/dictionary/Docsis40Test.java`
- `src/test/java/com/comcast/oscar/dictionary/DownstreamChannelListRegistryTest.java`
- `src/test/java/com/comcast/oscar/dictionary/EmbeddedServiceCatalogTest.java`
- `src/test/java/com/comcast/oscar/dictionary/NumericMetadataTest.java`
- `src/test/java/com/comcast/oscar/tlv/DownstreamChannelListTest.java`
- `src/test/resources/tlv41/binary-first.hex`
- `src/test/resources/tlv41/binary-first.txt`
- `src/test/resources/tlv41/customer-decimal.txt`
- `src/test/resources/tlv41/customer-hex.txt`

### 7. Public API additions

Java: NumericRepresentation, NumericFormat and its typed sign/order/unit/alignment
records, TlvMetadata, TlvRegistry.metadata()/numericFormat(), TlvDictionary.metadata(),
EmbeddedCodec.definitions(edition), the three-argument decode overload, and exporter
set/getNumericRepresentation(). Existing signatures/defaults remain available.
Python: `OscarCodec.tlv_definitions() -> TlvDefinitions`, frozen native definition/
format/alignment records and semantic scalar/collection types. Keyword-only
`numeric_representation` reaches decode/decode_file and compatible module delegates.
Consumers discover eligibility/ranges/units/paths/counts rather than hardcoding
TLV 41 conversion rules. [API documentation](../../user/python.md#numeric-presentation-and-metadata-discovery)
and the canonical class diagram reflect the actual ownership.

### 8. Input/output syntax

Use `DefaultScanning decimal:30;`; legacy `DefaultScanning 001E;` is equivalent.
Decimal output is reimportable; hex remains default. CLI: `-d decimal` with existing
optional decompile arguments. Strong Python selector:
`codec.decode(binary, numeric_representation=NumericRepresentation.DECIMAL)`.
Opaque arrays, vendor bytes, bit strings and existing enums retain their codecs.
Java diagnostics identify fields/paths; Python retains fixed redacted errors.

### 9. Synthetic customer example

[Decimal](../../../src/test/resources/tlv41/customer-decimal.txt) and
[hex](../../../src/test/resources/tlv41/customer-hex.txt) fixtures contain the exact
requested two-root scenario: single 555 MHz/30 s and descending 550→450 MHz/6 MHz
steps/60 s, then single 450 MHz/15 s, ascending 450→550 MHz/6 MHz and default 30 s.
This is an invented fragment; descending is the approved extension. Published
[3.1](../../../examples/docsis/3.1/tlv41/README.md) and
[4.0](../../../examples/docsis/4.0/tlv41/README.md) copies are checked byte-for-byte
against the regression sources (4.0 changes only the header). Additional pairs
cover a single channel with omitted timeout and repeated default scans. Complete
configuration tests add real minimum service-flow requirements and a public key.

### 10. Independent binary results

| Decimal | Octets | Expected payload |
| --- | --- | --- |
| 0 | 2 | 0000 |
| 1 | 2 | 0001 |
| 30 | 2 | 001E |
| 256 | 2 | 0100 |
| 65535 | 2 | FFFF |
| 256 | 4 | 00000100 |
| 6000000 | 4 | 005B8D80 |
| 450000000 | 4 | 1AD27480 |
| 550000000 | 4 | 20C85580 |
| 4294967295 | 4 | FFFFFFFF |

The complete two-root fragment is 76 octets, independently asserted as literals:

```text
2924010A02042114A0C00102001E02160102003C020420C8558003041AD274800404005B8D80
2924010A0102000F02041AD27480021202041AD27480030420C855800404005B8D800302001E
```

These vectors establish storage/width, separately from operational validity.
The binary-first fixture is 256 invented octets with nested upstream/downstream
flows, two SNMP coexistence containers each with repeated address rows, synthetic
addresses/strings, eRouter, opaque data, a 25-octet type-41 range, both MICs and EOF.
Direct Java reproduction and independent JCA MD5/HmacMD5 checks establish its
expected bytes; JPype receives that pre-existing binary. Unknown root 242 keeps
the catalog-only MIC verifier's CANNOT_VERIFY limitation explicit; separate
TLV 41 signed tests pass that verifier in both editions.

### 11. Acceptance traceability

| Acceptance | Requirement/task | Executed regression owner |
| --- | --- | --- |
| AC-01 | N41-R2/T2 | DownstreamChannelListTest.everyNumericLeafMatchesIndependentFixedWidthVectors |
| AC-02 | N41-R2/T2 | Same vectors; default/legacy fixtures and original 98 subprocess snapshots |
| AC-03 | N41-R2/T2 | Each numeric leaf plus independent complete customer literals |
| AC-04 | N41-R2/T2 | repeatedDefaultsAndRootsRetainExactSequenceAndBoundaries |
| AC-05 | N41-R2/T2 | mixedRepeatedRangesChannelsAndDefaultsRetainAllThreeRoots |
| AC-06 | N41-R3/T3 | customerFourWayMemoryRoundtripsRetainExactWireBoundaries; direct disassembler |
| AC-07 | N41-R2/T2 | Conditional alignment, ascending/descending customer cases, equal-endpoint rejection |
| AC-08 | N41-R3/T3 | Every-leaf export, actual CLI, Java four-way roundtrips |
| AC-09 | N41-R3/T3 | Default-overload identity, existing text goldens, CLI default |
| AC-10 | N41-R2/T2 | Every-leaf negatives, overflow/width/syntax/path diagnostics; Python redaction |
| AC-11 | N41-R3/T3 | Tlv41ApiTest, two successive Java cycles per representation combination |
| AC-12 | N41-R4/T4 | test_tlv41.Tlv41Test, source and installed OscarCodec |
| AC-13 | N41-R1,R4/T1,T4 | NumericMetadataTest, EmbeddedServiceCatalogTest, typed Python discovery |
| AC-14 | N41-R5/T5 | Permanent customer fixtures in Java/Python and published-copy tests |
| AC-15 | N41-R5/T5 | Both editions' signed byte identity and independent CM/CMTS verification |
| AC-16 | N41-R5/T5 | Full Java suite, original family/CVC/vendor/PacketCable snapshots, opaque checks |
| AC-17 | N41-R5/T5 | Example pair/fragment audits, executable API snippets, governance links/discovery |
| AC-18 | N41-R5/T5 | Scoped ARC prepare/complete, full native QA/source/wheel checks; approved staged milestone limitation |

BF-R1/BF-T1 additionally cover public full binary-first identity, private exact
parameter preservation under all six explicit DOCSIS selections, private opt-in
failure/skip rules, redacted output, repeated lifecycle and installed packaging.
No private full signed-file equality or modem interoperability is claimed.

### 12. Executed validation

Environment: Ubuntu 22.04.5 LTS x86_64, Linux 6.8.0-149, OpenJDK 21.0.13.1,
Python 3.10.12, JPype1 1.7.1. Starting release was v3.8.3; no version bump occurred.

| Command / scope | Result |
| --- | --- |
| `bash tools/run-all.sh` final run | Pass: 843 Java cases, 841 pass, two existing optional benchmark skips; zero failures/errors |
| Quality/tooling helpers in full gate | 56 pass |
| Release helper regressions | 16 pass; disposable repositories only |
| Python units | 26 pass |
| Source integration | 37 cases: 36 pass, one unconfigured optional private skip |
| `bash tools/sw-qa.sh` | All six enabled checks pass; new tests/worker included in strict scope |
| Installed final wheel, private fixture explicitly configured | 165 pass, zero failures/errors/skips; pip check and all four examples pass |
| Private source checks | Five cases pass with explicit 3.1 selection; two parameter-preserving passes |
| Additional private compatibility probe | Two passes for each of six DOCSIS selectors; compatibility only |
| Existing concurrent lifecycle and new numeric worker | Pass after handle-lifetime fix; both presentations and metadata retain no automatic worker attachment |
| `python3 tools/python/check_benchmarks.py` | 48 historical complete batches, 13332 raw samples, cold probes and archive hashes verified |
| Governance/docs/skill discovery | Pass under staged adoption; source manifests and copied skills unchanged |

Important commands retained for reproducibility:

```bash
bash tools/run-all.sh
bash tools/sw-qa.sh
.venv-python-build/bin/python tools/python/build_wheel.py --output dist/python-tlv41-accepted --skip-java-build
OSCAR_PRIVATE_DOCSIS_FIXTURE=/absolute/private/input.cfg OSCAR_PRIVATE_DOCSIS_CONFIG_TYPE=docsis-3.1 .venv-python-build/bin/python tools/python/validate.py --wheel dist/python-tlv41-accepted/oscar-3.8.3-py3-none-any.whl --offline
python3 tools/quality/check_governance.py
python3 tools/python/check_benchmarks.py
```

Build reused the just-packaged same-source JAR from the full gate. Final wheel:
6,844,216 bytes, SHA-256
`821d86a41c04a30738499c1724031c5f98aaa304b4983950cfa15711bd447057`;
engine SHA-256 `08ac7e556a8339faedf51a2453a9a29d4f034d8388985dc4d29295edd9a8f7e5`.
These are ignored local candidates, not published release artifacts.
One stale BridgeTest XML report is excluded from totals because its deleted
class was not executed. Coverage instrumentation is not configured in the Java
build and coverage.py is absent from the managed environment; no measured code
coverage percentage is claimed. Requirement/test mapping above is traceability.
The historical benchmark was verified, not rerun or represented as fresh timing.

### 13. ARC governance

The original canonical architecture/requirements/checklist were extended first;
original IDs, accepted history, predecessor records and local evidence policy
remain intact. Prepare gates were executed in dependency order. The focused runtime receipt `.arc/evidence/tlv41-acceptance-2026-12-08.json`
retains the first acceptance checkpoint. The fresh final receipt
`.arc/evidence/tlv41-final-acceptance-2026-12-08.json` covers all N41 tasks,
BF-T1 and the directly affected GOV-T1/JP-T1/JP-T5/PYS-T1/CIP-T1 source records.
Their older receipts became stale when this feature changed shared owners;
current local checks refresh those hashes while the original hosted acceptance
remains dated historical evidence. No new hosted pass is claimed.
Complete gates verify those source/test hashes. The full milestone still reports
only `ADOPTION: staged registration is not fully compliant`. The user explicitly
approved scoped acceptance while retaining that legacy status. It is not a strict
whole-project ARC pass. No generated `.arc` records are committed.

### 14. Remaining limitations and debt

Descending support is an OSCAR extension; device behavior remains unverified.
The optional-timeout table inconsistency is recorded in the design. Other numeric
TLVs, widths and signed presentation require separate source verification.
Unknown opaque roots remain outside catalog-only MIC verification; the synthetic
fixture has independent framing/JCA proof. The private key is unavailable, so
private full signed equality is inapplicable; exact original parameter bytes,
order, boundaries and values are checked without emitting them. Windows/macOS
were not executed in this local task, and prior native limitations remain in the
original JPype record. No new platform or performance claims are made.

### 15. Local commit workflow

Incremental local commits use the inspected `tools/git/git-save.sh --commit-msg`
helper and its exact candidate-tree native QA. Existing checkpoints are 5ed8133,
faeb161 and 65f725d. The final reviewed commit message is:

```text
Feature: Finish typed TLV 41 and binary-first coverage
- Add Python metadata and decimal export via JPype
- Bound Java handle lifetimes before worker detach
- Validate lab examples and private fixture safety
- Tests: Full Java/Python and installed wheel pass
```

The full verified final SHA is reported in the handoff after the commit succeeds.
No push, tag, merge or publication is authorized or executed.

### 16. Release recommendation

Recommend **3.9.0** for the backward-compatible API additions, after branch review
and any separately authorized integration. Helper usage was inspected. A future
preview is `python3 tools/release/release.py --bump minor --dry-run`; actual release
would use `python3 tools/release/release.py --bump minor` from the approved clean
checkout. These are proposals only; neither command was executed for this task.
