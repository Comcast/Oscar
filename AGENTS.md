# Agent instructions

These instructions apply to the entire Oscar repository. Follow additional
instructions in nested `AGENTS.md` files when working in those directories.

## Configuration-file skills

Use the appropriate repository skill when implementing, explaining, encoding,
decoding, or validating DOCSIS configuration-file TLVs, including registry,
editor, codec, and file-integrity changes:

- DOCSIS 3.1: [oscar-docsis-31-config-tlvs](skills/oscar-docsis-31-config-tlvs/SKILL.md),
  pinned to **CM-SP-MULPIv3.1-I25-230419** (I21 retained for historical citations).
- DOCSIS 4.0: [oscar-docsis-40-config-tlvs](skills/oscar-docsis-40-config-tlvs/SKILL.md),
    pinned to **CM-SP-MULPIv4.0-I12-261014**.

- DPoE 2.0: [oscar-dpoe-20-config-tlvs](skills/oscar-dpoe-20-config-tlvs/SKILL.md),
  pinned to **DPoE-SP-MULPIv2.0-I14-230322**. Use its DPoE-specific
  encodings and applicability rules; do not substitute DPoG exclusions.

- DPoG 1.0: [oscar-dpog-10-config-tlvs](skills/oscar-dpog-10-config-tlvs/SKILL.md),
  pinned to **DPoG-SP-MULPIv1.0-C01-160830**. Use its applicability and
  delegated-source checks before revisiting the DPoG editor.

- PacketCable: [oscar-packetcable-config-tlvs](skills/oscar-packetcable-config-tlvs/SKILL.md),
  pinned to PROV1.5 C01-191120, EUE-PROV C01-140314 and eDOCSIS I31-220831.
  Keep standalone edition profiles separate from opaque DOCSIS 216/220 wrappers.

- eRouter: [oscar-erouter-config-tlvs](skills/oscar-erouter-config-tlvs/SKILL.md),
  pinned to **CM-SP-eRouter-I21-220209**. Use for type-202 settings together
  with the target-family skill; check source ambiguities before encoding.

- OpenCable eSTB: [oscar-opencable-config-tlv](skills/oscar-opencable-config-tlv/SKILL.md),
  pinned to **OC-SP-HOST2.1-CFR-I17-130418**. Use sections 15.1.1 and 15.2
  for type-217 configuration, together with the target-family skill. Do not
  substitute eRouter enums, duplicate rules or PacketCable provisioning.

Current DOCSIS 4.0 implementation scope excludes L2VPN-specific settings and
eDOCSIS/eSAFE settings except the reviewed eRouter subset. Record
remaining settings as deferred rather than claiming coverage.
Generated configuration tests use a public lab key, not production credentials;
passing them is not proof of CM/CMTS interoperability.

Choose the version from the requested target and existing project context. If
the target remains ambiguous and affects the encoding, clarify it before making
version-dependent changes. For work spanning both versions, consult each skill
separately and preserve their edition boundaries; do not silently mix definitions.
These skills cover configuration files, not general DOCSIS protocol review.

Read the selected skill's source map first and its implementation guide when
changing code. Verify configuration-file applicability and encoding against the
bundled source, cite the exact issue and section, and test serialized bytes and
decoded meaning against source-derived expectations. Mark unresolved definitions
as unverified rather than inventing standard encodings.

## TLV registry format

Every catalog in `res/tlv-registry/` must follow
[the common format](docs/references/tlv-registry-format.md) and
[JSON Schema](docs/references/tlv-registry.schema.json). Embedded services use the same
TLV fields as base families; only their paths and parent attachment differ.
Keep unverified definitions and detailed source notes in skill references.
Do not introduce another runtime TLV schema. Run the catalog contract tests
and `tools/run-all.sh` after changes.

## QA hygiene

Use [qa-hygiene](skills/qa-hygiene/SKILL.md) for TLV catalog naming,
registry/parser hygiene changes, optimization, defect fixes, and QA hygiene reviews.
Apply the skill whenever adding or modifying handwritten Java, including review
of the affected class's public API banners and utility ownership. Before adding
hex parsing, validation, normalization or formatting, inspect `HexString` and
existing hex/datatype formatting classes. Keep reusable hex behavior in those
classes; keep TLV-specific length and protocol rules with their owning module.
Follow the skill's **Hex utility reuse check** and report the existing utility
reviewed, any semantic gap, and the chosen owner.
For optimization, benchmark the original implementation before editing, rerun
the same benchmark afterward, and retain results alongside correctness tests.
Follow [optimization QA](docs/development/testing/optimization-qa.md).
For defects, first demonstrate a failing regression test against the unfixed
code, then fix and rerun it; retain the test and report both outcomes. Exclude ANTLR-generated
Java from manual style/header cleanup and formatting; retain compilation and
parser tests as specified by that skill. Reuse the existing
JUnit checks for whitespace-free TLV identifiers across all catalogs.

## Documentation layout

