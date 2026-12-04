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
    "state": "Active",
    "approved": true,
    "architecture": [
      "PY-A1"
    ],
    "tasks": [
      "PY-T1"
    ],
    "acceptance": "Python SHALL delegate to Java; existing Java API signatures, Maven coordinates, packaging and CLI behavior MUST remain compatible and buildable without Python."
  },
  {
    "id": "PY-R2",
    "kind": "requirements",
    "anchor": "py-r2",
    "title": "The four typed memory/file operations SHALL support all 12 existing editions; exact edition ambiguity SHALL fail rather than silently select a default. Unfinalized encoding and signed compilation SHALL be distinguished.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "PY-A1",
      "PY-A2"
    ],
    "tasks": [
      "PY-T1"
    ],
    "acceptance": "The four typed memory/file operations SHALL support all 12 existing editions; exact edition ambiguity SHALL fail rather than silently select a default. Unfinalized encoding and signed compilation SHALL be distinguished."
  },
  {
    "id": "PY-R3",
    "kind": "requirements",
    "anchor": "py-r3",
    "title": "The process boundary SHALL use bounded binary-safe stdin/stdout, fixed redacted errors, explicit protocol/version and timeouts; secrets SHALL NOT occur in argv/logs; cache and working state SHALL be isolated with no intermediate configuration files.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "PY-A1",
      "PY-A2"
    ],
    "tasks": [
      "PY-T1"
    ],
    "acceptance": "The process boundary SHALL use bounded binary-safe stdin/stdout, fixed redacted errors, explicit protocol/version and timeouts; secrets SHALL NOT occur in argv/logs; cache and working state SHALL be isolated with no intermediate configuration files."
  },
  {
    "id": "PY-R4",
    "kind": "requirements",
    "anchor": "py-r4",
    "title": "File APIs SHALL prevent source aliases, require overwrite authorization, publish atomically and retain existing destinations on any processing failure.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "PY-A2"
    ],
    "tasks": [
      "PY-T1"
    ],
    "acceptance": "File APIs SHALL prevent source aliases, require overwrite authorization, publish atomically and retain existing destinations on any processing failure."
  },
  {
    "id": "PY-R5",
    "kind": "requirements",
    "anchor": "py-r5",
    "title": "All 12 deterministic cases SHALL perform two complete byte-identical round trips and match independent Java binary/text references; applicable 56 CVC cases, public PacketCable and vendor cases SHALL preserve bytes, ordering, hashes, boundaries and provenance without text repair.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "PY-A3"
    ],
    "tasks": [
      "PY-T2"
    ],
    "acceptance": "All 12 deterministic cases SHALL perform two complete byte-identical round trips and match independent Java binary/text references; applicable 56 CVC cases, public PacketCable and vendor cases SHALL preserve bytes, ordering, hashes, boundaries and provenance without text repair."
  },
  {
    "id": "PY-R6",
    "kind": "requirements",
    "anchor": "py-r6",
    "title": "The standalone wheel SHALL include Java dependencies/licenses, match the POM version, have no runtime Python dependency, install without a source checkout or compilers, and execute examples and tests from a clean environment.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "PY-A3"
    ],
    "tasks": [
      "PY-T3"
    ],
    "acceptance": "The standalone wheel SHALL include Java dependencies/licenses, match the POM version, have no runtime Python dependency, install without a source checkout or compilers, and execute examples and tests from a clean environment."
  },
  {
    "id": "PY-R7",
    "kind": "requirements",
    "anchor": "py-r7",
    "title": "CI SHALL validate the same wheel on Ubuntu, Windows and macOS and release SHALL retain existing JARs and add the wheel/checksum. Hosted validation SHALL NOT be reported passed without execution.",
    "owner": "integration-lead",
    "state": "Active",
    "approved": true,
    "architecture": [
      "PY-A3"
    ],
    "tasks": [
      "PY-T4",
      "PY-T5"
    ],
    "acceptance": "CI SHALL validate the same wheel on Ubuntu, Windows and macOS and release SHALL retain existing JARs and add the wheel/checksum. Hosted validation SHALL NOT be reported passed without execution."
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
