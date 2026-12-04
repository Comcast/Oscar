# Review, save and push a change

## Inspect before choosing files

From the target root inspect status, unstaged diff, staged diff and untracked paths.
Review moves as old/new pairs; ignored local files are not part of a fresh clone.
Check for nested repositories and credentials without printing sensitive values.
Separate unrelated changes rather than staging the entire tree by default.

## Commit message convention

PDE's baseline is one of Feature:, BugFix: or Documentation:, followed by a concise
imperative summary. Add detail lines and a Tests: line; maximum 60 characters per
message line. Report skipped/unavailable tests honestly. Example:

```text
Documentation: Define standalone desktop delivery rules
- Add OS installation and update acceptance checks
- Document required security and release gates
- Tests: Skills, links and helper tests pass
```

Review affected architecture/checklist/facts before the message. Do not edit them
just to say they were reviewed. Preparing a message is not committing it.

## PDE tools and current limitations

Use [git-save.sh](../../../tools/git/git-save.sh) as the save entrypoint.
The command takes --commit-msg MESSAGE, optionally followed by -- and individual
files/symlinks. Already-staged changes are always included, without an extra flag.
With no file list it commits only the existing index. Review that entire candidate
before supplying the command. Real directories remain rejected; discovery symlinks
are committed as entries without traversing their targets.

The helper runs the configured gate before staging selected files, verifies HEAD
and index stability, checks whitespace and rejects an empty commit. It does not
validate message grammar; the review owns that requirement. A failed commit can
leave the candidate staged for inspection. No reset or cleanup is automatic.

When validation runs, it observes the working tree. If a staged file has additional
unstaged edits, compare both versions: either explicitly select its reviewed final
version or validate the staged candidate in an isolated checkout before claiming
that version was tested. Do not silently absorb edits to resolve this distinction.

## Save helper acceptance requirements

A future implementation must demonstrate:

- Explicit-file saves include existing staged content and reject real directories.
- Saves commit only the reviewed index plus named files.
- A save with no file list preserves unstaged edits, including edits to the same file.
- Individual discovery symlinks are committed without traversing their targets.
- Gate failure or HEAD/index mutation prevents a commit; existing work remains.
- Empty candidates fail, and no save path pushes or tags.
- Message/path arguments are handled literally without eval or shell interpolation.

Use isolated temporary repositories and controlled gates for these tests. Do not
exercise them against a user's live remote. For actual commit-msg responses fill
in the real reviewed message, path and scope rather than copying syntax placeholders.

Use [git-push.sh](../../../tools/git/git-push.sh) only after a reviewed commit
and clean state. It fetches, checks ancestry and validates; it never commits.
A dirty-tree error is resolved by reviewing/saving intended changes, not resetting
or discarding work. A divergent remote requires reconciliation, not force-push.

Copy tools only with their shared lib.sh and project-specific .foundation.json.
The [tool map](../../../templates/tools/README.md) names all local dependencies.
Commit/push execution still needs the user's authorization; local tests of helpers
use disposable repositories and no live network remote.


[Skill](../SKILL.md)
