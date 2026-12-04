# Application updater module contract

[Tool map](README.md) · [Lifecycle review](../project/update-lifecycle.md)

Suggested owners: release client, eligibility selector, candidate model, bounded
downloader, package verifier, accepted-state recovery, native installer bridge,
normal-user restart coordinator and UI status adapter. No provider-specific or
OS-specific helper is implemented by this template.

Operations (conceptual, not runnable commands):

- check(context) -> current / eligible candidate / unsupported / safe error.
- prepare(candidate, accepted state) -> frozen plan + recovery reference.
- download(plan, cancel) -> private staged bytes + measured identity.
- verify(plan, bytes) -> verified package set or rejection.
- handoff(verified plan) -> native progress / partial failure / restart pending.
- confirm_restore(recovery ID) -> cleanup owned recovery data.

Each operation names privilege, timeout, limits, generation IDs and cancellation
boundary. Only the native installation bridge may request package-operation
privilege. It independently verifies the caller's input; UI validation is not its
trust boundary. Status never exposes tokens, document contents or raw private errors.

Failure fixtures: stale plan, redirect violation, wrong size/hash/package/architecture,
symlink staging, missing dependency, user denies authentication, installer partial
failure, original app won't close, restart fails, restore rejects schema. Keep the
old accepted state and a documented recovery route where the native flow permits it.
