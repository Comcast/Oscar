# OSCAR architecture

## Embedded-device catalogs

Status: DOCSIS and DOCSIS 4.0 attach the reviewed eRouter subset.
Regular DOCSIS also attaches OpenCable/eSTB. Selected legacy definitions have moved to shared source catalogs.
eMTA remains subject to verification of its specification and provisioning format.

### Ownership and attachment

Base family catalogs own outer embedded-device containers. Service catalogs own
relative child paths. Each base parent definition carries its own `reference`:
`[202]` references `erouter.json`; regular DOCSIS `[217]` references
`opencable.json`. All reviewed children are loaded. There is no attachment
array, selection allowlist or separate profile file.

`reference` is a local filename, not a URL or JSON Schema `$ref`.
The service's `parentPath` must match the referencing definition.
For example, eRouter `[2,4]` becomes `[202,2,4]`. Base catalogs own applicability.
DPoE, DPoG and DOCSIS 4.0 require separate applicability decisions. eMTA standalone
PacketCable provisioning must not be conflated with embedded DOCSIS settings.

```mermaid
flowchart TD
    D31["docsis.json"]
    D40["docsis40.json"]
    ER["erouter.json<br/>parentPath: [202]<br/>Reviewed relative child paths"]
    STB["opencable.json<br/>parentPath: [217]<br/>Reviewed relative child paths"]
    HEX["Opaque byte_array definitions<br/>201 ePS, 216 eMTA, 219 eTEA<br/>220 eDVA, 221 eSG"]
    LOAD["TlvRegistry loader<br/>Validate references and parent paths<br/>Prefix child paths; reject duplicates"]
    REG["Immutable registry for the selected family<br/>Full paths, names, codecs and bounds"]
    API["Existing dictionary API<br/>Parser, assembler and disassembler"]

    D31 -->|"202 reference"| ER
    D40 -->|"202 reference"| ER
    D31 -->|"217 reference"| STB
    D31 -->|"Defined directly; no reference"| HEX
    D31 -->|"Base definitions"| LOAD
    D40 -->|"Base definitions"| LOAD
    ER -->|"[2,4] becomes [202,2,4]"| LOAD
    STB -->|"[43,8] becomes [217,43,8]"| LOAD
    HEX -->|"Preserve payload bytes; do not decode children"| LOAD
    LOAD --> REG
    REG --> API
```

Each family is loaded separately; the diagram does not imply that DOCSIS and
DOCSIS 4.0 definitions are merged. Only regular DOCSIS enables the eSTB reference
and the five opaque placeholders. Composition resolves definitions, not the
order of TLV instances in a configuration file.

### Service catalog contract

All registries use the [common TLV JSON format](references/tlv-registry-format.md) and
[JSON Schema](references/tlv-registry.schema.json), including eRouter and OpenCable.
Definitions contain the same `TlvDefinition` fields as DOCSIS: `path`, `name`,
`codec`, `lengthMin`, `lengthMax`, `lengthBytes`, `supportedVersion`,
`maxInstances`, and `description`. No separate `kind`/`length` translation exists.

Embedded catalogs add only a `parentPath` header and relative paths. Their
entries pass through the same strict deserializer and registry validation.
Detailed specification notes and deferred definitions live in the corresponding
skill's `references/tlv-notes.md`, not a second runtime JSON schema. Base
parent references control activation and family applicability.

### Loader composition and validation

The loader validates the base catalog and every service before publishing
an immutable registry. Resolve catalog references only within the configured
catalog root; reject traversal, missing files, unsupported schema versions and
recursive includes. This initial design permits attachments to base containers,
not recursive service-to-service imports.

Validate the attachment is a container, expand relative paths, and reject missing
parents, duplicate paths, case-insensitive sibling-name collisions, invalid lengths
and incompatible codecs. No last-definition-wins merging. Unresolved definitions remain in source notes, outside runtime catalogs; a
missing referenced catalog is rejected. Declare omitted settings
rather than claiming full coverage. Composition changes paths and the inherited
family version, not codec names or payload widths.

Keep the public dictionary API based on full numeric paths. Migrate existing
202 children out of base catalogs atomically with loader activation so definitions
have a single active owner. Preserve existing parser names where compatible;
report changes such as legacy `202.43.11` versus source-defined `202.11` and provide
explicit compatibility/error behavior. Never silently reinterpret an old path.

### Configuration order, integrity and secrets

Definition lookup order is not configuration instance order. Preserve repeated
containers, children, unknown data and encounter order; B.3 treats successive
202 containers as successive portions of one eRouter configuration. Do not sort
instances during composition, editing or export. Recompute MICs only through the
existing configuration integrity pipeline after actual content changes.

Sensitivity metadata applies to display/logging, not stored bytes. Parent hex
previews must respect sensitive descendants. Synthetic credentials are required
for tests and published examples.

### Delivery checklist

- [x] Extract and verify the eRouter I21 source and provenance.
- [x] Define embedded-service ownership and attachment architecture.
- [x] Build the relative-path eRouter catalog with source constraints.
- [x] Allow repeated eRouter parents in both DOCSIS families; verify order and MICs.
- [x] Add structural and source-boundary catalog regression coverage.
- [ ] Resolve ambiguous widths, access-view range and OID representation.
- [x] Implement direct parent-reference composition and fail-fast validation.
- [x] Remove base-owned service children and document compatibility below.
- [ ] Verify codecs, parser/export integration and value constraints.
- [x] Test subset wire bytes, repeated containers and complete-file MIC round trips.
- [ ] Verify in-memory round trips for every existing family after activation.
- [x] Add DOCSIS 4.0 user examples for the enabled subset.
- [ ] Integrate editor-specific applicability and sensitivity metadata.
- [x] Review OpenCable/eSTB I17 and activate the verified subset beneath 217.
- [x] Verify eSTB SNMP/vendor encodings and repeated instances.
- [x] Allow repeated DOCSIS eSTB parents; test order, bytes and MIC round trips.
- [ ] Validate eSTB provisioning on hardware and device-specific dependencies.
- [ ] Review eMTA specifications before adding its catalog.

### Enabled eRouter subset

Both DOCSIS families declare parent 202 with `maxInstances: -1`. eRouter I21
Annex B.3, printed p.87 explicitly permits repeated containers and treats their
children as one configuration in encounter order. Child-specific repetition
rules still apply. `EmbeddedProfileTest` checks this registry contract, independent
wire bytes, interleaved containers and complete-file MIC round trips for both
families.

Both base catalogs attach 202.1, 202.2.1–6, 202.3, 202.10, 202.12, 202.13 and
202.42, with the 202.2 container owned by eRouter. Both families use the same
reviewed subset. DPoE is unchanged.

### Compatibility and opaque eSAFE payloads

Legacy unverified DOCSIS definitions 202.43 (including .8/.11), 202.53
(including .1–.4 and .2.1/.2.2), 202.54 (including .1–.4), and 202.2.7
are deferred, not copied into the reviewed catalog. Inputs using these settings
are preserved as opaque `UnknownTLV` instances when their framing is complete.
Their semantics remain unverified pending specification/codec review. Standalone 217.8 is removed; the supported VendorID is 217.43.8.
25.14 MaximumDownstreamLatency is grouped after 25.13 in catalog order.

DOCSIS 201 (ePS), 216 (eMTA), 219 (eTEA), 220 (eDVA), and 221 (eSG)
are opaque hex payloads, without invented child definitions. Users supply only
payload bytes; OSCAR writes the outer type and length. Reserved 203–215, 218,
and 222–231 are not assigned placeholder service names. This does not enable
these services in DOCSIS 4.0.

