# In-memory configuration API tests

Run from the repository root:

```bash
mvn -B -Dtest=ConfigurationApiRoundTripTest,SnmpExportTest test
```

`ConfigurationApiRoundTripTest` creates synthetic text, compiles it with
`ConfigurationFileImport` and `ConfigurationFile`, then passes the resulting
bytes to `ConfigurationFileExport`. Exported text is imported unchanged and
compiled again. Two successive round trips must preserve the complete binary,
including compiler-generated integrity fields and padding.
No configuration files, customer data, or external services are used.

| Family | Editions tested | Representative content |
| --- | --- | --- |
| DOCSIS | 1.0, 1.1, 2.0, 3.0 | Network access and SNMP values |
| DOCSIS | 3.1 | SNMP and nested upstream/downstream service flows |
| DOCSIS | 4.0 | Service class, rate units and nested AQM |
| DPoE | 1.0, 2.0 | SNMP and nested service flows |
| DPoG | 1.0 | SNMP and nested service flows |
| PacketCable | 1.0, 1.5, 2.0 | Delimiters, Snmp11, Snmp64 and generated hash |

Pass the explicit configuration type to the exporter. PacketCable editions
cannot be identified from their common delimiter alone; deprecated automatic
detection still emits `PacketCable-X.X`. DPoE 1.0 and 2.0 use the existing shared
DPoE catalog. DPoG has a dedicated parser/compiler/export path; see the
[DPoG guide](../../wiki/DPoE-&-DPoG.md) for constraints and additional tests.

These tests verify representative API behavior, not every TLV or device
interoperability. The shared key and all SNMP values are synthetic lab values.
DOCSIS 4.0 uses its currently supported catalog rather than assuming all
legacy DOCSIS entries are present.

## SNMP lookup resource protection

`NetSNMPResourceTest` checks the tracked OID map for duplicate JSON keys,
trailing data, invalid OID/name pairs, required security mappings, and readable
one-entry-per-line formatting. Maven tests use a separate mutable cache under
`target/test-snmp-cache/res/`, selected by `oscar.snmp.cache.path`, so lookup
activity cannot rewrite the tracked `res/DottedTextualNetSNMPMap.json`.
Runtime cache writes sort keys and retain readable JSON formatting.

## CVC binary preservation regression

Run `mvn -B -Dtest=CvcApiRoundTripTest test`. Synthetic byte arrays exercise
manufacturer CVC (32), co-signer CVC (33), manufacturer chain (81) and
co-signer chain (82), separately and together, at
1, 253, 254, 255, 508, 1025 and 2409 bytes. Tests check fragment lengths and payload
order independently, then compare complete binaries byte for byte after two
unchanged text round trips, including MICs and padding. No certificate files
are read; these tests do not validate DER syntax, signatures or certificate trust.
The 254-byte fragmentation expectation follows CM-SP-MULPIv3.1-I21-201020,
sections C.1.2.10 and C.1.2.11 for legacy CVCs, and
CM-SP-MULPIv3.1-I25-230419, C.1.2.21 and C.1.2.22 for chains.

The exporter flushes each contiguous fragment group before switching TLV types,
clears its payload buffer, and starts the next group independently. Tests cover
both certificate orders and raw inputs ending without an EOF marker, as well as
finalized configurations. All 56 cases must preserve bytes exactly. This guards
against the former loss of adjacent CVC entries and duplication of NetworkAccess.

The DOCSIS chain text names are `ManufacturerCVCChain` and `Co-signerCVCChain`.
They use the same hexadecimal payload syntax as the legacy CVC fields.
`Docsis31CvcChainTest` also checks independent, repeated TLV 53.2 containers
with IPv4 and IPv6 address/mask pairs. See the
[DOCSIS 3.1 coverage audit](../../../skills/oscar-docsis-31-config-tlvs/references/coverage-audit.md)
for the exact source editions and coverage limits.


## I25 configuration encoding regression

`Docsis31I25CatalogTest` checks the Table 108 configuration inventory, excluded
REG-only/reserved additions, repeatable metadata and the edition/source hash.
`Docsis31I25WireTest` uses explicit wire fragments for new configuration families,
including repeated ASF/HQoS children, channel selection, light sleep, AQM and
SYNC IPv4/IPv6. These fragments test codecs; they are not complete profiles.