Use [documentation-layout](skills/documentation-layout/SKILL.md) when changing
README, installation, development, or release documentation. Keep README focused
on installation choices and links; put detailed setup and build guidance in
`docs/wiki/development.md` and user JAR instructions in `docs/wiki/Installation.md`.

## User configuration examples

Keep user-facing samples under `examples/<family>/<version>/`. Update
`examples/README.md` and the family/version README when adding or changing
samples. State provenance, commands, verification and fragment versus complete
profile status. Use synthetic/public lab values. Keep published DOCSIS copies
synchronized with their existing regression fixtures; retain old fixture paths
for existing tests and download links.

## Skill maintenance

Keep canonical skill files and bundled references under `skills/<skill-name>/`.
Expose each skill through relative symbolic links at both
`.agents/skills/<skill-name>` and `.claude/skills/<skill-name>`; do not duplicate
the contents in discovery directories. Keep directory names and frontmatter
names identical. Preserve bundled source files and their manifest hashes.

After updating a skill, validate its `SKILL.md`, resolve both discovery links,
and check referenced files and source-manifest hashes. Keep extracted specification text and its provenance manifests. PDF originals
are intentionally excluded; obtain the matching issue if text is ambiguous.

## Commit workflow

Use `tools/git/git-save.sh --commit-msg "<message>"` to stage all repository
changes and create a local commit when requested. See [usage](docs/development/workflows/git-save.md).
Before preparing a commit message, inspect `git status --short`,
`git diff --stat`, `git diff`, and every untracked file so the message covers
the complete staged scope. When asked only for a message, return a copy/paste
helper command without executing it.

Use `Feature`, `BugFix`, or `Documentation` followed by a colon and an imperative
summary. Add `- ` detail lines, including a `- Tests: ` line describing validation.
Keep each message line at most 60 characters. Use a double-quoted argument with
literal newlines for multiline messages.

## Push workflow

Use `tools/git/git-push.sh --master` for validated main/master branch pushes.
It requires a clean checkout, skips already-published commits, rejects
behind/diverged branches, and runs local checks before upload. It does not
create tags or releases. See `tools/git/README.md`; keep that guide current
when changing helpers. Never push merely to validate a helper; use temporary
repositories for tests. Provide the command rather than executing a push
unless the user explicitly authorizes execution.

## eRouter scope update

The reviewed type-202 subset is now shared by DOCSIS and DOCSIS 4.0 through
direct parent-definition references. The enabled settings are initialization, TR-069 fields other than ACS Override, RA interval,
multicast server, Link-ID and topology. Remaining eSAFE settings and unresolved
eRouter encodings remain deferred. See `docs/architecture.md` in the repository.

<!-- pde-arc-governance -->
## Mandatory ARC governance

Apply skills/development-workflow/SKILL.md and tools/dev-scripts/arc/workflow.md.
Use the original authorities in .foundation.json arc.documents for every task.
Run the ARC prepare, completion and milestone gates; preserve history.
OSCAR overrides the imported generated-record retention rule: .foundation.json
selects evidence_storage=local. Gitignore .arc contents except README.md; keep skills
and canonical documents tracked. CI validates their graph/links without local
records. Explicit task completion still verifies that task's local receipt.
Do not append full snapshots or stage generated records for routine commits.
The integration lead serializes canonical edits and accepts evidence.
Specialists use scoped claims and handoffs; no competing ARC documents.

## Adopted PDE standards and Python

Apply the copied local skills/development-workflow, coding-style,
python-coding-style, reuse-first-changes, api-contracts, build-validation and
git-workflow skills. skills/README.md indexes the adopted standards and protocol
skills. All operative content resides here; no PDE checkout is required.
OSCAR protocol sources, Java QA headers, helper syntax and documentation owners
override generic starter conventions. Preserve original ARC paths registered in
.foundation.json. New functionality updates all affected original records before
implementation and validation. Staged adoption never claims legacy conformance.
Python is optional to the Java build; use strong domain enums/validated records,
unittest and a JPype1-only embedded Java boundary, and isolate build environments
here. OscarCodec is the primary API; no production Java subprocess transport or
Python codec algorithms. Configure the private SNMP cache before engine startup,
serialize shared engine operations and preserve JVM ownership. Never shut down or
restart a host JVM. Use install.sh --python --development for local binary-only
dependencies; the full --development profile includes those tools. Ordinary Maven
builds remain Python-independent.

## Python standards and software QA

Apply the copied skills/coding-style/references/python.md (PY-STYLE-01..13) and
skills/build-validation/references/python-qa.md. Run bash tools/sw-qa.sh before
accepting Python changes. Missing enabled tools block; failures fail; SKIPPED is
not PASS. Extend reviewed scope for materially changed owners. Use the existing
strong domain owner and precise class/instance types, meaningful private/test
documentation and ClassVar state. Preserve runtime and installed API contracts.
The declared incremental scope and private JPype exception are documented in
docs/development/python/standards.md. No bypass is authorized.