Authority: MULPI I21 C.3.2 delegates assignments to
[CM-SP-eDOCSIS-I30-190213 section 5.2.8.1, Table 5](https://account.cablelabs.com/server/alfresco/2cc53697-0e59-4983-a5ae-c08d4ab70136),
printed pp.46–47. Each opaque instance is bounded to 254 payload octets;
child semantics are not validated. No automatic fragmentation is provided.

D4 uses MULPI I12 Table 117 and C.3.2, p.848, for eSAFE applicability; eRouter
I21 B.3–B.4 supplies type 202 and child encodings. Variable payloads are bounded
by one-octet TLV lengths; no automatic fragmentation is introduced. Registry
metadata describes value constraints; this change does not add a general
cross-field/device-behavior validator.

## Configuration text strings

The ANTLR grammar accepts quoted scalar strings and quoted SNMP values.
`TlvTextString` owns escape decoding, export quoting and quote-aware comment
suppression. This keeps URL punctuation and whitespace out of grammar syntax
while preserving decoded bytes. Generated parser files are regenerated with
ANTLR 4.13.2; they are not edited manually. Quoted-string JUnit tests cover literal
URL bytes, escapes, nesting, SNMP, malformed input and binary/text round trips.
This parser capability is independent of embedded-service catalog activation.

### OpenCable/eSTB coverage

[opencable.json](../res/tlv-registry/opencable.json) attaches beneath 217 in
regular DOCSIS only. HOST2.1-CFR I17 targets DOCSIS 2.0/3.0 embedded modems;
no D4 attachment is inferred. The regular OSCAR `Docsis` parser uses its common
legacy family (internally named DOCSIS_VER_31); this is not a claim of D3.1 hardware.

All 34 source definitions are attached: IP mode, prefix validation, notification
receivers, SNMP coexistence/access views, VarBind, vendor container/ID and SEB
cipher bitmap. Legacy standalone 217.8 is removed; the supported VendorID
is 217.43.8. Opaque vendor child definitions are not
invented. Nested `Snmp11` replaces the unusable legacy `SnmpOID` spelling; scalar
VarBind syntax uses the existing grammar. Vendor data uses nested form, not an
opaque hexadecimal value on the container. Notification numeric fields now use
decimal integers of the specified width (previously raw hexadecimal).

Regular DOCSIS parent 217 has `maxInstances: -1`: eDOCSIS I30 section
5.2.8.1 permits multiple eSAFE containers and requires forwarding their contents
in received order. Child-specific repetition rules still apply. Each supported
container must contain complete child TLVs; automatic fragmentation and
reassembly of children split across containers remain unsupported.

For 217, import creates independent instances in encounter order; export walks
bounded child payloads in wire order and rejects unknown/truncated child data.
It reuses the existing scalar codecs. Other families retain their current parsing
behavior. The existing D4 duplicate-container rejection is a separate TODO.

See [OpenCable verification](development/testing/opencable-verification.md) for
source interpretations, test coverage, compatibility changes and the hardware
acceptance checklist. Historical cipher assignments are encoding facts, not
recommendations to enable obsolete TLS suites.

## SNMP VarBind naming and editing contract

When adding a specification-backed SNMP VarBind definition, use the OSCAR grammar
statement matching its TLV length field: `Snmp11` for the one-byte-length form,
and `Snmp64` for the two-byte-length form. Length means the outer TLV length
field width, not payload size or the SNMP BER length. Preserve the numeric TLV
path and confirm type/length encoding against the applicable specification;
naming does not authorize changing wire types.

This convention applies to complete SNMP VarBinds (OID, type, value), not bare
OID-valued settings such as access-view subtrees. Do not rename every `oid`
codec entry. New VarBind entries must agree across registry, grammar, parser,
exporter and UI, including nested parent paths. Avoid ambiguous `SnmpOID`
VarBind names. Cover independent wire bytes and binary/text round trips.

The UI presents OID, Type and Value fields for supported VarBind statements.
Validation must wrap nested statements in their actual registry ancestors before
compiling with OSCAR; validating a nested statement at the root is incorrect.

## Complete-file minimum validation

The user-facing [minimum configuration matrix](user/minimum-configuration.md) records
which family compilers enforce required settings and which checks remain absent.
Update that guide whenever family minimum-validation behavior changes.

`DocsisMinimumRequirements` owns top-level minimum checks as a public, stateless
module shared by compilers and UI/API callers. It accepts text or binary files
with explicit `InputFormat` and `DocsisVersion` enums, or in-memory text/bytes.
Legacy file-type integers are converted through `DocsisVersion.fromConfigurationFileType`
at compiler/API boundaries; validation never accepts an ambiguous integer version. Parsing and complete
assembly precede validation; missing parameters prevent finalization and writing.
Compilers validate generated integrity fields and End after finalization. Fragment
import/export remains available for editor drafts and codec tests.

- [x] Share one minimum validator across regular DOCSIS and DOCSIS 4.0 compilation.
- [x] Require 3/24/25 before finalization; preserve legacy DOCSIS 1.0 Class of Service.
- [x] Require 6/7/255 in finalized output; fix inverted legacy presence check.
- [x] Test text/binary inputs, missing settings, framing and valid shipped profiles.
- [x] Supply positive/negative examples and complete eRouter lab profiles.
- [ ] Integrate explicit minimum-validation feedback in OSCAR-UI after dependency update.

See [minimum validation](references/docsis-minimum-validation.md) for source boundaries,
API usage and limitations. Requiredness is separate from repetition, fragmentation,
child semantics and MIC authentication; this change does not implement those checks.

## Diagnostic logging

Log4j owns level filtering for simple parameterized messages. Expensive hex/JSON
formatting uses lazy suppliers where practical. Guards remain for diagnostic-only
loops, database iteration/checked operations and mutable state where unwrapping
would change evaluation or side effects. Shared-secret values are not logged.

- [x] Remove redundant guards and route debug-only console output through Log4j.
- [x] Remove legacy regex-group, parser/export hex, strip-loop and disassembly
  buffer traces, plus normal-operation stack dumps; preserve matcher state and
  processing loops.
- [x] Verify DOCSIS 3.1/4.0 compile/export/recompile bytes with DEBUG on and off.

Follow the [QA logging guidance](../skills/qa-hygiene/SKILL.md#debug-logging).

## Registry-only dictionary access

`TlvDictionary` and `TlvRegistry` own lookup and catalog loading. Dictionary
identifiers remain unchanged; their constants now live in `TlvDictionary`.
The retired SQL connection/query package, SQL-backed dictionary overload and
database export/path helpers have been removed. This is an intentional public
API removal during the revamp. Useful examples now use registry lookups;
database-only demos have been removed.

- [x] Remove database implementation and obsolete setup from examples.
- [x] Route remaining dictionary references through the JSON registry.

## Data type pattern validation

`DataTypeFormatConversion` shares octet/port fragments and precompiles its patterns.
IPv6 alternatives bound the number of explicit words, including dotted tails;
transport encoders read named captures from a single whole-input match.
Pair/MAC list repetition is possessive to avoid stack growth on large lists.
Mapped IPv6 transports retain 16 address bytes, and accepted MAC separators are
normalized before encoding. See [format contracts](references/data-type-formats.md).

- [x] Document pattern examples and remove the external regex reference.
- [x] Test range boundaries, malformed inputs, large lists and binary round trips.

## QA enforcement and build identity

The release number has one owner: the Maven project version. Resource filtering
is limited to `oscar-build.properties`; registries, MIB data and other resources
are copied verbatim. `BuildInfo` reads that metadata and fails explicitly when it
is missing or unfiltered. `Constants.OSCAR_VERSION` remains an API alias rather
than an independent literal; callers should rebuild to avoid old inlined constants.
Release tooling changes only the POM and applicable documentation. Packaging checks
compare both JAR manifests/resources with the POM; JUnit checks runtime banners.

- [x] Centralize the runtime version and test missing/unfiltered metadata.
- [x] Enforce SPDX headers on changed handwritten Java; test missing headers.
- [x] Exclude generated ANTLR files from formatting/manual hygiene, not compilation.
- [x] Complete reviewed datatype/dictionary API banners and remove byte-pair waste.
- [x] Replace the always-true bit-mask validator with tested complete-byte validation.
- [ ] Finish repository-wide legacy API documentation and strict compiler lint.

See [audit findings and limits](development/reviews/qa-hygiene-audit.md).

## One MIC generation path

`DocsisMicFinalizer` owns MIC insertion and End/padding for every DOCSIS compiler
revision. `DocsisMicRules` owns ordered legacy coverage and the MD5/HMAC-MD5
primitives; generation and `DocsisMicVerifier` share those rules. The verifier
still hashes original byte slices, never compiled replacement data. Family
validation stays in the compilers; DPoE uses the shared generation path with its
historical coverage, and DPoG retains its optional unsigned output.

Coverage is explicit: `LEGACY_COMPATIBILITY` preserves OSCAR's existing
DOCSIS 1.0-3.0/DPoE selection. `DOCSIS_31_AND_40` applies the separately reviewed
MULPI 3.1 I21 and 4.0 I12 Annex D.2.1 rules. The latter removes legacy types 4/26
and adds type 59 after type 20. This refactor does not certify the historical
profile against older specifications. There is one base ordering plus these
explicit differences, not independently maintained duplicate lists.

`DocsisTlvTypes` owns primitive compile-time wire identifiers. MIC coverage lists
use those names throughout; the original boxed `Constants` fields are compatibility
aliases. The identifier owner never depends on MIC rules, avoiding circular class
initialization. `TlvRegistry` owns named family identifiers used by compiler,
minimum-validation, dictionary and MIC profile selection; those callers do not
repeat catalog-name string literals. Tests check alias values and both initialization orders.

The old public MIC list remains a deprecated immutable alias; `getCmMIC(byte[])`
remains a compatibility delegate. Callers can no longer mutate the global list.
Standard MIC compilation retains parameter order; the existing extended-MIC
ordering behavior is unchanged. Complete output has one End byte and only the
zero padding needed for four-byte alignment. All string keys use UTF-8.

- [x] Remove duplicate compiler digest, stripping and trailer code.
- [x] Share selection and cryptographic primitives with verification.
- [x] Keep legacy/current coverage explicit and preserve public entry points.
- [x] Test independent digest inputs for all six DOCSIS revisions and repeated TLVs.
- [x] Retain explicit/implicit HMAC-MD5 and MMH regression coverage.

See [MIC API and compatibility notes](user/mic-verification.md#shared-generation-and-compatibility).

## Valueless text-template TLVs

A recognized valueless placeholder such as `NetworkAccess;` is accepted as
reference-template syntax. `TlvConfigurationFileParser.enterEmptyTLV()` validates
the name without assigning a value; the placeholder contributes no encoded TLV
to binary output. Unknown names are still errors. An explicit value such as
`NetworkAccess 0;` is not a placeholder and is encoded normally. This rule does
not classify an explicitly quoted empty string as an absent value; its handling
belongs to the relevant datatype and length constraints.

Parsing a template does not establish a complete configuration. If a required
TLV remains valueless, it is absent from the assembled binary and applicable
complete-file minimum validation can reject finalization. Keep fragment/template
parsing separate from those checks; do not silently supply deployment defaults.

## Configuration text export

`ConfigurationFileExport` separates input/family selection, ordered decoding and
certificate-fragment assembly, syntax rendering, catalog help, and file writing.
Input adapters share initialization. One append buffer renders the body; shared
leaf/SNMP/annotation helpers preserve values and paths. `PrettyPrint` remains the
owner of final indentation and empty-template-container removal. Public overloads
and per-instance option persistence remain compatible.
`TemplateBannerLevel` independently controls the leading comment: `FULL` is the
compatible default, `SPDX` retains copyright/license, and `SPDX_AUTHOR` adds
attribution; `DISABLE` omits the leading banner entirely. The exporter setter applies to subsequent text and file exports;
TLV selection, annotations, and binary encoding are unaffected.

- [x] Replace loop string concatenation and repeated constructor setup.
- [x] Document rendering stages, public contracts and shared immutable BER names.
- [x] Preserve exact body formatting with fixed pre-refactor fixtures.
- [x] Keep binary round trips and all-family template coverage as regression gates.
- [x] Bound definition lookup and reject incomplete rendering; report write failures.

See [text export](user/text-export.md) for the output and error contracts.

### Raw SNMP builder encoding

The three OID-based `TlvBuilder.add` overloads share one VarBind encoder.
The caller selects Snmp11 (one length byte) or Snmp64 (two length bytes);
short Snmp64 values retain the leading zero length byte. Limits apply to the
complete BER payload, including the OID and BER headers, not string characters.
Snmp11's 255-byte VarBind limit follows CM-SP-MULPIv3.1-I21-201020,
C.1.2.5, printed pp. 617–618. Snmp64 uses the existing PacketCable two-byte
wire contract; this does not make type 64 a DOCSIS SNMP definition.

Invalid inputs and oversized payloads throw `IllegalArgumentException` without
changing bytes or metadata. No automatic type promotion or fragmentation occurs.
SNMP4J encodes the VarBind directly, avoiding BERService's value logging on this
API path. Counter64 accepts the raw unsigned 64-bit pattern in a Java long;
Integer32 and unsigned 32-bit values are range-checked before conversion.

`TlvBuilderSnmpTest` locks down fixed headers, all three overloads, full BER
length boundaries, multibyte text, numeric types and failure atomicity. Its first
nine cases reproduced eight failures before the fix. An independent literal
Snmp64 fixture protects against using the same encoder as the sole test oracle.

## CI and release gate

A single `ci.yml` pipeline runs CodeQL before the supported OS matrix. Branch
pushes validate only. Version tags matching the POM publish JARs and checksums
only after every OS passes. Manual publication requests use the same gate.
See [development workflow](wiki/development.md#codeql-before-ci-and-release-builds)
for the matrix, permissions, recovery procedure and flow diagram.

## ZIP utility dependency

`utilities.Zip` uses OpenJDK `java.util.zip`; Zip4j is no longer a runtime
or build dependency. The two existing `ZipFile` signatures remain available:
the single-entry overload uses the given archive filename, while the map
overload appends `.zip` to its base name. Both add/replace entries while keeping
unrelated existing entries. Empty maps do nothing. Entry separators use `/`.

The utility writes one complete temporary archive, closes it, then replaces the
destination (atomic move when supported). Failed archive construction preserves
the destination and removes the temporary file. Existing ordinary STORED and
DEFLATED entries and archive comments are preserved; new entries use DEFLATE.
The legacy void methods log I/O failures rather than returning a success flag.

There is still no ZIP option in the bulk CLI. `ConfigurationFile.writeToZip()`
remains a deprecated no-op solely for compatibility; its historical `true`
return does not indicate that an archive was created. Its dead Zip4j helpers
were removed. OSCAR-UI has no source callers of either ZIP API.

`ZipTest` covers entry bytes, names, empty entries/maps, append/replacement,
STORED entries, comments, failed updates and temporary cleanup. The opt-in
[10,000-entry comparison](benchmarks/jdk-zip/README.md) records timings before
and after replacing Zip4j.

## Build toolchain security

Local checks, the installer, release tooling and CI use the checked-in Apache
Maven Wrapper. Its distribution URL and SHA-256 in
`.mvn/wrapper/maven-wrapper.properties` own the Maven pin. Wrapper downloads stay
in the user cache; system Maven and user credentials are not replaced. Use
`./mvnw` on Unix and `./mvnw.cmd` in Windows PowerShell.

The POM pins lifecycle plugins, including Clean, Resources, Install and Deploy,
instead of inheriting Maven's defaults. Dependency inspection is also
pinned. Clean, Resources, Shade and AntRun temporarily override Plexus Utils
for CVE-2025-67030. The inspection plugin overrides BeanUtils for CVE-2025-48734;
remove those overrides only after upstream plugins resolve
patched versions and a fresh scan confirms them. Build-plugin dependencies are
separate from application dependencies and are not included in the OSCAR JAR.

Audit both resolved dependency trees and the plugin libraries actually loaded
by the pinned Maven. Advisory matches require reachability review; no matches
are not proof that a build or application has no vulnerabilities. Installation and
deployment are separate from ordinary package/test checks. The unused Maven Site
lifecycle is disabled in `.mvn/jvm.config`, avoiding its obsolete server stack;
OSCAR documentation and wiki tooling do not use it. Re-enabling Site requires a
separate dependency review.

The 2026-10-22 OSV audit found no advisory matches across 164 distinct Maven
coordinates from application/test dependencies, active plugin dependency graphs,
observed package-time plugin class realms and the Maven distribution's embedded
POM metadata. This is a point-in-time inventory check, not an exploitability
assessment or a guarantee of security. Windows/macOS execution remains CI work.

`dependency:resolve-plugins` also inventories the unused Site plugin. Its
dependencies still have advisory matches; do not report those as fixed. For the
active-build inventory, use
`./mvnw dependency:resolve-plugins -DexcludeArtifactIds=maven-site-plugin`.
Confirm Site is absent from the effective build plugins and `./mvnw site` rejects
the disabled lifecycle before excluding it. Explicit plugin-goal invocation is
still possible: this setting is not a plugin execution sandbox. See the
[Maven release notes](https://maven.apache.org/docs/3.10.0/release-notes.html)
for the lifecycle property.

### Monthly dependency monitoring

`dependency-security.yml` runs on the default branch at 08:23 UTC on the first
day of each month, or manually through Actions. It does not run on pushes or PRs
and does not gate release publication. One Ubuntu runner invokes
`tools/quality/dependency-security.py` with the pinned Maven wrapper.

The scan queries OSV for all resolved application/test dependencies and Maven
plugins with their transitive dependencies. It excludes the unused Site plugin
only when absent from the effective build plugins; if Site is re-enabled, its
dependencies are included. This scheduled scope does not inspect Maven's own
distribution, dynamically loaded plugin libraries, JDK/OS packages, or GitHub
Actions. It supplements CodeQL and Dependabot rather than replacing them.

Any advisory match fails the job for review; an API or resolution error also
fails instead of reporting a clean scan. OSV pagination is consumed completely.
Only public Maven coordinates are sent to OSV. Reports under
`target/security-audit/` identify affected coordinates and advisory IDs; CI
retains the summary and JSON report for 35 days. The README badge reflects the
latest workflow outcome, not a guarantee of security or a scan of every commit.

## Recoverable text formatting diagnostics

`TextLinter` owns read-only syntax and SNMP value-format lint, exposed independently
of the compilers through immutable `TextLintReport` results. CLI and future
OSCAR-UI integrations share this API; neither should duplicate datatype rules.
See [text lint API and recovery](user/text-lint.md) for coordinates, limits, CLI usage,
examples and validation scope.

The generated ANTLR lexer and parser remain the syntax authority. A collecting
error listener allows default parser recovery within bounded statements. A
regression-tested boundary adapter prevents the legacy wildcard SNMP OID rule
from absorbing subsequent valid TLVs, and resumes after malformed quoted lines.
Generated parser sources and compilation entry points are unchanged. Unexpected
Java errors propagate; only expected input problems become lint diagnostics.

Diagnostics carry stable categories, severity, source ranges and lexical TLV
ancestry. Offsets use zero-based UTF-16 with exclusive ends; lines and columns
are one-based. An editor must associate each immutable report with its exact
buffer revision. Lint may skip damaged regions and must never emit a partial
binary or claim complete configuration conformance. Limits and invalid wrappers
are reported as incomplete scans. Compilation and final-file validation remain
separate operations.

## DOCSIS 3.1 I25 catalog and container ownership

Manufacturer and co-signer CVC chains (81/82) use the existing
`multi_tlv_byte_array` registry codec. Binary export joins successive fragments;
text import emits 254-byte fragments. A chain remains one logical registry
instance. Transport preservation does not validate certificate trust or MICs.

SNMP coexistence (53) permits repeated top-level entries and repeated 53.2
address-access containers. The parser creates independent container instances
from immutable templates; the decoder bounds child traversal to each instance.
The same mechanism applies to every DOCSIS container, including repeated ASF
matching criteria and Enhanced HQoS constituents. Registry structure drives this
behavior rather than a hard-coded list of special top-level types. IPv4 and IPv6
rows retain their values and wire order. Other file families retain their own
parsing rules.

The DOCSIS catalog edition is `CM-SP-MULPIv3.1-I25-230419`; its source hash
identifies the bundled I25 text. I21 remains available for historical citations.
New configuration entries include DUT filtering, UNI control, diplexer settings,
AQM/low-latency/HQoS, light sleep, and DOCSIS SYNC. TLV 88 is an opaque HEX
payload: the referenced LLX I02 does not publish its child numbers. Do not invent
child definitions. Reserved DOCSIS 4.0 and REG-only additions are excluded.

See the
[coverage audit](../skills/oscar-docsis-31-config-tlvs/references/coverage-audit.md)
for implemented paths, delegated specifications, and compatibility
limits. Registry presence and successful round trips do not prove complete
specification coverage.

## Vendor-scoped DOCSIS extension data

DOCSIS TLV 43 is scoped by its first child, VendorId (type 8, length 3).
MULPI 3.1 I25 C.1.1.18, printed p. 600, and C.1.1.18.2, p. 607,
permit repeated containers and vendor-defined child meanings. MULPI 4.0 I12
C.1.1.18, pp. 698–699, uses the same VendorId selection rule.

`DocsisVendorExtension` owns the shared instance checks. For VendorId `FFFFFF`,
the decoder uses known general-extension definitions and preserves unknown children
as hex. For any other VendorId, all children other than VendorId are opaque;
standard child numbers must not imply standard meanings. No vendor-specific
catalog is currently registered. Missing, malformed or duplicate VendorId fields,
truncated child framing, and overlong assembled containers are rejected.

### Unknown DOCSIS fields

DOCSIS 3.1 and 4.0 preserve structurally complete unknown fields at the root or
inside known containers. The instance name is always `UnknownTLV`; its numeric
`Type`, `ParentTypeList`, `byte_array` codec and hexadecimal `Value` remain separate
metadata. Shared registries are unchanged. Unknown contents are opaque, not
recursively guessed or declared specification-compliant.

```text
Docsis {
    eRouterConfig {
        TR-069ManagementServer {
            UnknownTLV 7 "01";
        }
    }
    UnknownTLV 242 "00:01:02";
}
```

This illustrates syntax, not a complete provisioning profile. The numeric type is
required to reconstruct the wire bytes. `UnknownTLV 242 "";` preserves a zero-length
field. Previous suffixed input names remain readable, but exports use the generic
name with a separate decimal type. Known identifiers cannot be disguised as raw
fields outside vendor-specific scope. VendorId-first and duplicate checks remain.
Unknown framing assumes one length octet; malformed/truncated input still fails.
Byte order, duplicates and payload bytes must survive binary/text/binary round trips.
Preservation does not authenticate MICs or validate unknown field semantics.

`ConfigurationFileExport.getTopLevelTLVJSON()` exposes opaque instance metadata.
Clients must use instance type/path metadata instead of requiring a registry entry,
and handle the separate type operand in `UnknownTLV` text. The ANTLR grammar owns
this syntax; generated parser files are regenerated, never manually patched.
`VendorExtensionRoundTripTest` covers nested/root unknown fields, vendor scope,
zero-length and repeated payloads, and malformed data. ACS Override 202.2.7 remains
unverified because eRouter I21 B.4.3.7 specifies length N; its bytes are preserved.

The disassembler reads files completely before decoding and fails construction on
unreadable input. Diagnostics use Log4j without dumping provisioning payloads;
public compatibility signatures remain unchanged. `TlvDisassembleFileTest` covers
the read failure and unchanged-input behavior.


## PacketCable version profiles and embedded boundaries

PacketCable 1.5/2.0 share `res/tlv-registry/packetcable.json` and its codecs.
`PacketCableVersion` is the protocol selector. The public
`TlvRegistry.forPacketCable(version)` API exposes edition-specific metadata:
1.5 excludes 38.8; 2.0 includes it. Existing `forFamily("packetcable")` exposes
the compatibility union, so clients needing edition accuracy must use the typed
API. PacketCable 1.0 remains a legacy compatibility route, not newly certified.
Text headers and explicit export types select the profile. Automatic binary
identification cannot reliably choose a PacketCable edition.

Type 38 is a composite with independent repeated receivers. Type 43 is opaque
HEX, including its inner sub-TLV headers. This preserves arbitrary vendor data
without introducing dynamic vendor definitions into the global registry.
`PacketCablePayloadValidation` checks standalone fragment framing and 2.0 ASCII
OUI encoding on text assembly and explicit binary export. It is a reusable API;
it does not validate mandatory MIB objects or authenticate a provisioning file.

Standalone files have 254 start/end markers. DOCSIS 216 (eMTA) and 220 (eDVA)
are separate eSAFE envelopes and remain opaque; no catalog reference attaches
the standalone registry. eDOCSIS permits repeated envelopes with ordered
forwarding but delegates payload encoding to each service specification. Never
infer that an embedded device consumes its whole standalone file inside one TLV.
See the [PacketCable source map](../skills/oscar-packetcable-config-tlvs/references/source-map.md)
for exact sections, source hashes, coverage and outstanding semantic checks.


## Registry source edition notation

A registry's `edition` identifies the specification issue(s) from which its
reviewed definitions derive, separately from the OSCAR release version. For a
single source, use its complete specification identifier. For multiple sources,
join complete identifiers with exactly ` + ` (space, plus, space):

```json
"edition": "PKT-SP-PROV1.5-C01-191120 + PKT-SP-EUE-PROV-C01-140314"
```

Use ` + ` consistently, rather than mixing it with `|`. Preserve the individual
identifiers so API/UI consumers, including About, can display each source
separately. The combined string records provenance; it does not select a runtime
protocol profile or claim complete compliance with every listed specification.
Keep source hashes and per-definition applicability in the corresponding source
manifest and coverage notes. This notation does not change the existing single
`sourceSha256` field into a hash of all listed sources.

## Deferred numeric presentation of short byte arrays

Historical proposal below; [FREQ-A1](architecture.md#freq-a1) establishes integer
codecs for numeric scalars and implements all frequency leaves plus TLV 41.
Verified metadata and the original implementation history remain available.
Other opaque fields and signed formats require independent protocol review.

Track the proposed optional decimal representation for verified numeric byte-array
TLVs of one through four bytes in the [text-export TODO](user/text-export.md#todo-optional-numeric-display-for-short-byte-arrays).
This may require registry presentation metadata shared by CLI and UI consumers.
Canonical hex encoding remains unchanged until display-only versus reimportable
syntax, signedness, width and byte order are explicitly defined and tested.

## Deferred digit-map editing and validation support

The [digit-map TODO](user/text-lint.md#todo-digit-map-text-validation-and-editing-api)
tracks specification-based text validation and reusable extraction/replacement
APIs. OSCAR owns dialect-aware diagnostics and SNMP encoding; OSCAR-UI owns the
notepad-style editor and companion-file save workflow. Validation must be
read-only and distinguish dial-plan syntax from provisioning/device acceptance.


## GOV-A1

Local governance. Generic standards and original ARC records remain project-local. PDE is reviewed read-only at cf8273f985c7512f008db0ea6977d42800b51e13; copied standards have explicit provenance. Preserve all original protocol/architecture/history sections. Source: .foundation.json, tools/dev-scripts/arc/, skills/. Validation: tools/quality/check_governance.py and test_governance.py.


Adopted development helpers live under tools/dev-scripts/, with no root shim.
Move the ARC CLI/model/operations/validation/procedure into tools/dev-scripts/arc/
and the unchanged environment helper into tools/dev-scripts/environment/. Update
ARC initialization/adoption output paths so future consumers use the same layout.
The validation owner remains tools/quality/check_governance.py; it resolves the
relocated ARC modules independently of the caller's working directory. Update
AGENTS, copied skill/template navigation, local provenance hashes and LF rules.
Original canonical document paths, IDs, accepted snapshots and raw evidence remain
in place; historical command strings and original upstream hashes are retained.
Regression owner: tools/quality/test_governance.py, covering outside-directory
status, new/adopted projects and manifest integrity.

Development documentation has one maintained home under docs/development/. Move
the unique DOCSIS 4.0 implementation checkpoint and SNMP refresh checkpoint from
the root development/ folder without rewriting their historical status/evidence.
Update README, wiki, resource, symbol-table and release-version owner references;
register the DOCSIS checkpoint's new subordinate path in .foundation.json. Keep
legacy registry migration prototypes/audit byte-identical under ignored
local/development/tlv-registry/. Canonical ARC locations remain unchanged.
Validation reuses the existing release-helper suite and documentation-link gate.
Full .arc snapshots are explicit acceptance checkpoints, not required per commit;
routine edits use Git history and concise validation records. OSCAR explicitly
selects local-only generated state: .arc/ is ignored except README.md, while the
canonical documents, skills and helper code remain tracked. Default CI validates
the document graph, links, ownership, dependencies and skill discovery without
loading local snapshots/receipts. Explicit completion checks require a valid local
receipt for the selected task; missing historical local files do not block unrelated
work. Tracked-storage behavior remains the default for other helper consumers.
Existing local records remain on disk; the user authorized removal from the remote
branch, without rewriting Git history.



Documentation navigation is owned by docs/README.md, with user guides under
docs/user/, contracts under docs/references/ and development testing, reviews and
workflows under docs/development/. Preserve docs/wiki page names and canonical ARC
paths. Keep scientific/benchmark assets in place. Move the unchanged registry
schema beside its format reference under docs/references/; update the catalog
contract test and all documentation/skill links together. The
[layout record](development/documentation-layout.md) maps moves and their inbound
references; it is subordinate navigation, never another architecture baseline.
Extend tools/quality/check_governance.py to validate links across all maintained
documentation and reject new root-level guides. Reuse the wiki renderer and test
repository links with fragments through offline publication fixtures.

Requirements: [GOV-R1](wiki/Requirements.md#gov-r1).


## PY-A1

Python process boundary. Create src/com/comcast/oscar/python/{Bridge,ConfigurationType,Protocol}.java. Reuse ConfigurationFileImport, ConfigurationFileExport, ConfigurationFile, TlvBuilder, TlvVariableBinding and TlvDictionary. Reject the legacy CLI: file-only I/O, banners, mutable command state and key-path parsing cannot meet this contract. No existing Java public API signatures, coordinates, codecs or CLI behavior change. Python never owns configuration algorithms.

Requirements: [PY-R1](wiki/Requirements.md#py-r1), [PY-R2](wiki/Requirements.md#py-r2), [PY-R3](wiki/Requirements.md#py-r3).


## PY-A2

Python package and atomic files. Create python/src/oscar/{codec,runtime,types,exceptions,__init__}.py. Public encode/decode and encode_file/decode_file signatures match the request. ConfigType is a typed enum with stable string wire names validated against Java constants. RuntimeOptions is an immutable validated record; Operation is a closed enum. Reject primitive edition selectors. Decode requires an explicit type; encode detects only unique headers. Docsis and DPoE shared headers require an explicit edition. No secret means import-only bytes, without complete-file validation or generated integrity. A supplied secret invokes existing commit/finalization (including PacketCable hashes and DPoG validation); empty signing secrets are rejected by existing rules. No text repair or codec duplication. Atomic sibling writes use exclusive publication unless overwrite=True; aliases of input are rejected.

Requirements: [PY-R2](wiki/Requirements.md#py-r2), [PY-R3](wiki/Requirements.md#py-r3), [PY-R4](wiki/Requirements.md#py-r4).


## PY-A3

Distribution and parity. Create tools/python/{build_wheel,validate}.py, python/pyproject.toml, examples and unittest categories. Wheel bundles the shaded JAR and dependency licenses, uses the POM version, and requires Java 21 and Python 3.10+. Maven remains usable without Python. A Java test-only reference generator independently reuses the original 12-case and 56-case synthetic providers; Python uses those exact vectors and two iterations. Public PacketCable fixture provenance/hashes remain unchanged. Existing cross-platform jobs install and test the same wheel, and release attaches it alongside existing JARs. Hosted execution remains unverified until actually run.

Requirements: [PY-R5](wiki/Requirements.md#py-r5), [PY-R6](wiki/Requirements.md#py-r6), [PY-R7](wiki/Requirements.md#py-r7).

```arc
[
  {
    "id": "GOV-A1",
    "kind": "architecture",
    "anchor": "gov-a1",
    "title": "Local governance",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "GOV-R1"
    ]
  },
  {
    "id": "PY-A1",
    "kind": "architecture",
    "anchor": "py-a1",
    "title": "Python process boundary",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "PY-R1",
      "PY-R2",
      "PY-R3"
    ],
    "successor": "JP-A1",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-A2",
    "kind": "architecture",
    "anchor": "py-a2",
    "title": "Python package and atomic files",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "PY-R2",
      "PY-R3",
      "PY-R4"
    ],
    "successor": "JP-A2",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  },
  {
    "id": "PY-A3",
    "kind": "architecture",
    "anchor": "py-a3",
    "title": "Distribution and parity",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "PY-R5",
      "PY-R6",
      "PY-R7"
    ],
    "successor": "JP-A3",
    "reason": "User-authorized class-based JPype migration supersedes the subprocess delivery; original text, IDs, evidence and completion history remain in accepted baselines.",
    "reference": "2026-12-04 attached OSCAR class-based Python API and JPype request"
  }
]
```


### DPoE loss-guard correspondence

Under PY-A1, DPoECompiler retains its inherited DocsisCompiler envelope. The
process adapter reuses ConfigurationFile.stripFinalize's legacy DOCSIS-envelope
operation solely to compare pre/post-export parameter bytes. Actual processing
continues to select DPoE; no existing Java API is changed. This distinguishes
ordinary terminal padding from discarded unknown parameters. The regression
compares complete encoded binaries, including all MICs and finalization bytes.
The single registered project validation owner is tools/run-all.sh, which invokes
ARC/link checks and the Java/Python source boundary checks. Maven remains Java-only.


### Verbatim execution evidence

GOV-A1 also owns .gitattributes: ARC receipts and command logs use -text, so
checkout line-ending conversion cannot invalidate recorded byte hashes. Raw log
whitespace is preserved with a narrowly scoped Git whitespace exception. This
never relaxes handwritten source checks or edits captured output.

## JP-A1

Current approved successor to historical PY-A1. Python applications use OscarCodec
with independent ConfigType selection; Java stays the sole importer/exporter/compiler.
Reuse all existing Java configuration owners. Retain the unreleased module helpers
as compatibility delegates (local artifact users may already use them); class methods
own the implementation. No signature changes to existing Java consumers or POM.
A small EmbeddedCodec safety facade, justified by thread-local logging suppression,
synchronized Java state, DPoE no-loss checks and sanitized failures, invokes the
existing Java APIs; JPype JClass, constructors, methods and JArray/JByte perform actual
communication and conversion. Remove Bridge/Protocol only after migration parity.
Extend codec.py, __init__.py, ConfigurationType.java; create EmbeddedCodec.java.
Validation: unit/test_api.py, EmbeddedCodecTest.java and roundtrip/test_roundtrip.py.

```mermaid
classDiagram
    class OscarCodec {
        -ConfigType config_type
        +__init__(config_type)
        +encode(config_text, shared_secret) bytes
        +decode(config_data, numeric_representation) ConfigurationText
        +tlv_definitions() TlvDefinitions
        +encode_file(input_file, output_file, shared_secret, overwrite) Path
        +decode_file(input_file, output_file, overwrite, numeric_representation) Path
    }
    class ConfigType {
        <<enumeration>>
    }
    class NumericRepresentation {
        <<enumeration>>
        HEXADECIMAL
        DECIMAL
    }
    class TlvDefinition {
        <<immutable native snapshot>>
        +TlvPath path
        +TlvCodec codec
        +NumericFormat display_format
    }
    class NumericFormat {
        <<immutable Java-validated metadata>>
    }
    class JavaRuntime {
        <<internal singleton>>
        +ensure_started()
        +validate_runtime()
        +resolve_class()
        +is_started() bool
    }
    class RuntimeOptions {
        <<immutable validated record>>
        +Path jvm_path
        +Path jar_path
        +Path cache_parent
    }
    class JvmState {
        <<enumeration>>
        NEW
        INITIALIZING
        READY
        FAILED
    }
    class JPype {
        <<external>>
        +startJVM()
        +JClass()
        +JArray()
    }
    class EmbeddedCodec {
        <<minimal safety facade>>
        +encode() byte[]
        +decode() String
    }
    class OscarJavaAPI {
        <<existing authoritative owners>>
    }
    class OscarError
    class EncodeError
    class DecodeError
    class JavaRuntimeError
    OscarCodec --> ConfigType
    OscarCodec --> NumericRepresentation
    OscarCodec --> TlvDefinition
    TlvDefinition --> NumericFormat
    OscarCodec --> JavaRuntime
    JavaRuntime --> RuntimeOptions
    JavaRuntime --> JvmState
    JavaRuntime --> JPype
    JPype --> EmbeddedCodec
    EmbeddedCodec --> OscarJavaAPI
    OscarError <|-- EncodeError
    OscarError <|-- DecodeError
    OscarError <|-- JavaRuntimeError
```

Requirements: [JP-R1](wiki/Requirements.md#jp-r1),
[JP-R2](wiki/Requirements.md#jp-r2), [JP-R5](wiki/Requirements.md#jp-r5).

## JP-A2

Extend runtime.py as internal JavaRuntime manager: lazy initialization under one
process-wide lock, JPype JVM library discovery with explicit OSCAR_JVM override,
architecture validation before loading and Java 21/dependency/engine validation.
Reuse only compatible pre-existing JVMs with the same engine identity, safe isolated
SNMP cache configured before OSCAR initialization; reject uncertain compatibility.
Never shut down or restart the JVM. Reject inherited fork state; use spawn/forkserver
before JVM startup. No process timeouts or safe hard cancellation exist in this model.
Serialize calls internally and in the Java facade for mutable parser/dictionary/cache
state; external Java calls bypassing the facade remain caller-owned. Do not change
global streams or root logging. Suppress OSCAR events for the current operation
thread only. Reject unsafe logging/cache ownership in application-owned JVMs.
Secrets are operation arguments only; bounds and redacted Python/Java errors remain.
Extend NetSNMP.isSnmptranslateInstalled with an embedded-mode-only opt-out: numeric
exports and bundled OID aliases must not invoke host snmptranslate or depend on
working-directory MIB paths. Ordinary Java/CLI lookup behavior remains unchanged.
The installed Unicode-path parity regression exposed host-tool output corrupting
OID aliases; retain the failed receipt and verify the whole independent corpus.
Keep existing atomic sibling-write helpers; class file methods call class memory
methods. Extend types.py/exceptions.py; preserve legacy runtime exception import
through an alias to JavaRuntimeError. Validation: unit/test_runtime.py,
integration/test_lifecycle.py, integration/test_engine.py and unit/test_api.py.

Requirements: [JP-R3](wiki/Requirements.md#jp-r3), [JP-R4](wiki/Requirements.md#jp-r4).

## JP-A3

Extend existing wheel tools/metadata, installed tests/examples and CI. Bundle only
portable Java artifacts; resolve JPype1 separately with compatible prebuilt wheels
and never silently build native code. Preserve POM version authority and all JARs.
Capture baseline wheel hash/revision and memory binary/text snapshots before removal;
benchmarks under python/benchmarks run legacy code only in isolated test workers.
Measure identical full finalized DOCSIS fixtures at 1,10,100,1000 operations with
an explicitly recorded bounded caller count and separate cold/first observations,
parity, cold/first and steady timings, percentiles, throughput and environment.
Independent Java providers and all 98 parity cases remain unchanged. New lifecycle
subprocesses are test isolation, never production Java IPC. Hosted OS/release
execution remains explicitly deferred; preserve staged legacy governance gaps.
Source: tools/python/, python/pyproject.toml, .github/workflows/ci.yml, benchmarks.
Validation: installed unit/integration/roundtrip/packaging, examples and Java suite.

Requirements: [JP-R5](wiki/Requirements.md#jp-r5),
[JP-R6](wiki/Requirements.md#jp-r6), [JP-R7](wiki/Requirements.md#jp-r7).

```arc
[
  {
    "id": "JP-A1",
    "kind": "architecture",
    "anchor": "jp-a1",
    "title": "OscarCodec and direct authoritative Java integration",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "JP-R1",
      "JP-R2",
      "JP-R5"
    ],
    "predecessors": [
      "PY-A1"
    ]
  },
  {
    "id": "JP-A2",
    "kind": "architecture",
    "anchor": "jp-a2",
    "title": "Shared JVM lifecycle, security and atomic files",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "JP-R3",
      "JP-R4"
    ],
    "predecessors": [
      "PY-A2"
    ]
  },
  {
    "id": "JP-A3",
    "kind": "architecture",
    "anchor": "jp-a3",
    "title": "JPype distribution, migration evidence and measured performance",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "JP-R5",
      "JP-R6",
      "JP-R7"
    ],
    "predecessors": [
      "PY-A3"
    ]
  }
]
```

### JP-A3 Python development setup owner

Extend install.sh --development to dispatch project-local runtime/build dependency
setup through tools/python/setup_environment.py. The same helper owns --python
inspection, binary-only pip and offline wheelhouse support; ordinary Maven builds
remain independent. Validate with tools/quality/test_python_setup.py under JP-T7.

### JP-A2 JVM thread ownership

Lazy initialization may occur on a Python worker. Detach an adapter-created JVM's
creator thread before that worker exits, including failed initialization. JPype
thread attachment probes are cached Python customizer functions: resolving a
Java class method can itself attach the caller and invalidate a later probe.
Each codec operation releases newly attached worker resources while retaining
application-owned attachments. Encode converts/copies and releases temporary
Java handles before detaching. State uses the closed JvmState lifecycle enum.
Fresh-process concurrency tests retain first-call, shutdown and attachment proof.

### JP-A1 class and owner navigation

| UML element | Implementation owner | Contract |
| --- | --- | --- |
| OscarCodec | [codec.py](../python/src/oscar/codec.py) | [JP-R2](wiki/Requirements.md#jp-r2) |
| ConfigType | [types.py](../python/src/oscar/types.py) | [JP-R2](wiki/Requirements.md#jp-r2) |
| JavaRuntime | [runtime.py](../python/src/oscar/runtime.py) | [JP-R3](wiki/Requirements.md#jp-r3) |
| EmbeddedCodec | [Java safety facade](../src/com/comcast/oscar/python/EmbeddedCodec.java) | [JP-R1](wiki/Requirements.md#jp-r1) |
| OscarJavaAPI | [Existing Java configuration owners](../src/com/comcast/oscar/configurationfile/ConfigurationFile.java) | [JP-R1](wiki/Requirements.md#jp-r1) |
| JPype | [Reviewed official API](https://jpype.readthedocs.io/en/v1.7.1/api.html) | [JP-R3](wiki/Requirements.md#jp-r3) |

Workflow/document implementation under JP-T5 depends on installed packaging,
while the independent long-running benchmark remains JP-T4. Final reporting
requires both; documentation editing need not wait for benchmark collection.

### JP-A2 Unicode engine provenance

JPype's Unicode classpath loader can omit CodeSource locations. The runtime accepts
that specific JPype loader only after resolving every matching class resource via
JarURLConnection and verifying each complete JAR hash against the bundled engine.
Unknown loaders, loose classes and conflicting archives fail. Native classpath
locations use their CodeSource URI. This preserves the same engine-identity gate
for installed paths containing spaces or non-ASCII characters.

### JP-A3 workflow syntax acceptance

The first v3.8.0 hosted attempts rejected ci.yml before creating jobs: the
plain run scalar contained a colon followed by a space in --only-binary=:all: -r.
Extend [.github/workflows/ci.yml](../.github/workflows/ci.yml) with a block scalar
for that command. Extend [the workflow regression owner](../tools/quality/test_python_workflow.py)
to reject unquoted run scalars containing YAML mapping tokens. Validate the entire
file using an available YAML parser locally; that check does not establish hosted
execution. Preserve the pushed tag and all publication gates.

Requirement: [JP-R7](wiki/Requirements.md#jp-r7). Task: [JP-T5](development/checklist.md#jp-t5).

### JP-A3 cross-platform validation recovery

Run [47464234617](https://github.com/Comcast/Oscar/actions/runs/47464234617)
identified two setup-fixture assumptions on macOS and a JPype native-library load
failure under a non-ASCII Windows dependency installation. Extend
tools/quality/test_python_setup.py to resolve physical temporary roots and fake
uname/Linux inside the apt prerequisite fixture. Preserve the Linux-only installer
contract; no host package commands run in these tests. Extend tools/python/validate.py
to use an ASCII installation directory on Windows and fail before downloads if its
physical parent is non-ASCII. Other hosts retain the Unicode installation probe.
Reuse all wheel categories, examples and Unicode payload/JAR/cache lifecycle probes.
Add tools/quality/test_python_validation.py for platform-path selection and early
rejection without executing package setup. No runtime, codec or dependency changes.

JPype 1.7.1's Windows native-extension discovery uses platform narrow/short paths
([pinned source](https://github.com/jpype-project/jpype/blob/v1.7.1/native/common/jp_context.cpp#L181-L208)).
This validation restriction does not satisfy non-ASCII Windows dependency-install
acceptance under JP-R3. Keep that limitation and the native rerun/release gate
explicitly pending under JP-T6; do not drop a matrix target or suppress failures.
Requirements: [JP-R3](wiki/Requirements.md#jp-r3),
[JP-R6](wiki/Requirements.md#jp-r6), [JP-R7](wiki/Requirements.md#jp-r7).

## PYS-A1

Adopt PDE revision 2c3c056a4bc2300681e9f5c5a13f98489e1bf036 and reviewed local
semantic-return additions read-only, retaining exact source hashes. Copy its
Python specialization into skills/coding-style/references/python.md and retain the
separate python-coding-style discovery entrypoint with OSCAR overrides. Copy the
central QA engine closure (runner, contracts, components and Git candidate adapter)
under tools/dev-scripts/qa/ with original notices and recorded upstream/local hashes.
The tools/sw-qa.sh entrypoint uses .foundation.json python_qa; native tool settings
remain in python/pyproject.toml and focused tooling configuration. Extend the
existing install.sh Python development pin closure with Ruff. No runtime dependency
or new documentation generator is introduced.

Initial enforcement covers python/src/oscar, python/examples, tools/python, the
imported QA engine and new QA regressions. Keep legacy support tooling/tests and
archived benchmark harnesses as explicit adoption debt; do not reformat evidence.
Run the entire existing behavioral suite regardless of incremental lint scope.
Define ConfigurationWireName/JavaConfigurationCode, ConfigurationTypeEntry and
ConfigurationTypeManifest in types.py; all manifest producers reuse the typed entry
conversion and return the named manifest instead of primitive dict signatures.
ValidatedConfigurationPaths names source/destination roles; codec/file outputs,
CPU sets, engine origins and JNI callbacks reuse shared semantic result types.
Standalone wheel tooling owns BuiltWheelPath without importing the runtime.
Move shared CPU/JVM finite domains to the existing types.py owner, retaining runtime
re-exports and existing Enum identities/values. Add explicit instance/ClassVar
contracts, meaningful private documentation and readable compatible __all__.
JPype's generated classes/Java reflection remain the only narrowly documented
dynamic boundary; public inspection returns a named opaque JavaClassHandle and typed callers
receive validated scalar/domain results. Do not introduce unchecked casts or widen
public API types. Keep the existing Java engine and lifecycle rules unchanged.

Save and push reuse exact-tree QA through the copied Git adapter, retaining OSCAR
helper syntax and all existing checks. Source validation and CI invoke the same
policy rather than duplicating linter lists. Missing enabled tools block acceptance.
No bypass is authorized. The policy remains separate from scientific and native
platform acceptance. Validate the installed wheel, API parity, type re-exports,
strict typing failures, missing-tool/failed-check behavior and candidate-tree guards.

Requirements: [PYS-R1](wiki/Requirements.md#pys-r1).

```arc
[
  {
    "id": "PYS-A1",
    "kind": "architecture",
    "anchor": "pys-a1",
    "title": "Python standards and central QA ownership",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "PYS-R1"
    ]
  }
]
```

## CIP-A1

The v3.8.2 tag run [47674722132](https://github.com/Comcast/Oscar/actions/runs/47674722132)
failed Unix quality fixtures and Windows installed lifecycle validation. Reuse and
extend the following existing owners; do not bypass tests or alter protocol code.

| Owner | Disposition and responsibility |
| --- | --- |
| tools/quality/test_python_standards.py | Extend the disposable push fixture with real prerequisite suites; retain intentional failing QA and an untouched local remote. |
| python/src/oscar/runtime.py | Extend cache startup transport using an ASCII percent-encoded file URI in oscar.snmp.cache.path; compare the exact startup property and decode through Java File/URI before filesystem policy checks. |
| src/com/comcast/oscar/netsnmp/NetSNMP.java | Extend the existing cache file owner to accept file URIs alongside unchanged native-path overrides; use java.io.File(java.net.URI), without a second path parser. |
| src/test/java/com/comcast/oscar/netsnmp/NetSNMPResourceTest.java | Extend independent Unicode/space/percent URI, invalid URI and legacy path assertions. |
| python/tests/integration/lifecycle_worker.py | Extend fresh-process probes for both startup representations, unchanged cache bytes, classpath rejection and cleanup. |
| python/tests/integration/test_lifecycle.py | Extend installed/source probe registration; the parent owns probe directories and removes copied JARs only after the child process exits, retaining every previous mode. |
| docs/user/python.md | Explain both compatible startup representations and lifetime/validation requirements. |
| .github/workflows/ci.yml | Extend only the macOS Intel job budget to 45 minutes; all other matrix jobs retain 30 minutes, with unchanged tests and individual probe bounds. |

JNI startup options use the platform encoding; JPype 1.7.1 forwards UTF-8 strings.
Use ASCII URI transport to avoid Windows code-page reinterpretation, while retaining
the caller's actual Unicode directory. Java File(URI) remains the filesystem decoder
on both sides. Exact startup identity, private-directory checks and pre-class-load
cache configuration remain mandatory. Legacy native paths remain accepted. The
non-ASCII Windows native dependency-install limitation remains separate.

Pinned evidence: [JPype startup](https://github.com/jpype-project/jpype/blob/v1.7.1/native/python/pyjp_module.cpp),
[JNI options](https://docs.oracle.com/en/java/javase/21/docs/specs/jni/invocation.html).
Requirements: [CIP-R1](wiki/Requirements.md#cip-r1).
Task: [CIP-T1](development/checklist.md#cip-t1).

```arc
[
  {
    "id": "CIP-A1",
    "kind": "architecture",
    "anchor": "cip-a1",
    "title": "Hosted QA fixture and Unicode JVM cache recovery",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "CIP-R1"
    ]
  }
]
```

The first recovery [branch run](https://github.com/Comcast/Oscar/actions/runs/47677628107)
confirmed cache transport on Windows but found a retained copied-JAR lock.
Fresh-process JVM shutdown does not guarantee DLL/JAR handle release. The parent
probe runner owns the temporary root through subprocess completion; worker probes
never delete their own loaded engine. Cleanup failures remain test failures.

Recovery acceptance: [47678895011](https://github.com/Comcast/Oscar/actions/runs/47678895011)
passed CodeQL, wheel creation and all eight platform jobs at
893cb0a559843b6aa79f8c0fe7b99b52b5408c9d. Intel completed just below its 30-minute
job bound. Allow that target 45 minutes for host variation; preserve every test,
individual 120-second lifecycle probe and publication dependency. The subsequent
release must rerun this unchanged validation graph on its own tagged revision.

## N41-A1

Historical accepted design, superseded by [FREQ-A1](architecture.md#freq-a1).
Original design: [TLV 41](development/tlv41/design.md). Registry-owned optional
displayFormat describes numeric presentation without changing byte_array codecs or
the existing nine-field TlvDefinition constructor. Typed metadata and representation
selectors reach Python through JPype; Java owns conversion and validation.
Dynamic decode handles must die inside the active operation guard, before worker
JNI detachment; host-owned attachments remain untouched. Parser
instances retain wire order and parent-local cardinality. Direct TlvDisassemble
uses existing bounded decoding for each actual type-41 root occurrence; other
legacy grouping contracts remain intact. Descending ranges are an
explicit user-approved extension to both pinned MULPI issues. Canonical history
and local evidence policy remain intact. Requirements N41-R1 through N41-R5 link
the dependency-ordered N41-T1 through N41-T5 delivery.

```arc
[
  {
    "id": "N41-A1",
    "kind": "architecture",
    "anchor": "n41-a1",
    "title": "TLV 41 numeric presentation with ordered instance ownership",
    "owner": "integration-lead",
    "state": "Superseded",
    "requirements": [
      "N41-R1",
      "N41-R2",
      "N41-R3",
      "N41-R4",
      "N41-R5"
    ],
    "historical_state": "Active",
    "successor": "FREQ-A1",
    "reason": "Retain the accepted delivery at c338ac3 and every original receipt; the user replaced its byte-array/default-hex contract with the integer contract. Ordering, metadata, JPype and scientific tests remain in use.",
    "reference": "2026-12-08 user-directed integer migration"
  }
]
```

## BF-A1

Extend the existing [JPype architecture](architecture.md#jp-a1), not a second runtime.
[Binary-first plan](development/python/binary-first.md) owns public structural
fixtures and an opt-in private path. Java retains encoding and integrity; Python
assertions use memory-only operations with payload-free private diagnostics.
Requirement: [BF-R1](wiki/Requirements.md#bf-r1).

```arc
[
  {
    "id": "BF-A1",
    "kind": "architecture",
    "anchor": "bf-a1",
    "title": "Binary-first public and private JPype fixtures",
    "requirements": [
      "BF-R1"
    ],
    "owner": "integration-lead",
    "state": "Active"
  }
]
```

## FREQ-A1

User-directed successor for numeric presentation: numeric scalar frequencies, port
numbers, range bounds/steps and numeric type selectors use integer codecs. Container
structure and opaque bytes remain distinct. The declared payload width owns integer
serialization. N41 ordering, metadata, APIs and historical evidence are retained; its
byte-array presentation decision is superseded for these numeric fields.

Extend DictionaryTLV, the existing TlvAssembler integer branch, TlvDisassemble and
NumericTlvValue; retain the exporter and JPype APIs. Integer default export is plain
decimal; explicit hexadecimal remains selectable and decimal: remains an alias.
Bare digit-only input now means decimal under integer codecs; legacy hex examples
use explicit brackets, avoiding guesses. Convert all frequency leaves, including
legacy DOCSIS/DPoE entries; deprecated FrequencyOffset remains deprecated without a
new operational-support claim. Do not change container codecs or unrelated fields.

Create tools/quality/check_frequency_codecs.py and its unittest owner. The script
reads all catalogs, detects matching leaves by name and actual child/reference
structure, reports path/name/codec findings and returns nonzero. It never writes.
The existing configurable QA runner invokes it from sw-qa; no new dependency.
Requirement: [FREQ-R1](wiki/Requirements.md#freq-r1).

```arc
[
  {
    "id": "FREQ-A1",
    "kind": "architecture",
    "anchor": "freq-a1",
    "title": "Integer frequency scalars and read-only registry QA",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "FREQ-R1"
    ],
    "predecessors": [
      "N41-A1"
    ]
  }
]
```

## CI41-A1

The failure in [v3.8.4 run 48187997907](https://github.com/Comcast/Oscar/actions/runs/48187997907) is test-owned: Tlv41ApiTest.codec changes the JVM cache-path property without restoring it. Extend that existing test class with per-test capture/restoration and an end-of-class no-leak assertion. Reuse NetSNMPResourceTest unchanged as an independent downstream cache/resource consumer. Production NetSNMP, EmbeddedCodec, registry and codec behavior remain unchanged. Requirement: [CI41-R1](wiki/Requirements.md#ci41-r1).

```arc
[
  {
    "id": "CI41-A1",
    "kind": "architecture",
    "anchor": "ci41-a1",
    "title": "Isolate TLV 41 test JVM cache configuration",
    "owner": "integration-lead",
    "state": "Active",
    "requirements": [
      "CI41-R1"
    ]
  }
]
```
