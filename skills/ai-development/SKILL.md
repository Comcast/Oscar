---
name: ai-development
description: Use coding agents with clear repository scope, durable context and evidence-based handoffs.
---

# Ai Development

Read repository instructions, architecture, active checklist and relevant software facts before changing code. Treat repository-specific restrictions as local policy. State assumptions and implementation/verification boundaries; ask only when missing information changes the authorized task.

Keep reusable instructions in canonical skills and use relative discovery links. Project context belongs in tracked documentation, not only chat history or personal memory. At handoff report changed behavior, tests and remaining gaps; do not call prepared commands executed. Update software facts when meaningful behavior is discovered. Use [development workflow](../development-workflow/SKILL.md) to distinguish new and existing codebases.

[Skill catalog](../README.md)

## Standalone procedure

Read the [operational guide](references/procedure.md) for inputs, implementation
steps, examples, failure cases and acceptance checks. Required resources are in
PDE; no other repository is required or referenced by the procedure.

## Changeable guidance

When this task relies on external APIs, tooling, platform support or other changing
contracts, apply [knowledge-freshness](../knowledge-freshness/SKILL.md) and update
affected local guidance from verified official evidence as part of the task.

When changes originate outside the current reviewed session, apply
[external-change-review](../external-change-review/SKILL.md) before adoption or handoff.
