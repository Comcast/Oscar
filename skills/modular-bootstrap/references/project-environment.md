# Namespaced development checkout roots

[Modular setup](../SKILL.md) · [Working helper](../../../tools/dev-scripts/environment/project_environment.py) · [Adoption template](../../../templates/tools/project-environment.md)

## Contract

Use a project-specific variable such as `WIDGET_PROJECT_ROOT`, never a shared
PROJECT_ROOT/PATH/HOME variable. Resolve the physical checkout from the installer's
own location, not from inherited variables or the caller's working directory.
This export is for human navigation: keep build/resource discovery independent
so fresh checkouts, CI and installed applications do not require shell setup.

## Operation

Copy the helper and its Apache-2.0 license locally into the adopted bundle.
Supply a lowercase project ID, a namespaced uppercase variable, and the resolved
checkout root containing install.sh. Wire an explicit `--register-env` action,
plus post-success development registration. The action requires Python 3.10+ and
POSIX Bash; do not hide Python installation in the environment-only path.
Normal development provisioning can provide Python before invoking the helper.

The helper defaults to apply and accepts `--check`, `--dry-run` or explicit
`--replace` when selecting a different checkout. It stores a safely quoted
export under the user's XDG configuration root in project-env/<project-id>.sh.
It adds only project-marked blocks in .bashrc and the active Bash login file,
respecting .bash_profile/.bash_login/.profile precedence. Preserve unrelated
bytes and permissions, create private backups before replacement and avoid
rewriting already-correct files. Reject redirected/foreign targets, conflicting
roots without explicit replacement, user-modified exports and ambiguous markers.

Check/dry-run do not create directories, logs, caches or backups. Parse the whole
registration before changing files. Writes are atomic per file, with original
content rechecked immediately before replacement; a later failure reports a
partial registration rather than claiming cross-file rollback. User config
inspection has a finite byte limit. Never evaluate existing exports as code.

An executed installer cannot export into its parent terminal. Print an explicit
source command for that terminal; new Bash sessions load marked startup blocks.
First-time installation starts inside the cloned checkout. Subsequent user
recipes use a quoted, guarded variable, for example:

```bash
cd "${WIDGET_PROJECT_ROOT:?Load the project environment first}"
```

## Acceptance

Use disposable HOME/XDG roots with real Bash processes: preview/check filesystem
invariance, repeated registration/no duplicate hooks, unchanged user text and
permissions, separate projects, conflicting/moved roots, spaces/quotes/shell
metacharacters, preferred login file and interactive/login startup. Exercise
installer dispatch without dependency setup and propagate failures. Use only
explicitly authorized actual-user registration after fixture checks. Keep that
host evidence separate from new-machine provisioning, builds and other shells.
