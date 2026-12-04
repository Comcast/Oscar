# Shared CI and release blueprint

[Workflow templates](README.md) · [Tool contracts](../tools/README.md)

This is a nonexecuting blueprint. Select current reviewed action pins and runners,
implement the referenced commands, and configure repository permissions/required
checks before turning it into live YAML. No application packaging scripts are
provided by PDE. These abstract jobs explain ordering rather than fake success.

## CI entrypoint

```text
events: default-branch push, PR, manual, workflow_call(release=false)
permissions: contents read by default
preflight: version + tooling + formatter/linter
core: needs preflight; unit/integration/feature-mode checks
security: dependency inventories/audits + secret/data hygiene
codeql: configured languages/build modes + upload + explicit alert policy
native: needs preflight; declared OS/arch matrix; preserve all failures
required: needs every mandatory job; runs even after failure;
          success only if each required result is success
```

The aggregate must not interpret skipped/canceled as success. Conditional optional
jobs need an explicit eligibility rule separate from mandatory jobs. Include each
independent lockfile and every advertised native target in the matrix inventory.

## Release entrypoint

```text
event: push tag matching routing pattern v* (exact syntax checked next)
identity: exact version/tag/commit + allowed ancestry + collision policy
validate: call shared CI at tagged revision with release=true
package: target-specific build/stage/sign/verify and installed lifecycle
collect: require matching run/commit/version/target and exact asset set
publish: needs identity + validation + package + collection success;
         contents write only here; immutable final release bytes
```

A project may perform package/lifecycle inside shared CI's release branch instead
of a separate package job; keep a single implementation of each gate. Choose
release concurrency that does not cancel partial publication. Do not rely on
branch path filters as a reason to skip required tag/security validation.

## Concrete aggregate condition pattern

For a chosen job list, the validation job's body must fail if any required result
is not success. Pass expressions through environment variables, then compare quoted
values rather than interpolating untrusted context into shell commands. Example
logic for three declared jobs:

```bash
for result in "$CORE_RESULT" "$SECURITY_RESULT" "$NATIVE_RESULT"; do
    test "$result" = success || exit 1
done
```

This is only an aggregate pattern; it does not configure CodeQL or native jobs.
Add every required result, including CodeQL, signing and package checks where
applicable. An always-running body with no comparisons can produce false success.

## Artifact acceptance examples

Reject a Windows package bearing the correct version but built from another
commit; a matrix row with no artifact; an unlisted extra archive; a checksum file
that omits an installer; and signed bytes whose hash was measured before signing.
Record the exact [asset allowlist](release-assets.md) and [pipeline matrix](pipeline-matrix.md).
