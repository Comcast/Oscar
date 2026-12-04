# README badge patterns

[Templates](README.md)

Use these as text patterns and replace repository/workflow/branch with real values.
Do not paste a template URL as an operational badge or create a workflow just to
make a badge green. Private access must never be solved by embedding a token.

Put applicable badges directly below the README title. For an unfinished project,
include an explicit In development signal and matching introductory maturity text.
The usual metadata row covers status, source version, toolchain, declared platform
targets and actual license/usage terms when those values have owning evidence.

For public metadata, an optional static Shields badge uses label/message/color:

```markdown
[![Status: In development](https://img.shields.io/badge/Status-In_development-yellow)](docs/development/README.md)
```

The target path above is a template: replace it with the actual status owner.
Encode literal dashes as double dashes in Shields path values, such as
Apache--2.0. Link the source version to its canonical file; a target badge links
to a guide that distinguishes declared targets from actual platform validation.
Use local static SVGs instead when external image services are unsuitable.

```markdown
[![CI](https://github.com/OWNER/REPOSITORY/actions/workflows/ci.yml/badge.svg?branch=BRANCH)](https://github.com/OWNER/REPOSITORY/actions/workflows/ci.yml)
[![Release](https://github.com/OWNER/REPOSITORY/actions/workflows/release.yml/badge.svg)](https://github.com/OWNER/REPOSITORY/actions/workflows/release.yml)
```

Use a dedicated security badge only for a real workflow/check view; when security
is part of CI, explain that scope instead of pretending a separate workflow exists.
For local static metadata badges, create reviewed SVGs for maturity/source version/
usage/targets and link them to the owning local document. Keep text alternatives,
legible colors and dark/light rendering. A badge's existence is not test evidence.

Basic metadata without an image service can be a small README table:

| Signal | Honest value | Evidence |
| --- | --- | --- |
| Maturity | Under development | Current status guide |
| Source version | Value from VERSION | Canonical version file |
| CI | Not configured / actual workflow | Real workflow/results |
| Release | None published / actual release | Real release record |
| Security | Configured coverage and gaps | Security guide/results |
| Usage/license | Actual chosen policy | Owning policy/license |
| Platforms | Target and tested/pending status | Delivery matrix |

Avoid duplicating one CI status in multiple badges. Update static source-version
labels with the version maintenance process; do not relabel them latest release.
