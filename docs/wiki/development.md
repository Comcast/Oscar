# Development Guide

[README](../../README.md) · [Run the release JAR](Installation.md)

## Checkout and prerequisites

Install Git, a **Java 21 JDK** (including `javac`), and Python 3.
Use a JDK matching the host architecture. Windows and macOS Java instructions
are in the [installation guide](Installation.md). Use the checked-in Maven Wrapper:
`./mvnw` on Linux/macOS or `./mvnw.cmd` in Windows PowerShell. It downloads
the checksum-pinned Maven distribution from `.mvn/wrapper/maven-wrapper.properties`
into the user Maven cache on first use; later runs reuse it. No system Maven
installation or administrator access is needed. On Unix, provide curl or wget,
unzip, and sha256sum or shasum. Windows uses PowerShell.
The repository installer is for Linux, not Windows or macOS.

```bash
git clone https://github.com/Comcast/Oscar.git
cd Oscar
java -version
javac -version
./mvnw -version
```

On supported Linux hosts, install development prerequisites with:

```bash
./install.sh --development
```

To install prerequisites and build the executable JAR:

```bash
./install.sh --build-oscar-jar
```

The build creates local `oscar.jar` and `latest-build` symlinks into `dist/`.
CI publishes a regular `oscar.jar` file. The development installer also provides
GitHub CLI; authentication and publication are separate actions.

## Build and test

