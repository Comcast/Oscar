# Foundational ARC governance

[Workflow skill](../SKILL.md) · [CLI](../../../tools/dev-scripts/arc/arc.py) ·
[Record contract](arc-records.md) · [Project instructions](../../../templates/project/AGENTS.md)

## One project, one authority

Apply to initialization, architecture/requirements/planning, additions, bug fixes,
refactors, removals, API/UI changes, tests, validation, acceptance and handoffs.
Read `.foundation.json` → `arc.documents` before work. It designates exactly one
architecture, one requirements baseline and one checklist at project-chosen paths.
Those original documents own content; metadata only selects them. PDE supplies
the mechanism, never a second copy of a consumer's requirements.

Feature designs, experiments and reports are subordinate references. Register
existing subordinate documents explicitly; they cannot contain authoritative ARC
entry blocks. Never create architecture-v2, new-requirements, feature-checklist or
replacement-arc authorities. Do not infer authority from a familiar filename.
Existing linked sections remain useful; establish one project-wide canonical
status owner, with subordinate views linking back to its entries.

## Initialization and existing adoption

Copy the complete `tools/dev-scripts/arc/` directory into the consumer and register it
with the consumer's existing validation command. It has no PDE runtime dependency.
The CLI takes `--root` before its action; omitted root is the current directory.
Python standard library is sufficient. Inspection and graph/history checks are
portable Python; execution capture currently targets POSIX development hosts.

New project example (these are deliberate example paths, not prescribed names):

```bash
python3 tools/dev-scripts/arc/arc.py init --architecture docs/design.md \
  --requirements docs/obligations.md --checklist docs/delivery.md \
  --lead integration-lead
```

This creates three minimum documents and installs local tools, a discoverable
workflow skill and an AGENTS governance block without overwriting existing owners.
The initial governance requirement is unapproved and its review task Proposed;
it is not fictional product acceptance. Define product owners, requirements and
tasks before implementation. Existing configuration keys remain intact.

For an existing project, inspect its actual records first, then use `adopt` with
those three paths. Adoption preserves their bytes, records staged status and
missing coverage, and creates no replacement documents. Append `arc` JSON blocks
indexing existing IDs/anchors. Map existing status labels with `status_map`.
Do not renumber old IDs, rewrite legacy prose or invent old execution receipts.
Establish the first baseline explicitly with the lead and an acceptance reference:

```bash
python3 tools/dev-scripts/arc/arc.py baseline --actor integration-lead \
  --reference 'Reviewed adoption checkpoint; older evidence remains historical'
```

For the default `evidence_storage=tracked` policy, this is the first known accepted
snapshot in a no-Git project. Track/back up the baseline; later explicit snapshots
append rather than rewrite it. With Git, the checker also compares available
committed authority history. A local commit is not externally approved acceptance.

OSCAR instead selects `evidence_storage=local` by explicit user instruction. Generated
.arc data stays in the development checkout and is ignored except README.md. Skills
and original ARC documents remain tracked. Default CI checks validate the document
graph, source owners, links and available Git authority history without loading
local snapshots or receipts. Explicit complete/milestone gates still require local
execution evidence for the selected task(s); historical citations are retained as
attribution without making old private files checkout dependencies. Routine edits
do not create another full snapshot. Existing records are kept locally, and prior
tracked versions remain in Git history. This is a storage policy, not permission
to mark unexecuted behavior accepted or to bypass hosted release checks.

Staged adoption lists each remaining legacy path and reason under `arc.legacy`.
`check --allow-staged` reports those gaps and returns success only when all new
structured records pass. Scoped prepare/complete may use that flag intentionally;
milestone acceptance never may. Remove gaps and select strict only after evidence
supports complete coverage. A staged pass is explicitly NOT full compliance.
Unmapped legacy prose is preserved by snapshots but is not semantically parsed.

## Add, modify, remove and correct

- Add: append architecture ownership, approved testable requirements and dependent
  tasks, with stable IDs, reverse links, concrete source/test paths and acceptance.
  Run the prepare gate before implementation. Planning never grants execution permission.
- Compatible modification: preserve ID and meaning, record rationale/change
  reference, update relationships and acceptance. Accepted meaning fields need a
  compatible revision carrying the previous entry digest. Preserve prior receipts
  under historical_evidence and execute replacement checks for the revised code.
- Incompatible modification: append a successor ID; mark the old entry Superseded,
  state the reason and successor, and retain reciprocal predecessors. Update all
  active consumers. Never recycle IDs or silently redefine accepted obligations.
- Removal: keep entries and previous evidence, mark Deprecated with a reason and
  reference, record replacement if applicable, and retire/rework active
  dependencies. Baseline file hashes retain deleted source/test attribution.
- Editorial-only correction: create no artificial functional requirement. Preserve
  IDs, anchors and links. If accepted document text changes, record a reviewed
  document revision; snapshots retain the original text.

