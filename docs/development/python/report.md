# Python encode/decode implementation report

> Historical subprocess delivery record. Preserve its original findings and counts.
> Current class-based JPype behavior and acceptance are in [the migration report](jpype-review.md)
> and the [canonical JP architecture](../../architecture.md#jp-a1).

Final local acceptance captures have passed. The completed local checks below are
reconciled with the original [checklist](../checklist.md); this report is subordinate.

## Governance

The initial clean OSCAR checkout was 1545307, Maven version 3.7.9, Java 21.
Local PDE revision cf8273f985c7512f008db0ea6977d42800b51e13 supplied the current
standards. PDE was inspected read-only and remains unchanged. Eighteen applicable
standards skills, supporting references/templates and the local ARC tools were
copied into OSCAR. Python guidance itself was copied into a separate operative
[python-coding-style skill](../../../skills/python-coding-style/SKILL.md), not a
link-only wrapper. Discovery aliases resolve exclusively within OSCAR.

Before implementation, OSCAR had architecture prose and runtime requirements,
but no ARC registration or delivery checklist. Its original authorities now remain:

- [docs/architecture.md](../../architecture.md): original architecture plus GOV-A1 and PY-A1..PY-A3.
- [docs/wiki/Requirements.md](../../wiki/Requirements.md): original runtime requirements plus GOV-R1 and PY-R1..PY-R7.
- [docs/development/checklist.md](../checklist.md): the one current task/status owner, GOV-T1 and PY-T1..PY-T5.

Forward and reverse requirement/task/architecture links, dependencies, source/test
ownership, compatible revisions, historical receipts and original-text snapshots
are validated by the copied local engine. Existing protocol skills, sources,
manifests and historical implementation/test records remain in place. Adoption
is explicitly **staged** for old architecture/runtime prose; it is not full legacy
ARC compliance. The new Python/governance scope is fully structured. Verbatim ARC bytes/logs are protected against Git newline conversion and
log-whitespace rewriting. The default
registered validation owner is tools/run-all.sh. Source provenance, local reference
adaptations and retained notices are recorded in the
[adoption record](../pde-adoption.md) and
[provenance manifest](../../../skills/pde-reference/provenance.json).

## Architecture and API

The existing CLI was rejected for this boundary because it requires configuration
files, emits banners/diagnostics and accepts file-based key arguments. The new
three-file Java adapter delegates to ConfigurationFileImport, ConfigurationFile,
ConfigurationFileExport, TlvBuilder, TlvVariableBinding, TlvDictionary and their
existing compiler/registry owners. No existing Java production file, public
signature, Maven coordinate, POM, artifact entry point or CLI behavior changed.
The only existing Java edits are package-private test-provider access for shared
vectors. Maven/wrapper files contain no Python dependency; normal Java builds and
tests remain independent of Python. External OSCAR-UI consumers were not rebuilt.

The five-module Python runtime has no third-party Python dependencies. It exposes:

```python
encode(config_text: str, *, config_type: ConfigType | None = None,
       shared_secret: str | None = None) -> bytes
decode(config_data: bytes, *, config_type: ConfigType | None = None) -> str
encode_file(input_file: str | Path, output_file: str | Path, *,
            config_type: ConfigType | None = None,
            shared_secret: str | None = None, overwrite: bool = False) -> Path
decode_file(input_file: str | Path, output_file: str | Path, *,
            config_type: ConfigType | None = None, overwrite: bool = False) -> Path
```

ConfigType uses explicit stable Enum values validated against all 12 existing Java
constants. Operations, response status and errors use finite typed enums; runtime
options are immutable validated records. Public errors are OscarError,
ConfigurationError, EncodeError, DecodeError, OscarRuntimeError and FileOperationError.
Strict mypy and public annotation/docstring checks validate the typed boundary.

API decisions: shared_secret=None requests unfinalized import bytes; supplying a
string invokes the existing compiler. PacketCable/DPoG can use an empty string for
their existing unkeyed finalization. This keeps the requested signatures and
separates raw fixture preservation from complete-file compilation without text
repair. Shared Docsis/DPoE headers require an explicit edition. Only unique headers
are auto-detected; all binary decoding requires ConfigType. No compatibility
fallback silently selects a protocol edition.

The OSC1 framed UTF-8 JSON/base64 protocol is binary-safe, bounded and separate
from software release versions. Only stdin carries keys. The dedicated process
suppresses inherited diagnostics, returns fixed error categories, isolates SNMP
cache/working state and creates no intermediate configuration files. Shell-based
subprocess construction, persistent services, native bridges and Python codecs
were not introduced. File APIs protect aliases, require overwrite permission and
use atomic publication with failure cleanup.

The existing HexString utility and JDK HexFormat were reviewed/reused in Java
reference paths; Base64 is transport encoding, not a new hexadecimal/TLV codec.
All configuration parsing, validation, MICs, hashes and numeric OID handling remain
Java-owned. The DPoE loss guard reuses the existing inherited-envelope helper,
distinguishing ordinary padding from lost unknown parameters.

## Test coverage and results

Linux x86_64, Python 3.10.12 and Java 21 are the actual local execution scope.
The full Java gate passed 774 tests with two opt-in benchmarks skipped. The
Python unit suite has 18 cases; engine integration has seven, packaging three,
and byte/text parity 98. Bounded accepted receipt groups cover the same 126
unique tests; the default CI invocation still runs the complete suite.

| Explicit edition | Two complete iterations | Independent Java binary/text parity |
| --- | --- | --- |
| DOCSIS 1.0 | Passed | Passed |
| DOCSIS 1.1 | Passed | Passed |
| DOCSIS 2.0 | Passed | Passed |
| DOCSIS 3.0 | Passed | Passed |
| DOCSIS 3.1 | Passed | Passed |
| DOCSIS 4.0 | Passed | Passed |
| DPoE 1.0 | Passed | Passed |
| DPoE 2.0 | Passed | Passed |
| DPoG 1.0 | Passed | Passed |
| PacketCable 1.0 | Passed | Passed |
| PacketCable 1.5 | Passed | Passed |
| PacketCable 2.0 | Passed | Passed |

The shared direct-Java generator independently produces reference bytes and exact
export text using the original Java providers, not the adapter. All final binary
comparisons include TLVs, repeats, ordering, nested lengths, SNMP, generated MICs,
PacketCable hashes, markers and padding. No binary fields are masked or normalized.

CVC coverage is the original 56 combinations of certificate type/order and
1/253/254/255/508/1025/2409-byte synthetic payloads, with two unchanged iterations.
Four pinned public PacketCable fixture/edition combinations retain upstream
revision, SHA-256 and GPLv2 notices. Twenty-six supported vendor/unknown scenarios
mirror the Java cases, including the existing explicitly deferred D4 nested scope.
These are byte-preservation/wire-format results, not certificate trust, device
provisioning or full specification conformance.

Unit/integration/package checks cover primitive selector rejection, malformed
input/response/version/status, missing/incompatible Java, subprocess errors and
timeouts, Unicode/spaced paths, secret redaction, invalid Unicode secrets, raw vs
finalized encoding, cache isolation, source/destination aliases, no-clobber races,
existing output preservation, cleanup, wheel metadata/RECORD and dependency notices.
The invalid-Unicode-secret and minimal-DPoE-padding regressions were demonstrated
failing before their fixes; original outputs are retained in .arc/evidence/.

The earlier complete-run supervisor ended with status 143 before receipt creation;
its successful test output is retained but not accepted as a receipt. Failed/stale
and superseded captures remain distinct from accepted current evidence. See the
[validation history and accepted receipts](validation.md).

## Distribution

[Build, installation, API, troubleshooting and platform instructions](../../user/python.md)
are complete. The optional build uses python/build-requirements.txt in a project-local
environment; the wheel derives its version from the POM, includes the shaded Java
engine and applicable notices, and contains no test fixtures or PDE governance tools.
End users install a downloaded wheel offline with Java 21 and Python 3.10+, without
Maven or compilation. No Java installation or PyPI publication is performed.

The final candidate is dist/python-accepted/oscar-3.7.9-py3-none-any.whl,
6,811,198 bytes, SHA-256
`a418f6bc80487f235172e99c00f02ac649fe7766bd43f6b5554a8e28ad3aa8e2`.
Generated wheels, staging and virtual environments remain ignored. The wheel was
installed with --no-index --no-deps in clean environments, with source overrides
removed; tests, pip check and all four examples use that installed artifact.
Examples: roundtrip_memory.py, encode_file.py, decode_file.py and families_memory.py
under python/examples/. They demonstrate all four families, explicit types,
secret input, errors and overwrite protection.

The existing CI pipeline retains CodeQL/Java checks, builds one candidate wheel,
tests that same artifact across the existing Ubuntu/Windows/macOS matrix, and adds
wheel/checksum assets beside every original JAR/checksum asset after all OS gates.
YAML syntax and source-level dependency/asset guards were checked locally. No hosted
jobs or actual release publication were executed. The py3-none-any file is a local
portable candidate by dependency inspection; cross-platform acceptance remains
mandatory before hosted release publication.

## Remaining work and verified commits

PY-T5 remains explicitly deferred: actual hosted Windows/macOS/Ubuntu results and
tagged-release asset lifecycle verification require a separately authorized push.
Full historical ARC reconciliation remains staged; no legacy scientific acceptance
was invented. Imported PDE tool notices remain unchanged, including NOASSERTION;
this task does not relicense that material or authorize source publication.

Implementation checkpoint: 7d9e68f60aeb8f51a48dde1ab5c5655b62071728,
“Feature: Add typed Python codec and local ARC governance”. The final verified
acceptance commit is reported separately after Git confirms it. No push, tag,
merge, release publication or system-wide installation is authorized or performed.

## New and modified file owners

| Scope | Files/owners |
| --- | --- |
| New Java process adapter | src/com/comcast/oscar/python/Bridge.java, ConfigurationType.java, Protocol.java |
| New Python public runtime | python/src/oscar/__init__.py, codec.py, runtime.py, types.py, exceptions.py, py.typed |
| New optional packaging/validation | python/pyproject.toml, build-requirements.txt, tools/python/build_wheel.py, tools/python/validate.py, python/licenses/ |
| New executable examples | python/examples/roundtrip_memory.py, encode_file.py, decode_file.py, families_memory.py |
| New tests | PythonReferenceTest.java, BridgeTest.java, python/tests/{unit,integration,roundtrip,packaging}/, tools/quality/{check_governance,test_governance,test_python_workflow}.py |
| Existing test-only visibility changes | ConfigurationApiRoundTripTest.configurations, CvcApiRoundTripTest.certificates/payload |
| CI and quality owner extensions | .github/workflows/ci.yml, scripts/ci-verify.sh; original Java stages retained |
| Documentation/navigation | README.md, docs/development/testing/api-roundtrip-tests.md, docs/user/python.md, docs/wiki/development.md, docs/development/README.md and python/ design/validation/report |
| Canonical governance | .foundation.json, original architecture/requirements, new official checklist, .arc/baseline.json and immutable execution artifacts |
| Adopted standards | skills/ plus local .agents/.claude discovery, templates/, copied dev-scripts/arc and environment helper; source hashes retained |
| Preservation and notices | .gitignore, THIRD_PARTY_NOTICES.md, existing source/protocol/fixture notices retained; generated artifacts ignored |

No existing Java production algorithms, parser grammar, registries, POM,
installer behavior, other repository, or published release was modified.
