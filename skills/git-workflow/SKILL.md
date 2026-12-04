---
name: git-workflow
description: Review and save explicit changes, validate outgoing commits and push without implicit commits.
---

# Git Workflow

Inspect tracked, staged and untracked scope before preparing messages. Prefer commands unless execution is explicitly authorized. Read the target helper before using it: names do not guarantee identical behavior across projects.

Use separate save and push operations. Stage explicit reviewed paths; do not sweep unrelated files or nested repositories into a commit. Push requires clean state, known destination, ancestry checks and the project's validation gate. Never treat tests as permission to publish or force-push. Explain skipped validation.

The foundation helpers and exact syntax are documented in [Git and versions](../pde-reference/git.md). Verify all outgoing changes, not only the final diff; a revert does not prove intervening commits were documentation-only.

[Skill catalog](../README.md)

## Message and gate lessons

PDE's baseline commit convention uses Feature:, BugFix: or
Documentation: followed by a concise summary, detail lines and a Tests: line;
keep each line at most 60 characters. This is a documented convention, not an
implemented validator in PDE's current git-save helper. Target-project conventions
can override it. Never describe a prepared message or command as executed.

A documentation-only shortcut must classify every outgoing commit, including
rename/merge paths, rather than only the net diff; reverted code still traverses
history. Unknown classification or inspection failure requires the full gate.
Test omission must be explicit and retain other applicable guards. PDE currently
runs its full configured gate and has no docs-only/test-skip mode.

Review architecture, checklist and validation evidence for the complete pending
scope before drafting a message. Do not modify those documents merely to record
that a review occurred.

## Branch versus release

Branch pushes use [CI/CD](../github-cicd/SKILL.md); release identity and retry
follow [tag rules](../release-versioning/references/tag-rules.md). A request for
a commit message does not authorize tagging or publication.

## Standalone procedure

Read the [operational guide](references/procedure.md) for inputs, implementation
steps, examples, failure cases and acceptance checks. Required resources are in
PDE; no other repository is required or referenced by the procedure.

## Changeable guidance

When this task relies on external APIs, tooling, platform support or other changing
contracts, apply [knowledge-freshness](../knowledge-freshness/SKILL.md) and update
affected local guidance from verified official evidence as part of the task.

When changes originate outside the current reviewed session, apply
[external-change-review](../external-change-review/SKILL.md) before adoption or handoff.

## Required commit-msg behavior

These requirements apply in future repositories adopting this workflow:

- GIT-01: Treat `commit-msg` as a request for a concrete save-helper command,
  not execution. Inspect the actual target checkout/helper and its supported modes.
- GIT-02: Review tracked, staged, unstaged and untracked scope, including deletions,
  renames and symlinks. Inspect unfamiliar changes with external-change-review.
- GIT-03: Review requirements, architecture, checklist and validation evidence;
  reconcile material gaps before describing work as complete.
- GIT-04: Supply the real repository path, reviewed message and explicit file scope.
  Never return placeholder paths/messages for an actual commit-msg request.
- GIT-05: Preserve the existing index and unrelated work. Include reviewed staged
  content automatically; no staged-content opt-in flag is required. Never recommend
  clearing the index merely to satisfy the helper. State what the resulting commit includes.
- GIT-06: Use the target save helper as the canonical entrypoint, including for
  symlinks and staged changes. If it lacks a required capability, explain the gap
  and make an authorized focused improvement; do not invent flags or silently
  replace it with raw git add/commit commands.
- GIT-07: Require the configured validation gate, index/HEAD stability guards,
  whitespace checking and a nonempty candidate before committing. Failures stop
  the operation without discarding changes. Report validation limits honestly.
- GIT-08: Use the agreed message grammar and line limit. Describe the entire
  candidate, including previously staged work, not only the latest edit.
- GIT-09: Save never implies push, tagging, publication, force operations or a
  version bump. Report prepared commands separately from executed operations.

Adopt the [helper contract and acceptance checks](references/procedure.md) with
local tools and validation configuration; no external project checkout is needed.
