# Project environment registration adoption

[Procedure](../../skills/modular-bootstrap/references/project-environment.md) · [Helper](../../dev-scripts/environment/project_environment.py) · [Helper license](../../dev-scripts/environment/LICENSE)

Choose a lowercase project identifier, namespaced variable, local helper/test
owners and documented Bash/platform scope. Copy the complete helper/license
closure into the consumer; it must not call another checkout. Existing installers
remain dispatchers and retain their dependency/build policies.

An internal invocation after deriving the actual root is:

```bash
python3 -B tools/development/project_environment.py \
  --project-id widget --variable WIDGET_PROJECT_ROOT --root "$project_directory"
```

The public installer action is `./install.sh --register-env`; support read-only
check/dry-run and explicit replacement through that action. Successful development
setup invokes registration once after prerequisites/setup succeed. Do not mix it
into application-package installation. Print changed destinations and the source
command; document which startup files are touched, private backups, repeat/conflict
behavior and removal of only that project's marked blocks.

Acceptance belongs to the target's own fixture and installer tests; helper tests
alone do not prove the consumer dispatcher or supported provisioning platforms.
