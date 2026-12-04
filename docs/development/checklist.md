# OSCAR delivery checklist

This is the canonical current status owner. Historical implementation and
validation records remain at their original paths and are not retroactively accepted.


## GOV-T1

Active: Register original ARC; validate bidirectional links, copied standards/discovery and preserve staged legacy history.

Requirements: [GOV-R1](../wiki/Requirements.md#gov-r1). Dependencies: none.


## PY-T1

Active: Existing Java regression passes; typed API, protocol/redaction, bounds, ambiguity, subprocess and atomic-file regressions pass.

Requirements: [PY-R1](../wiki/Requirements.md#py-r1), [PY-R2](../wiki/Requirements.md#py-r2), [PY-R3](../wiki/Requirements.md#py-r3), [PY-R4](../wiki/Requirements.md#py-r4). Dependencies: GOV-T1.


## PY-T2

Active: 12 two-iteration byte/text parity cases, 56 CVC cases, pinned public PacketCable and vendor cases pass against installed wheel.

Requirements: [PY-R5](../wiki/Requirements.md#py-r5). Dependencies: PY-T1.


## PY-T3

Active: Build/inspect/install wheel offline in a clean environment and execute all examples and installed-package tests.

Requirements: [PY-R6](../wiki/Requirements.md#py-r6). Dependencies: PY-T1.


## PY-T4

Active: Workflow source preserves Java checks and adds one wheel producer, all-platform consumers and release asset/checksum. Local validation only.

Requirements: [PY-R7](../wiki/Requirements.md#py-r7). Dependencies: PY-T2, PY-T3.


## PY-T5

Deferred: Actual hosted Ubuntu/Windows/macOS wheel validation and tagged-release asset lifecycle evidence. Deferred: no push or publication authorized.

Requirements: [PY-R7](../wiki/Requirements.md#py-r7). Dependencies: none.

```arc
[
  {
    "id": "GOV-T1",
    "kind": "checklist",
    "anchor": "gov-t1",
    "title": "Register original ARC; validate bidirectional links, copied standards/discovery and preserve staged legacy history.",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "GOV-R1"
    ],
    "dependencies": [],
    "source": [
      ".foundation.json",
      "AGENTS.md",
      "dev-scripts/arc/arc.py",
      "skills/python-coding-style/SKILL.md"
    ],
    "tests": [
      "tools/quality/check_governance.py",
      "tools/quality/test_governance.py"
    ],
    "planned": [
      ".foundation.json",
      "AGENTS.md",
      "dev-scripts/arc/arc.py",
      "skills/python-coding-style/SKILL.md",
      "tools/quality/check_governance.py",
      "tools/quality/test_governance.py"
    ],
    "acceptance": "Register original ARC; validate bidirectional links, copied standards/discovery and preserve staged legacy history.",
    "evidence": [],
    "historical_evidence": [
      ".arc/evidence/governance-2026-12-04.json"
    ]
  },
  {
    "id": "PY-T1",
    "kind": "checklist",
    "anchor": "py-t1",
    "title": "Existing Java regression passes; typed API, protocol/redaction, bounds, ambiguity, subprocess and atomic-file regressions pass.",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "PY-R1",
      "PY-R2",
      "PY-R3",
      "PY-R4"
    ],
    "dependencies": [
      "GOV-T1"
    ],
    "source": [
      "src/com/comcast/oscar/python/Bridge.java",
      "src/com/comcast/oscar/python/ConfigurationType.java",
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/types.py",
      "python/src/oscar/exceptions.py",
      "python/src/oscar/__init__.py"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/python/BridgeTest.java",
      "python/tests/unit/test_api.py",
      "python/tests/unit/test_runtime.py"
    ],
    "planned": [
      "src/com/comcast/oscar/python/Bridge.java",
      "src/com/comcast/oscar/python/ConfigurationType.java",
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/types.py",
      "python/src/oscar/exceptions.py",
      "python/src/oscar/__init__.py",
      "src/test/java/com/comcast/oscar/python/BridgeTest.java",
      "python/tests/unit/test_api.py",
      "python/tests/unit/test_runtime.py"
    ],
    "acceptance": "Existing Java regression passes; typed API, protocol/redaction, bounds, ambiguity, subprocess and atomic-file regressions pass.",
    "evidence": []
  },
  {
    "id": "PY-T2",
    "kind": "checklist",
    "anchor": "py-t2",
    "title": "12 two-iteration byte/text parity cases, 56 CVC cases, pinned public PacketCable and vendor cases pass against installed wheel.",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "PY-R5"
    ],
    "dependencies": [
      "PY-T1"
    ],
    "source": [
      "src/test/java/com/comcast/oscar/configurationfile/PythonReferenceTest.java",
      "python/tests/roundtrip/test_roundtrip.py"
    ],
    "tests": [
      "python/tests/roundtrip/test_roundtrip.py",
      "python/tests/integration/test_engine.py"
    ],
    "planned": [
      "src/test/java/com/comcast/oscar/configurationfile/PythonReferenceTest.java",
      "python/tests/roundtrip/test_roundtrip.py",
      "python/tests/integration/test_engine.py"
    ],
    "acceptance": "12 two-iteration byte/text parity cases, 56 CVC cases, pinned public PacketCable and vendor cases pass against installed wheel.",
    "evidence": []
  },
  {
    "id": "PY-T3",
    "kind": "checklist",
    "anchor": "py-t3",
    "title": "Build/inspect/install wheel offline in a clean environment and execute all examples and installed-package tests.",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "PY-R6"
    ],
    "dependencies": [
      "PY-T1"
    ],
    "source": [
      "tools/python/build_wheel.py",
      "tools/python/validate.py",
      "python/pyproject.toml",
      "python/examples/encode_file.py",
      "python/examples/decode_file.py",
      "python/examples/roundtrip_memory.py"
    ],
    "tests": [
      "python/tests/packaging/test_wheel.py"
    ],
    "planned": [
      "tools/python/build_wheel.py",
      "tools/python/validate.py",
      "python/pyproject.toml",
      "python/examples/encode_file.py",
      "python/examples/decode_file.py",
      "python/examples/roundtrip_memory.py",
      "python/tests/packaging/test_wheel.py"
    ],
    "acceptance": "Build/inspect/install wheel offline in a clean environment and execute all examples and installed-package tests.",
    "evidence": []
  },
  {
    "id": "PY-T4",
    "kind": "checklist",
    "anchor": "py-t4",
    "title": "Workflow source preserves Java checks and adds one wheel producer, all-platform consumers and release asset/checksum. Local validation only.",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "PY-R7"
    ],
    "dependencies": [
      "PY-T2",
      "PY-T3"
    ],
    "source": [
      ".github/workflows/ci.yml",
      "docs/python.md",
      "docs/api-roundtrip-tests.md"
    ],
    "tests": [
      "tools/quality/test_governance.py"
    ],
    "planned": [
      ".github/workflows/ci.yml",
      "docs/python.md",
      "docs/api-roundtrip-tests.md",
      "tools/quality/test_governance.py"
    ],
    "acceptance": "Workflow source preserves Java checks and adds one wheel producer, all-platform consumers and release asset/checksum. Local validation only.",
    "evidence": []
  },
  {
    "id": "PY-T5",
    "kind": "checklist",
    "anchor": "py-t5",
    "title": "Actual hosted Ubuntu/Windows/macOS wheel validation and tagged-release asset lifecycle evidence. Deferred: no push or publication authorized.",
    "owner": "integration-lead",
    "state": "Deferred",
    "requirements": [
      "PY-R7"
    ],
    "dependencies": [],
    "source": [
      ".github/workflows/ci.yml"
    ],
    "tests": [
      "python/tests/packaging/test_wheel.py"
    ],
    "planned": [
      ".github/workflows/ci.yml",
      "python/tests/packaging/test_wheel.py"
    ],
    "acceptance": "Actual hosted Ubuntu/Windows/macOS wheel validation and tagged-release asset lifecycle evidence. Deferred: no push or publication authorized.",
    "evidence": [],
    "reason": "Hosted platform and release lifecycle execution requires an authorized push; local source verification is PY-T4."
  }
]
```
