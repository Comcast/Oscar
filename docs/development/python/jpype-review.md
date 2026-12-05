# JPype migration assessment and evidence

Current delivery belongs to [JP tasks](../checklist.md#current-jpype-migration),
[canonical architecture](../../architecture.md#jp-a1) and
[requirements](../../wiki/Requirements.md#jpype-migration-requirements).
This report is subordinate. Historical subprocess delivery remains in
[the original report](report.md) and [validation history](validation.md).

## Reviewed starting point

The clean starting revision is `85d62bd80193177b19267b40b26a809ba849c14d`.
Its portable subprocess wheel is `oscar-3.7.9-py3-none-any.whl`, 6,811,198 bytes,
SHA-256 `a418f6bc80487f235172e99c00f02ac649fe7766bd43f6b5554a8e28ad3aa8e2`.
Original local artifact: ignored `dist/python-accepted/`; source can be rebuilt
from that Git revision with its documented tools. Do not publish this artifact
as the new class-based implementation merely because the filenames match.

PDE was reviewed read-only at `cf8273f985c7512f008db0ea6977d42800b51e13`.
Its current copied standards and separate `python-coding-style` remain physically
present in OSCAR. No external PDE link or runtime checkout requirement is added.

| Existing owner | Observed contract / migration gap | Disposition |
| --- | --- | --- |
| `python/src/oscar/codec.py` memory functions | Validated typed editions, bounded input, raw/finalized distinction; no codec instance | Extend with `OscarCodec`; retain thin function compatibility delegates |
| Same module `_paths/_read/_publish` | Same-file/hardlink rejection, bounded reads, sibling atomic publication, explicit overwrite | Reuse; class file methods call class memory methods |
| `python/src/oscar/runtime.py` | One Java version process and one framed engine process per call; per-call cache and timeout | Replace production transport with lazy shared JPype runtime |
| `Bridge.java` / `Protocol.java` | Process-only logging suppression, JSON/base64 framed transport | Preserve until parity; retire obsolete production IPC afterward |
| `ConfigurationType.java` | All 12 codes derived from original Java constants, family headers/dictionaries | Reuse typed Java enum; expose documented read-only identity |
| `ConfigurationFileImport` / `ConfigurationFile` | Java parsing and compiler/finalization authority | Reuse directly behind minimal safety facade |
| `ConfigurationFileExport` / `TlvBuilder` / `TlvVariableBinding` / `TlvDictionary` | Family-specific length widths, numeric OID deterministic export | Reuse; preserve DPoE loss guard |
| `NetSNMP` | Mutable static map, property-selected cache, optional external OID translation | Serialize codec calls and configure private cache before initialization |
| Parser/compiler Log4j calls | DEBUG messages can include input; ordinary Java logging is caller-owned | Scoped operation-thread suppression; retain other threads, levels and streams |
| Independent Java reference generator | 12 full profiles, 56 CVC, 4 external PacketCable, 26 vendor vectors | Preserve independently generated binary and exact text parity |
| Wheel and release helpers | POM version, shaded JAR, notices, single wheel candidate, existing JAR assets | Extend runtime dependency and binary-only dependency installation |

The four module functions have not been published by this work. They are retained
as compatibility delegates because prior local wheel users may already call them.
`OscarCodec` owns the implementation. No deprecation warning or second backend is
introduced. `OscarRuntimeError` remains an alias to the new `JavaRuntimeError`.

## Verified external contracts

Reviewed on 2026-12-04 using official primary sources:

- [JPype 1.7.1 user guide](https://jpype.readthedocs.io/en/v1.7.1/userguide.html):
  embedded JNI, matching interpreter/JVM architecture, one JVM, no restart, fork
  restrictions and primitive-array conversion.
- [JPype API](https://jpype.readthedocs.io/en/v1.7.1/api.html): lazy caller-owned
  startJVM, JClass, JArray/JByte; convertStrings=False preserves explicit conversion.
- [JPype1 1.7.1 metadata](https://pypi.org/pypi/JPype1/1.7.1/json): Python >=3.8,
  Apache-2.0, runtime `packaging` dependency; prebuilt CPython 3.10/3.12 wheels for
  Linux x64/ARM64, Windows x64, and macOS universal2. This is wheel availability,
  not evidence of successful OSCAR execution on those operating systems.

Policy: declare `JPype1>=1.7.1,<1.8`; pin local/CI acceptance to 1.7.1 and its
transitive packaging wheel. Re-review the integration before adopting a new minor
series. Require pip `--only-binary=:all:` for dependencies; fail when matching
wheels are unavailable. Never silently compile JPype or download/install Java.
Windows ARM-hosted CI uses matching x64 Python and JVM; native Windows ARM64
support is not established by an x64 emulation result.

## Lifecycle and security limits

The existing engine has mutable static SNMP state. Codec operations are
serialized, including across distinct codec instances; this does not establish
safety for unrelated Java consumers bypassing the facade or host logging/cache
reconfiguration during a call. A shared JVM cannot safely reproduce child-process
kill timeouts, per-operation heap isolation or restart. Input size bounds remain.
Use process-level application isolation with spawn when hard cancellation is
required. Do not fork after JVM startup or inherit a JVM into worker processes.

A compatible application-owned JVM must explicitly opt into the isolated-cache
startup contract and expose the exact engine JAR. Missing classes, wrong Java,
architecture, cache ownership or logging compatibility fail with fixed diagnostics.
The adapter never automatically shuts down or restarts the application JVM.

## Executed original regression baseline

Before production refactoring, the unchanged source Java/adapter gate passed:
774 Java passes, two optional benchmark skips, 18 Python unit tests and seven
source engine cases. The original installed wheel passed all 126 tests and all
four examples from a fresh environment outside the checkout. The 98 independent
reference cases each performed two full unchanged binary iterations. Their binary
and exact text digests are retained in python/tests/fixtures/subprocess-baseline.json.

Raw original runs: .arc/evidence/jpype-baseline-regression-2026-12-04.log and
.arc/evidence/jpype-baseline-wheel-2026-12-04.log. The JPype API probe separately
confirmed direct Java construction and all 256 signed byte conversions. Initial
serial subprocess measurements (counts 1/10/100) are preserved in
.arc/evidence/jpype-serial-initial-2026-12-04.json; that preliminary run was
intentionally interrupted, and its partial results do not prove the full counts.
The full four-caller workload is tracked separately under JP-T4.

## Delivered implementation

`OscarCodec` is the primary class; [the canonical UML](../../architecture.md#jp-a1)
shows actual owners, immutable runtime options and lifecycle state. The class
retains only ConfigType. Its four methods return native bytes/str/Path; file
methods reuse memory methods and the original atomic sibling publication helpers.
Enums cover editions, runtime states, CPU architecture and sanitized error kinds.
Configuration strings, lengths and bytes retain their natural primitive types.
Public method documentation, bounds and strict mypy checks are preserved.

Actual JPype use resides in `python/src/oscar/runtime.py`:

| Method | Direct embedded responsibility |
| --- | --- |
| RuntimeOptions.discover | JPype native JVM discovery and explicit native-library/JAR overrides |
| JavaRuntime.ensure_started / _connect | One synchronized lazy startJVM; reuse validated application JVMs; no shutdown/restart |
| validate_runtime / resolve_class | JVM version/charset/CPU, JClass dependencies and engine identity |
| _origin_jars | CodeSource or verified JPype Unicode-loader JarURLConnection origins; complete JAR hashes |
| _operation | Serialize calls, preserve host-owned attachments and release newly attached worker threads |
| encode | Construct Java edition argument, call EmbeddedCodec.encode and copy byte[] to Python bytes |
| decode | JArray(JByte) conversion, EmbeddedCodec.decode and native Python Unicode result |
| _translated_failure | Typed fixed diagnostics, with no Java exception retained as Python context |

`EmbeddedCodec` is a small Java safety boundary, not a second codec. It calls
ConfigurationFileImport, ConfigurationFile/commit, ConfigurationFileExport,
TlvDictionary, TlvBuilder and TlvVariableBinding. It retains the accepted DPoE
no-loss guard and export settings. Its static lock serializes mutable engine
state; the Python lock also protects initialization and JNI ownership. Scoped
Log4j filtering denies operation-thread events before formatting. Other threads,
root levels and Java stdout/stderr remain intact. Unsafe host ACCEPT filters fail
rather than bypassing privacy. Hosts must not reconfigure logging/cache or invoke
shared mutable engine code concurrently outside the facade.

The one non-adapter Java change is a minimal embedded-only opt-out in
NetSNMP.isSnmptranslateInstalled. Installed tests exposed host `snmptranslate`
misinterpreting a spaced working-directory MIB path and corrupting OID aliases.
Embedded mode uses numeric OIDs and bundled aliases without this optional process;
ordinary Java/CLI behavior is unchanged. Unknown non-bundled textual OIDs require
numeric input. No TLV algorithms, protocol definitions, scientific fixtures,
POM coordinates, CLI APIs or release JAR selection changed.

Obsolete production Bridge.java, Protocol.java, framed JSON/base64 IPC, subprocess
version probes, exit-code translation and per-call process timeout handling are
removed. The old runtime survives only in its frozen baseline wheel and benchmark
archive. Test worker subprocesses isolate JVM lifecycles; they are not a second
production transport. Module compatibility functions delegate to OscarCodec.

## Validation of the delivered candidate

Accepted local wheel: `dist/python-jpype-numeric/oscar-3.7.9-py3-none-any.whl`,
**6,816,601 bytes**, SHA-256
`0752346949218e4f21f0a15c243c127e5fe837bfdd28eec37340a5817e7b7c66`.
Its bundled engine SHA-256 is
`6a9a14146a923a590193639dcedc8ac421c2904d4607c80025646f5b33d493ce`.
These are local artifacts, not published release claims. Version 3.7.9 still
comes solely from the POM; a filename shared with the baseline is not identity.

| Executed gate | Result |
| --- | --- |
| Full tools/run-all.sh | Pass; Java 777 cases, 775 pass, two existing optional benchmark skips; zero errors/failures |
| Source Python | 21 unit and 26 integration tests pass |
| Installed wheel | 149 tests: 21 unit, 26 integration, 98 roundtrip, four packaging; all pass |
| Installed examples / dependency metadata | Four examples and pip check pass; no source imports or OSCAR_JAR override |
| Quality / release / Git helper tests | 30 / 16 / 18 pass respectively |
| Style / types | Black checks pass on changed Python/runtime/tools; strict mypy passes all five runtime modules |
| Java hygiene | Existing repository header/copyright/compile gate passes; focused new-facade javac -Xlint:all -Werror passes; direct strict lint of legacy NetSNMP retains the pre-existing Runtime.exec(String) warning |
| Setup | Six tests include binary-only pins, offline/error/read-only paths, actual --python dispatch and mocked missing python3-venv provisioning |
| Evidence archive | 48 complete measured batches / 13,332 raw samples, cold probes, recomputed summaries and SHA-256 checks pass |

The Java summary excludes one stale, ignored XML report for the deleted BridgeTest;
its three historical cases are not counted as executed. Original source providers,
reference generator and scientific/test binary assets remain unchanged.
The full gate's raw log and current XML summary are preserved under `.arc/evidence/`.

Every following edition passes exact direct-Java and original-subprocess parity,
including both successive memory-only binary → text → binary iterations:

| Edition | First encode / Java text | Iteration 1 | Iteration 2 |
| --- | --- | --- | --- |
| DOCSIS 1.0 | Pass | Identical | Identical |
| DOCSIS 1.1 | Pass | Identical | Identical |
| DOCSIS 2.0 | Pass | Identical | Identical |
| DOCSIS 3.0 | Pass | Identical | Identical |
| DOCSIS 3.1 | Pass | Identical | Identical |
| DOCSIS 4.0 | Pass | Identical | Identical |
| DPoE 1.0 | Pass | Identical | Identical |
| DPoE 2.0 | Pass | Identical | Identical |
| DPoG 1.0 | Pass | Identical | Identical |
| PacketCable 1.0 | Pass | Identical | Identical |
| PacketCable 1.5 | Pass | Identical | Identical |
| PacketCable 2.0 | Pass | Identical | Identical |

The unchanged 56 CVC, four pinned public PacketCable and 26 vendor cases also
pass two iterations. Comparisons include complete bytes, ordering, nested/repeated
TLVs, family length widths, integrity, delimiters/EOF and padding. Immutable
subprocess digests cover all 98 cases, plus separate actual legacy Unicode/key
references. No text repair or normalization occurs between iterations. Synthetic
certificate preservation does not validate DER, trust chains or signatures.

Lifecycle tests cover lazy/concurrent first use, 32 mixed-edition operations,
24 concurrent secret-isolation calls, application-owned JVM reuse/rejection,
missing/conflicting dependencies, late properties, native header architectures,
old/missing Java, startup failure, shutdown/restart rejection, fork guard/spawn,
Unicode classpaths/cache parents, cache removal and sensitive logging. Conversion
coverage includes all 256 byte values and Java's existing Unicode-as-hex SNMP
export behavior. Atomic file/error/alias/no-clobber protections remain exercised.

Failures found during implementation are retained rather than overwritten:
worker-created JVM attachment cleanup, an initially incorrect attachment probe,
a tests.packaging discovery collision with JPype's dependency, JPype's null
CodeSource on Unicode classpaths, and optional host SNMP lookup in a spaced cwd.
The final installed run verifies the corrected implementation. Failed receipts
are identified as attempts, never accepted as passing historical evidence.

## Performance

The [complete comparison](../../benchmarks/python-jpype/README.md) preserves original
and three final JPype trials, original harness/logs, cold probes, individual
samples, every 1/10/100/1000 batch, mean/median/p95, throughput, environment, source
and engine hashes, CSV and integrity manifest. Every operation checks full parity.

At 1000 operations with four concurrent callers, median candidate wall times:

| Operation | Original seconds | JPype seconds | Measured ratio |
| --- | ---: | ---: | ---: |
| Encode | 1284.697 | 5.680 | 226.2x |
| Decode | 833.271 | 5.604 | 148.7x |
| Roundtrip | 1760.372 | 11.822 | 148.9x |

This is one 132-byte finalized DOCSIS 3.1 fixture on a shared eight-vCPU Ubuntu VM,
with uncontrolled load/cache/JIT effects. The original full trial took about 73
minutes; JPype has three fresh-process repetitions. Batch throughput and contended
call latency are reported separately. Cold readiness scopes differ: the original
launches/discards a JVM, while JPype retains its initialized engine. There is no
claim of universal acceleration or pure equivalent JVM-start speedup.

## Dependencies, setup, distribution and CI

The wheel explicitly requires **JPype1>=1.7.1,<1.8**; local/CI acceptance pins
JPype1 1.7.1 and packaging 26.4. Existing build dependencies remain isolated and
pinned. Runtime Java requirements are CPython 3.10+ and matching 64-bit Java 21+,
UTF-8, on a platform with compatible binary JPype wheels. No Maven, javac or native
compiler is needed by wheel users. Java is never automatically downloaded.

`install.sh --development` now includes the project-local binary-only Python
runtime and development environment, including the Ubuntu venv/ensurepip
prerequisite. `--python --development` sets up just that environment; focused
--check/--dry-run are read-only and --offline/--wheelhouse prohibit Python network
resolution. Actual focused inspection and mocked prerequisite dispatch passed;
a fresh host-wide provisioning run was not performed.

Installed validation uses a new venv under a Unicode/spaced path, a separate
compatible wheelhouse, --no-index/--only-binary and runtime constraints. It verifies
the bundled engine/dependency inventory, licenses, RECORD and public annotations,
all tests, pip metadata and four executable examples including a secure getpass
path. Wheel and Java dependency notices remain complete; JPype native code and
packaging are separate distributions with their own notices. Existing reusable
Java APIs and ordinary Maven builds remain independent of Python/JPype.

CI source preserves CodeQL, existing Java checks and thin/all/alias JAR release
assets. One wheel producer feeds all eight configured consumers: Ubuntu
22.04/24.04/26.04 x64, Ubuntu 24.04 ARM64, macOS 15 ARM64/Intel and Windows
2025 x64/11 ARM-hosted x64 emulation. Explicit matching Python/JVM architectures
and binary-only runtime dependencies are source-tested. Same-candidate installed
validation and examples gate release attachment. Native Windows ARM64 support is
not claimed. Hosted jobs, CodeQL execution, installer lifecycles and tagged-release
publication have not been executed here.

## Governance, history and remaining scope

The only authorities remain docs/architecture.md, docs/wiki/Requirements.md and
docs/development/checklist.md. JP-A1..3 / JP-R1..7 / JP-T0..7 preserve reciprocal
traceability, source/test ownership and scoped immutable receipts. Historical
PY-A/PY-R/PY-T subprocess records retain IDs, supersession and prior evidence.
No alternative architecture, requirements or status baseline is introduced.
Original protocol notes, hashes, captures, vendors and PacketCable evidence remain
in place. Copied PDE skills stay physical, local and self-contained; discovery
links target those local copies and do not depend on a PDE checkout.

Local JP-T0..5/JP-T7 and refreshed GOV-T1 are accepted only after their completion
gates. JP-T6 remains Deferred for actual hosted/release execution. ARC registration
is still staged with two pre-existing legacy-document gaps, so a full milestone
cannot be called compliant. These gaps do not represent failed JPype parity.

Updated navigation covers the root README, Python guide, development index,
API parity guide, current migration report, historical subprocess banners and QA
skill. Remaining documentation debt is the declared legacy ARC mapping and future
hosted evidence; historical records intentionally keep their original findings.
A broader Black check reports six untouched tools/quality files. Supplemental
strict javac lint of NetSNMP reports the existing deprecated Runtime.exec(String)
call; the unchanged baseline source reproduces it. These pre-existing findings
remain recorded rather than suppressed or expanded into unrelated changes.
No hard embedded timeout/cancellation, JVM restart, per-operation heap isolation,
external concurrent engine mutation, device interoperability or whole-spec
conformance is claimed. Existing deferred Java catalog/protocol scope remains.

The preparation checkpoint was locally committed as
`b3d5283d6b62f7262c7d86c3f7019081f575833c`. The final verified implementation
commit is reported by full SHA and actual message in the handoff. All commits
use the inspected git-save --commit-msg helper. No push, tag, merge or publication
is authorized or performed.

## v3.8.0 hosted release rejection and local correction

After the user ran the minor-release command, the v3.8.0 tag reached GitHub at
fb47ab9be1101a90799aa00829db72897a39a8f0. No GitHub release was present. The
[hosted attempt](https://github.com/Comcast/Oscar/actions/runs/47463213852)
failed before creating jobs: ci.yml line 121 used a plain run scalar containing
--only-binary=:all: -r. YAML treats colon-space as a mapping token. The prior
source checks matched command text without parsing YAML, so they missed this
syntax defect; the earlier local gate is historical acceptance, not hosted success.

The local correction uses a block scalar and adds a standard-library regression
against unquoted run mapping tokens. The regression fails on the unchanged tagged
workflow and passes after correction; the complete corrected file also parses
with the already installed PyYAML 5.4.1. No dependency was added or installed.
The full quality-helper suite (31 tests), ARC/link/skill checks and changed-file
style checks pass. Java/codec tests are not rerun for this workflow-only change;
their prior runtime evidence remains in place.

Local captures `.arc/evidence/jpype-hosted-yaml-rejection-2026-12-04.json`
and `.arc/evidence/jpype-workflow-yaml-before-2026-12-04.log` are preserved locally. JP-T5/GOV-T1 are reopened and accepted only against new correction
evidence; JP-T6 remains Deferred for successful hosted validation/publication.
The existing tag still contains the invalid workflow: rerunning that immutable
revision will not pick up the local fix. No push, tag move, workflow dispatch or
release publication is performed by this correction.

## v3.8.1 Maven bootstrap failure

The [reported CodeQL job](https://github.com/Comcast/Oscar/actions/runs/47464232305/job/145496926128)
checked out b5e166e016e1e2f670fc365f4fb8d0812639d51d and passed CodeQL initialization.
Its build command failed while wget fetched the pinned Maven 3.10.0 archive, before
Java compilation or security analysis. Dependent wheel/platform/publication jobs
were skipped. The quiet downloader did not record an HTTP status or lower-level
network cause; this is a bootstrap failure, not an observed Java/test failure.

A later local HEAD request returned HTTP 200. An actual mvnw --version invocation
using an empty temporary MAVEN_USER_HOME downloaded the same pinned archive,
passed wrapper SHA-256 verification and launched Maven successfully (exit 0).
No version, checksum, wrapper launcher, security gate or release tag was changed.
Local `.arc/evidence/maven-bootstrap-job-2026-12-04.log` and
`.arc/evidence/maven-empty-cache-2026-12-04.log` retain the captured evidence. A hosted rerun is still needed; none was dispatched here.

The concurrent user-requested root cleanup moves adopted helpers to
[tools/dev-scripts](../../../tools/dev-scripts/arc/arc.py), with current ownership
and validation in [PDE adoption](../pde-adoption.md#local-development-tool-location).
Historical evidence keeps original paths. This move does not claim to fix the
remote download or establish hosted release success.

## Generated-record retention policy

On 2026-12-04 the user requested that .arc contents be local-only, retaining a
tracked README.md. The paths above identify local captures, not published download
links. Previously tracked captures remain in Git history. Skills, original ARC
documents, independent test vectors and the performance archive remain tracked.
CI validates the tracked documentation graph without requiring these local files;
selected-task completion checks still validate local execution receipts.

## v3.8.1 native CI investigation

[Tag run 47464234617](https://github.com/Comcast/Oscar/actions/runs/47464234617)
validated revision b5e166e016e1e2f670fc365f4fb8d0812639d51d. CodeQL, the wheel
producer and all four Ubuntu targets passed. Publication was skipped because:

- [macOS ARM64](https://github.com/Comcast/Oscar/actions/runs/47464234617/job/145497776731)
  and [macOS Intel](https://github.com/Comcast/Oscar/actions/runs/47464234617/job/145497776740)
  each failed two setup fixtures: temporary roots resolved through `/private/var`,
  and an apt-install fixture used the host's Darwin uname instead of faking Linux.
  The fixtures now use physical roots and a fake uname. Both failures reproduced
  locally using a symlinked TMPDIR and a simulated Darwin host, then passed.
- [Windows x64](https://github.com/Comcast/Oscar/actions/runs/47464234617/job/145497776780)
  and [Windows ARM runner with x64 Java/Python](https://github.com/Comcast/Oscar/actions/runs/47464234617/job/145497776735)
  passed Java checks. Installed-wheel tests then failed in JPype's native loader:
  the dependency environment contained `ü`, and the reported DLL path stopped
  there. The validator now uses an ASCII dependency installation on Windows,
  rejecting a non-ASCII physical parent before downloads or mutation. This does
  not repair the upstream native loader or establish Unicode dependency-install
  support. See [upstream issue 1380](https://github.com/jpype-project/jpype/issues/1380)
  and the [pinned implementation](https://github.com/jpype-project/jpype/blob/v1.7.1/native/common/jp_context.cpp#L181-L208).

The regression tests exercise path selection, early rejection and retention of
all categories/examples. Unicode payload, file, engine-JAR and cache probes stay
enabled, and other OSs retain the Unicode installation fixture. No dependency,
codec, production runtime or matrix target changes are required. Local evidence
belongs to [JP-T3](../checklist.md#jp-t3), [JP-T5](../checklist.md#jp-t5) and
[JP-T7](../checklist.md#jp-t7). Native rerun, Windows Unicode dependency installation
and actual release publication remain pending under [JP-T6](../checklist.md#jp-t6).
