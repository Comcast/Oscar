# Requirements

## Runtime
- Java 21 (JRE/JDK)

## Build
- Maven 3.9+

## Platforms
- Linux (primary)
- CI targets Ubuntu 22.04, 24.04, and 26.04 LTS

## Optional
- Net-SNMP (`snmptranslate`) for dotted/textual OID translation support
- See [NetSNMP](./NetSNMP.md)


## GOV-R1

Every functional change SHALL update the one original ARC, retain historical evidence, and run local validation. Staged legacy adoption MUST remain explicit.

Adopted helper code SHALL reside under tools/dev-scripts/, with active tooling,
bootstrap output and navigation using that location. The root dev-scripts path
SHALL NOT remain as a directory or compatibility link. Original ARC authority,
upstream hashes and historical evidence SHALL remain preserved.
Maintained development records SHALL live under docs/development/, preserving
historical meaning, links, release references and ignored local scratch status.
Maintained guides SHALL be grouped by audience, discoverable through docs/README.md
and the wiki, with repaired inbound links and unchanged canonical ARC paths.
Historical findings, benchmark bytes, source hashes and schema bytes SHALL be
preserved. Schema relocation SHALL update its test and documentation references. The documentation gate SHALL detect broken links in the reorganized
guides and prevent scattered root-level Markdown guides.
Routine commits SHALL NOT require another full ARC snapshot.
OSCAR SHALL gitignore generated .arc contents except README.md. CI SHALL validate
tracked ARC documents and skills without those local artifacts. Explicit task
completion SHALL still require the selected task's executed local receipt.



