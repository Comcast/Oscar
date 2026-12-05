# Project ARC procedure

This installed procedure is invoked by AGENTS.md and development-workflow.
Read `.foundation.json` arc.documents: these are the project's single original
architecture, requirements baseline and checklist. Subordinate reports never
replace them. The integration lead owns identifiers, canonical edits and acceptance.

Before initialization/change/refactoring/removal/API/UI/test work, discover those
records and governing IDs. Append contracts, approved requirements and tasks in
that order. Do not implement an unapproved task. Preserve IDs and original history.
Compatible meaning changes need a revision reason/reference and previous digest;
incompatible changes need a successor and reciprocal predecessor. Deprecation
retains a reason, old source references and old evidence. Editorial corrections
preserve anchors without inventing functional obligations.

Original documents contain JSON arrays in fences labelled `arc`. Common entry
fields: id, kind (architecture/requirements/checklist), anchor (existing heading),
title, owner, state. Architecture lists requirements; requirements list architecture,
tasks, approved and acceptance; checklist entries list requirements, dependencies,
source, tests, acceptance and evidence. Arrays contain IDs or project-relative
file paths as appropriate. Empty dependencies means none. Planned paths go in
planned until implemented. source/tests/evidence remain navigable through status.

Supported states: Proposed, Active, In Progress, Implemented — Pending Validation,
Validated, Complete, Blocked, Deferred, Superseded, Deprecated. status_map adapts
existing labels. Retired entries retain reason and removal/change reference; Superseded also has successor,
with predecessors on the successor. Completion and retirement are independent.

Use `python3 tools/dev-scripts/arc/arc.py check --gate prepare --task ID` before code.
Use the complete gate after executed evidence, and milestone for final acceptance.
`status` prints registered records and bidirectional IDs/source/tests/evidence.
`check` is read-only and never executes commands found in project documents.
Install this command in the project's real validation/CI entrypoint as well.

Capture an explicitly authorized command using `run --task ID --output PATH
--timeout SECONDS -- COMMAND ARG...`; it records actual exit status, output,
source/test digests, UTC times, environment and revision. It never overwrites a
receipt. Attach successful receipt paths to evidence; preserve old receipts in
historical_evidence. Native/scientific acceptance remains the lead's responsibility;
passing a command is not proof that it tests the requested behavior. POSIX capture
bounds output to 8 MiB and execution to at most 3600 seconds. Inspection is portable.

`baseline --actor LEAD --reference TEXT` explicitly appends accepted snapshots.
Snapshots retain original text, IDs and evidence hashes. The default tracked policy
requires a retained baseline. OSCAR explicitly selects evidence_storage=local: keep
generated .arc data local/ignored except README.md, with skills and canonical records
tracked. Default checks use those documents and available Git history, without
local artifacts. Explicit completion still verifies the selected task's local
receipt; historical artifacts do not block unrelated work. Routine commits do not
append snapshots. Never reset records to disguise a failure. Without Git, the first reviewed snapshot is
only the earliest known state. Document revisions in arc.document_revisions carry
path, previous (model.digest of old text), reason and reference. Entry revisions
carry previous (model.digest of old parsed entry), compatible:true, reason/reference.
Canonical relocation also requires arc.migrations from/to/reason/reference.
No declaration independently authenticates approval; review its diff.

Existing projects use adopt with discovered original paths. Annotate legacy IDs
without rewriting history. Staged adoption lists remaining legacy paths/reasons;
check --allow-staged reports incomplete coverage explicitly. It never makes a
milestone compliant. Strict mode requires reconciled records and no legacy gaps.

Specialists receive assigned A/R/C IDs, dependencies, source/test ownership,
acceptance and required evidence through claim --actor NAME --task ID. The lead
serializes canonical edits. Handoff uses returned token and actor; stale authority
fingerprints or out-of-scope source changes fail. Overlapping source/test ownership
is rejected. The lead can reconcile a stale claim with token and reason, retaining
an audit entry before reassigning. Raw file editors are cooperative participants,
not a security boundary. No command grants commit, push or installation permission.

Report actual checks, deferred/blocked work, staged coverage, historical preservation
and remaining runtime gaps. Do not claim unmodified external repositories comply.