## Exact text output

`ConfigurationFileExportTextTest` adds character-for-character output checks to
binary round trips: indentation, full TLV paths, repeated containers, SNMP 11/64,
certificate text, quote-safe comment suppression and family headers. It also
checks bounded lookup, constructor errors and disk-write behavior. See
[text export](../../user/text-export.md) and the fixed fixtures under
`src/test/resources/export-text/`.

## Raw SNMP builder regression

`TlvBuilderSnmpTest` tests the public OID-based builder overloads directly.
It checks a literal Snmp64 byte fixture, both length widths, complete BER payloads
at 255/256 and 65535/65536 bytes, multibyte strings, numeric ranges, IP addresses,
and unchanged builder state after rejected input. These are synthetic TLV
fragments, not complete provisionable configuration files.

Run with `mvn -B -Dtest=TlvBuilderSnmpTest test`. The initial nine regression
cases produced eight failures against the old implementation before the fix.

## Hexadecimal display regression

`HexDumpTest` checks exact row layout at 16-byte boundaries, nonzero offsets,
ASCII limits, every byte value, fixed-width conversions, input immutability and
invalid ranges/hex. Seven failing cases were reproduced before fixing the
implementation. See [hexadecimal display](../../references/hex-dump.md) and its benchmark record.

## Public PacketCable interoperability fixtures

