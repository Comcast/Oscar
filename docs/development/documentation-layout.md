# Documentation layout record

This navigation record implements [GOV-A1](../architecture.md#gov-a1),
[GOV-R1](../wiki/Requirements.md#gov-r1) and [GOV-T1](checklist.md#gov-t1).
The original ARC remains authoritative. Paths below describe the 2026-12-04 move.

## Migration map

Inbound owners were inspected before moving. Relative links, literal tool paths
and skill references are repaired together; Git history retains the original paths.

| Original path | Destination | Responsibility / reason | Inbound owners |
| --- | --- | --- | --- |
| `docs/python.md` | [docs/user/python.md](../user/python.md) | User task/API guide | `README.md`, `THIRD_PARTY_NOTICES.md`, `docs/development/checklist.md`, `docs/development/python/report.md`, `docs/wiki/development.md`, `python/README.md`, `skills/documentation-layout/SKILL.md`, `tools/python/build_wheel.py`, `tools/quality/check_governance.py`, `tools/quality/test_governance.py` |
| `docs/minimum-configuration.md` | [docs/user/minimum-configuration.md](../user/minimum-configuration.md) | User task/API guide | `README.md`, `docs/architecture.md`, `docs/docsis-minimum-validation.md` |
| `docs/mic-verification.md` | [docs/user/mic-verification.md](../user/mic-verification.md) | User task/API guide | `README.md`, `docs/architecture.md`, `docs/minimum-configuration.md`, `docs/wiki/API-Overview.md`, `docs/wiki/CLI-Overview.md`, `docs/wiki/development.md` |
| `docs/text-export.md` | [docs/user/text-export.md](../user/text-export.md) | User task/API guide | `docs/api-roundtrip-tests.md`, `docs/architecture.md` |
| `docs/text-lint.md` | [docs/user/text-lint.md](../user/text-lint.md) | User task/API guide | `docs/architecture.md`, `examples/docsis/3.1/lint/README.md` |
| `docs/data-type-formats.md` | [docs/references/data-type-formats.md](../references/data-type-formats.md) | Technical contract/catalog reference | `docs/architecture.md`, `docs/wiki/API-Overview.md` |
| `docs/docsis-minimum-validation.md` | [docs/references/docsis-minimum-validation.md](../references/docsis-minimum-validation.md) | Technical contract/catalog reference | `docs/architecture.md`, `docs/minimum-configuration.md`, `docs/wiki/API-Overview.md`, `examples/docsis/3.1/minimum/README.md` |
| `docs/dpog-catalog.md` | [docs/references/dpog-catalog.md](../references/dpog-catalog.md) | Technical contract/catalog reference | `examples/dpog/1.0/README.md` |
| `docs/hex-dump.md` | [docs/references/hex-dump.md](../references/hex-dump.md) | Technical contract/catalog reference | `docs/api-roundtrip-tests.md` |
| `docs/snmp-value-export.md` | [docs/references/snmp-value-export.md](../references/snmp-value-export.md) | Technical contract/catalog reference | `README.md`, `docs/wiki/development.md` |
| `docs/tlv-registry-format.md` | [docs/references/tlv-registry-format.md](../references/tlv-registry-format.md) | Technical contract/catalog reference | `AGENTS.md`, `docs/architecture.md`, `skills/oscar-erouter-config-tlvs/references/oscar-workflow.md`, `skills/oscar-erouter-config-tlvs/references/tlv-notes.md`, `skills/oscar-opencable-config-tlv/references/oscar-workflow.md`, `skills/oscar-opencable-config-tlv/references/tlv-notes.md`, `skills/qa-hygiene/SKILL.md` |
| `docs/tlv-symbol-tables.md` | [docs/references/tlv-symbol-tables.md](../references/tlv-symbol-tables.md) | Technical contract/catalog reference | `docs/development/checklist.md`, `docs/wiki/TLV-Dictionary.md` |
| `docs/api-roundtrip-tests.md` | [docs/development/testing/api-roundtrip-tests.md](testing/api-roundtrip-tests.md) | Developer testing or verification procedure | `.foundation.json`, `docs/development/checklist.md`, `docs/development/python/report.md`, `docs/python.md`, `docs/text-export.md`, `docs/wiki/development.md`, `examples/packetcable/1.0/README.md`, `python/README.md`, `skills/documentation-layout/SKILL.md` |
| `docs/optimization-qa.md` | [docs/development/testing/optimization-qa.md](testing/optimization-qa.md) | Developer testing or verification procedure | `AGENTS.md`, `skills/qa-hygiene/SKILL.md` |
| `docs/opencable-verification.md` | [docs/development/testing/opencable-verification.md](testing/opencable-verification.md) | Developer testing or verification procedure | `docs/architecture.md`, `docs/wiki/CLI-Examples.md`, `skills/oscar-opencable-config-tlv/references/oscar-workflow.md`, `skills/oscar-opencable-config-tlv/references/source-map.md` |
| `docs/dpoe-registry-review.md` | [docs/development/reviews/dpoe-registry-review.md](reviews/dpoe-registry-review.md) | Historical audit; preserve findings and limits | `docs/wiki/DPoE-&-DPoG.md`, `examples/dpoe/2.0/README.md`, `examples/dpoe/2.0/lab-vlan1501-notes.md`, `skills/oscar-dpoe-20-config-tlvs/references/oscar-workflow.md` |
| `docs/qa-hygiene-audit.md` | [docs/development/reviews/qa-hygiene-audit.md](reviews/qa-hygiene-audit.md) | Historical audit; preserve findings and limits | `docs/architecture.md`, `docs/wiki/development.md` |
| `docs/git-save.md` | [docs/development/workflows/git-save.md](workflows/git-save.md) | Contributor workflow | `AGENTS.md` |
| `docs/wiki-publishing.md` | [docs/development/workflows/wiki-publishing.md](workflows/wiki-publishing.md) | Contributor workflow | `docs/wiki/development.md` |

| `docs/tlv-registry.schema.json` | [docs/references/tlv-registry.schema.json](../references/tlv-registry.schema.json) | Technical contract; colocate with its format guide after user location review | `AGENTS.md`, `docs/architecture.md`, `skills/qa-hygiene/SKILL.md`, embedded-service skill workflows, `EmbeddedServiceCatalogTest.java` |

## Retained owners and protected assets

| Location | Audience / responsibility | Constraint |
| --- | --- | --- |
| `docs/architecture.md`, `docs/wiki/Requirements.md`, `docs/development/checklist.md` | Canonical ARC | Keep paths, IDs, anchors, history and reverse links |
| `docs/wiki/*.md` | Installation, CLI/API introductions, examples and development entry points | Preserve page names for wiki export; link to focused guides |
| `docs/development/python/*.md` | Current JPype review plus historical subprocess design/report and validation | Keep dated evidence and supersession distinctions |
| `docs/development/docsis40-implementation.md`, `snmp-map-refresh/README.md` | Historical protocol/maintenance checkpoints | Preserve source editions, dates, counts and pending work |
| `docs/development/pde-adoption.md` | Governance adoption and provenance | Preserve staged legacy disposition |
| `docs/benchmarks/*` | Scientific/performance evidence and reproducible harnesses | Keep all files and bytes in place, including README and SHA256SUMS |
| `docs/references/tlv-registry.schema.json` | Machine-readable technical contract | Contents unchanged; test and all links follow the move |
| `docs/images/*`, `docs/references/desktop-delivery.md` | Existing assets and delivery reference | Retain paths |
| `skills/*`, discovery links, source manifests | Agent procedures and pinned source evidence | Keep local copies, discovery and source hashes valid |

## Content comparison

- Minimum configuration describes user finalization across families; the DOCSIS
  minimum-validation reference documents one reusable API. Keep both and cross-link.
- Registry format defines the common schema; symbol tables explain loading and
  catalog ownership. DPoG applicability and the dated DPoE audit contain separate
  source decisions. These are not duplicate schemas or competing requirements.
- Optimization QA describes measurement procedure; QA hygiene and DPoE reviews
  retain findings at their review checkpoints. OpenCable verification records
  automated checks and pending hardware acceptance, not a conformance certificate.
- Wiki pages remain introductions and route readers to detailed owners. No full
  guide is copied into the wiki. Publication still requires its separate workflow.

## Compatibility and remaining debt

Guide headings/anchors remain unchanged; repository links now use their new paths.
External bookmarks to former root guides need updating; Git history preserves
those versions. Dated findings are preserved, not revalidated by this reorganization.
Historical DPoE/QA findings, pending OpenCable hardware acceptance, staged legacy
ARC coverage and hosted platform/release acceptance remain separate work.
