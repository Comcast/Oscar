# Use agents with durable project context

## Start and scope

Read instructions, task requirements, active architecture/checklist and relevant
facts. Inspect current worktree before edits. Determine whether the task asks for
planning, implementation, review or command preparation; do not treat them as
interchangeable authorization. Resolve ambiguity from existing evidence first.

## Work loop

State the concrete outcome and assumptions. Trace existing owners, make a focused
change, run checks appropriate to its behavior and record discoveries. Keep updates
about findings and remaining uncertainty, not a transcript of every command.
Capture reusable facts in tracked documentation instead of relying on chat memory.

When the user steers the task, incorporate the correction into the same requirements
and checklist; do not restart or abandon earlier accepted scope silently. If a
prerequisite blocks the next item, identify the gap rather than doing unrelated work.
Use only explicitly authorized parallel-agent workflows; helpers do not expand scope.

## Handoff

Provide changed behavior, affected files, checks run/results, omissions and next
required action. Distinguish prepared commands from executed commands, source
builds from installed tests, and planned features from delivered support.
Use [AGENTS template](../../../templates/project/AGENTS.md) and
[software-fact template](../../../templates/project/software-fact.md). PDE's
canonical guidance remains usable without the original project conversations.


[Skill](../SKILL.md)

## Foundational governance gate

Apply [ARC governance](../../development-workflow/references/arc-governance.md).
Initialization registers original authorities; task execution uses their IDs and
gates; handoffs reconcile scope and captured evidence through the integration lead.
A legacy staged result is not full compliance. Never create a competing ARC.