Architecture: [GOV-A1](../architecture.md#gov-a1). Tasks: [GOV-T1](../development/checklist.md#gov-t1).


## PY-R1

Python SHALL delegate to Java; existing Java API signatures, Maven coordinates, packaging and CLI behavior MUST remain compatible and buildable without Python.

Architecture: [PY-A1](../architecture.md#py-a1). Tasks: [PY-T1](../development/checklist.md#py-t1).


## PY-R2

The four typed memory/file operations SHALL support all 12 existing editions; exact edition ambiguity SHALL fail rather than silently select a default. Unfinalized encoding and signed compilation SHALL be distinguished.

Architecture: [PY-A1](../architecture.md#py-a1), [PY-A2](../architecture.md#py-a2). Tasks: [PY-T1](../development/checklist.md#py-t1).


## PY-R3

The process boundary SHALL use bounded binary-safe stdin/stdout, fixed redacted errors, explicit protocol/version and timeouts; secrets SHALL NOT occur in argv/logs; cache and working state SHALL be isolated with no intermediate configuration files.

Architecture: [PY-A1](../architecture.md#py-a1), [PY-A2](../architecture.md#py-a2). Tasks: [PY-T1](../development/checklist.md#py-t1).


## PY-R4

File APIs SHALL prevent source aliases, require overwrite authorization, publish atomically and retain existing destinations on any processing failure.

Architecture: [PY-A2](../architecture.md#py-a2). Tasks: [PY-T1](../development/checklist.md#py-t1).


## PY-R5

All 12 deterministic cases SHALL perform two complete byte-identical round trips and match independent Java binary/text references; applicable 56 CVC cases, public PacketCable and vendor cases SHALL preserve bytes, ordering, hashes, boundaries and provenance without text repair.

Architecture: [PY-A3](../architecture.md#py-a3). Tasks: [PY-T2](../development/checklist.md#py-t2).


## PY-R6

The standalone wheel SHALL include Java dependencies/licenses, match the POM version, have no runtime Python dependency, install without a source checkout or compilers, and execute examples and tests from a clean environment.

Architecture: [PY-A3](../architecture.md#py-a3). Tasks: [PY-T3](../development/checklist.md#py-t3).


## PY-R7

CI SHALL validate the same wheel on Ubuntu, Windows and macOS and release SHALL retain existing JARs and add the wheel/checksum. Hosted validation SHALL NOT be reported passed without execution.

Architecture: [PY-A3](../architecture.md#py-a3). Tasks: [PY-T4](../development/checklist.md#py-t4), [PY-T5](../development/checklist.md#py-t5).

```arc
[
  {
    "id": "GOV-R1",
    "kind": "requirements",
    "anchor": "gov-r1",
    "title": "Every functional change SHALL update the one original ARC, retain historical evidence, and run local validation. Staged legacy adoption MUST remain explicit.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "GOV-A1"
    ],
    "tasks": [
      "GOV-T1"
    ],
    "acceptance": "Every functional change SHALL update the one original ARC, retain historical evidence, and run local validation. Staged legacy adoption MUST remain explicit."
  },
  {
    "id": "PY-R1",
    "kind": "requirements",
    "anchor": "py-r1",
    "title": "Python SHALL delegate to Java; existing Java API signatures, Maven coordinates, packaging and CLI behavior MUST remain compatible and buildable without Python.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "PY-A1"
    ],
    "tasks": [
      "PY-T1"
    ],
    "acceptance": "Python SHALL delegate to Java; existing Java API signatures, Maven coordinates, packaging and CLI behavior MUST remain compatible and buildable without Python.",
    "successor": "JP-R1",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-R2",
    "kind": "requirements",
    "anchor": "py-r2",
    "title": "The four typed memory/file operations SHALL support all 12 existing editions; exact edition ambiguity SHALL fail rather than silently select a default. Unfinalized encoding and signed compilation SHALL be distinguished.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "PY-A1",
      "PY-A2"
    ],
    "tasks": [
      "PY-T1"
    ],
    "acceptance": "The four typed memory/file operations SHALL support all 12 existing editions; exact edition ambiguity SHALL fail rather than silently select a default. Unfinalized encoding and signed compilation SHALL be distinguished.",
    "successor": "JP-R2",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-R3",
    "kind": "requirements",
    "anchor": "py-r3",
    "title": "The process boundary SHALL use bounded binary-safe stdin/stdout, fixed redacted errors, explicit protocol/version and timeouts; secrets SHALL NOT occur in argv/logs; cache and working state SHALL be isolated with no intermediate configuration files.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "PY-A1",
      "PY-A2"
    ],
    "tasks": [
      "PY-T1"
    ],
    "acceptance": "The process boundary SHALL use bounded binary-safe stdin/stdout, fixed redacted errors, explicit protocol/version and timeouts; secrets SHALL NOT occur in argv/logs; cache and working state SHALL be isolated with no intermediate configuration files.",
    "successor": "JP-R3",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-R4",
    "kind": "requirements",
    "anchor": "py-r4",
    "title": "File APIs SHALL prevent source aliases, require overwrite authorization, publish atomically and retain existing destinations on any processing failure.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "PY-A2"
    ],
    "tasks": [
      "PY-T1"
    ],
    "acceptance": "File APIs SHALL prevent source aliases, require overwrite authorization, publish atomically and retain existing destinations on any processing failure.",
    "successor": "JP-R4",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-R5",
    "kind": "requirements",
    "anchor": "py-r5",
    "title": "All 12 deterministic cases SHALL perform two complete byte-identical round trips and match independent Java binary/text references; applicable 56 CVC cases, public PacketCable and vendor cases SHALL preserve bytes, ordering, hashes, boundaries and provenance without text repair.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "PY-A3"
    ],
    "tasks": [
      "PY-T2"
    ],
    "acceptance": "All 12 deterministic cases SHALL perform two complete byte-identical round trips and match independent Java binary/text references; applicable 56 CVC cases, public PacketCable and vendor cases SHALL preserve bytes, ordering, hashes, boundaries and provenance without text repair.",
    "successor": "JP-R5",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-R6",
    "kind": "requirements",
    "anchor": "py-r6",
    "title": "The standalone wheel SHALL include Java dependencies/licenses, match the POM version, have no runtime Python dependency, install without a source checkout or compilers, and execute examples and tests from a clean environment.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "PY-A3"
    ],
    "tasks": [
      "PY-T3"
    ],
    "acceptance": "The standalone wheel SHALL include Java dependencies/licenses, match the POM version, have no runtime Python dependency, install without a source checkout or compilers, and execute examples and tests from a clean environment.",
    "successor": "JP-R6",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-R7",
    "kind": "requirements",
    "anchor": "py-r7",
    "title": "CI SHALL validate the same wheel on Ubuntu, Windows and macOS and release SHALL retain existing JARs and add the wheel/checksum. Hosted validation SHALL NOT be reported passed without execution.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "PY-A3"
    ],
    "tasks": [
      "PY-T4",
      "PY-T5"
    ],
    "acceptance": "CI SHALL validate the same wheel on Ubuntu, Windows and macOS and release SHALL retain existing JARs and add the wheel/checksum. Hosted validation SHALL NOT be reported passed without execution.",
    "successor": "JP-R7",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  }
]
```


### PY-R3 and PY-R5 integrity clarification

The adapter loss guard MUST distinguish inherited compiler-envelope handling
from lost parameter data. Minimal padded DPoE profiles SHALL decode and re-encode
without changing complete binary bytes; unknown unsupported DPoE parameters SHALL
fail explicitly. This clarifies the original no-loss obligation; it does not grant
permission to normalize binary comparisons or change existing Java consumers.


### GOV-R1 evidence-byte preservation

Captured ARC data and logs SHALL retain exact bytes through Git checkout; source
whitespace rules SHALL NOT normalize immutable execution evidence.

## JPype migration requirements

PY-R1 through PY-R7 above are preserved historical contracts, superseded by the
following user-approved successors. In particular PY-R3 process IPC/timeouts and
PY-R6 dependency-free Python are deliberately replaced, not silently redefined.

## JP-R1

Python SHALL invoke existing Java APIs through JPype1 without production Java subprocesses or custom JNI; existing Java API, Maven, CLI and packaging contracts SHALL remain compatible and independent of Python.

Architecture: [JP-A1](../architecture.md#jp-a1). Tasks: [JP-T1](../development/checklist.md#jp-t1), [JP-T5](../development/checklist.md#jp-t5).

## JP-R2

OscarCodec SHALL be the primary typed API with instance-local ConfigType, operation-local secrets, native Python return values, all 12 editions, explicit ambiguity and preserved raw/finalized semantics; compatibility helpers SHALL delegate once.

Architecture: [JP-A1](../architecture.md#jp-a1). Tasks: [JP-T1](../development/checklist.md#jp-t1).

## JP-R3

A process-wide synchronized lazy JVM manager SHALL validate JVM library architecture, Java 21+, engine identity and dependencies, reject fork/restart/incompatible existing JVMs, configure an isolated cache before engine loading and never automatically shut down the JVM. Operations SHALL serialize shared Java state, redact failures and suppress only operation-thread OSCAR diagnostics; embedded timeouts SHALL NOT be promised.

The no-process and cache-isolation contract includes optional host OID lookup:
embedded mode uses numeric OIDs/bundled aliases and does not probe snmptranslate.
Engine identity validation also applies to Unicode installation paths. Existing
Java/CLI defaults remain unchanged.

Architecture: [JP-A2](../architecture.md#jp-a2). Tasks: [JP-T1](../development/checklist.md#jp-t1), [JP-T2](../development/checklist.md#jp-t2).

## JP-R4

Class file methods SHALL reuse memory methods and preserve bounded input, source-alias rejection, atomic publication, explicit overwrite authorization and existing destinations on failure.

Architecture: [JP-A2](../architecture.md#jp-a2). Tasks: [JP-T1](../development/checklist.md#jp-t1), [JP-T2](../development/checklist.md#jp-t2).

## JP-R5

JPype SHALL match independent Java and original subprocess binaries/text for all 12 cases, two unchanged full-binary iterations and the existing 56 CVC, 4 external PacketCable and 26 vendor cases; lifecycle, byte values, Unicode, errors, concurrency, secret and cache isolation SHALL be tested.

Architecture: [JP-A1](../architecture.md#jp-a1), [JP-A3](../architecture.md#jp-a3). Tasks: [JP-T0](../development/checklist.md#jp-t0), [JP-T2](../development/checklist.md#jp-t2).

## JP-R6

The POM-versioned OSCAR wheel SHALL bundle Java dependencies/notices, declare JPype1 with a reviewed version policy, install using only compatible binary Python dependencies, and pass clean installed tests/examples without a source checkout or compilers.

Architecture: [JP-A3](../architecture.md#jp-a3). Tasks: [JP-T3](../development/checklist.md#jp-t3), [setup JP-T7](../development/checklist.md#jp-t7).

## JP-R7

Reproducible subprocess and JPype benchmarks SHALL measure cold/first and repeated encode/decode/roundtrip counts 1,10,100,1000 with parity and environment/latency/throughput; CI SHALL test the same wheel and matching JVM/Python architectures on supported OSs and retain all Java release assets; unexecuted hosted evidence SHALL remain deferred.

Workflow source acceptance includes YAML syntax: command arguments containing
colon-space mapping tokens require block or quoted scalars. This clarifies the
existing CI contract; it does not replace the hosted validation/publication gate.
Setup fixtures SHALL isolate the simulated OS and resolve physical temporary paths.
The v3.8.1 native failures are recorded in the [recovery design](../architecture.md#jp-a3-cross-platform-validation-recovery).
With pinned JPype 1.7.1, Windows validation uses an ASCII dependency-install parent
and SHALL reject a non-ASCII parent before mutation or downloads. Unicode
payload, engine-JAR and cache tests remain required. Non-ASCII Windows native
dependency installation remains an explicit JP-R3 acceptance gap under JP-T6;
a successful local Linux test does not close it or establish a native rerun.

Architecture: [JP-A3](../architecture.md#jp-a3). Tasks: [JP-T4](../development/checklist.md#jp-t4), [JP-T5](../development/checklist.md#jp-t5), [JP-T6](../development/checklist.md#jp-t6).

```arc
[
  {
    "id": "JP-R1",
    "kind": "requirements",
    "anchor": "jp-r1",
    "title": "Python SHALL invoke existing Java APIs through JPype1 without production Java subprocesses or custom JNI; existing Java API, Maven, CLI and packaging contracts SHALL remain compatible and independent of Python.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "JP-A1"
    ],
    "tasks": [
      "JP-T1",
      "JP-T5"
    ],
    "acceptance": "Python SHALL invoke existing Java APIs through JPype1 without production Java subprocesses or custom JNI; existing Java API, Maven, CLI and packaging contracts SHALL remain compatible and independent of Python.",
    "predecessors": [
      "PY-R1"
    ]
  },
  {
    "id": "JP-R2",
    "kind": "requirements",
    "anchor": "jp-r2",
    "title": "OscarCodec SHALL be the primary typed API with instance-local ConfigType, operation-local secrets, native Python return values, all 12 editions, explicit ambiguity and preserved raw/finalized semantics; compatibility helpers SHALL delegate once.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "JP-A1"
    ],
    "tasks": [
      "JP-T1"
    ],
    "acceptance": "OscarCodec SHALL be the primary typed API with instance-local ConfigType, operation-local secrets, native Python return values, all 12 editions, explicit ambiguity and preserved raw/finalized semantics; compatibility helpers SHALL delegate once.",
    "predecessors": [
      "PY-R2"
    ]
  },
  {
    "id": "JP-R3",
    "kind": "requirements",
    "anchor": "jp-r3",
    "title": "A process-wide synchronized lazy JVM manager SHALL validate JVM library architecture, Java 21+, engine identity and dependencies, reject fork/restart/incompatible existing JVMs, configure an isolated cache before engine loading and never automatically shut down the JVM. Operations SHALL serialize shared Java state, redact failures and suppress only operation-thread OSCAR diagnostics; embedded timeouts SHALL NOT be promised.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "JP-A2"
    ],
    "tasks": [
      "JP-T1",
      "JP-T2"
    ],
    "acceptance": "A process-wide synchronized lazy JVM manager SHALL validate JVM library architecture, Java 21+, engine identity and dependencies, reject fork/restart/incompatible existing JVMs, configure an isolated cache before engine loading and never automatically shut down the JVM. Operations SHALL serialize shared Java state, redact failures and suppress only operation-thread OSCAR diagnostics; embedded timeouts SHALL NOT be promised.",
    "predecessors": [
      "PY-R3"
    ]
  },
  {
    "id": "JP-R4",
    "kind": "requirements",
    "anchor": "jp-r4",
    "title": "Class file methods SHALL reuse memory methods and preserve bounded input, source-alias rejection, atomic publication, explicit overwrite authorization and existing destinations on failure.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "JP-A2"
    ],
    "tasks": [
      "JP-T1",
      "JP-T2"
    ],
    "acceptance": "Class file methods SHALL reuse memory methods and preserve bounded input, source-alias rejection, atomic publication, explicit overwrite authorization and existing destinations on failure.",
    "predecessors": [
      "PY-R4"
    ]
  },
  {
    "id": "JP-R5",
    "kind": "requirements",
    "anchor": "jp-r5",
    "title": "JPype SHALL match independent Java and original subprocess binaries/text for all 12 cases, two unchanged full-binary iterations and the existing 56 CVC, 4 external PacketCable and 26 vendor cases; lifecycle, byte values, Unicode, errors, concurrency, secret and cache isolation SHALL be tested.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "JP-A1",
      "JP-A3"
    ],
    "tasks": [
      "JP-T0",
      "JP-T2"
    ],
    "acceptance": "JPype SHALL match independent Java and original subprocess binaries/text for all 12 cases, two unchanged full-binary iterations and the existing 56 CVC, 4 external PacketCable and 26 vendor cases; lifecycle, byte values, Unicode, errors, concurrency, secret and cache isolation SHALL be tested.",
    "predecessors": [
      "PY-R5"
    ]
  },
  {
    "id": "JP-R6",
    "kind": "requirements",
    "anchor": "jp-r6",
    "title": "The POM-versioned OSCAR wheel SHALL bundle Java dependencies/notices, declare JPype1 with a reviewed version policy, install using only compatible binary Python dependencies, and pass clean installed tests/examples without a source checkout or compilers.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "JP-A3"
    ],
    "tasks": [
      "JP-T3",
      "JP-T7"
    ],
    "acceptance": "The POM-versioned OSCAR wheel SHALL bundle Java dependencies/notices, declare JPype1 with a reviewed version policy, install using only compatible binary Python dependencies, and pass clean installed tests/examples without a source checkout or compilers.",
    "predecessors": [
      "PY-R6"
    ]
  },
  {
    "id": "JP-R7",
    "kind": "requirements",
    "anchor": "jp-r7",
    "title": "Reproducible subprocess and JPype benchmarks SHALL measure cold/first and repeated encode/decode/roundtrip counts 1,10,100,1000 with parity and environment/latency/throughput; CI SHALL test the same wheel and matching JVM/Python architectures on supported OSs and retain all Java release assets; unexecuted hosted evidence SHALL remain deferred.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "JP-A3"
    ],
    "tasks": [
      "JP-T4",
      "JP-T5",
      "JP-T6"
    ],
    "acceptance": "Reproducible subprocess and JPype benchmarks SHALL measure cold/first and repeated encode/decode/roundtrip counts 1,10,100,1000 with parity and environment/latency/throughput; CI SHALL test the same wheel and matching JVM/Python architectures on supported OSs and retain all Java release assets; unexecuted hosted evidence SHALL remain deferred.",
    "predecessors": [
      "PY-R7"
    ]
  }
]
```

### JP-R6 development setup clarification

User steering requires install.sh --development to install JPype1, packaging and
the optional wheel/style tools in a checkout-local virtual environment. A focused
--python mode and read-only --check/--dry-run reuse the same setup owner.
Task: [JP-T7](../development/checklist.md#jp-t7).

## PYS-R1

Maintained Python API, examples and selected tooling SHALL follow copied
PY-STYLE-01..13 with strict configured QA, compatible exports and an isolated
documented JPype boundary. The single types.py owner SHALL retain equivalent
domain identities and existing re-exports. All selected functions/classes/modules
SHALL have meaningful documentation and precise annotations; shared state SHALL
use ClassVar. Existing Enum comparison behavior and wire values SHALL remain stable.

Native header signatures, record byte widths and adapter limits SHALL have
meaningful constant names with separate format facts and application policy.
Python dependency commands SHALL isolate inherited Python import paths.

The central runner SHALL execute every enabled configured check and distinguish
PASS, FAIL, BLOCKED and SKIPPED; missing tools and failures MUST stop acceptance.
Save/push SHALL validate the exact candidate tree. Existing tests, installed-wheel
checks and scientific hashes SHALL remain required. Tools are development-only.
Unchanged legacy modules, imported history and unsupported native acceptance
SHALL remain explicitly outside the initial style certification.

Architecture: [PYS-A1](../architecture.md#pys-a1).
Tasks: [PYS-T1](../development/checklist.md#pys-t1).

```arc
[
  {
    "id": "PYS-R1",
    "kind": "requirements",
    "anchor": "pys-r1",
    "title": "Maintained Python API, examples and selected tooling SHALL follow copied PY-STYLE-01..13 with strict configured QA, compatible exports and an isolated documented JPype boundary.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "PYS-A1"
    ],
    "tasks": [
      "PYS-T1"
    ],
    "acceptance": "Copied standards/discovery/provenance are self-contained; declared native QA checks execute and pass; meaningful regression and installed-wheel tests preserve API/engine behavior; historical scientific assets remain unchanged; adoption debt and native gaps stay explicit."
  }
]
```

## CIP-R1

The push QA regression SHALL execute actual nonempty prerequisite suites before
asserting that failed candidate QA prevents mutation of its disposable local remote.
JVM cache startup transport SHALL accept an ASCII file URI preserving the exact
Unicode filesystem path, alongside the existing native-path form. Both forms SHALL
retain startup identity, private-directory checks, classpath provenance and cache
isolation before engine class initialization. No startup properties SHALL be repaired
after startup to hide incompatible configuration. All eight hosted platform checks
SHALL pass before release assets publish; preserve failed tags and original evidence.
The macOS Intel job SHALL remain bounded at 45 minutes after the measured near-30-minute
passing run; other targets and individual probe bounds SHALL remain unchanged.

Architecture: [CIP-A1](../architecture.md#cip-a1).
Task: [CIP-T1](../development/checklist.md#cip-t1).

```arc
[
  {
    "id": "CIP-R1",
    "kind": "requirements",
    "anchor": "cip-r1",
    "title": "Preserve startup cache identity and nonempty QA fixtures across hosted platforms",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "CIP-A1"
    ],
    "tasks": [
      "CIP-T1"
    ],
    "acceptance": "Execute nonempty prerequisite fixtures, reject deliberately failing QA before local-remote mutation, preserve legacy path and ASCII URI startup cache transport with Unicode filesystem identity, and pass local plus all eight hosted platforms before release publication."
  }
]
```

## N41-R1

Registry metadata SHALL describe the seven unsigned TLV 41 leaves, verified widths, units, ranges, conditional SC-QAM alignment and repeat limits in both DOCSIS catalogs; preserve existing wire codecs and schema compatibility.

Architecture: [N41-A1](../architecture.md#n41-a1). Task: [N41-T1](../development/checklist.md#n41-t1).

```arc
[
  {
    "id": "N41-R1",
    "kind": "requirements",
    "anchor": "n41-r1",
    "title": "Registry metadata SHALL describe the seven unsigned TLV 41 leaves, verified widths, units, ranges, conditional SC-QAM alignment and repeat limits in both DOCSIS catalogs; preserve existing wire codecs and schema compatibility.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "N41-A1"
    ],
    "tasks": [
      "N41-T1"
    ],
    "acceptance": "Registry metadata SHALL describe the seven unsigned TLV 41 leaves, verified widths, units, ranges, conditional SC-QAM alignment and repeat limits in both DOCSIS catalogs; preserve existing wire codecs and schema compatibility.",
    "successor": "FREQ-R1",
    "reason": "The user explicitly replaced byte-array/default-hex presentation with integer codecs and ordinary decimal text; preserve original accepted implementation, tests and history.",
    "reference": "2026-12-08 user-directed frequency integer migration"
  }
]
```

## N41-R2

Explicit decimal: input SHALL encode fixed-width unsigned big-endian TLV 41 values; retain legacy hex meaning, reject malformed/overflow/wrong widths and duplicate singleton attributes, preserve ordered repeated containers and accept descending ranges as an explicit OSCAR extension.

Architecture: [N41-A1](../architecture.md#n41-a1). Task: [N41-T2](../development/checklist.md#n41-t2).

```arc
[
  {
    "id": "N41-R2",
    "kind": "requirements",
    "anchor": "n41-r2",
    "title": "Explicit decimal: input SHALL encode fixed-width unsigned big-endian TLV 41 values; retain legacy hex meaning, reject malformed/overflow/wrong widths and duplicate singleton attributes, preserve ordered repeated containers and accept descending ranges as an explicit OSCAR extension.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "N41-A1"
    ],
    "tasks": [
      "N41-T2"
    ],
    "acceptance": "Explicit decimal: input SHALL encode fixed-width unsigned big-endian TLV 41 values; retain legacy hex meaning, reject malformed/overflow/wrong widths and duplicate singleton attributes, preserve ordered repeated containers and accept descending ranges as an explicit OSCAR extension.",
    "successor": "FREQ-R1",
    "reason": "The user explicitly replaced byte-array/default-hex presentation with integer codecs and ordinary decimal text; preserve original accepted implementation, tests and history.",
    "reference": "2026-12-08 user-directed frequency integer migration"
  }
]
```

## N41-R3

Default hex and selected reimportable decimal output SHALL preserve every ordered TLV 41 instance and boundary through Java and CLI public interfaces, leaving opaque values unchanged.

Architecture: [N41-A1](../architecture.md#n41-a1). Task: [N41-T3](../development/checklist.md#n41-t3).

```arc
[
  {
    "id": "N41-R3",
    "kind": "requirements",
    "anchor": "n41-r3",
    "title": "Default hex and selected reimportable decimal output SHALL preserve every ordered TLV 41 instance and boundary through Java and CLI public interfaces, leaving opaque values unchanged.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "N41-A1"
    ],
    "tasks": [
      "N41-T3"
    ],
    "acceptance": "Default hex and selected reimportable decimal output SHALL preserve every ordered TLV 41 instance and boundary through Java and CLI public interfaces, leaving opaque values unchanged.",
    "successor": "FREQ-R1",
    "reason": "The user explicitly replaced byte-array/default-hex presentation with integer codecs and ordinary decimal text; preserve original accepted implementation, tests and history.",
    "reference": "2026-12-08 user-directed frequency integer migration"
  }
]
```

## N41-R4

OscarCodec SHALL expose typed numeric presentation and immutable registry metadata through JPype with Java as sole codec owner and unchanged default behavior.

Architecture: [N41-A1](../architecture.md#n41-a1). Task: [N41-T4](../development/checklist.md#n41-t4).

```arc
[
  {
    "id": "N41-R4",
    "kind": "requirements",
    "anchor": "n41-r4",
    "title": "OscarCodec SHALL expose typed numeric presentation and immutable registry metadata through JPype with Java as sole codec owner and unchanged default behavior.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "N41-A1"
    ],
    "tasks": [
      "N41-T4"
    ],
    "acceptance": "OscarCodec SHALL expose typed numeric presentation and immutable registry metadata through JPype with Java as sole codec owner and unchanged default behavior.",
    "successor": "FREQ-R1",
    "reason": "The user explicitly replaced byte-array/default-hex presentation with integer codecs and ordinary decimal text; preserve original accepted implementation, tests and history.",
    "reference": "2026-12-08 user-directed frequency integer migration"
  }
]
```

## N41-R5

Independent vectors, permanent customer fixtures, Java/Python four-way roundtrips, independent CM/CMTS MIC verification, source/installed tests, examples and full repository QA SHALL substantiate AC-01 through AC-18; retain staged legacy ARC status under approved feature-scoped acceptance.

Architecture: [N41-A1](../architecture.md#n41-a1). Task: [N41-T5](../development/checklist.md#n41-t5).

```arc
[
  {
    "id": "N41-R5",
    "kind": "requirements",
    "anchor": "n41-r5",
    "title": "Independent vectors, permanent customer fixtures, Java/Python four-way roundtrips, independent CM/CMTS MIC verification, source/installed tests, examples and full repository QA SHALL substantiate AC-01 through AC-18; retain staged legacy ARC status under approved feature-scoped acceptance.",
    "owner": "integration-lead",
    "state": "Superseded",
    "approved": true,
    "architecture": [
      "N41-A1"
    ],
    "tasks": [
      "N41-T5"
    ],
    "acceptance": "Independent vectors, permanent customer fixtures, Java/Python four-way roundtrips, independent CM/CMTS MIC verification, source/installed tests, examples and full repository QA SHALL substantiate AC-01 through AC-18; retain staged legacy ARC status under approved feature-scoped acceptance.",
    "successor": "FREQ-R1",
    "reason": "The user explicitly replaced byte-array/default-hex presentation with integer codecs and ordinary decimal text; preserve original accepted implementation, tests and history.",
    "reference": "2026-12-08 user-directed frequency integer migration"
  }
]
```

## BF-R1

Production OscarCodec SHALL perform two binary-first cycles for an independently generated public DOCSIS fixture covering nested flows, repeated SNMP coexistence, opaque payload, MICs and EOF, with complete deterministic equality; opt-in private input SHALL use explicit editions, safe failures and semantic equality when the provisioning key is unavailable; preserve existing 12-family, lifecycle, installation and archived subprocess/benchmark evidence.

Architecture: [BF-A1](../architecture.md#bf-a1). Task: [BF-T1](../development/checklist.md#bf-t1).

```arc
[
  {
    "id": "BF-R1",
    "kind": "requirements",
    "anchor": "bf-r1",
    "title": "Binary-first JPype fixture parity and customer confidentiality",
    "approved": true,
    "architecture": [
      "BF-A1"
    ],
    "tasks": [
      "BF-T1"
    ],
    "acceptance": "Production OscarCodec SHALL perform two binary-first cycles for an independently generated public DOCSIS fixture covering nested flows, repeated SNMP coexistence, opaque payload, MICs and EOF, with complete deterministic equality; opt-in private input SHALL use explicit editions, safe failures and semantic equality when the provisioning key is unavailable; preserve existing 12-family, lifecycle, installation and archived subprocess/benchmark evidence.",
    "owner": "integration-lead",
    "state": "Active"
  }
]
```

## FREQ-R1

All scalar registry names containing Freq case-insensitively SHALL use integer codecs across every catalog; numeric frequencies, port numbers, range endpoints/steps and numeric type selectors belong to integer codecs with declared widths. TLV 41 numeric leaves SHALL use ordinary decimal integer input/output with full unsigned widths, explicit hex and decimal-marker compatibility; preserve ordered instances, metadata, MICs and JPype delegation. A separate read-only script SHALL enforce the frequency rule through sw-qa and never modify catalogs.

Architecture: [FREQ-A1](../architecture.md#freq-a1). Task: [FREQ-T1](../development/checklist.md#freq-t1).

```arc
[
  {
    "id": "FREQ-R1",
    "kind": "requirements",
    "anchor": "freq-r1",
    "title": "Integer frequency scalars and read-only registry QA",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "FREQ-A1"
    ],
    "tasks": [
      "FREQ-T1"
    ],
    "acceptance": "All scalar registry names containing Freq case-insensitively SHALL use integer codecs across every catalog; numeric frequencies, port numbers, range endpoints/steps and numeric type selectors belong to integer codecs with declared widths. TLV 41 numeric leaves SHALL use ordinary decimal integer input/output with full unsigned widths, explicit hex and decimal-marker compatibility; preserve ordered instances, metadata, MICs and JPype delegation. A separate read-only script SHALL enforce the frequency rule through sw-qa and never modify catalogs.",
    "predecessors": [
      "N41-R1",
      "N41-R2",
      "N41-R3",
      "N41-R4",
      "N41-R5"
    ]
  }
]
```

## CI41-R1

Architecture: [CI41-A1](../architecture.md#ci41-a1). Task: [CI41-T1](../development/checklist.md#ci41-t1). Restore global test configuration on successful and failed test exits; a class-level guard must catch missing cleanup independently of discovery order. Hosted acceptance requires the actual patch pipeline, including all existing targets.

```arc
[
  {
    "id": "CI41-R1",
    "kind": "requirements",
    "anchor": "ci41-r1",
    "title": "TLV 41 tests SHALL restore the suite cache startup property",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "CI41-A1"
    ],
    "tasks": [
      "CI41-T1"
    ],
    "acceptance": "TLV 41 API tests SHALL restore oscar.snmp.cache.path after each test, including failures, and retain a class-level no-leak assertion. Alphabetical execution with NetSNMPResourceTest SHALL preserve the original startup cache and tracked resources. Preserve every runtime, codec and hosted platform gate; the patch release SHALL pass all eight native jobs, CodeQL, wheel build and publication before hosted acceptance."
  }
]
```
