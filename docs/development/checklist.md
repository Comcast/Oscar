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
      ".gitattributes",
      ".gitignore",
      "AGENTS.md",
      "README.md",
      "THIRD_PARTY_NOTICES.md",
      "docs/README.md",
      "docs/development/README.md",
      "docs/development/docsis40-implementation.md",
      "docs/development/documentation-layout.md",
      "docs/development/pde-adoption.md",
      "docs/development/python/report.md",
      "docs/development/reviews/dpoe-registry-review.md",
      "docs/development/reviews/qa-hygiene-audit.md",
      "docs/development/snmp-map-refresh/README.md",
      "docs/development/testing/api-roundtrip-tests.md",
      "docs/development/testing/opencable-verification.md",
      "docs/development/testing/optimization-qa.md",
      "docs/development/workflows/git-save.md",
      "docs/development/workflows/wiki-publishing.md",
      "docs/references/README.md",
      "docs/references/data-type-formats.md",
      "docs/references/docsis-minimum-validation.md",
      "docs/references/dpog-catalog.md",
      "docs/references/hex-dump.md",
      "docs/references/snmp-value-export.md",
      "docs/references/tlv-registry-format.md",
      "docs/references/tlv-registry.schema.json",
      "docs/references/tlv-symbol-tables.md",
      "docs/user/README.md",
      "docs/user/mic-verification.md",
      "docs/user/minimum-configuration.md",
      "docs/user/python.md",
      "docs/user/text-export.md",
      "docs/user/text-lint.md",
      "docs/wiki/API-Overview.md",
      "docs/wiki/CLI-Examples.md",
      "docs/wiki/CLI-Overview.md",
      "docs/wiki/DPoE-&-DPoG.md",
      "docs/wiki/Home.md",
      "docs/wiki/TLV-Dictionary.md",
      "docs/wiki/development.md",
      "examples/docsis/3.1/lint/README.md",
      "examples/docsis/3.1/minimum/README.md",
      "examples/dpoe/2.0/README.md",
      "examples/dpoe/2.0/lab-vlan1501-notes.md",
      "examples/dpog/1.0/README.md",
      "examples/packetcable/1.0/README.md",
      "python/README.md",
      "res/README.md",
      "skills/development-workflow/SKILL.md",
      "skills/development-workflow/references/arc-governance.md",
      "skills/development-workflow/references/arc-records.md",
      "skills/documentation-layout/SKILL.md",
      "skills/modular-bootstrap/references/project-environment.md",
      "skills/oscar-dpoe-20-config-tlvs/references/oscar-workflow.md",
      "skills/oscar-erouter-config-tlvs/references/oscar-workflow.md",
      "skills/oscar-erouter-config-tlvs/references/tlv-notes.md",
      "skills/oscar-opencable-config-tlv/references/oscar-workflow.md",
      "skills/oscar-opencable-config-tlv/references/source-map.md",
      "skills/oscar-opencable-config-tlv/references/tlv-notes.md",
      "skills/pde-reference/provenance.json",
      "skills/python-coding-style/SKILL.md",
      "skills/qa-hygiene/SKILL.md",
      "skills/repository-baseline/references/procedure.md",
      "src/test/java/com/comcast/oscar/dictionary/EmbeddedServiceCatalogTest.java",
      "templates/tools/README.md",
      "templates/tools/project-environment.md",
      "tools/dev-scripts/arc/arc.py",
      "tools/dev-scripts/arc/model.py",
      "tools/dev-scripts/arc/operations.py",
      "tools/dev-scripts/arc/validation.py",
      "tools/dev-scripts/arc/workflow.md",
      "tools/dev-scripts/environment/project_environment.py",
      "tools/python/build_wheel.py",
      "tools/quality/check_governance.py",
      "tools/quality/test_governance.py",
      "tools/release/release.py"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/dictionary/EmbeddedServiceCatalogTest.java",
      "tools/maintenance/test_update_wiki.py",
      "tools/quality/check_governance.py",
      "tools/quality/test_governance.py",
      "tools/quality/test_python_validation.py",
      "tools/release/test_release.py"
    ],
    "planned": [
      ".foundation.json",
      ".gitattributes",
      ".gitignore",
      "AGENTS.md",
      "README.md",
      "THIRD_PARTY_NOTICES.md",
      "docs/README.md",
      "docs/development/README.md",
      "docs/development/docsis40-implementation.md",
      "docs/development/documentation-layout.md",
      "docs/development/pde-adoption.md",
      "docs/development/python/report.md",
      "docs/development/reviews/dpoe-registry-review.md",
      "docs/development/reviews/qa-hygiene-audit.md",
      "docs/development/snmp-map-refresh/README.md",
      "docs/development/testing/api-roundtrip-tests.md",
      "docs/development/testing/opencable-verification.md",
      "docs/development/testing/optimization-qa.md",
      "docs/development/workflows/git-save.md",
      "docs/development/workflows/wiki-publishing.md",
      "docs/references/README.md",
      "docs/references/data-type-formats.md",
      "docs/references/docsis-minimum-validation.md",
      "docs/references/dpog-catalog.md",
      "docs/references/hex-dump.md",
      "docs/references/snmp-value-export.md",
      "docs/references/tlv-registry-format.md",
      "docs/references/tlv-registry.schema.json",
      "docs/references/tlv-symbol-tables.md",
      "docs/user/README.md",
      "docs/user/mic-verification.md",
      "docs/user/minimum-configuration.md",
      "docs/user/python.md",
      "docs/user/text-export.md",
      "docs/user/text-lint.md",
      "docs/wiki/API-Overview.md",
      "docs/wiki/CLI-Examples.md",
      "docs/wiki/CLI-Overview.md",
      "docs/wiki/DPoE-&-DPoG.md",
      "docs/wiki/Home.md",
      "docs/wiki/TLV-Dictionary.md",
      "docs/wiki/development.md",
      "examples/docsis/3.1/lint/README.md",
      "examples/docsis/3.1/minimum/README.md",
      "examples/dpoe/2.0/README.md",
      "examples/dpoe/2.0/lab-vlan1501-notes.md",
      "examples/dpog/1.0/README.md",
      "examples/packetcable/1.0/README.md",
      "python/README.md",
      "res/README.md",
      "skills/development-workflow/SKILL.md",
      "skills/development-workflow/references/arc-governance.md",
      "skills/development-workflow/references/arc-records.md",
      "skills/documentation-layout/SKILL.md",
      "skills/modular-bootstrap/references/project-environment.md",
      "skills/oscar-dpoe-20-config-tlvs/references/oscar-workflow.md",
      "skills/oscar-erouter-config-tlvs/references/oscar-workflow.md",
      "skills/oscar-erouter-config-tlvs/references/tlv-notes.md",
      "skills/oscar-opencable-config-tlv/references/oscar-workflow.md",
      "skills/oscar-opencable-config-tlv/references/source-map.md",
      "skills/oscar-opencable-config-tlv/references/tlv-notes.md",
      "skills/pde-reference/provenance.json",
      "skills/python-coding-style/SKILL.md",
      "skills/qa-hygiene/SKILL.md",
      "skills/repository-baseline/references/procedure.md",
      "src/test/java/com/comcast/oscar/dictionary/EmbeddedServiceCatalogTest.java",
      "templates/tools/README.md",
      "templates/tools/project-environment.md",
      "tools/dev-scripts/arc/arc.py",
      "tools/dev-scripts/arc/model.py",
      "tools/dev-scripts/arc/operations.py",
      "tools/dev-scripts/arc/validation.py",
      "tools/dev-scripts/arc/workflow.md",
      "tools/dev-scripts/environment/project_environment.py",
      "tools/python/build_wheel.py",
      "tools/quality/check_governance.py",
      "tools/quality/test_governance.py",
      "tools/quality/test_python_validation.py",
      "tools/release/release.py"
    ],
    "acceptance": "Register original ARC; validate bidirectional links, copied standards/discovery and preserve staged legacy history.",
    "evidence": [
      ".arc/evidence/ci41-local-recovery-2026-12-08.json"
    ],
    "historical_evidence": [
      ".arc/evidence/governance-2026-12-04.json",
      ".arc/evidence/governance-final-2026-12-04.json",
      ".arc/evidence/governance-accepted-2026-12-04.json",
      ".arc/evidence/governance-delivery-2026-12-04.json",
      ".arc/evidence/governance-verbatim-2026-12-04.json",
      ".arc/evidence/jpype-final-governance-2026-12-04.json",
      ".arc/evidence/jpype-workflow-yaml-final-2026-12-04.json",
      ".arc/evidence/tools-relocation-validation-2026-12-04.json",
      ".arc/evidence/local-records-cleanup-2026-12-04.json",
      ".arc/evidence/local-records-publish-check-2026-12-04.json",
      ".arc/evidence/documentation-layout-schema-2026-12-04.json",
      ".arc/evidence/native-ci-portability-2026-12-04.json",
      ".arc/evidence/python-standards-ci-2026-12-05.json",
      ".arc/evidence/ci-recovery-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-parent-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-acceptance-2026-12-06.json",
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json",
      ".arc/evidence/frequency-integers-accepted-2026-12-08.json"
    ],
    "revisions": [
      {
        "previous": "a41735aa7583e2427e2838547d5f6446fe1ee8091de22ccd572176f6a1bf0121",
        "compatible": true,
        "reason": "Preserve exact evidence bytes and raw log whitespace across Git checkout platforms.",
        "reference": "2026-12-04 final raw-evidence integrity review"
      }
    ],
    "reason": "Preserve prior codec, installed-wheel and scientific acceptance in historical receipts. Test-only cache-isolation refresh passed full repository QA (848 Java cases, two existing benchmark skips), seven native QA checks, 59 quality, 16 release-helper, 26 Python unit, 37 integration (one optional private skip) and 18 Git-helper cases. No production or wire contract changed. CI41-T1 separately owns pending hosted recovery; legacy ARC adoption remains staged.",
    "failed_attempts": [
      ".arc/evidence/documentation-layout-2026-12-04.json",
      ".arc/evidence/python-standards-2026-12-05.json"
    ]
  },
  {
    "id": "PY-T1",
    "kind": "checklist",
    "anchor": "py-t1",
    "title": "Existing Java regression passes; typed API, protocol/redaction, bounds, ambiguity, subprocess and atomic-file regressions pass.",
    "owner": "integration-lead",
    "state": "Superseded",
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
    ],
    "successor": "JP-T1",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-T2",
    "kind": "checklist",
    "anchor": "py-t2",
    "title": "12 two-iteration byte/text parity cases, 56 CVC cases, pinned public PacketCable and vendor cases pass against installed wheel.",
    "owner": "integration-lead",
    "state": "Superseded",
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
    ],
    "successor": "JP-T2",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-T3",
    "kind": "checklist",
    "anchor": "py-t3",
    "title": "Build/inspect/install wheel offline in a clean environment and execute all examples and installed-package tests.",
    "owner": "integration-lead",
    "state": "Superseded",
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
    ],
    "successor": "JP-T3",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-T4",
    "kind": "checklist",
    "anchor": "py-t4",
    "title": "Workflow source preserves Java checks and adds one wheel producer, all-platform consumers and release asset/checksum. Local validation only.",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "PY-R7"
    ],
    "dependencies": [
      "PY-T2",
      "PY-T3"
    ],
    "source": [
      ".github/workflows/ci.yml",
      "docs/user/python.md",
      "docs/development/testing/api-roundtrip-tests.md"
    ],
    "tests": [
      "tools/quality/test_python_workflow.py"
    ],
    "planned": [
      ".github/workflows/ci.yml",
      "docs/user/python.md",
      "docs/development/testing/api-roundtrip-tests.md",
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
    ],
    "successor": "JP-T5",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-T5",
    "kind": "checklist",
    "anchor": "py-t5",
    "title": "Actual hosted Ubuntu/Windows/macOS wheel validation and tagged-release asset lifecycle evidence. Deferred: no push or publication authorized.",
    "owner": "integration-lead",
    "state": "Superseded",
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
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "successor": "JP-T6",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  }
]
```

## Current JPype migration

PY tasks above retain their original completed/deferred prose as historical
checkpoints; their structured states are Superseded. JP tasks own current delivery.

## JP-T0

Complete: Capture unchanged Java/Python baseline, migration outputs and subprocess benchmarks before replacing production transport.

Requirements: [JP-R5](../wiki/Requirements.md#jp-r5). Dependencies: none.

## JP-T1

Complete: Implement typed OscarCodec, shared JPype JVM runtime, scoped Java safety facade and unchanged atomic-file protections.

Requirements: [JP-R1](../wiki/Requirements.md#jp-r1), [JP-R2](../wiki/Requirements.md#jp-r2), [JP-R3](../wiki/Requirements.md#jp-r3), [JP-R4](../wiki/Requirements.md#jp-r4). Dependencies: JP-T0.

## JP-T2

Complete: Validate JPype lifecycles, concurrent isolation and all preserved independent/migration reference round trips.

Requirements: [JP-R3](../wiki/Requirements.md#jp-r3), [JP-R4](../wiki/Requirements.md#jp-r4), [JP-R5](../wiki/Requirements.md#jp-r5). Dependencies: JP-T1.

## JP-T3

Complete: Build, inspect and binary-only offline-install complete wheel; validate all installed tests and examples.

Requirements: [JP-R6](../wiki/Requirements.md#jp-r6). Dependencies: JP-T2.

## JP-T4

Complete: Capture JPype measurements at all four operation counts with parity and comparative environment/latency/throughput report.

Requirements: [JP-R7](../wiki/Requirements.md#jp-r7). Dependencies: JP-T2.

## JP-T5

Complete: Reconcile docs, examples, lifecycle limits, workflow binary dependencies and all existing Java regressions; remove unused transport after parity.

Requirements: [JP-R1](../wiki/Requirements.md#jp-r1), [JP-R7](../wiki/Requirements.md#jp-r7). Dependencies: JP-T3, JP-T4.

## JP-T6

Deferred: Execute hosted Windows/macOS/Ubuntu matrix and tagged-release lifecycle after separate publication authorization.

Requirements: [JP-R7](../wiki/Requirements.md#jp-r7). Dependencies: none.

```arc
[
  {
    "id": "JP-T0",
    "kind": "checklist",
    "anchor": "jp-t0",
    "title": "Capture unchanged Java/Python baseline, migration outputs and subprocess benchmarks before replacing production transport.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "JP-R5"
    ],
    "dependencies": [],
    "source": [
      ".arc/evidence/jpype-original-benchmark-2026-12-04.py",
      "python/tests/fixtures/subprocess-baseline.json",
      ".arc/evidence/jpype-baseline-regression-2026-12-04.log",
      ".arc/evidence/jpype-baseline-wheel-2026-12-04.log",
      ".arc/evidence/jpype-baseline-java-summary-2026-12-04.json"
    ],
    "tests": [
      ".arc/evidence/jpype-original-roundtrip-test-2026-12-04.py"
    ],
    "planned": [
      "python/benchmarks/compare.py",
      "python/tests/roundtrip/test_roundtrip.py"
    ],
    "acceptance": "Capture unchanged Java/Python baseline, migration outputs and subprocess benchmarks before replacing production transport.",
    "evidence": [
      ".arc/evidence/jpype-baseline-confirmed-2026-12-04.json"
    ],
    "failed_attempts": [
      ".arc/evidence/jpype-baseline-verification-2026-12-04.json"
    ]
  },
  {
    "id": "JP-T1",
    "kind": "checklist",
    "anchor": "jp-t1",
    "title": "Implement typed OscarCodec, shared JPype JVM runtime, scoped Java safety facade and unchanged atomic-file protections.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "JP-R1",
      "JP-R2",
      "JP-R3",
      "JP-R4"
    ],
    "dependencies": [
      "JP-T0"
    ],
    "source": [
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/types.py",
      "python/src/oscar/exceptions.py",
      "python/src/oscar/__init__.py",
      "src/com/comcast/oscar/python/EmbeddedCodec.java",
      "src/com/comcast/oscar/python/ConfigurationType.java",
      "src/com/comcast/oscar/netsnmp/NetSNMP.java"
    ],
    "tests": [
      "python/tests/unit/test_api.py",
      "python/tests/unit/test_runtime.py",
      "src/test/java/com/comcast/oscar/python/EmbeddedCodecTest.java"
    ],
    "planned": [
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/types.py",
      "python/src/oscar/exceptions.py",
      "python/src/oscar/__init__.py",
      "src/com/comcast/oscar/python/EmbeddedCodec.java",
      "src/com/comcast/oscar/python/ConfigurationType.java",
      "python/tests/unit/test_api.py",
      "python/tests/unit/test_runtime.py",
      "src/test/java/com/comcast/oscar/python/EmbeddedCodecTest.java"
    ],
    "acceptance": "Implement typed OscarCodec, shared JPype JVM runtime, scoped Java safety facade and unchanged atomic-file protections.",
    "evidence": [
      ".arc/evidence/frequency-integers-accepted-2026-12-08.json"
    ],
    "predecessors": [
      "PY-T1"
    ],
    "historical_evidence": [
      ".arc/evidence/jpype-api-runtime-2026-12-04.json",
      ".arc/evidence/jpype-core-accepted-2026-12-04.json",
      ".arc/evidence/jpype-core-final-2026-12-04.json",
      ".arc/evidence/jpype-core-delivery-2026-12-04.json",
      ".arc/evidence/jpype-origin-parity-2026-12-04.json",
      ".arc/evidence/jpype-numeric-isolation-2026-12-04.json",
      ".arc/evidence/python-standards-ci-2026-12-05.json",
      ".arc/evidence/ci-recovery-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-parent-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-acceptance-2026-12-06.json",
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "reason": "Integer-codec acceptance: full tools/run-all.sh passed with 848 Java cases (846 passed, two existing optional benchmark skips), 59 quality tests, 16 release-helper tests, 26 Python units and 37 source integrations with the private fixture enabled. The installed wheel passed all 165 tests, pip check and four examples. The read-only checker passes seven catalogs after reporting 20 prior violations; its tests preserve exact input bytes. Two private cycles preserve parameter bytes/order; unavailable provisioning key excludes regenerated signed-file identity. Earlier receipts remain historical; legacy ARC adoption remains explicitly staged. No OSCAR-UI or hosted-platform acceptance is inferred.",
    "failed_attempts": [
      ".arc/evidence/python-standards-2026-12-05.json"
    ]
  },
  {
    "id": "JP-T2",
    "kind": "checklist",
    "anchor": "jp-t2",
    "title": "Validate JPype lifecycles, concurrent isolation and all preserved independent/migration reference round trips.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "JP-R3",
      "JP-R4",
      "JP-R5"
    ],
    "dependencies": [
      "JP-T1"
    ],
    "source": [
      "python/tests/roundtrip/test_roundtrip.py",
      "python/tests/integration/lifecycle_worker.py",
      "python/tests/fixtures/subprocess-baseline.json",
      "python/tests/fixtures/subprocess-unicode.json",
      "src/test/java/com/comcast/oscar/configurationfile/PythonReferenceTest.java",
      "src/test/java/com/comcast/oscar/configurationfile/ConfigurationApiRoundTripTest.java",
      "src/test/java/com/comcast/oscar/configurationfile/CvcApiRoundTripTest.java"
    ],
    "tests": [
      "python/tests/integration/test_engine.py",
      "python/tests/integration/test_lifecycle.py",
      "python/tests/integration/test_migration.py"
    ],
    "planned": [
      "python/tests/roundtrip/test_roundtrip.py",
      "python/tests/integration/test_engine.py",
      "python/tests/integration/test_lifecycle.py",
      "python/tests/integration/test_migration.py"
    ],
    "acceptance": "Validate JPype lifecycles, concurrent isolation and all preserved independent/migration reference round trips.",
    "evidence": [
      ".arc/evidence/ci-recovery-acceptance-2026-12-06.json"
    ],
    "predecessors": [
      "PY-T2"
    ],
    "historical_evidence": [
      ".arc/evidence/jpype-parity-runtime-2026-12-04.json",
      ".arc/evidence/jpype-origin-parity-2026-12-04.json",
      ".arc/evidence/jpype-numeric-isolation-2026-12-04.json",
      ".arc/evidence/python-standards-ci-2026-12-05.json",
      ".arc/evidence/ci-recovery-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-parent-push-2026-12-06.json"
    ],
    "reason": "Full local gate and 155 installed-wheel tests passed; recovery source 893cb0a passed CodeQL, wheel build and all eight hosted platform jobs in run 47678895011. No protocol algorithms, test targets, per-probe bounds or historical evidence were changed. Tagged publication is validated separately; whole-project ARC adoption remains staged.",
    "failed_attempts": [
      ".arc/evidence/python-standards-2026-12-05.json"
    ]
  },
  {
    "id": "JP-T3",
    "kind": "checklist",
    "anchor": "jp-t3",
    "title": "Build, inspect and binary-only offline-install complete wheel; validate all installed tests and examples.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "JP-R6"
    ],
    "dependencies": [
      "JP-T2"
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
      "python/tests/packaging/test_wheel.py",
      "tools/quality/test_python_validation.py"
    ],
    "planned": [
      "python/examples/decode_file.py",
      "python/examples/encode_file.py",
      "python/examples/families_memory.py",
      "python/examples/roundtrip_memory.py",
      "python/pyproject.toml",
      "python/tests/packaging/test_wheel.py",
      "tools/python/build_wheel.py",
      "tools/python/validate.py",
      "tools/quality/test_python_validation.py"
    ],
    "acceptance": "Build, inspect and binary-only offline-install complete wheel; validate all installed tests and examples.",
    "evidence": [
      ".arc/evidence/python-standards-ci-2026-12-05.json"
    ],
    "predecessors": [
      "PY-T3"
    ],
    "failed_attempts": [
      ".arc/evidence/jpype-wheel-installed-2026-12-04.json",
      ".arc/evidence/jpype-installed-accepted-2026-12-04.json",
      ".arc/evidence/documentation-layout-2026-12-04.json",
      ".arc/evidence/python-standards-2026-12-05.json"
    ],
    "historical_evidence": [
      ".arc/evidence/jpype-installed-numeric-2026-12-04.json",
      ".arc/evidence/documentation-layout-schema-2026-12-04.json",
      ".arc/evidence/native-ci-portability-2026-12-04.json"
    ],
    "reason": "Accepted local Python standards scope after all six native QA checks, full repository gate, 154 installed-wheel tests and examples, semantic return/path/manifest regressions, exact-tree save/push guards and unchanged benchmark integrity. Historical performance evidence is preserved; no new timing or native platform acceptance is claimed. JP-T6 remains deferred."
  },
  {
    "id": "JP-T4",
    "kind": "checklist",
    "anchor": "jp-t4",
    "title": "Capture JPype measurements at all four operation counts with parity and comparative environment/latency/throughput report.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "JP-R7"
    ],
    "dependencies": [
      "JP-T2"
    ],
    "source": [
      "python/benchmarks/compare.py",
      "tools/python/check_benchmarks.py",
      "docs/benchmarks/python-jpype/README.md",
      "docs/benchmarks/python-jpype/SHA256SUMS",
      "docs/benchmarks/python-jpype/cold-executions.json",
      "docs/benchmarks/python-jpype/comparison.csv",
      "docs/benchmarks/python-jpype/final-executions.json",
      "docs/benchmarks/python-jpype/final.log",
      "docs/benchmarks/python-jpype/jpype-1.json",
      "docs/benchmarks/python-jpype/jpype-2.json",
      "docs/benchmarks/python-jpype/jpype-3.json",
      "docs/benchmarks/python-jpype/original-harness.py",
      "docs/benchmarks/python-jpype/subprocess-cold-1.json",
      "docs/benchmarks/python-jpype/subprocess-cold-2.json",
      "docs/benchmarks/python-jpype/subprocess-cold-3.json",
      "docs/benchmarks/python-jpype/subprocess.json",
      "docs/benchmarks/python-jpype/subprocess.log"
    ],
    "tests": [
      "tools/python/check_benchmarks.py"
    ],
    "planned": [
      "tools/python/check_benchmarks.py"
    ],
    "acceptance": "Capture JPype measurements at all four operation counts with parity and comparative environment/latency/throughput report.",
    "evidence": [
      ".arc/evidence/python-standards-ci-2026-12-05.json"
    ],
    "historical_evidence": [
      ".arc/evidence/jpype-performance-archive-2026-12-04.json"
    ],
    "reason": "Accepted local Python standards scope after all six native QA checks, full repository gate, 154 installed-wheel tests and examples, semantic return/path/manifest regressions, exact-tree save/push guards and unchanged benchmark integrity. Historical performance evidence is preserved; no new timing or native platform acceptance is claimed. JP-T6 remains deferred.",
    "failed_attempts": [
      ".arc/evidence/python-standards-2026-12-05.json"
    ]
  },
  {
    "id": "JP-T5",
    "kind": "checklist",
    "anchor": "jp-t5",
    "title": "Reconcile docs, examples, lifecycle limits, workflow binary dependencies and all existing Java regressions; remove unused transport after parity.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "JP-R1",
      "JP-R7"
    ],
    "dependencies": [
      "JP-T3"
    ],
    "source": [
      ".github/workflows/ci.yml",
      "scripts/ci-verify.sh",
      "docs/user/python.md",
      "docs/development/testing/api-roundtrip-tests.md",
      "AGENTS.md",
      "skills/qa-hygiene/SKILL.md",
      "README.md",
      "THIRD_PARTY_NOTICES.md",
      "docs/wiki/development.md",
      "docs/development/README.md",
      "docs/development/python/design.md",
      "docs/development/python/report.md",
      "docs/development/python/validation.md",
      "docs/development/python/jpype-review.md",
      "python/README.md"
    ],
    "tests": [
      "tools/quality/test_python_workflow.py"
    ],
    "planned": [
      ".github/workflows/ci.yml",
      "scripts/ci-verify.sh",
      "docs/user/python.md",
      "docs/development/testing/api-roundtrip-tests.md",
      "AGENTS.md",
      "skills/qa-hygiene/SKILL.md",
      "README.md",
      "THIRD_PARTY_NOTICES.md",
      "docs/wiki/development.md",
      "docs/development/README.md",
      "docs/development/python/design.md",
      "docs/development/python/report.md",
      "docs/development/python/validation.md",
      "docs/development/python/jpype-review.md",
      "python/README.md",
      ".arc/evidence/jpype-final-regression-2026-12-04.log",
      ".arc/evidence/jpype-final-java-summary-2026-12-04.json",
      ".arc/evidence/jpype-git-helper-regressions-2026-12-04.log",
      "tools/quality/test_python_workflow.py"
    ],
    "acceptance": "Reconcile docs, examples, lifecycle limits, workflow binary dependencies and all existing Java regressions; remove unused transport after parity.",
    "evidence": [
      ".arc/evidence/frequency-integers-accepted-2026-12-08.json"
    ],
    "predecessors": [
      "PY-T4"
    ],
    "failed_attempts": [
      ".arc/evidence/jpype-documentation-delivery-2026-12-04.json",
      ".arc/evidence/documentation-layout-2026-12-04.json",
      ".arc/evidence/python-standards-2026-12-05.json"
    ],
    "historical_evidence": [
      ".arc/evidence/jpype-final-governance-2026-12-04.json",
      ".arc/evidence/jpype-workflow-yaml-final-2026-12-04.json",
      ".arc/evidence/tools-relocation-validation-2026-12-04.json",
      ".arc/evidence/local-records-cleanup-2026-12-04.json",
      ".arc/evidence/local-records-publish-check-2026-12-04.json",
      ".arc/evidence/documentation-layout-schema-2026-12-04.json",
      ".arc/evidence/native-ci-portability-2026-12-04.json",
      ".arc/evidence/python-standards-ci-2026-12-05.json",
      ".arc/evidence/ci-recovery-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-parent-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-acceptance-2026-12-06.json",
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "reason": "Integer-codec acceptance: full tools/run-all.sh passed with 848 Java cases (846 passed, two existing optional benchmark skips), 59 quality tests, 16 release-helper tests, 26 Python units and 37 source integrations with the private fixture enabled. The installed wheel passed all 165 tests, pip check and four examples. The read-only checker passes seven catalogs after reporting 20 prior violations; its tests preserve exact input bytes. Two private cycles preserve parameter bytes/order; unavailable provisioning key excludes regenerated signed-file identity. Earlier receipts remain historical; legacy ARC adoption remains explicitly staged. No OSCAR-UI or hosted-platform acceptance is inferred."
  },
  {
    "id": "JP-T6",
    "kind": "checklist",
    "anchor": "jp-t6",
    "title": "Execute hosted Windows/macOS/Ubuntu matrix and tagged-release lifecycle after separate publication authorization.",
    "owner": "integration-lead",
    "state": "Deferred",
    "requirements": [
      "JP-R7"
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
    "acceptance": "Execute hosted Windows/macOS/Ubuntu matrix and tagged-release lifecycle after separate publication authorization.",
    "evidence": [],
    "predecessors": [
      "PY-T5"
    ],
    "reason": "v3.8.1 tag run 47464234617 passed CodeQL, wheel creation and all four Ubuntu jobs. Both macOS jobs failed host-dependent setup tests. Both Windows jobs passed Java and failed JPype native loading from a Unicode validation installation. Release was skipped. Native rerun and non-ASCII Windows dependency installation remain pending; do not infer acceptance from Linux checks."
  }
]
```

## JP-T7

Complete: Extend install.sh --development with project-local binary-only Python
runtime/build tools; expose a focused --python profile and read-only inspection.
Requirements: [JP-R6](../wiki/Requirements.md#jp-r6). Dependencies: none.

```arc
[
  {
    "id": "JP-T7",
    "kind": "checklist",
    "anchor": "jp-t7",
    "title": "Install JPype and development tools in a project-local venv via install.sh --development; focused Python setup and read-only check/dry-run never invoke host installation.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "JP-R6"
    ],
    "dependencies": [],
    "source": [
      "install.sh",
      "tools/python/setup_environment.py",
      "python/runtime-requirements.txt",
      "python/build-requirements.txt"
    ],
    "tests": [
      "tools/quality/test_python_setup.py"
    ],
    "planned": [
      "tools/python/setup_environment.py",
      "tools/quality/test_python_setup.py"
    ],
    "acceptance": "Development setup includes JPype and packaging plus wheel/style tools; binary-only pip, isolation, missing/read-only/offline/error paths pass without system provisioning.",
    "evidence": [
      ".arc/evidence/python-standards-ci-2026-12-05.json"
    ],
    "historical_evidence": [
      ".arc/evidence/jpype-setup-2026-12-04.json",
      ".arc/evidence/jpype-setup-reviewed-2026-12-04.json",
      ".arc/evidence/jpype-development-setup-2026-12-04.json",
      ".arc/evidence/native-ci-portability-2026-12-04.json"
    ],
    "reason": "Accepted local Python standards scope after all six native QA checks, full repository gate, 154 installed-wheel tests and examples, semantic return/path/manifest regressions, exact-tree save/push guards and unchanged benchmark integrity. Historical performance evidence is preserved; no new timing or native platform acceptance is claimed. JP-T6 remains deferred.",
    "failed_attempts": [
      ".arc/evidence/python-standards-2026-12-05.json"
    ]
  }
]
```

## PYS-T1

Complete: Adopt copied Python standards and explicit incremental QA.
Requirements: [PYS-R1](../wiki/Requirements.md#pys-r1). Dependencies: none.

```arc
[
  {
    "id": "PYS-T1",
    "kind": "checklist",
    "anchor": "pys-t1",
    "title": "Adopt copied Python standards, central native QA and compatible runtime type/documentation changes.",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "PYS-R1"
    ],
    "dependencies": [],
    "source": [
      ".foundation.json",
      ".gitattributes",
      ".github/workflows/ci.yml",
      ".gitignore",
      "AGENTS.md",
      "THIRD_PARTY_NOTICES.md",
      "docs/development/README.md",
      "docs/development/python/standards.md",
      "docs/user/python.md",
      "docs/wiki/development.md",
      "python/build-requirements.txt",
      "python/pyproject.toml",
      "python/src/oscar/__init__.py",
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/types.py",
      "python/tests/unit/test_api.py",
      "python/tests/unit/test_runtime.py",
      "scripts/ci-verify.sh",
      "skills/build-validation/SKILL.md",
      "skills/build-validation/references/python-qa.md",
      "skills/coding-style/SKILL.md",
      "skills/coding-style/references/common-engineering.md",
      "skills/coding-style/references/contracts-and-domain-types.md",
      "skills/coding-style/references/python.md",
      "skills/pde-reference/provenance.json",
      "skills/python-coding-style/SKILL.md",
      "tools/dev-scripts/qa/components.py",
      "tools/dev-scripts/qa/contracts.py",
      "tools/dev-scripts/qa/git_candidate.py",
      "tools/dev-scripts/qa/pyproject.toml",
      "tools/dev-scripts/qa/runner.py",
      "tools/git/README.md",
      "tools/git/git-push.sh",
      "tools/git/git-save.sh",
      "tools/python/build_wheel.py",
      "tools/python/check_benchmarks.py",
      "tools/python/setup_environment.py",
      "tools/python/tool_types.py",
      "tools/python/validate.py",
      "tools/quality/test_governance.py",
      "tools/quality/test_python_setup.py",
      "tools/quality/test_python_standards.py",
      "tools/sw-qa.sh"
    ],
    "tests": [
      "tools/quality/test_python_standards.py",
      "python/tests/unit/test_api.py",
      "python/tests/unit/test_runtime.py",
      "python/tests/integration/test_lifecycle.py",
      "tools/git/test_git_push.py"
    ],
    "planned": [
      ".foundation.json",
      ".gitattributes",
      ".github/workflows/ci.yml",
      ".gitignore",
      "AGENTS.md",
      "THIRD_PARTY_NOTICES.md",
      "docs/development/README.md",
      "docs/development/python/standards.md",
      "docs/user/python.md",
      "docs/wiki/development.md",
      "python/build-requirements.txt",
      "python/pyproject.toml",
      "python/src/oscar/__init__.py",
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/types.py",
      "python/tests/unit/test_api.py",
      "python/tests/unit/test_runtime.py",
      "scripts/ci-verify.sh",
      "skills/build-validation/SKILL.md",
      "skills/build-validation/references/python-qa.md",
      "skills/coding-style/SKILL.md",
      "skills/coding-style/references/common-engineering.md",
      "skills/coding-style/references/contracts-and-domain-types.md",
      "skills/coding-style/references/python.md",
      "skills/pde-reference/provenance.json",
      "skills/python-coding-style/SKILL.md",
      "tools/dev-scripts/qa/components.py",
      "tools/dev-scripts/qa/contracts.py",
      "tools/dev-scripts/qa/git_candidate.py",
      "tools/dev-scripts/qa/pyproject.toml",
      "tools/dev-scripts/qa/runner.py",
      "tools/git/README.md",
      "tools/git/git-push.sh",
      "tools/git/git-save.sh",
      "tools/python/build_wheel.py",
      "tools/python/check_benchmarks.py",
      "tools/python/setup_environment.py",
      "tools/python/tool_types.py",
      "tools/python/validate.py",
      "tools/quality/test_governance.py",
      "tools/quality/test_python_setup.py",
      "tools/quality/test_python_standards.py",
      "tools/sw-qa.sh"
    ],
    "acceptance": "Copied standards/discovery/provenance are self-contained; declared native QA checks execute and pass; meaningful regression and installed-wheel tests preserve API/engine behavior; historical scientific assets remain unchanged; adoption debt and native gaps stay explicit.",
    "evidence": [
      ".arc/evidence/ci41-local-recovery-2026-12-08.json"
    ],
    "failed_attempts": [
      ".arc/evidence/python-standards-2026-12-05.json"
    ],
    "reason": "Preserve prior codec, installed-wheel and scientific acceptance in historical receipts. Test-only cache-isolation refresh passed full repository QA (848 Java cases, two existing benchmark skips), seven native QA checks, 59 quality, 16 release-helper, 26 Python unit, 37 integration (one optional private skip) and 18 Git-helper cases. No production or wire contract changed. CI41-T1 separately owns pending hosted recovery; legacy ARC adoption remains staged.",
    "historical_evidence": [
      ".arc/evidence/python-standards-ci-2026-12-05.json",
      ".arc/evidence/ci-recovery-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-parent-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-acceptance-2026-12-06.json",
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json",
      ".arc/evidence/frequency-integers-accepted-2026-12-08.json"
    ]
  }
]
```

## CIP-T1

Complete: Fix v3.8.2 hosted QA and Windows cache startup failures.
All eight hosted targets passed at 893cb0a559843b6aa79f8c0fe7b99b52b5408c9d.
Tagged publication remains a separate validation graph on the new release revision.
Requirement: [CIP-R1](../wiki/Requirements.md#cip-r1). Dependencies: none.
Architecture: [CIP-A1](../architecture.md#cip-a1).
Historical failed run: [v3.8.2](https://github.com/Comcast/Oscar/actions/runs/47674722132).
Local recovery: full repository gate, 155 installed-wheel tests and all examples
passed; the empty-suite regression failed before the fixture fix and passed after.
Both new Java URI regressions failed before implementation and passed after.
Hosted source-platform acceptance passed in [47678895011](https://github.com/Comcast/Oscar/actions/runs/47678895011);
publication is checked separately by the tagged workflow.

```arc
[
  {
    "id": "CIP-T1",
    "kind": "checklist",
    "anchor": "cip-t1",
    "title": "Repair and validate hosted QA and Unicode JVM cache startup",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "CIP-R1"
    ],
    "dependencies": [],
    "source": [
      "python/src/oscar/runtime.py",
      "src/com/comcast/oscar/netsnmp/NetSNMP.java",
      "tools/quality/test_python_standards.py",
      "python/tests/integration/lifecycle_worker.py",
      "docs/user/python.md",
      ".github/workflows/ci.yml"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/netsnmp/NetSNMPResourceTest.java",
      "tools/quality/test_python_standards.py",
      "python/tests/integration/test_lifecycle.py"
    ],
    "acceptance": "Execute nonempty prerequisite fixtures, reject deliberately failing QA before local-remote mutation, preserve legacy path and ASCII URI startup cache transport with Unicode filesystem identity, and pass local plus all eight hosted platforms before release publication.",
    "evidence": [
      ".arc/evidence/frequency-integers-accepted-2026-12-08.json"
    ],
    "historical_evidence": [
      ".arc/evidence/ci-recovery-local-2026-12-06.json",
      ".arc/evidence/ci-recovery-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-parent-push-2026-12-06.json",
      ".arc/evidence/ci-recovery-acceptance-2026-12-06.json",
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "reason": "Integer-codec acceptance: full tools/run-all.sh passed with 848 Java cases (846 passed, two existing optional benchmark skips), 59 quality tests, 16 release-helper tests, 26 Python units and 37 source integrations with the private fixture enabled. The installed wheel passed all 165 tests, pip check and four examples. The read-only checker passes seven catalogs after reporting 20 prior violations; its tests preserve exact input bytes. Two private cycles preserve parameter bytes/order; unavailable provisioning key excludes regenerated signed-file identity. Earlier receipts remain historical; legacy ARC adoption remains explicitly staged. No OSCAR-UI or hosted-platform acceptance is inferred."
  }
]
```

CIP-T1 recovery iteration: [47677628107](https://github.com/Comcast/Oscar/actions/runs/47677628107)
passed Windows cache transport but failed copied-JAR cleanup. Parent-owned cleanup
after worker exit passed on all eight targets in run 47678895011. No target or
assertion was suppressed. The macOS Intel job budget now retains a 45-minute bound
for the measured runtime; the release reruns its exact tagged candidate.

## N41-T1

Completed at c338ac3; current integer contract supersedes this historical task.
See [FREQ-T1](checklist.md#freq-t1). Original acceptance and receipts are retained below.

Complete: Registry metadata SHALL describe the seven unsigned TLV 41 leaves, verified widths, units, ranges, conditional SC-QAM alignment and repeat limits in both DOCSIS catalogs; preserve existing wire codecs and schema compatibility.

Requirement: [N41-R1](../wiki/Requirements.md#n41-r1). Architecture: [N41-A1](../architecture.md#n41-a1).
Design and acceptance: [TLV 41](tlv41/design.md).

```arc
[
  {
    "id": "N41-T1",
    "kind": "checklist",
    "anchor": "n41-t1",
    "title": "Registry metadata SHALL describe the seven unsigned TLV 41 leaves, verified widths, units, ranges, conditional SC-QAM alignment and repeat limits in both DOCSIS catalogs; preserve existing wire codecs and schema compatibility.",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "N41-R1"
    ],
    "dependencies": [],
    "source": [
      "src/com/comcast/oscar/dictionary/NumericFormat.java",
      "src/com/comcast/oscar/dictionary/TlvMetadata.java",
      "src/com/comcast/oscar/datatype/NumericRepresentation.java",
      "src/com/comcast/oscar/dictionary/TlvRegistry.java",
      "res/tlv-registry/docsis.json",
      "res/tlv-registry/docsis40.json",
      "docs/references/tlv-registry.schema.json"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/dictionary/DownstreamChannelListRegistryTest.java",
      "src/test/java/com/comcast/oscar/dictionary/NumericMetadataTest.java"
    ],
    "acceptance": "Registry metadata SHALL describe the seven unsigned TLV 41 leaves, verified widths, units, ranges, conditional SC-QAM alignment and repeat limits in both DOCSIS catalogs; preserve existing wire codecs and schema compatibility.",
    "evidence": [
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "historical_evidence": [
      ".arc/evidence/tlv41-registry-formatted-2026-12-08.json",
      ".arc/evidence/tlv41-acceptance-2026-12-08.json"
    ],
    "reason": "Retain the accepted delivery at c338ac3 and every original receipt; the user replaced its byte-array/default-hex contract with the integer contract. Ordering, metadata, JPype and scientific tests remain in use.",
    "historical_state": "Complete",
    "successor": "FREQ-T1",
    "reference": "2026-12-08 user-directed integer migration"
  }
]
```

## N41-T2

Completed at c338ac3; current integer contract supersedes this historical task.
See [FREQ-T1](checklist.md#freq-t1). Original acceptance and receipts are retained below.

Complete: Explicit decimal: input SHALL encode fixed-width unsigned big-endian TLV 41 values; retain legacy hex meaning, reject malformed/overflow/wrong widths and duplicate singleton attributes, preserve ordered repeated containers and accept descending ranges as an explicit OSCAR extension.

Requirement: [N41-R2](../wiki/Requirements.md#n41-r2). Architecture: [N41-A1](../architecture.md#n41-a1).
Design and acceptance: [TLV 41](tlv41/design.md).

```arc
[
  {
    "id": "N41-T2",
    "kind": "checklist",
    "anchor": "n41-t2",
    "title": "Explicit decimal: input SHALL encode fixed-width unsigned big-endian TLV 41 values; retain legacy hex meaning, reject malformed/overflow/wrong widths and duplicate singleton attributes, preserve ordered repeated containers and accept descending ranges as an explicit OSCAR extension.",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "N41-R2"
    ],
    "dependencies": [
      "N41-T1"
    ],
    "source": [
      "src/com/comcast/oscar/datatype/NumericTlvValue.java",
      "src/com/comcast/oscar/tlv/DownstreamChannelList.java",
      "src/com/comcast/oscar/tlv/TlvAssembler.java",
      "src/com/comcast/oscar/parser/TlvConfigurationFileParser.java",
      "ANTLR/grammar/tlv.g4"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/tlv/DownstreamChannelListTest.java"
    ],
    "acceptance": "Explicit decimal: input SHALL encode fixed-width unsigned big-endian TLV 41 values; retain legacy hex meaning, reject malformed/overflow/wrong widths and duplicate singleton attributes, preserve ordered repeated containers and accept descending ranges as an explicit OSCAR extension.",
    "evidence": [
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "historical_evidence": [
      ".arc/evidence/tlv41-input-2026-12-08.json",
      ".arc/evidence/tlv41-acceptance-2026-12-08.json"
    ],
    "reason": "Retain the accepted delivery at c338ac3 and every original receipt; the user replaced its byte-array/default-hex contract with the integer contract. Ordering, metadata, JPype and scientific tests remain in use.",
    "historical_state": "Complete",
    "successor": "FREQ-T1",
    "reference": "2026-12-08 user-directed integer migration"
  }
]
```

## N41-T3

Completed at c338ac3; current integer contract supersedes this historical task.
See [FREQ-T1](checklist.md#freq-t1). Original acceptance and receipts are retained below.

Complete: Default hex and selected reimportable decimal output SHALL preserve every ordered TLV 41 instance and boundary through Java and CLI public interfaces, leaving opaque values unchanged.

Requirement: [N41-R3](../wiki/Requirements.md#n41-r3). Architecture: [N41-A1](../architecture.md#n41-a1).
Design and acceptance: [TLV 41](tlv41/design.md).

```arc
[
  {
    "id": "N41-T3",
    "kind": "checklist",
    "anchor": "n41-t3",
    "title": "Default hex and selected reimportable decimal output SHALL preserve every ordered TLV 41 instance and boundary through Java and CLI public interfaces, leaving opaque values unchanged.",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "N41-R3"
    ],
    "dependencies": [
      "N41-T2"
    ],
    "source": [
      "src/com/comcast/oscar/configurationfile/ConfigurationFileExport.java",
      "src/com/comcast/oscar/python/EmbeddedCodec.java",
      "src/com/comcast/oscar/cli/commands/Decompile.java",
      "src/com/comcast/oscar/cli/CommandRun.java",
      "src/com/comcast/oscar/tlv/TlvDisassemble.java",
      "src/com/comcast/oscar/dictionary/TlvDictionary.java"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/api/Tlv41ApiTest.java"
    ],
    "acceptance": "Default hex and selected reimportable decimal output SHALL preserve every ordered TLV 41 instance and boundary through Java and CLI public interfaces, leaving opaque values unchanged.",
    "evidence": [
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "historical_evidence": [
      ".arc/evidence/tlv41-export-2026-12-08.json",
      ".arc/evidence/tlv41-acceptance-2026-12-08.json"
    ],
    "reason": "Retain the accepted delivery at c338ac3 and every original receipt; the user replaced its byte-array/default-hex contract with the integer contract. Ordering, metadata, JPype and scientific tests remain in use.",
    "historical_state": "Complete",
    "successor": "FREQ-T1",
    "reference": "2026-12-08 user-directed integer migration"
  }
]
```

## N41-T4

Completed at c338ac3; current integer contract supersedes this historical task.
See [FREQ-T1](checklist.md#freq-t1). Original acceptance and receipts are retained below.

Complete: OscarCodec SHALL expose typed numeric presentation and immutable registry metadata through JPype with Java as sole codec owner and unchanged default behavior.

Requirement: [N41-R4](../wiki/Requirements.md#n41-r4). Architecture: [N41-A1](../architecture.md#n41-a1).
Design and acceptance: [TLV 41](tlv41/design.md).

```arc
[
  {
    "id": "N41-T4",
    "kind": "checklist",
    "anchor": "n41-t4",
    "title": "OscarCodec SHALL expose typed numeric presentation and immutable registry metadata through JPype with Java as sole codec owner and unchanged default behavior.",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "N41-R4"
    ],
    "dependencies": [
      "N41-T3"
    ],
    "source": [
      "python/src/oscar/types.py",
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/__init__.py"
    ],
    "tests": [
      "python/tests/integration/test_tlv41.py",
      "python/tests/integration/tlv41_worker.py"
    ],
    "acceptance": "OscarCodec SHALL expose typed numeric presentation and immutable registry metadata through JPype with Java as sole codec owner and unchanged default behavior.",
    "evidence": [
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "reason": "Retain the accepted delivery at c338ac3 and every original receipt; the user replaced its byte-array/default-hex contract with the integer contract. Ordering, metadata, JPype and scientific tests remain in use.",
    "historical_evidence": [
      ".arc/evidence/tlv41-python-source-2026-12-08.json",
      ".arc/evidence/tlv41-acceptance-2026-12-08.json"
    ],
    "historical_state": "Complete",
    "successor": "FREQ-T1",
    "reference": "2026-12-08 user-directed integer migration"
  }
]
```

## N41-T5

Completed at c338ac3; current integer contract supersedes this historical task.
See [FREQ-T1](checklist.md#freq-t1). Original acceptance and receipts are retained below.

Complete: Independent vectors, permanent customer fixtures, Java/Python four-way roundtrips, independent CM/CMTS MIC verification, source/installed tests, examples and full repository QA SHALL substantiate AC-01 through AC-18; retain staged legacy ARC status under approved feature-scoped acceptance.

Requirement: [N41-R5](../wiki/Requirements.md#n41-r5). Architecture: [N41-A1](../architecture.md#n41-a1).
Design and acceptance: [TLV 41](tlv41/design.md).

```arc
[
  {
    "id": "N41-T5",
    "kind": "checklist",
    "anchor": "n41-t5",
    "title": "Independent vectors, permanent customer fixtures, Java/Python four-way roundtrips, independent CM/CMTS MIC verification, source/installed tests, examples and full repository QA SHALL substantiate AC-01 through AC-18; retain staged legacy ARC status under approved feature-scoped acceptance.",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "N41-R5"
    ],
    "dependencies": [
      "N41-T4"
    ],
    "source": [
      ".foundation.json",
      "ANTLR/grammar/tlv.g4",
      "docs/development/README.md",
      "docs/development/python/binary-first.md",
      "docs/development/testing/api-roundtrip-tests.md",
      "docs/development/tlv41/design.md",
      "docs/development/tlv41/validation.md",
      "docs/references/tlv-registry-format.md",
      "docs/references/tlv-registry.schema.json",
      "docs/user/python.md",
      "docs/user/text-export.md",
      "examples/README.md",
      "examples/docsis/3.1/README.md",
      "examples/docsis/3.1/tlv41/README.md",
      "examples/docsis/3.1/tlv41/multiple-decimal.txt",
      "examples/docsis/3.1/tlv41/multiple-hex.txt",
      "examples/docsis/3.1/tlv41/repeated-defaults-decimal.txt",
      "examples/docsis/3.1/tlv41/repeated-defaults-hex.txt",
      "examples/docsis/3.1/tlv41/single-decimal.txt",
      "examples/docsis/3.1/tlv41/single-hex.txt",
      "examples/docsis/4.0/README.md",
      "examples/docsis/4.0/tlv41/README.md",
      "examples/docsis/4.0/tlv41/multiple-decimal.txt",
      "examples/docsis/4.0/tlv41/multiple-hex.txt",
      "examples/docsis/4.0/tlv41/repeated-defaults-decimal.txt",
      "examples/docsis/4.0/tlv41/repeated-defaults-hex.txt",
      "examples/docsis/4.0/tlv41/single-decimal.txt",
      "examples/docsis/4.0/tlv41/single-hex.txt",
      "python/src/oscar/__init__.py",
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/types.py",
      "python/tests/integration/test_binary_first.py",
      "python/tests/integration/test_tlv41.py",
      "python/tests/integration/tlv41_worker.py",
      "res/tlv-registry/docsis.json",
      "res/tlv-registry/docsis40.json",
      "src/com/comcast/oscar/cli/CommandRun.java",
      "src/com/comcast/oscar/cli/commands/Decompile.java",
      "src/com/comcast/oscar/configurationfile/ConfigurationFileExport.java",
      "src/com/comcast/oscar/datatype/NumericRepresentation.java",
      "src/com/comcast/oscar/datatype/NumericTlvValue.java",
      "src/com/comcast/oscar/dictionary/NumericFormat.java",
      "src/com/comcast/oscar/dictionary/TlvDictionary.java",
      "src/com/comcast/oscar/dictionary/TlvMetadata.java",
      "src/com/comcast/oscar/dictionary/TlvRegistry.java",
      "src/com/comcast/oscar/parser/TlvConfigurationFileParser.java",
      "src/com/comcast/oscar/parser/tlv.tokens",
      "src/com/comcast/oscar/parser/tlvLexer.java",
      "src/com/comcast/oscar/parser/tlvLexer.tokens",
      "src/com/comcast/oscar/parser/tlvParser.java",
      "src/com/comcast/oscar/python/EmbeddedCodec.java",
      "src/com/comcast/oscar/tlv/DownstreamChannelList.java",
      "src/com/comcast/oscar/tlv/TlvAssembler.java",
      "src/com/comcast/oscar/tlv/TlvDisassemble.java",
      "src/test/java/com/comcast/oscar/api/Tlv41ApiTest.java",
      "src/test/java/com/comcast/oscar/compiler/DocsisMinimumRequirementsTest.java",
      "src/test/java/com/comcast/oscar/configurationfile/BinaryFirstFixtureTest.java",
      "src/test/java/com/comcast/oscar/dictionary/Docsis40Test.java",
      "src/test/java/com/comcast/oscar/dictionary/DownstreamChannelListRegistryTest.java",
      "src/test/java/com/comcast/oscar/dictionary/EmbeddedServiceCatalogTest.java",
      "src/test/java/com/comcast/oscar/dictionary/NumericMetadataTest.java",
      "src/test/java/com/comcast/oscar/tlv/DownstreamChannelListTest.java",
      "src/test/resources/tlv41/binary-first.hex",
      "src/test/resources/tlv41/binary-first.txt",
      "src/test/resources/tlv41/customer-decimal.txt",
      "src/test/resources/tlv41/customer-hex.txt"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/api/Tlv41ApiTest.java",
      "python/tests/integration/test_tlv41.py",
      "src/test/java/com/comcast/oscar/compiler/DocsisMinimumRequirementsTest.java"
    ],
    "acceptance": "Independent vectors, permanent customer fixtures, Java/Python four-way roundtrips, independent CM/CMTS MIC verification, source/installed tests, examples and full repository QA SHALL substantiate AC-01 through AC-18; retain staged legacy ARC status under approved feature-scoped acceptance.",
    "evidence": [
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "historical_evidence": [
      ".arc/evidence/tlv41-acceptance-2026-12-08.json"
    ],
    "reason": "Retain the accepted delivery at c338ac3 and every original receipt; the user replaced its byte-array/default-hex contract with the integer contract. Ordering, metadata, JPype and scientific tests remain in use.",
    "historical_state": "Complete",
    "successor": "FREQ-T1",
    "reference": "2026-12-08 user-directed integer migration"
  }
]
```

## BF-T1

Complete: [BF-R1](../wiki/Requirements.md#bf-r1), [BF-A1](../architecture.md#bf-a1).
Reuse accepted JP-T1/JP-T2/JP-T5; current validation must be rerun.
[Plan and safe evidence](python/binary-first.md).

```arc
[
  {
    "id": "BF-T1",
    "kind": "checklist",
    "anchor": "bf-t1",
    "title": "Validate public and opt-in private binary-first JPype fixtures",
    "requirements": [
      "BF-R1"
    ],
    "dependencies": [
      "JP-T1",
      "JP-T2",
      "JP-T5"
    ],
    "source": [
      "docs/development/python/binary-first.md",
      "src/test/resources/tlv41/binary-first.hex",
      "src/test/resources/tlv41/binary-first.txt"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/configurationfile/BinaryFirstFixtureTest.java",
      "python/tests/integration/test_binary_first.py"
    ],
    "acceptance": "Production OscarCodec SHALL perform two binary-first cycles for an independently generated public DOCSIS fixture covering nested flows, repeated SNMP coexistence, opaque payload, MICs and EOF, with complete deterministic equality; opt-in private input SHALL use explicit editions, safe failures and semantic equality when the provisioning key is unavailable; preserve existing 12-family, lifecycle, installation and archived subprocess/benchmark evidence.",
    "evidence": [
      ".arc/evidence/frequency-integers-accepted-2026-12-08.json"
    ],
    "owner": "integration-lead",
    "state": "Complete",
    "historical_evidence": [
      ".arc/evidence/tlv41-acceptance-2026-12-08.json",
      ".arc/evidence/tlv41-final-acceptance-2026-12-08.json"
    ],
    "reason": "Integer-codec acceptance: full tools/run-all.sh passed with 848 Java cases (846 passed, two existing optional benchmark skips), 59 quality tests, 16 release-helper tests, 26 Python units and 37 source integrations with the private fixture enabled. The installed wheel passed all 165 tests, pip check and four examples. The read-only checker passes seven catalogs after reporting 20 prior violations; its tests preserve exact input bytes. Two private cycles preserve parameter bytes/order; unavailable provisioning key excludes regenerated signed-file identity. Earlier receipts remain historical; legacy ARC adoption remains explicitly staged. No OSCAR-UI or hosted-platform acceptance is inferred."
  }
]
```

## FREQ-T1

Complete: implemented [FREQ-R1](../wiki/Requirements.md#freq-r1) under
[FREQ-A1](../architecture.md#freq-a1). Preserve prior completed IDs and receipts.
Run the checker before/after, every affected integer vector and the actual private
TLV 41 file; show its numeric TLV 41 output while redacting identifiers and MICs.
Current acceptance is scoped; staged legacy ARC remains explicit.

Validation: full repository gate passed; 848 Java cases (two existing benchmark
skips), 59 quality tests, 16 release-helper tests, 26 Python units, 37 source
integrations and 165 installed-wheel tests passed with private input enabled.
The checker is read-only and passes all seven catalogs. The requested TLV 41
output was shown without exposing identifiers or MICs elsewhere in the file.
No OSCAR-UI or hosted-platform execution is claimed.

```arc
[
  {
    "id": "FREQ-T1",
    "kind": "checklist",
    "anchor": "freq-t1",
    "title": "Integer frequency scalars and read-only registry QA",
    "owner": "integration-lead",
    "state": "Complete",
    "requirements": [
      "FREQ-R1"
    ],
    "dependencies": [],
    "source": [
      ".foundation.json",
      "docs/development/README.md",
      "docs/development/frequency-integers.md",
      "docs/development/testing/api-roundtrip-tests.md",
      "docs/development/tlv41/design.md",
      "docs/development/tlv41/validation.md",
      "docs/references/tlv-registry-format.md",
      "docs/user/python.md",
      "docs/user/text-export.md",
      "examples/docsis/3.1/tlv41/README.md",
      "examples/docsis/3.1/tlv41/multiple-decimal.txt",
      "examples/docsis/3.1/tlv41/multiple-hex.txt",
      "examples/docsis/3.1/tlv41/repeated-defaults-decimal.txt",
      "examples/docsis/3.1/tlv41/repeated-defaults-hex.txt",
      "examples/docsis/3.1/tlv41/single-decimal.txt",
      "examples/docsis/3.1/tlv41/single-hex.txt",
      "examples/docsis/4.0/tlv41/README.md",
      "examples/docsis/4.0/tlv41/multiple-decimal.txt",
      "examples/docsis/4.0/tlv41/multiple-hex.txt",
      "examples/docsis/4.0/tlv41/repeated-defaults-decimal.txt",
      "examples/docsis/4.0/tlv41/repeated-defaults-hex.txt",
      "examples/docsis/4.0/tlv41/single-decimal.txt",
      "examples/docsis/4.0/tlv41/single-hex.txt",
      "python/src/oscar/codec.py",
      "python/src/oscar/runtime.py",
      "python/src/oscar/types.py",
      "python/tests/integration/tlv41_worker.py",
      "res/tlv-registry/docsis.json",
      "res/tlv-registry/docsis40.json",
      "res/tlv-registry/dpoe.json",
      "src/com/comcast/oscar/cli/commands/Decompile.java",
      "src/com/comcast/oscar/configurationfile/ConfigurationFileExport.java",
      "src/com/comcast/oscar/datatype/NumericRepresentation.java",
      "src/com/comcast/oscar/datatype/NumericTlvValue.java",
      "src/com/comcast/oscar/dictionary/DictionaryTLV.java",
      "src/com/comcast/oscar/dictionary/TlvRegistry.java",
      "src/com/comcast/oscar/python/EmbeddedCodec.java",
      "src/com/comcast/oscar/tlv/TlvAssembler.java",
      "src/com/comcast/oscar/tlv/TlvDisassemble.java",
      "src/test/java/com/comcast/oscar/dictionary/Docsis40Test.java",
      "src/test/resources/tlv41/binary-first.txt",
      "src/test/resources/tlv41/customer-decimal.txt",
      "src/test/resources/tlv41/customer-hex.txt",
      "tools/quality/check_frequency_codecs.py"
    ],
    "tests": [
      "tools/quality/test_frequency_codecs.py",
      "src/test/java/com/comcast/oscar/dictionary/NumericMetadataTest.java",
      "src/test/java/com/comcast/oscar/tlv/DownstreamChannelListTest.java",
      "src/test/java/com/comcast/oscar/api/Tlv41ApiTest.java",
      "python/tests/integration/test_tlv41.py",
      "python/tests/integration/test_binary_first.py",
      "src/test/java/com/comcast/oscar/dictionary/FrequencyIntegerTest.java"
    ],
    "planned": [],
    "acceptance": "All scalar registry names containing Freq case-insensitively SHALL use integer codecs across every catalog; numeric frequencies, port numbers, range endpoints/steps and numeric type selectors belong to integer codecs with declared widths. TLV 41 numeric leaves SHALL use ordinary decimal integer input/output with full unsigned widths, explicit hex and decimal-marker compatibility; preserve ordered instances, metadata, MICs and JPype delegation. A separate read-only script SHALL enforce the frequency rule through sw-qa and never modify catalogs.",
    "evidence": [
      ".arc/evidence/ci41-local-recovery-2026-12-08.json"
    ],
    "predecessors": [
      "N41-T1",
      "N41-T2",
      "N41-T3",
      "N41-T4",
      "N41-T5"
    ],
    "historical_evidence": [
      ".arc/evidence/frequency-integers-accepted-2026-12-08.json"
    ],
    "reason": "Preserve prior codec, installed-wheel and scientific acceptance in historical receipts. Test-only cache-isolation refresh passed full repository QA (848 Java cases, two existing benchmark skips), seven native QA checks, 59 quality, 16 release-helper, 26 Python unit, 37 integration (one optional private skip) and 18 Git-helper cases. No production or wire contract changed. CI41-T1 separately owns pending hosted recovery; legacy ARC adoption remains staged."
  }
]
```

## CI41-T1

Implemented locally; hosted verification pending under [CI41-R1](../wiki/Requirements.md#ci41-r1) and [CI41-A1](../architecture.md#ci41-a1). Retain the original failed hosted run, deterministic before/after reproduction and original feature receipts. Local validation does not establish hosted recovery.

```arc
[
  {
    "id": "CI41-T1",
    "kind": "checklist",
    "anchor": "ci41-t1",
    "title": "Repair v3.8.4 order-dependent cache test failures",
    "owner": "integration-lead",
    "state": "Implemented — Pending Validation",
    "requirements": [
      "CI41-R1"
    ],
    "dependencies": [],
    "source": [
      ".foundation.json",
      "src/test/java/com/comcast/oscar/api/Tlv41ApiTest.java"
    ],
    "tests": [
      "src/test/java/com/comcast/oscar/api/Tlv41ApiTest.java",
      "src/test/java/com/comcast/oscar/netsnmp/NetSNMPResourceTest.java"
    ],
    "acceptance": "Demonstrate the cache property leak before fixing it; pass the class-level guard, alphabetical and reverse-alphabetical paired suites, full local QA and all eight hosted platforms with unchanged parameter/MIC regressions. Record patch publication and actual hosted evidence separately from local validation.",
    "evidence": [
      ".arc/evidence/ci41-local-recovery-2026-12-08.json"
    ],
    "historical_evidence": [],
    "reason": "Local recovery passed: the original alphabetical pair failed both NetSNMP cache assertions, the new class-level guard failed before cleanup, and alphabetical/reverse pairs now pass. Full repository gate passed: 848 Java cases (two existing benchmark skips), 59 quality tests, 16 release-helper tests, 26 Python units, 37 integrations (one optional private skip) and 18 Git-helper tests. Hosted patch recovery and publication remain pending."
  }
]
```

CI41 local reproduction: `./mvnw -q -Dsurefire.runOrder=alphabetical -Dtest=Tlv41ApiTest,NetSNMPResourceTest test` failed both independent cache assertions before cleanup. The new end-of-class guard also failed alone before cleanup. After per-test restoration, both alphabetical and reverse-alphabetical pairs pass (20 cases each); the full local gate and 18 Git-helper cases pass. Patch publication and all hosted targets remain pending.
