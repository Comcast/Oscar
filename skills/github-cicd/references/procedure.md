# Implement branch CI and tag CD

## Repository-owned commands

Start from [pipeline blueprint](../../../templates/workflows/pipeline-blueprint.md),
[pipeline matrix](../../../templates/workflows/pipeline-matrix.md) and the
[validation contract](../../../templates/tools/validation.md). These are design
examples, not live workflows. Replace declared command contracts with implemented
repository scripts before installing workflow YAML. Never make placeholder steps
print success to satisfy a release gate.

## Event and job graph

CI accepts pushes to the actual master/main branch, pull requests and explicit
manual runs. Include merge-queue events if the project uses them. Optional schedules
refresh security/advisory evidence. Release accepts version tags and validates exact
syntax, canonical committed version and allowed branch ancestry before downstream
jobs. Manual release dispatch must still identify and verify a tag.

```text
PR / branch push -> preflight -> unit/integration/native checks
                              -> CodeQL and dependency/security checks
                              -> required-result aggregate
version tag -> identity -> shared CI -> native package/lifecycle/signing
                                    -> exact asset collection -> publish
```

Choose where package jobs run without duplicating validation: a release parameter
can enable additional packaging in a reusable workflow. All required security and
native results must reach the aggregate. A skipped dependency, canceled target or
failed analysis cannot be hidden behind a green reporting job. If an always-running
aggregate executes, it explicitly tests needs.<job>.result for each required job.

## Security inventory and permissions

List each language, build/extraction mode, independently resolved lockfile and
security tool. CodeQL covers configured supported languages, not every file by
magic; private feature availability and language support must be checked during
adoption. Define severity policy separately from successful analysis/upload.
Audit transitive dependencies for each lock, scan secrets/curated data and validate
workflow/shell/configuration. Preserve findings and review any scoped exceptions
with rationale/owner/expiry; do not suppress a new advisory just to ship.

Default to read-only contents. Give analysis only required reporting permission,
and publication/signing jobs only their required secrets/permissions. Never expose
those secrets to untrusted PR code or combine privileged events with an untrusted
checkout. Pin/review actions and native tool downloads under the project's policy.
Record actual permissions, branch protections and required check names; workflow
file presence alone does not configure repository settings.

## Build, artifacts and cache

For standalone delivery, establish the
[single-checkout source closure](repository-independence.md) before relying on
build caches. Every supported consumer must resolve its application code without
another project repository, source-access credential or sibling checkout.

Specify OS, architecture, compiler, SDK, locks and build-profile fingerprints.
Fail-fast false can preserve independent platform reports; it must not weaken
release eligibility. Cache dependencies, not stale final app outputs. Verify any
cross-run dependency archive and exclude workspace/test binaries. Release artifacts
must match the current run/commit/target or an explicitly verified reuse contract.

Use deterministic artifact names and manifests. Collect by exact expected targets;
reject missing, duplicate, extra and wrong-version files. Recompute hashes after
final signing/packaging. Native installed checks operate on the packaged bytes.
Do not rebuild a different package to make a compatibility target pass unnoticed.

## Publication and failure

The final publish job requires complete aggregate success and exact assets. Limit
its write permission to that job; use intended deployment environments if configured.
Serialize release operations per tag and avoid canceling partially completed publish
runs. A successful branch CI is not permission to publish and a tag alone is not
a release. Private repositories require a designed download/auth route for users;
never embed a maintainer token in the desktop updater.

Partial prereleases are opt-in product policy only: global security passes, every
included platform passes its own native gates, absent platforms are listed, overall
CI remains failed, and stable discovery excludes it. If a workflow fix is required,
make a new commit/tag; rerunning old history uses its old workflow.

## Review cases

Simulate skipped CodeQL, missing audit lock, one canceled target, wrong-commit
artifact, duplicate installer, hash mismatch, concurrent release attempt and retry
after partial upload. Verify no stable publication in each invalid case. Use
[minimal assets](minimal-assets.md) and [tag rules](../../release-versioning/references/tag-rules.md).
Do not claim hosted success from YAML or local tests alone.


[Skill](../SKILL.md)