Dependency security is checked monthly, on the first day at 08:23 UTC, through
the [Dependency security workflow](https://github.com/Comcast/Oscar/actions/workflows/dependency-security.yml).
Use **Run workflow** to check sooner, or run locally:

```bash
python3 tools/quality/dependency-security.py
```

This resolves dependencies and queries OSV; it requires network access but no
API key. Reports are written to `target/security-audit/`. Exit status is `0`
for no advisory matches, `1` for findings, and `2` for an incomplete scan.
See [scope and limitations](../architecture.md#monthly-dependency-monitoring).

Run from the checkout root (use `./mvnw.cmd` instead in PowerShell):

```bash
./mvnw package
./mvnw test
```

See [in-memory API round-trip coverage](../development/testing/api-roundtrip-tests.md) for the
supported configuration editions and focused test command.

The package step runs tests and builds executable and thin JARs. To run the
current executable build on Linux or macOS:

```bash
java -jar target/oscar-3.2.1-all.jar --help
```

In PowerShell use `java -jar .\target\oscar-3.2.1-all.jar --help`.

Full repository validation uses Bash, the formatter, hygiene checks, and Maven:

```bash
tools/run-all.sh
```

Use the repository's Linux development environment for the complete shell
workflow; Maven alone does not run all tooling checks.

## Artifacts and runtime resources

| Artifact | Purpose |
| --- | --- |
| `oscar-all.jar` / `oscar.jar` | Standalone CLI with runtime dependencies |
| `oscar-thin.jar` | Integration library requiring a dependency classpath |

Release assets include individual SHA-256 checksum files. Neither variant
includes examples or test classes. Build a thin-JAR classpath locally with:

```bash
./mvnw dependency:copy-dependencies -DincludeScope=runtime -DoutputDirectory=target/lib
java -cp "target/oscar-3.2.1.jar:target/lib/*" com.comcast.oscar.cli.Main --help
```

Windows classpaths use `;` instead of `:`. Downloaded thin JARs likewise require
their runtime dependencies; they are not standalone replacements for `oscar.jar`.

See [resource maintenance](../../res/README.md) for the bundled SNMP map and
runtime cache; do not maintain a duplicate map in a consuming application.

| Directory | Contents |
| --- | --- |
| `target/` | Maven output |
| `dist/` | Packaged release artifacts |
| `output/` | Generated examples and test output |

`tools/clean.sh --all` removes generated outputs. Use it only when cleanup is
intended, not as a prerequisite for every build.

## Examples and API development

Use [CLI Examples](CLI-Examples.md) for DOCSIS lab profiles and compile/decompile
commands. The public lab key is not a production credential; `-k` takes a file.
Read [MIC verification](../user/mic-verification.md),
[SNMP value export](../references/snmp-value-export.md), and
[DOCSIS 4.0 coverage](../development/docsis40-implementation.md) for API
behavior and current limitations. Passing fixtures does not establish device
interoperability.

## Version bumps

The release version is defined only in `pom.xml`. Maven generates
`oscar-build.properties`; `BuildInfo.version()` and the CLI banners read it.
Run Maven `process-resources` before launching compiled classes from an IDE;
the legacy Ant build is not a supported version-metadata build path.
Missing or unfiltered metadata fails explicitly instead of reporting a stale version.

Use Python 3 and the bump-only helper to update the POM and current documentation
references. Java source is not rewritten:

```bash
tools/bump-version.sh --bump minor --dry-run
tools/bump-version.sh --bump minor
```

The default is a patch bump; `--bump major`, `--bump minor`, and `--bump patch`
are supported (`maintenance` is an alias for patch). Alternatively, select a
higher numeric version with `--set-version 4.0.0`. The script validates all
input files before writing, preserves unrelated documentation edits, and works
from any directory when invoked by its path. It does not build, commit, tag,
or push, and dry runs leave files unchanged. Review the diff and run
`tools/run-all.sh` before committing and tagging the release.

After committing, ensure a release tag exists locally, or explicitly publish it
to `origin`:

```bash
tools/update-tag.sh --tag v3.2.1
tools/update-tag.sh -t v3.2.1 --push
```

Tags must start with `v` and have three numeric components. Missing local tags
are annotated on the current commit; existing tags are never moved. `--push`
also checks `origin`, fetches remote-only tags, publishes missing remote tags,
and rejects conflicts. Without `--push`, no remote is contacted. The helper
does not bump versions, commit changes, or publish a GitHub release.

## Prepare a release

Commit the intended changes first. The release helper requires a clean working
tree on `main` or `master`. By default it bumps the patch version, runs checks,
builds, commits, tags, and pushes to `origin`:

```bash
python3 tools/release/release.py --bump maintenance
```

Use `--bump minor` or `--bump major` for larger releases. Inspect without changes:

```bash
python3 tools/release/release.py --next-version
python3 tools/release/release.py --dry-run
```

`--no-push`, `--no-tag`, and `--no-commit` control the corresponding Git actions.
Use `--help` for constraints. Preparing a release is separate from publishing
its GitHub release below.

## Publish a GitHub release

Authenticate GitHub CLI after installing development prerequisites:

```bash
gh auth login
gh auth status
```

Publish an existing pushed tag (compatible with older `gh` versions):

```bash
python3 tools/release/publish-release.py --tag v3.2.1 --dry-run
python3 tools/release/publish-release.py --tag v3.2.1
```

Pushing a version tag automatically starts the unified `ci.yml` pipeline.
No separate publish command is needed for new tags. The helper above is a manual
recovery command: it checks the remote tag, then dispatches the same pipeline
at that tag. It never creates a release ahead of validation. An existing
published release is left unchanged; an existing draft requires review.
`--dry-run` checks GitHub state without dispatching a workflow.

For an old tag that predates the unified workflow, use the original run's
GitHub rerun controls; dispatch requires `ci.yml` to support it at that tag.

This publisher does not bump versions, commit, push tags, or build locally.
Use `tools/release/release.py` for local release preparation and
`tools/update-tag.sh --tag v3.2.1 --push` to publish the prepared tag first.

## Documentation maintenance

Keep the root README focused on user installation and links. Maintain setup,
build, release, and resource details here or in focused linked guides. Follow
[documentation-layout](../../skills/documentation-layout/SKILL.md).

Wiki sources live under `docs/wiki/`. Preview with `tools/update-wiki.sh`; see
[wiki publishing](../development/workflows/wiki-publishing.md) before publishing.

## Push branch changes

After committing, run:

```bash
tools/git/git-push.sh --master
```

This checks and pushes only the current main/master branch; it does not create
or publish a release. See the [Git helper guide](../../tools/git/README.md)
for clean-checkout requirements, validation, and retry behavior.

## Registry architecture

See [embedded-device catalog architecture](../architecture.md#embedded-device-catalogs)
for eRouter composition and the planned eSTB/eMTA extension model.

## QA hygiene scope

`tools/run-all.sh` formats handwritten Java, checks changed SPDX headers and years,
runs quality/release helper tests, compiles/packages, verifies both JAR versions,
and runs JUnit. Generated ANTLR sources are excluded from manual formatting and
header checks, but remain compiled and tested. See the
[QA audit](../development/reviews/qa-hygiene-audit.md) for manual checks and remaining legacy gaps.


## CodeQL before CI and release builds

`.github/workflows/ci.yml` owns one pipeline for master/main pushes, version-tag
pushes, pull requests and manual dispatch. One CodeQL Java analysis gates a
matrix of Ubuntu 22.04/24.04/26.04, macOS 14 Apple Silicon and Windows 11 ARM
(x64 Temurin Java under emulation). Unix jobs retain the formatting, hygiene
and Python tooling checks. Every OS builds JARs and runs JUnit with
`./mvnw -B clean verify`; reports are retained even on failure.

Only a version-tag push or manual dispatch at a version tag can publish.
All OS jobs must succeed, and the tag must be `vMAJOR.MINOR.PATCH` matching
the POM version. The final job builds thin/all JARs, checks their contents,
generates SHA-256 checksums and publishes the release assets with generated
notes. Master/main pushes and pull requests run validation only; they never
publish a JAR release. Failed or cancelled prerequisites block publication.
Runs for the same ref are serialized to avoid overlapping publication.

CodeQL findings go to GitHub Security. A successful analysis containing alerts
does not itself fail this gate; alert severity policy is separate. Disable
GitHub default CodeQL setup if enabled to avoid duplicate analysis. Local lint
and tests do not replace the GitHub OS matrix or the security scan.

```mermaid
flowchart TD
    Event[Branch push, PR, tag push or manual run] --> Scan[CodeQL]
    Scan --> OS[Ubuntu + macOS + Windows checks]
    OS --> Gate{All pass and version tag?}
    Gate -->|Branch or PR| Done[Validation complete; no release]
    Gate -->|Tag matches POM| Jars[Build JARs and checksums]
    Jars --> Publish[Publish GitHub release and assets]
    Scan -->|Failure| Stop[Block downstream jobs]
    OS -->|Failure| Stop
```

The README's unified status badge covers the complete pipeline. Windows tests
use x64 emulation on ARM, not native x64 hardware; no MSI is built by OSCAR.

### Recheck an up-to-date branch

Use `tools/git/git-push.sh --master --force-push` to run local checks even
when origin already has the current commit. This option never passes Git's
force flag, overwrites tags, bypasses checks, or permits uncommitted changes.
The no-change message suggests this option; dirty checkouts still require
committing or stashing first.


## Optional Python wheel

The ordinary Maven Java build/test remains independent of Python. For the
additional wheel, use the project-local optional environment described in the
[Python guide](../user/python.md#examples-and-development). The wheel helper derives
its version from pom.xml and bundles the existing shaded JAR and dependency
notices. End users install the wheel plus JPype1 binary dependencies without
Maven or a compiler. Python and Java must have matching 64-bit architectures.

Run tools/python/validate.py against the built wheel to create an isolated offline
installation, execute unittest categories and examples, and check package metadata.
See [exact parity methodology](../development/testing/api-roundtrip-tests.md#python-public-api-parity).
The CI workflow builds one candidate wheel and tests that same artifact in the
Ubuntu x64/ARM64, macOS ARM64/x64 and Windows x64 matrix before adding it alongside
the tagged Java release assets. Each job selects matching Python/JVM architectures.
The local release helper still performs its documented Java checks/build/tag
preparation; the tagged hosted pipeline owns wheel production/publication.
No Python runtime dependency enters the Maven library. No PyPI publication exists.
Hosted execution/publication remains unverified until actual workflow evidence.

Canonical [ARC registration](../../.foundation.json) retains the original
[architecture](../architecture.md), [requirements](Requirements.md) and
[delivery/status checklist](../development/checklist.md). Apply the copied local
PDE skills and explicit staged-adoption limits before each functional change.

## Optional Python development dependencies

`./install.sh --development` includes JPype1, its packaging dependency and the
pinned wheel/style tools in `.venv-python-build`, including Ruff, Black and strict
mypy. Run `bash tools/sw-qa.sh` for the shared local/CI Python policy; see the
[standards and adoption scope](../development/python/standards.md). Python dependencies use prebuilt
wheels (`--only-binary=:all:`); incompatible hosts fail instead of compiling native
code. Existing Java/Maven builds remain independent of Python. The full development
installer retains its existing Linux host-tool setup and associated privileges,
including Ubuntu python3-venv when venv/ensurepip is unavailable.

For only the project-local Python environment, without host package provisioning:

```bash
./install.sh --python --development
./install.sh --python --development --check
./install.sh --python --development --dry-run
```

Omit `--development` from the focused profile for runtime dependencies alone.
Checks and dry runs create no environment or dependency cache and never start Java.
Python 3.10+ with venv/ensurepip must already be installed for this focused mode.
An existing environment is reused; only missing/different pinned dependencies are
installed. No activation or shell-startup edits are made by Python setup.

For offline Python dependency setup, supply an existing compatible binary wheelhouse:

```bash
./install.sh --python --development --offline --wheelhouse /path/to/wheelhouse
```

The wheelhouse must include both `python/runtime-requirements.txt` and
`python/build-requirements.txt` closures for development setup. Offline here applies
to Python dependencies; it does not make the separate host-tool installer offline.
See [Python integration](../user/python.md) and the
[JPype migration assessment](../development/python/jpype-review.md) for current
API implementation/acceptance status and remaining hosted validation.
