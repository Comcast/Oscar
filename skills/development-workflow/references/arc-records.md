# ARC record contract

[Governance procedure](arc-governance.md) · [Model](../../../tools/dev-scripts/arc/model.py)

`.foundation.json` adds `arc` without replacing unrelated keys. Version 1 fields:
`documents` (architecture/requirements/checklist relative paths), `lead`, `mode`
(strict or staged), `baseline`, `status_map`, `subordinate`, `scan_roots`, `legacy`,
optional `document_revisions` and `migrations`. All resource paths remain within
this project. Default competing-document scan covers root Markdown and `docs/`;
register other documentation roots explicitly. Archives, private local files and
unrelated generated directories must not be governance scan roots.

Append one or more fenced blocks labelled `arc` to original authorities. Each
block is a JSON array; do not put authoritative blocks in subordinate reports.
Example architecture entry (the document must have heading `## a1`):

```json
{
  "id": "A1", "kind": "architecture", "anchor": "a1",
  "title": "Accepted result publication", "owner": "integration-lead",
  "state": "Active", "requirements": ["R1"]
}
```

Requirement entry in its original requirements document:

```json
{
  "id": "R1", "kind": "requirements", "anchor": "r1",
  "title": "Failed transformation MUST preserve the accepted result",
  "owner": "integration-lead", "state": "Active", "approved": true,
  "architecture": ["A1"], "tasks": ["T1"],
  "acceptance": "Failure and cancellation leave accepted bytes unchanged."
}
```

Task in the original checklist (resolve example file paths before execution):

```json
{
  "id": "T1", "kind": "checklist", "anchor": "t1",
  "title": "Implement and validate publication", "owner": "specialist",
  "state": "Active", "requirements": ["R1"], "dependencies": [],
  "source": ["src/publication.py"], "tests": ["tests/test_publication.py"],
  "planned": ["src/publication.py", "tests/test_publication.py"],
  "acceptance": "Success publishes once; failure preserves accepted bytes.",
  "evidence": []
}
```

Planned paths may be absent before validation; validated/completed paths must
exist. `historical_evidence` retains old receipts after reopening. Receipt fields
are produced by `run`, never filled in from assumptions. For Deprecated and
Superseded tasks the baseline preserves original source/test hashes when files
are removed. Historical output/evidence artifacts remain required.

All IDs are globally unique across the three authorities; preserve existing IDs
or persistent anchors instead of renumbering. `kind` must match its document role.
Every active entry needs title, owner and valid anchor. Architecture requirements,
requirement architecture/tasks and task requirements must have return links.
Task dependencies are IDs, never positional assumptions. Empty dependencies means
none; omission means unknown. Deferred requires reason; Deprecated and Superseded also require a change reference.
Superseded additionally
requires a same-kind successor whose predecessors list contains the old ID.

Compatible meaning revisions carry `revisions` objects with `previous` equal to
model.digest of the prior parsed entry (including its document), `compatible: true`,
`reason` and `reference`. A reviewer determines compatibility; the tool preserves
and checks the declaration. Incompatible changes require successor IDs instead.
Whole-document revision declarations retain original accepted text in the baseline.
These explicit mechanisms support reviewable migration, not automatic approval.

The engine bounds each document to 4 MiB and each document's entry inventory to
10,000. These are tooling intake limits, not product budgets. Dependency traversal
is O(V + E); complete document/hash inspection necessarily reads all input bytes.
No universal O(log n) claim applies to whole-project validation.

Evidence capture runs at most 3,600 seconds and retains at most 8 MiB of command
output. Default timeout is 300 seconds. Split longer acceptance into bounded tasks
or reviewed project-specific runner changes. Failed receipts remain inspectable
but cannot satisfy completion. The local POSIX runner does not sandbox authorized
commands or grant installation/network/publication permission.

PDE has no selected blanket distribution license. Newly authored ARC source uses
SPDX NOASSERTION rather than assigning a license without authorization; consumers
must resolve their own project licensing before distribution. No third-party
implementation is copied by this framework.
