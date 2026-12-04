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

## Design review limits

The existing engine has mutable static SNMP state. Codec operations will be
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
