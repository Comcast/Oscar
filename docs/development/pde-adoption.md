# PDE governance adoption

Reviewed local PDE revision cf8273f985c7512f008db0ea6977d42800b51e13 on
2026-12-04. OSCAR baseline: 1545307 (3.7.9), Java 21. Initial checkout clean.
Original docs/architecture.md and docs/wiki/Requirements.md remain authorities;
docs/development/checklist.md is the new, single delivery/status authority.
No former architecture sections, completion markers, protocol sources or test
evidence were deleted. Legacy prose remains explicitly staged/unmapped; the
Python scope has complete structured forward/reverse IDs. This is not a claim
that historical work has fresh ARC execution receipts.

Required generic skills were copied, including supporting references and
templates, not linked to the PDE checkout. Python-specific PDE content is copied
into its own discoverable python-coding-style skill. Imported ARC tool notices
are retained unchanged. The provenance manifest records source hashes; local
reference adaptations are validated against this repository. Java QA/protocol
requirements override starter examples. Python wheels contain none of the
governance tools or private PDE source documents.

Run python3 tools/dev-scripts/arc/arc.py check --allow-staged and the task-specific
prepare/complete gates. Full-project milestone remains gated by historical ARC
reconciliation and actual hosted platform execution; neither is inferred.

## Local development-tool location

On 2026-12-04 the user requested a lean project root. The six adopted helper files
moved from dev-scripts/ to tools/dev-scripts/. The ARC CLI, its self-installation
paths, governance checker, agent instructions and skill/template navigation use
the new location. The environment helper remains byte-identical. No root shim or
external PDE link is retained. Original upstream hashes and historical evidence
keep their original paths; local adaptation hashes and the relocation map are in
[the provenance record](../../skills/pde-reference/provenance.json).

## ARC documents and helper state

Architecture, requirements and checklist documents are the engineering authorities.
The copied PDE initializer creates .arc/baseline.json for its historical validation
mechanism. That is a helper implementation choice, not an OSCAR runtime requirement
or an inherent requirement of the ARC documentation method. Repeated snapshots and
intermediate execution captures caused the generated folder to grow.

On 2026-12-04 the user explicitly selected local-only generated state. OSCAR's
.foundation.json sets evidence_storage=local. .arc contents are gitignored except
README.md; existing local data is preserved. Skills and canonical documents remain
tracked. CI checks their IDs, links, ownership, dependencies and available Git
history without generated snapshots or receipts. Explicit task completion still
requires that task's executed local receipt. Historical citations remain attributed,
and previously tracked records remain recoverable from Git history. This does not
change other repositories or weaken hosted testing/publication gates.