For changed accepted document text, `arc.document_revisions` records `path`,
`previous` (the JSON-string SHA-256 printed/computed by model.digest on the old
text), `reason` and `reference`. Baselines retain the old text; approval is reviewed
in version control, not inferred from a Boolean. Canonical path migrations also
require `arc.migrations` records with from/to/reason/reference. IDs and old evidence
remain preserved. A mapping authorizes relocation, not deletion of contracts.

## States and gates

| State | Meaning |
| --- | --- |
| Proposed | Decision not approved for implementation |
| Active | Approved obligation or ready task |
| In Progress | Assigned work underway |
| Implemented — Pending Validation | Source exists; acceptance outstanding |
| Validated | Executed evidence meets acceptance |
| Complete | Integration lead accepts validated scope |
| Blocked | Named prerequisite or decision prevents progress |
| Deferred | Explicitly excluded from current delivery, with reason |
| Superseded | Retained contract replaced by a named successor |
| Deprecated | Retired behavior with reason and retained history |

Use `status_map` for local labels/checkbox-derived labels; do not impose spelling
changes on a consumer. Disposition and historical completion are separate: retiring
an accepted task does not erase evidence or make it unfinished. Reopening a task
moves previous receipts to historical_evidence and records why. The CLI cannot
judge whether prose obligations are scientifically complete; the lead must review.

```bash
python3 tools/dev-scripts/arc/arc.py check --gate prepare --task T1
python3 tools/dev-scripts/arc/arc.py check --gate complete --task T1
python3 tools/dev-scripts/arc/arc.py check --gate milestone
python3 tools/dev-scripts/arc/arc.py status
```

Prepare requires ownership, approved governing requirements, acceptance, explicit
dependencies and validated prerequisites. Complete requires Validated/Complete,
resolvable source/tests and fresh passing execution receipts. Milestone checks all
nonretired tasks, strict adoption and the same evidence obligations. Domain-specific,
scientific, installed-platform, regression and release gates remain applicable;
encode their required checks in tasks and do not substitute a link check for them.

## Execution evidence and reverse navigation

Validation never executes commands read from documents. Use the explicit capture
operation only for a command already authorized for this task:

```bash
python3 tools/dev-scripts/arc/arc.py run --task T1 \
  --output .arc/evidence/review-001.json --timeout 300 -- \
  python3 tools/dev-scripts/arc/arc.py check
```

The receipt records command argv, platform, UTC times, revision (or unversioned
baseline), actual exit status, source/test SHA-256 values and captured output hash.
It refuses to overwrite a prior run. Timeout, source mutation and output overflow
fail acceptance. Use repeated `--also-task ID` to capture one shared check for multiple task scopes.
Attach the successful receipt path to each covered task's evidence list;
the integration lead separately decides whether that command proves acceptance.
Validation does not trust an `executed` flag alone: it checks linkage, output, file hashes and the governing acceptance contract.
Current and historical receipt lists must be disjoint. Receipts are auditable local assertions, not cryptographic proof that
an adversarial author ran a meaningful test. Never claim this detects all fabricated
results; review captured output, test independence and project acceptance scope.

`status` exposes each canonical path/anchor and both A/R/C directions plus
source/tests/evidence. Receipts link back to tasks/source/tests. Navigate the
canonical entry for current state and accepted baseline for historical state.
Machine checks detect broken references; they cannot infer an omitted requirement
from arbitrary application code. The lead audits full changed scope against tasks.

## Integration lead and specialists

The integration lead allocates IDs, owns canonical edits, resolves architecture
conflicts, reconciles requirements and alone accepts checklist completion.
Specialists receive A/R/C IDs, dependencies, source/test boundaries, acceptance and
expected evidence. They propose changes to canonical records rather than editing
competing documents. One lead serializes canonical changes; no independent agents
write canonical records concurrently. Parallel agents may work only on disjoint
assigned files. A lease is a work assignment, not permission to execute or publish.

```bash
python3 tools/dev-scripts/arc/arc.py claim --actor specialist --task T1
# Retain the returned token; pass it to handoff after validation.
```

`handoff --actor specialist --token TOKEN` checks canonical fingerprints and graph
integrity. Any ARC change during the assignment forces lead reconciliation and a
fresh assignment. Overlapping tasks/source files are rejected. `reconcile` requires
the lead, token and reason, and preserves the retired assignment in an audit log.
The filesystem write lock serializes tool mutations; an existing lock is not
silently removed. Inspect an interrupted owner before manually recovering it.
Raw editor changes cannot be prevented by a cooperative CLI: fingerprint checks
and Git review detect drift; they do not authenticate individual humans or agents.
No AI transport or scheduler is introduced. Existing agent instructions invoke
this protocol, and the normal validation gate checks the registered project.

## Adoption boundaries and acceptance

Copy/adopt explicitly; do not modify other repositories or claim they are governed
merely because PDE now contains this tool. Preserve unrelated index/worktree state.
Run isolated tests for init/adopt/add/modify/supersede/remove, duplicates, broken
forward/reverse links, evidence failure/staleness, cycles, historical deletion,
competing documents and conflicting assignments. Run the standalone resource/link
checks and existing project gate. Report strict versus staged status, actual checks,
remaining legacy gaps, semantic review limits and unverified platforms separately.
