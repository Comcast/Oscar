# OSCAR documentation

Start with the [installation guide](wiki/Installation.md),
[CLI overview](wiki/CLI-Overview.md) or [Python API](user/python.md).
The [wiki home](wiki/Home.md) introduces the main workflows; focused guides
below own the detailed behavior and contracts.

| Audience | Start here | Contents |
| --- | --- | --- |
| Users and API callers | [User guides](user/README.md) | Python, minimum configurations, MICs, text export and lint |
| Integrators and catalog maintainers | [Technical references](references/README.md) | TLV format, symbol tables, datatype/SNMP contracts and applicability |
| Contributors | [Development records](development/README.md) | Setup, testing, workflows, reviews and acceptance evidence |
| Performance reviewers | [Benchmark archives](#benchmark-archives) | Reproducible measurements and their limitations |

## Canonical project records

[Architecture](architecture.md), [requirements](wiki/Requirements.md) and
[delivery checklist](development/checklist.md) retain their original locations.
Feature reports and historical audits support these authorities; the checklist
owns current delivery status.

## Benchmark archives

- [Python JPype migration](benchmarks/python-jpype/README.md)
- [Bulk CLI and ZIP](benchmarks/bulk-cli/README.md)
- [JDK ZIP utility](benchmarks/jdk-zip/README.md)
- [Hex display](benchmarks/hex-dump/README.md)
- [Byte-array conversion](benchmarks/byte-array-to-integer/README.md)
- [Line-ending conversion](benchmarks/dos-to-unix/README.md)

Raw samples, harnesses, hashes and source evidence stay with their existing owners.
See the [layout and migration record](development/documentation-layout.md) for
the organization rules, preserved historical distinctions and remaining debt.
