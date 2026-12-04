# Local tool and template map

[Templates](../README.md) · [Adoption](../../docs/adoption.md)

Every operational skill uses PDE-owned resources. Future repositories adopt these
resources explicitly; instructions must not depend on an unrelated checkout.

| Need | Available in PDE | Status / adoption responsibility |
| --- | --- | --- |
| Save/push/tag | [Git helpers](../../dev-scripts/git/) and [usage](../../docs/git.md) | Working helpers; copy lib.sh too, configure target gate; save supports individual symlinks and existing staged content automatically |
| Version synchronization | [version.py](../../dev-scripts/git/version.py), [configuration example](../project/foundation.json) | Working exact-pattern helper; structured formats may need an adapter |
| Developer Ubuntu setup | [install.sh](../../install.sh), [bootstrap modules](../../dev-scripts/bootstrap/) | Working bounded support scope; does not install an application package |
| Consumer development installer | [Development setup contract](development-setup.md) | Generic nonexecuting template: explicit intent, read-only probes, pinned local tools and isolated regression cases |
| PDE validation | [all.sh](../../dev-scripts/validation/all.sh), [static checks](../../dev-scripts/validation/check.py) | Working PDE checks, not an automatic language-test runner for another app |
| Standalone skill resources | [portability check](../../dev-scripts/validation/portability.py) | Working local-resource/discovery check |
| Target build/test entrypoint | [Validation contract](validation.md), [starter gate](../workflows/validate.sh) | Template: replace PDE commands with target-owned checks |
| DEB/MSI/DMG staging/build/verification | [Packaging contract](packaging.md) | Design template; no production packager is supplied |
| App update/check/install/restart | [Updater contract](updater.md) | Design template; no production updater is supplied |
| GitHub branch/security/release graph | [Pipeline blueprint](../workflows/pipeline-blueprint.md) | Nonexecuting design template; bind actual commands/actions before adoption |
| Badges | [Badge patterns](../project/badges.md) | Examples; replace identity and point at real evidence |

Keep tooling modular and resolve paths from the target checkout. Do not symlink a
consumer to PDE's absolute location. Record copied file versions and local changes;
refresh through explicit review rather than running an external mutable script.

- [AI provider adapter](ai-provider-adapter.md): design template for provider-specific
  transport and shared UI lifecycle; no production client is supplied.

- [SSH setup module](../../dev-scripts/bootstrap/lib/ssh-key.sh): working Ubuntu
  bootstrap component, with existing-key preservation and explicit consent.

- [Namespaced checkout environment](project-environment.md): working standalone
  [helper](../../dev-scripts/environment/project_environment.py) and scoped
  [Apache-2.0 license](../../dev-scripts/environment/LICENSE), explicit installer
  action, backed-up startup blocks and read-only inspection.

## Foundational ARC governance

[Canonical records, initialization, lifecycle gates and agent ownership](../../skills/development-workflow/references/arc-governance.md)
extend the existing development-workflow skill. One project owns one ARC;
accepted history and actual validation evidence remain traceable.

## Hello World development-flow examples

[Four language programs, three Python wrappers and individual ARC records](../../examples/hello-world/README.md)
show planning, implementation, tests and captured acceptance with runnable code.
