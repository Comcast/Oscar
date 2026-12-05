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
