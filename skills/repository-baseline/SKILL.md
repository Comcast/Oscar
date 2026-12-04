---
name: repository-baseline
description: Start or review a repository README, basic badges, development records and discoverable project navigation.
---

# Repository Baseline

## New repository baseline

Start with purpose, intended users, supported scope and current maturity. README
should link a table of contents, installation/quick start, examples, user guides,
development setup, Architecture → Requirements → Developer checklist, tests, release policy,
software facts and contribution instructions. Separate user installation from
building source. Identify version ownership and actual license/usage terms; being
private does not select a license. Do not invent one.

Keep canonical skills and relative discovery links, ignore generated/local data,
and link architecture/feature records from a maintained index. Existing projects
retain working conventions; adopt missing pieces without wholesale restructuring.
Use [README starter](../../templates/project/readme-starter.md).

## Logo presentation

When a project supplies a logo, place it prominently above the title with rounded
outer corners, descriptive alternative text and preserved proportions. This is
the standard README presentation; explicit brand or project constraints override
it. Keep original artwork and create separate presentation assets where needed.
Use light/dark variants with a fallback when available. Read the
[logo procedure](references/procedure.md#rounded-logo-presentation) for an SVG
clipping example, asset-preservation rules and visual acceptance checks.

## Basic badges with honest meanings

| Badge | Source of truth / when to show |
| --- | --- |
| Status | Documented planned/development/stable maturity |
| Version | Canonical version for source; distinguish from latest published release |
| CI / Master | Actual workflow and branch, linked to run results |
| Release | Actual release workflow or published release; identify which |
| Security | Real security workflow when present; explain CodeQL/audit coverage |
| License / usage | Actual license or private usage policy, not an invented SPDX choice |
| Platforms | Declared targets linked to tested/pending matrix; target is not certification |
| Language/toolchain | Real declared pin or minimum version, not inferred from local PATH |

Put applicable badges below the title. Projects still being built use an explicit
**In development** status badge and matching maturity text. Status, source version,
toolchain, declared targets and license/usage form the usual metadata row when
their owning evidence exists; workflow signals depend on configured workflows.

Keep one badge per useful signal; avoid duplicate CI badges. Optional coverage
badges require measured reports; never hardcode a passing score. A green workflow
badge does not mean zero vulnerabilities or that every platform is supported.
Link each badge to its owning evidence, and update version badges when the source
changes. If a signal is not configured, show a truthful pending/not-configured
status or omit the dynamic badge with an explanatory note—never create fake success.

For private repositories use authenticated GitHub workflow links/badges when
available; do not embed tokens or send private metrics to a public badge service.
Static local SVG badges are an option for documented metadata. Preserve legibility
in dark/light GitHub rendering. Validate relative links/anchors and installation
commands. Use [CI/CD](../github-cicd/SKILL.md) when establishing real checks.

[Catalog](../README.md) · [Source primer](../../docs/references/desktop-delivery.md)

## Standalone procedure

Read the [operational guide](references/procedure.md) for inputs, implementation
steps, examples, failure cases and acceptance checks. Required resources are in
PDE; no other repository is required or referenced by the procedure.

## Changeable guidance

When this task relies on external APIs, tooling, platform support or other changing
contracts, apply [knowledge-freshness](../knowledge-freshness/SKILL.md) and update
affected local guidance from verified official evidence as part of the task.

When a new repository includes third-party material, adopt [third-party-reuse](../third-party-reuse/SKILL.md) and its local notices template; do not invent a project license or erase component licenses.
