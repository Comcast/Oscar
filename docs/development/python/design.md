# Python integration design

> Historical subprocess delivery record. Preserve its original findings and counts.
> Current class-based JPype behavior and acceptance are in [the migration report](jpype-review.md)
> and the [canonical JP architecture](../../architecture.md#jp-a1).

Authority: [PY-A1 through PY-A3](../../architecture.md#py-a1),
[PY-R1 through PY-R7](../../wiki/Requirements.md#py-r1),
[official tasks](../checklist.md#py-t1). This file is subordinate.

Reuse assessment: existing ConfigurationFileImport owns parsing and header
selection; ConfigurationFile owns finalization; ConfigurationFileExport owns
dotted-OID text export and catalog selection; TlvVariableBinding/TlvDictionary
own family length widths; NetSNMP owns isolated writable cache initialization.
The existing file-based CLI cannot meet binary-safe memory I/O/redaction.
No existing production Java owner needs a behavior change. A new process-only
adapter suppresses all inherited diagnostics and returns fixed error categories.

Protocol: OSC1 magic, unsigned big-endian 32-bit JSON byte count, UTF-8 JSON with
explicit operation/edition names and base64 payload. Request/response frames are
bounded; stdin includes secrets, argv never does. Python bounds subprocess time
and Java heap. Each call owns an isolated temporary working directory and SNMP
cache; no intermediate configuration text or binaries are written.

The API distinguishes import-only encoding (shared_secret=None) from full
compiler finalization (supplied secret). Raw PacketCable/vendor fragments can
therefore preserve source bytes without adding integrity fields. Full deterministic
reference cases supply the same public key as Java and include all generated
fields. Automatic binary edition inference is rejected. Ambiguous Docsis/DPoE
text headers require ConfigType; unique headers use Java parser detection.

Coverage mapping: ConfigurationApiRoundTripTest -> 12 Python named cases, two
iterations and independent Java binary/text references; CvcApiRoundTripTest ->
56 synthetic payload/ordering cases; PublicPacketCableRoundTripTest -> 4 pinned
fixture/edition combinations; VendorExtensionRoundTripTest -> opaque/nested
unknowns and malformed boundary cases. Supporting SNMP/export/DEBUG/MIC/I25/CVC/
DPoG/PacketCable tests remain Java authorities and are retained in the full suite;
Python exercises their public adapter behavior, not duplicate internal algorithms.
Runtime/unit/packaging tests cover protocol errors, runtime failure, timeout,
input types, sensitive diagnostics, atomic writes, aliases and wheel contents.

No PyPI, native bridges, persistent services or new codec implementation. Existing
legacy Java limits are inherited; success is not full deployment conformance.


Boundary review: reject malformed Unicode in secret text before subprocess
execution; Java repeats the validity/code-point bound at its own stdin boundary.
The regression failed before correction and passes afterward. Fixed request and
response enums use explicit stable strings, not Python/Java enum ordinals.
The new download-artifact major was checked against the official actions repository
README on 2026-12-04; hosted execution remains a separate acceptance requirement.


Validation correspondence: the delivery helper supports typed test categories and
repeatable unittest -k filters to bound local evidence captures. Grouping does not
change test cases, assertions, vectors or wheel bytes. Full-suite CI remains the
default. All four families have executable memory examples; empty-string secrets
request unkeyed PacketCable/DPoG finalization, while None remains import-only.
