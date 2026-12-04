# Git and version control

[Home](../README.md#git-and-version-control)

## Contents

- [Save](#save)
- [Push](#push)
- [Versions](#versions)
- [Tags and release strategy](#tags-and-release-strategy)
- [Adopting helpers](#adopting-helpers)

## Save

Review status, diff, staged diff and intended untracked files first. The helper
commits the existing staged candidate plus any individual files/symlinks explicitly
listed after --. No extra flag is needed for staged changes. With no file list,
it saves staged changes only. It rejects real directories and never automatically
stages unrelated unstaged or untracked files. It runs the configured validation
gate, verifies HEAD/index stability, checks whitespace and rejects empty commits.
It never pushes. If commit/check fails after staging, the staged candidate remains
for review; nothing is automatically reset.

```bash
cd /path/to/PersonalDevelopmentEnviroment && dev-scripts/git/git-save.sh --commit-msg "Documentation: Improve setup guide" -- docs/installation.md
```

A commit-msg request returns a concrete git-save.sh command for the reviewed
candidate, with real paths and message; never a placeholder example.
Commit messages should describe behavior and validation. Do not run this example
unless those changes are reviewed and ready. The migration itself requires a
separate explicit file-scope review; do not use git add -A blindly.

## Push

```bash
cd /path/to/PersonalDevelopmentEnviroment && dev-scripts/git/git-push.sh --remote origin
```

Requires a clean attached branch and configured remote. Fetches remote state,
rejects ahead/diverged ancestry, validates, rechecks HEAD/branch/cleanliness and
pushes that branch. Supports an initial branch push. Never commits, tags,
force-pushes, publishes packages or silently skips tests. Remote changes after
validation are protected by Git's ordinary non-force push rejection.

## Versions

VERSION owns this repository's major.minor.patch number. A bump only edits the
candidate; it does not commit or tag. Start from a reviewed tree to keep scope clear.

```bash
cd /path/to/PersonalDevelopmentEnviroment && python3 dev-scripts/git/version.py --check
cd /path/to/PersonalDevelopmentEnviroment && python3 dev-scripts/git/version.py --bump patch --dry-run
cd /path/to/PersonalDevelopmentEnviroment && python3 dev-scripts/git/version.py --bump minor
```

.foundation.json declares version_file and optional version_targets, each with
path and an exact pattern containing one `{version}`. For example, a package
version line can be represented as `version = "{version}"`. Each pattern must
match exactly once. All files are checked before writing; ordinary failures
restore original bytes. Abrupt interruption still requires reviewing the files.
Structured multi-package formats may need a dedicated project adapter.

## Tags and release strategy

Commit the reviewed, validated candidate first. Then explicitly create a local
annotated tag; an existing tag is an error rather than an invitation to bump again.

```bash
cd /path/to/PersonalDevelopmentEnviroment && dev-scripts/git/git-tag.sh --create
```

Tags are not pushed automatically. This private foundation has no publication
pipeline. Follow the [release checklist](../../templates/project/release.md) when
adapting these practices to application packages. Record package/install/hosted
verification separately; a tag alone proves none of them.

## Adopting helpers

Copy the whole dev-scripts/git directory and configure .foundation.json with a
nonempty validation argument array. Commands are executed without shell eval;
configuration is trusted project-owned code and must be reviewed. Run the helper
from the target repository root. Never point its gate at publication or installation.
Helpers do not install global aliases, hooks or modify Git identity.
