---
name: release-versioning
description: Plan version changes, release validation and recoverable tagging with a canonical version owner.
---

# Release Versioning

Identify the canonical version source and all derived package/lock/documentation versions. Synchronize and validate a complete candidate before tagging. Do not infer published wheels, packages or supported platforms from a tag alone.

Keep local validation, commit, annotated tag, push and publication explicit. Require a clean, validated candidate and known branch/remote; retry an existing release without blindly incrementing again. Do not move existing tags or rewrite published history. Reuse validation gates across CI/release while keeping packaging checks additional.

Generic version helpers support configured exact text replacements; structured manifests need project-specific adapters when this is insufficient. Never use broad version-string replacement. See the [release template](../../templates/project/release.md) and [helper guide](../pde-reference/git.md).

[Skill catalog](../README.md)

## Detailed lessons

For applicable changes, read [packaging and recovery](references/packaging-and-recovery.md).

## Tag identity and retries

Use [tag rules](references/tag-rules.md) for branch/tag ordering and failure recovery.
Use [GitHub CI/CD](../github-cicd/SKILL.md) for hosted security and publication gates.

## Standalone procedure

Read the [operational guide](references/procedure.md) for inputs, implementation
steps, examples, failure cases and acceptance checks. Required resources are in
PDE; no other repository is required or referenced by the procedure.

## Changeable guidance

When this task relies on external APIs, tooling, platform support or other changing
contracts, apply [knowledge-freshness](../knowledge-freshness/SKILL.md) and update
affected local guidance from verified official evidence as part of the task.
