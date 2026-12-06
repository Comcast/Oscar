# Python standards adoption

The [canonical architecture](../../architecture.md#pys-a1),
[requirement](../../wiki/Requirements.md#pys-r1) and
[delivery task](../checklist.md#pys-t1) own this incremental adoption.
PDE revision `2c3c056a4bc2300681e9f5c5a13f98489e1bf036` and subsequent local
semantic-return additions were inspected read-only. The later worktree bytes
are identified by source hashes, independently of committed HEAD.
The complete Python specialization and QA procedure are copied locally, with
upstream and adapted hashes in [provenance](../../../skills/pde-reference/provenance.json).
The separate [Python skill](../../../skills/python-coding-style/SKILL.md) remains
discoverable and routes to the single [standards owner](../../../skills/coding-style/references/python.md).

## Reuse and enforcement scope

| Owner | Disposition and responsibility |
| --- | --- |
| `python/src/oscar/types.py` | Extend the existing shared domain owner with CPU architecture and JVM state; preserve runtime re-exports and existing Enum semantics |
| `python/src/oscar/runtime.py` | Keep lazy JVM, synchronization, provenance and redaction owners; add explicit ClassVar contracts and private documentation |
| `python/src/oscar/codec.py` | Preserve public signatures, input validation and atomic publication; document private ownership and instance attribute types |
| `python/src/oscar/__init__.py` | Preserve the export sequence and compatibility aliases; use a narrow Black exclusion for paired export layout |
| `python/examples/`, `tools/python/` | Enforce native Ruff and strict mypy; retain existing packaging/setup/validation owners |
| `tools/dev-scripts/qa/` | Copy the complete runner/contract/component/Git-adapter execution closure, retaining SPDX NOASSERTION notices and native 110-column policy |
| `tools/sw-qa.sh`, `.foundation.json` | One QA entrypoint and enabled-check inventory; native configs retain rule ownership |
| `tools/git/`, `scripts/ci-verify.sh`, CI wheel producer | Reuse exact candidate QA and the central policy; retain all other checks and OSCAR helper syntax |

Ruff 0.11.13 is added only to the development requirements. Existing Black/mypy
pins and the Python 3.10 baseline are retained. No Pydantic dependency is needed:
validated RuntimeOptions already owns the codec's structured discovery inputs,
and Java remains the configuration parser/compiler. All runtime requirements
and the existing Java/Python transport/lifecycle contracts remain unchanged.

## Dynamic boundary and manual review

JPype generates Java classes and reflection objects at runtime without complete
static stubs. The existing runtime module remains the single integration owner;
only private handles/resolution/provenance/error-translation use Any. The narrowly
scoped native-config exception does not relax strict checking or allow Any in
public signatures. The compatibility inspection method returns opaque object;
codec operations return checked bytes, text, domain selectors or scalar manifests.
No unchecked casts or type-ignore comments are introduced. Engine identity,
thread cleanup, secret isolation and sanitized failures retain behavioral tests.

Manual review covers private helpers not diagnosed by public-only documentation
rules, attribute initialization, Enum/public import compatibility, export order,
semantic names and allocation/retention. Public declarations keep useful contract
banners. Binary/source fixtures and scientific archive bytes remain untouched.

## Running QA

From the OSCAR root, use `bash tools/sw-qa.sh --list` or `--check-only` for
inspection, and `bash tools/sw-qa.sh` to execute all configured checks. Generated
source-bound reports live under ignored `build/python-qa/`; exact Git candidate
reports live under `.git/python-qa/`. PASS requires actual execution. Missing
managed tools block; diagnostics fail; inspection/SKIPPED cannot satisfy acceptance.

`./install.sh --python --development` supplies the selected binary-only tool
closure in `.venv-python-build`; the full development profile includes it.
The existing native CI matrix and full Java/Python tests remain acceptance owners.
Local source QA is not hosted macOS/Windows or release-publication evidence.

## Remaining adoption debt

Unchanged legacy Python under `tools/{release,maintenance,quality}/`, copied ARC
and environment helpers, existing test bodies and the historical benchmark harness
are outside the initial Ruff/mypy style certification. They still execute their
existing behavioral checks; Python test/benchmark formatting remains enforced.
New QA regressions and materially changed interfaces follow the new standard.
Expand the declared policy and fix debt when changing another owner; do not hide
new diagnostics in a baseline. No diagnostic baseline or bypass is adopted here.

The unchanged comparison harness intentionally supports both the historical
subprocess API and JPype. Its typed summary interface is reused; legacy internal
diagnostics are explicitly outside PYS-R1 through the narrow compare import
policy. Its source and historical evidence are preserved. Archive hashes and
expected measurements are independently checked. Non-ASCII Windows JPype dependency
installation and native release acceptance remain [separate pending gates](../checklist.md#jp-t6).

## Native format constants and setup isolation

Native signature names and dimensions in runtime.py now distinguish ELF, PE and
Mach-O facts from existing adapter read/admission limits. Apple's FAT_MAGIC,
FAT_CIGAM, FAT_MAGIC_64 and FAT_CIGAM_64 are named explicitly. A fat_arch record
is 20 bytes and fat_arch_64 is 32 bytes; these are record widths, not CPU widths.
Independent byte fixtures exercise both byte orders and both table layouts.

An inherited PYTHONPATH exposed another checkout's metadata during initial pip
checks, including in a fresh venv. Pip probes/setup now use Python isolated mode
(-I), preserving the caller's environment while checking only the selected venv.
The regression requires that isolation flag; dependency setup is also exercised
in a fresh project-local checkout fixture without deleting existing environments.

The user's manifest-type clarification is implemented in the same types.py owner:
ConfigurationWireName and JavaConfigurationCode give scalar domain identity,
ConfigurationTypeEntry defines one tuple association, and ConfigurationTypeManifest
defines the complete mapping. Runtime producers share one entry conversion and
manifest builder. Python values remain ordinary str/int/tuple/dict for compatibility;
NewType enforces static distinction, not additional runtime validation.

ValidatedConfigurationPaths is a named tuple record with SourceConfigurationPath
and DestinationConfigurationPath fields. File methods access source/destination
by role, retaining tuple unpacking and ordinary Path values. EncodedConfiguration,
ConfigurationText, ConfigurationFileContent and PublishedConfigurationPath name
codec/file results; CPU sets, engine JAR origins and JNI callback tuples also reuse
central semantic definitions. BuiltWheelPath belongs to the independent standalone
tooling owner, tools/python/tool_types.py, so setup/build tools do not import the
codec or shadow the standard library's types module. Generic CLI exit statuses
and context-manager plumbing keep native framework types.
