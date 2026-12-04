# Desktop delivery decisions and official references

[Reference index](README.md) · [Skills](../../skills/README.md)

Share branch and release validation, check canonical tag/version agreement, and
make updater capability conditional on the installed package and verified OS path.
Use an explicit installer matrix, same-run artifact selection, required security
gates and evidence-backed target badges without duplicating equivalent badges.

Minimum release assets means the minimum required by actual consumers. A product
may need desktop packages, CLI archives, language bindings, hashes or updater
metadata. Do not remove a required output based on an outdated desktop-only plan.
Draft-upload replacement is not permission to overwrite published artifacts.
Partial prereleases require explicit product policy and cannot masquerade as a
complete stable release. Verify native lifecycle separately from packaging checks.

Use accessible Update and About actions. Direct install and an informational
About-first route are different interaction designs; choose based on supported
updater capability and make the action clear. Theme colors, timings and platform
support are product policies, not universal OS requirements.

## Official references

Checked 2026-11-19; verify again when selecting action/tool versions or platform APIs.

- GitHub [reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows): shared workflow_call jobs and explicit inputs/secrets.
- GitHub [token permissions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/automatic-token-authentication): grant minimum required job permissions.
- GitHub [workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows): branch/tag event behavior; configure triggers for the chosen graph.
- GitHub [CodeQL configuration](https://docs.github.com/en/code-security/reference/code-scanning/workflow-configuration-options): languages, build behavior, scan triggers and alert-policy configuration.
- Microsoft [major upgrades](https://learn.microsoft.com/en-us/windows/win32/msi/major-upgrades) and [UpgradeCode](https://learn.microsoft.com/en-us/windows/win32/msi/using-an-upgradecode): distinguish MSI product changes and product-family identity.
- Apple [distribution](https://developer.apple.com/macos/distribution) and [notarization](https://developer.apple.com/documentation/Security/notarizing-macos-software-before-distribution): distinguish Developer ID/notarization from local integrity signing.
- Debian [package files](https://www.debian.org/doc/debian-policy/ch-files.html): file ownership/configuration lifecycle; consult current policy for the selected package format.

Generic policy decisions (minimal assets, layout, immutable publication and review
records) are PDE recommendations, not mandates attributed
to these platform documents. No provider or signing credentials were inspected.
