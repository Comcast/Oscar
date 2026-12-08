# OSCAR development

The original canonical records are [architecture](../architecture.md),
[requirements](../wiki/Requirements.md) and [delivery checklist](checklist.md).
Historical protocol implementation and test evidence retains its original meaning.
The checkpoints below were consolidated from the former root development/ folder.
New feature designs and validation reports are subordinate to that ARC.

## Setup and contributor workflows

- [Development setup, builds, tests and releases](../wiki/development.md)
- [Save repository changes](workflows/git-save.md)
- [Preview and publish the separate GitHub wiki](workflows/wiki-publishing.md)
- [Documentation layout and migration record](documentation-layout.md)
- [PDE adoption and local standards](pde-adoption.md)

## Current protocol features

- [Integer frequency codecs, TLV 41 and read-only QA](frequency-integers.md)
- [Historical TLV 41 design and ordered-instance findings](tlv41/design.md)

## Testing and verification

- [Java/Python API round-trip methodology](testing/api-roundtrip-tests.md)
- [Optimization QA and measurement procedure](testing/optimization-qa.md)
- [OpenCable verification and pending hardware acceptance](testing/opencable-verification.md)
- [Performance evidence](../README.md#benchmark-archives)

## Current Python integration

- [Binary-first public and opt-in private fixture validation](python/binary-first.md)

- [Python standards, native QA and adoption scope](python/standards.md)

- [Current Python JPype migration and acceptance](python/jpype-review.md)
- [Python performance measurements](../benchmarks/python-jpype/README.md)
- [Python validation](python/validation.md)

## Reviews and historical records

- [Historical subprocess design and coverage mapping](python/design.md)
- [Historical subprocess delivery report](python/report.md)
- [DPoE registry review](reviews/dpoe-registry-review.md), dated source audit
- [QA hygiene audit](reviews/qa-hygiene-audit.md), recorded fixes and remaining debt

- [DOCSIS 4.0 historical implementation checkpoint](docsis40-implementation.md)
- [SNMP map refresh checkpoint and remaining work](snmp-map-refresh/README.md)

These checkpoints contain unique scope decisions, source references and executed
evidence; they are not duplicate copies of the current architecture, registry
format or resource maintenance guide. Preserve their historical dates and counts.
Untracked legacy registry migration prototypes/audit are archived byte-identically
under ignored local/development/tlv-registry/. They are historical artifacts, not
maintained exporters; do not execute them against current catalogs.

Return to [all documentation](../README.md) or the [wiki](../wiki/Home.md).