`PublicPacketCableRoundTripTest` tests two unchanged binaries from the independent
[rlaager/docsis project](https://github.com/rlaager/docsis), pinned to commit
`94e8845838c0bea2c12e8002001f04a62ca1e3d0`. The digit-map and TLV-64 fixtures
are tested under explicit PacketCable 1.5 and 2.0 profiles, with SHA-256 checks
and exact binary → text → binary comparisons. Tests require no network and use
numeric OIDs rather than host-specific MIB name resolution.

See [fixture provenance and license](../../../src/test/resources/packetcable-public/README.md)
for source links, unchanged text inputs, hashes and coverage limits. These tests
exercise common SNMP and delimiter encodings, not device provisioning validity,
2.0-only fields or embedded DOCSIS payloads. Run with:

```bash
./mvnw -B -Dtest=PublicPacketCableRoundTripTest test
```

## Python public API parity

`OscarCodec` calls existing Java import/export/compiler owners through JPype1.
`PythonReferenceTest` independently calls those Java APIs and shares the original
ConfigurationApiRoundTripTest/CvcApiRoundTripTest providers. It writes synthetic
reference JSON under ignored target/python-reference/ and never invokes Python
or EmbeddedCodec. Expected bytes/text do not come from the wrapper under test.

| Independent authority | Class-based Python coverage |
| --- | --- |
| ConfigurationApiRoundTripTest | All 12 editions; exact Java binary/text parity; two successive unchanged full-byte iterations |
| CvcApiRoundTripTest | All 56 sizes/certificate-order cases; two complete byte-identical iterations |
| PublicPacketCableRoundTripTest | Four original fixture/edition combinations; pinned SHA-256 and two import-only iterations |
| VendorExtensionRoundTripTest | 26 opaque/unknown/nested cases; bytes/order and malformed-input checks |
| Original subprocess wheel | Immutable binary/text digests for all 98 vectors, plus two Unicode input/key references |
| Existing SNMP/resource/export/MIC/DPoG/PacketCable Java tests | Original authorities retained; all-byte conversion, Unicode, isolated cache, sensitive logging and typed errors complement them |

Every named round-trip case constructs OscarCodec with an explicit ConfigType,
compares its first encode against independent Java bytes, then performs two
memory-only decode/encode iterations without text repair, intermediate files or
normalization. Comparisons include ordering, nested/repeated TLVs, type/length
widths, SNMP, MICs/PacketCable hashes, EOF and padding. Python returns native
bytes/str and keeps Java objects internal. None requests unfinalized import-only
encoding; supplied strings select existing Java commit/finalization. Source
fixtures remain unchanged and are excluded from the wheel; their
[GPLv2 provenance](../../../src/test/resources/packetcable-public/README.md) remains intact.
Synthetic certificate preservation is not trust, DER or signature validation.

JPype tests use fresh Python worker processes where JVM state must be isolated.
They cover lazy/single/concurrent startup, instance/type/secret isolation,
compatible/incompatible pre-existing JVMs, classpath/dependency identity,
Unicode classpaths, native header/architecture checks, old/missing Java,
startup failures, no restart, fork rejection, spawn, cache lifetime and logging.
Test subprocesses isolate JVM lifecycles; production never launches Java processes.
Non-ASCII SNMP data follows the existing Java hex-text export policy and retains
complete UTF-8 binary bytes. The original subprocess wheel verifies that behavior.

Set up the optional development environment and generate independent references:

```bash
./install.sh --python --development
./mvnw -B -Dtest=PythonReferenceTest,EmbeddedCodecTest test
PYTHONPATH=python/src .venv-python-build/bin/python -m unittest discover -s python/tests/unit -v
```

Build and validate the actual installed wheel outside the checkout:

```bash
.venv-python-build/bin/python tools/python/build_wheel.py
.venv-python-build/bin/python tools/python/validate.py --wheel dist/python/oscar-<version>-py3-none-any.whl
```

Validation first resolves prebuilt JPype/packaging wheels into a local wheelhouse,
then installs the OSCAR wheel **offline** with --no-index, --find-links and
--only-binary=:all: into a fresh environment. Unix hosts use a Unicode/spaced
installation path; Windows uses an ASCII installation because pinned JPype1
1.7.1's native-library loader failed in the Unicode venv during the v3.8.1 run.
Windows non-ASCII dependency installation remains pending. Unicode configuration,
engine-JAR and cache probes remain enabled on every target. The validator
removes source PYTHONPATH/OSCAR_JAR overrides, runs installed unit/integration/
roundtrip/packaging tests, pip check, all four examples and a mocked getpass
example path. Missing reference vectors fail instead of skipping coverage.

Use --offline --wheelhouse DIRECTORY to prohibit dependency downloads entirely.
--category selects unit/integration/roundtrip/packaging; default all includes
examples. Repeat --name-pattern for OR-combined unittest filters when bounded
receipt capture is needed. Discovery explicitly imports tests.packaging under
the tests namespace so it cannot shadow JPype's real packaging dependency.

Style/type/governance checks:

```bash
.venv-python-build/bin/python -m black --config python/pyproject.toml --check python/src/oscar python/tests python/examples python/benchmarks
.venv-python-build/bin/python -m black --check tools/python
.venv-python-build/bin/python -m mypy --config-file python/pyproject.toml python/src/oscar
python3 tools/quality/check_governance.py
```

The repository gate is tools/run-all.sh; ordinary ./mvnw verify remains Java-only.
CI builds one wheel and consumes that same candidate across matching Python/JVM
architectures on Ubuntu, Windows and macOS before release attachment. Prepared
workflow files do not prove hosted execution. See the
[delivery checklist](../checklist.md#current-jpype-migration),
[actual migration evidence](../python/jpype-review.md) and
[benchmark method/results](../../benchmarks/python-jpype/README.md).

## TLV 41 and binary-first additions

[Current integer codec acceptance](../frequency-integers.md) retains the
[historical TLV 41 coverage](../tlv41/validation.md) for all seven numeric leaves,
independent fixed-width vectors, ordinary decimal/explicit hex identity, both
editions, mixed repeated instances, direct disassembly, actual CLI and all four
Java/Python memory representation combinations. Public examples are synchronized
with test fixtures and checked for their fragment/finalized status.

[Binary-first fixture procedure](../python/binary-first.md) keeps the customer
original ignored and compares parameters without payload-bearing diagnostics.
The public fixture is entirely synthetic and independently reproduced by direct
Java APIs plus JCA digest checks. It includes nested service flows, two SNMP
coexistence parents with repeated address rows, opaque data, an eRouter extension,
the full 25-octet TLV 41 range, MICs and EOF. Both passes require complete signed
binary equality for this public fixture. Opt-in private tests require exact
parameter preservation but cannot regenerate the unknown provisioning key or
claim full signed-file equality. No input repairs are made between API calls.
