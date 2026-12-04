# Prepare a recoverable release candidate

## Inputs

Identify canonical version, all derived manifests/locks/docs, intended branch,
remote, tag convention and deliverable set. Record existing local/remote tag and
release state before mutation. A filename, branch name or badge is not the version owner.

## Candidate sequence

1. Review source scope and clean/commit it according to the project's release helper.
2. Bump the canonical version once, reset lower components for major/minor, and
   synchronize derived fields through named owners. Validate all replacements
   before writing. Inspect the complete candidate.
3. Run required local gates and generated-document checks; commit only the intended
   release candidate. Confirm HEAD version equals the expected tag.
4. Create the annotated tag, then push exact intended refs only when authorized.
5. Hosted checks run at that immutable revision; publish only verified deliverables.

PDE's [version.py](../../../tools/release/release.py) supports check and local
patch/minor/major candidates with exact configured patterns. It does not understand
all lockfile/manifests or promise a transactional recovery from host power loss.
Use [foundation.json](../../../templates/project/foundation.json) as the configuration
example, adapting targets and a real gate. [git-tag.sh](../../../tools/git/update-tag.sh)
creates a local annotated tag; it does not publish it.

## Recovery walkthrough

If validation fails before commit, preserve and inspect the candidate. If upload
fails after the tag exists, compare the exact commit/version and resume that release
state; another bump would create unnecessary identity. If published bytes must
change, create a new reviewed version. Never move a published tag to pull in a
workflow fix. Read [tag rules](tag-rules.md) and use the
[release checklist](../../../templates/project/release.md).


[Skill](../SKILL.md)

## Package acceptance

For a complete desktop distribution, inspect and execute bundled tools and
check their manuals. Verify a clean desktop-only install without a separately
downloaded CLI package, a CLI-only install without the desktop, coexistence,
independent removal and an upgrade preserving the independent CLI. Reconcile
copy/paste install commands and updater asset requirements with that contract.
Record native lifecycle evidence separately from synthetic archive inspection.
