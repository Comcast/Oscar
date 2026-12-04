---
name: github-cicd
description: Design GitHub branch CI, security gates and release-tag CD with verified native artifacts, immutable identity and standalone application source checks.
---

# Github Cicd

## Branch and tag graph

Prefer a clear Master/CI entrypoint for pushes to the actual default branch
(master or main), pull requests and explicit manual validation. A Release
entrypoint handles version tags and calls the same reusable validation graph.
Use workflow_call for shared jobs rather than copying shell bodies; builders and
verifiers stay in repository scripts. Add schedules for refreshed advisory checks
when appropriate. Runner/action versions and language support must be verified
when adopting the skill, not copied from historical source examples.

A branch push validates code; it does not imply version bump or publication.
A v* trigger is only routing: validate exact tag syntax, committed canonical
version, allowed branch ancestry and immutable commit identity before packaging.
Run release validation on that tagged revision. Local checks never replace hosted
required checks. See [tag rules](../release-versioning/references/tag-rules.md).

## Security and required results

Inventory implementation languages, build modes and every independent dependency
lock, including UI/adapters. Configure CodeQL for supported languages and actual
build paths. Verify private-repository feature entitlement before promising it;
unavailable analysis is a documented gap, not a successful check. Distinguish a
successful analysis/upload job from an alert-free result; define severity/merge/
release policy explicitly. Use ecosystem audits (for example Cargo, Python or
Maven tools) for applicable locks, plus secret and fixture hygiene and workflow/
shell checks. CodeQL does not replace dependency or secret scanning.

Never silently suppress advisories or skip targets to obtain a release. Any
accepted exception needs an explicit reviewed scope, reason, owner and expiry.
Do not leak findings with private payloads into logs/artifacts. Keep untrusted PR
code away from signing/publishing secrets; use least-privilege job permissions,
reviewed action references and explicit secret flow. Do not combine privileged
pull_request_target execution with untrusted checkout. Inspect the current
[official guidance](../../docs/references/desktop-delivery.md#official-references).

## Native delivery and publication

Use a declared target matrix with independent failures visible. An aggregate gate
must inspect every required job result, including failure, cancellation and skip;
an always-running reporting job is not automatically success. Do not let continue-on-error or a missing artifact quietly satisfy publication. Signing, package
inventory, hashes and native lifecycle checks apply to the actual deliverable bytes.

Transfer artifacts by exact run/commit/target identity, with an explicit manifest.
Reject absent, duplicate, unexpected or stale artifacts and mismatched versions.
Never use an artifact from another run merely because its filename matches.
Cache dependencies by platform/architecture/toolchain/SDK/lock fingerprint; caches
are not release evidence. Reverify any deliberately reused release dependency.

For a project requiring standalone delivery, apply the
[single-checkout source contract](references/repository-independence.md).
Setup, builds, tests, packaging and runtime must work without another project
repository, sibling checkout, source-access credential or warm Git source cache.
Normal locked registry packages and pinned development tools remain supported.

Publish only after required gates, with write permissions limited to the publishing
job. Keep release concurrency from canceling a partially completed publication;
branch validation may cancel superseded work. Complete stable releases are the
default. Partial prereleases require explicit product policy, global security
success, per-included-platform lifecycle success, honest missing-target notes,
failed overall status and exclusion from stable updater discovery.

Use the [minimal asset policy](references/minimal-assets.md) and
[pipeline matrix](../../templates/workflows/pipeline-matrix.md). This skill adds no
live workflows, credentials, signing or publication authorization to PDE.

[Catalog](../README.md) · [Source primer](../../docs/references/desktop-delivery.md)

## Standalone procedure

Read the [operational guide](references/procedure.md) for inputs, implementation
steps, examples, failure cases and acceptance checks. Required resources are in
PDE; no other repository is required or referenced by the procedure.

## Changeable guidance

When this task relies on external APIs, tooling, platform support or other changing
contracts, apply [knowledge-freshness](../knowledge-freshness/SKILL.md) and update
affected local guidance from verified official evidence as part of the task.
