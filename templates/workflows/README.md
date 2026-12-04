# Validation workflow template

[Templates](../README.md)

Use [validate.sh](validate.sh) as a repository-owned gate. Replace the foundation
commands with the target's meaningful checks. Local push and hosted CI should call
the same gate; packaging adds checks rather than replacing them. Never put a push,
installer or publication command inside validation. Select and verify hosted
runner/action versions when adopting CI; no hosted execution is implied here.

- [CI/CD pipeline matrix](pipeline-matrix.md)
- [Release asset allowlist](release-assets.md)

- [Shared CI/release implementation blueprint](pipeline-blueprint.md)
