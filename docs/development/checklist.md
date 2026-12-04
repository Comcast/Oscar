# OSCAR delivery checklist

This is the canonical current status owner. Historical implementation and
validation records remain at their original paths and are not retroactively accepted.


## GOV-T1

Complete: Register original ARC; validate bidirectional links, copied standards/discovery and preserve staged legacy history.

Requirements: [GOV-R1](../wiki/Requirements.md#gov-r1). Dependencies: none.


## PY-T1

Complete: Existing Java regression passes; typed API, protocol/redaction, bounds, ambiguity, subprocess and atomic-file regressions pass.

Requirements: [PY-R1](../wiki/Requirements.md#py-r1), [PY-R2](../wiki/Requirements.md#py-r2), [PY-R3](../wiki/Requirements.md#py-r3), [PY-R4](../wiki/Requirements.md#py-r4). Dependencies: GOV-T1.


## PY-T2

Complete: 12 two-iteration byte/text parity cases, 56 CVC cases, pinned public PacketCable and vendor cases pass against installed wheel.

Requirements: [PY-R5](../wiki/Requirements.md#py-r5). Dependencies: PY-T1.


## PY-T3

Complete: Build/inspect/install wheel offline in a clean environment and execute all examples and installed-package tests.

Requirements: [PY-R6](../wiki/Requirements.md#py-r6). Dependencies: PY-T1.


## PY-T4

Complete: Workflow source preserves Java checks and adds one wheel producer, all-platform consumers and release asset/checksum. Local validation only.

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
    "state": "Complete",
    "requirements": [
      "GOV-R1"
    ],
    "dependencies": [],
    "source": [
      ".foundation.json",
      "AGENTS.md",
      "dev-scripts/arc/arc.py",
      "skills/python-coding-style/SKILL.md",
      ".gitattributes"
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
    "evidence": [
      ".arc/evidence/governance-verbatim-2026-12-04.json"
    ],
    "historical_evidence": [
      ".arc/evidence/governance-2026-12-04.json",
      ".arc/evidence/governance-final-2026-12-04.json",
      ".arc/evidence/governance-accepted-2026-12-04.json",
      ".arc/evidence/governance-delivery-2026-12-04.json"
    ],
    "revisions": [
      {
        "previous": "a41735aa7583e2427e2838547d5f6446fe1ee8091de22ccd572176f6a1bf0121",
        "compatible": true,
        "reason": "Preserve exact evidence bytes and raw log whitespace across Git checkout platforms.",
        "reference": "2026-12-04 final raw-evidence integrity review"
      }
    ]
  },
  {
    "id": "PY-T1",
    "kind": "checklist",
    "anchor": "py-t1",
    "title": "Existing Java regression passes; typed API, protocol/redaction, bounds, ambiguity, subprocess and atomic-file regressions pass.",
    "owner": "integration-lead",
    "state": "Complete",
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
      "python/src/oscar/__init__.py",
      "src/com/comcast/oscar/python/Protocol.java",
      "scripts/ci-verify.sh"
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
    "evidence": [
      ".arc/evidence/python-boundary-accepted-2026-12-04.json"
    ],
    "historical_evidence": [
      ".arc/evidence/python-boundary-2026-12-04.json"
    ],
    "revisions": [
      {
        "previous": "db656d1cd6edd09c760cb71f674eda5ff66cde800b122b0793e27e73df9ac2dc",
        "compatible": true,
        "reason": "Revalidate the DPoE loss guard and add the complete source integration gate; public Java contracts remain unchanged.",
        "reference": "2026-12-04 minimal DPoE padding regression"
      }
    ]
  },
  {
    "id": "PY-T2",
    "kind": "checklist",
    "anchor": "py-t2",
    "title": "12 two-iteration byte/text parity cases, 56 CVC cases, pinned public PacketCable and vendor cases pass against installed wheel.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "PY-R5"
    ],
    "dependencies": [
      "PY-T1"
    ],
    "source": [
      "src/test/java/com/comcast/oscar/configurationfile/PythonReferenceTest.java",
      "python/tests/roundtrip/test_roundtrip.py",
      "src/test/java/com/comcast/oscar/configurationfile/ConfigurationApiRoundTripTest.java",
      "src/test/java/com/comcast/oscar/configurationfile/CvcApiRoundTripTest.java"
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
    "evidence": [
      ".arc/evidence/python-accepted-cvc-2026-12-04.json",
      ".arc/evidence/python-accepted-other-2026-12-04.json",
      ".arc/evidence/python-accepted-api-examples-2026-12-04.json"
    ]
  },
  {
    "id": "PY-T3",
    "kind": "checklist",
    "anchor": "py-t3",
    "title": "Build/inspect/install wheel offline in a clean environment and execute all examples and installed-package tests.",
    "owner": "integration-lead",
    "state": "Complete",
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
      "python/examples/roundtrip_memory.py",
      "python/examples/families_memory.py"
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
    "evidence": [
      ".arc/evidence/python-wheel-accepted-2026-12-04.json",
      ".arc/evidence/python-accepted-api-examples-2026-12-04.json"
    ],
    "revisions": [
      {
        "previous": "1b6eb441ca83006302f2e66633ca3c2d975585450b93e24a1a97968cf4867ebb",
        "compatible": true,
        "reason": "Add explicit examples for each supported family and document empty-string finalization without a fabricated key.",
        "reference": "2026-12-04 final requirement/example correspondence review"
      }
    ],
    "historical_evidence": [
      ".arc/evidence/python-wheel-build-2026-12-04.json",
      ".arc/evidence/python-installed-api-package-2026-12-04.json"
    ]
  },
  {
    "id": "PY-T4",
    "kind": "checklist",
    "anchor": "py-t4",
    "title": "Workflow source preserves Java checks and adds one wheel producer, all-platform consumers and release asset/checksum. Local validation only.",
    "owner": "integration-lead",
    "state": "Complete",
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
      "tools/quality/test_python_workflow.py"
    ],
    "planned": [
      ".github/workflows/ci.yml",
      "docs/python.md",
      "docs/api-roundtrip-tests.md",
      "tools/quality/test_governance.py",
      "tools/quality/test_python_workflow.py"
    ],
    "acceptance": "Workflow source preserves Java checks and adds one wheel producer, all-platform consumers and release asset/checksum. Local validation only.",
    "evidence": [
      ".arc/evidence/python-workflow-docs-2026-12-04.json"
    ],
    "revisions": [
      {
        "previous": "f97e64c2227cae7151140507e13093f38aa37e03f499b68187ea4be6988fbac6",
        "compatible": true,
        "reason": "Make protocol/ref-provider/workflow-test file ownership explicit without changing accepted behavior.",
        "reference": "2026-12-04 reviewed implementation checkpoint"
      }
    ]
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
