# Release asset allowlist

[Workflow templates](README.md)

| Exact asset pattern | OS/architecture | Consumer | Required dependency/alias | Size policy | Hash/signature owner | CI producer and verifier |
| --- | --- | --- | --- | --- | --- | --- |

List user installers and necessary updater/integrity files separately from internal
Actions logs, debug/support reports and intermediate inputs. Record an explicit
reason for each public or private-release download. Validate the actual final bytes,
missing/extra files, version and same-run identity. Never use a wildcard upload as
the inventory definition. Define complete versus explicitly allowed partial policy.
