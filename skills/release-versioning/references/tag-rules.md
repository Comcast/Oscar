# Git tag and release identity rules

[Version skill](../SKILL.md) · [CI/CD](../../github-cicd/SKILL.md)

1. Inspect clean branch state, remote ancestry and the canonical version. Resolve
   the actual default/release branch; do not assume master in a main repository.
2. Bump/synchronize the candidate explicitly and validate all derived files. Commit
   source changes separately from release-only metadata when the helper requires it.
3. Create an annotated vMAJOR.MINOR.PATCH tag at the exact validated commit under
   this baseline convention. Check local and remote collisions first. Signing is
   a separately configured policy; annotated does not mean cryptographically signed.
4. Push only the intended branch and tag. Use atomic ref push when the selected
   workflow supports it. Never force-push, move a published tag or push all tags.
5. Hosted release validates tag syntax/version/ancestry and reruns required checks
   on the tagged revision before exposing artifacts. A tag is not a release asset.

## Retry states

| State | Action |
| --- | --- |
| Uncommitted version candidate | Inspect exact file scope; resume only if the helper verifies it; do not bump again blindly |
| Local commit/tag, remote absent | Revalidate exact object/version and retry the intended refs |
| Remote tag exists at same commit, publication incomplete | Inspect run and asset state; retry permitted missing work without replacing published bytes |
| Tag name points to another commit | Stop and resolve identity; do not overwrite it |
| Published release needs changed bytes/code/workflow | Make a new reviewed commit/version/tag |

Rerunning a historical workflow does not pick up later workflow edits. Preserve
failure evidence, distinguish draft staging from immutable published assets, and
verify final size/hash metadata when publication is authorized. No --force flag
may bypass dirty-tree, tag identity or validation guards. PDE currently provides
separate local bump/tag/push helpers; this reference does not add combined modes.
