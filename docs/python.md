# Python encode/decode

OSCAR's optional `oscar` wheel provides a typed, standard-library Python adapter
to the bundled Java engine. It contains the shaded JAR and dependency notices.
It requires **Python 3.10+ and Java 21+**. End users need no Maven, Java compiler,
native compiler, source checkout or bridging library. No Java runtime is downloaded.
Python never implements configuration codecs. Existing Java APIs, Maven coordinates
and CLI behavior remain unchanged. Python is not required for `./mvnw verify`.

## Install

Download the wheel and its SHA-256 sidecar from the matching OSCAR GitHub release
when available. A local candidate or a version number does not establish that a
wheel has been published. PyPI publication is out of scope.

Ubuntu/macOS:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install ./oscar-<version>-py3-none-any.whl
java -version
python -c 'from importlib.metadata import version; print(version("oscar"))'
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .\oscar-<version>-py3-none-any.whl
java -version
python -c "from importlib.metadata import version; print(version('oscar'))"
```

Verify the wheel against its release checksum before installation. On Ubuntu use
`sha256sum -c <wheel>.sha256`; on macOS use `shasum -a 256 -c <wheel>.sha256`.
On Windows compare `Get-FileHash <wheel> -Algorithm SHA256` with the sidecar.

Install Java 21 separately for your OS, following the existing
[Java installation guide](wiki/Installation.md). Set `JAVA_HOME` to the runtime
root, or make `java` available through PATH. `OSCAR_JAVA` selects a specific
executable; paths with spaces and Unicode are supported. The discovery order is
OSCAR_JAVA, JAVA_HOME/bin/java, then PATH. An invalid explicit choice fails;
it does not silently fall back. `OSCAR_JAR` can override the bundled engine for
development; ordinary wheel users should leave it unset.

Upgrade using `python -m pip install --upgrade ./oscar-<new-version>-py3-none-any.whl`.
Remove with `python -m pip uninstall oscar`. Deactivate/remove the virtual environment
when no longer needed. These commands do not install/remove Java.

## Memory API

```python
from oscar import ConfigType, encode, decode

config_type = ConfigType.DOCSIS_3_1
text = """Docsis {
NetworkAccess 1;
UpstreamServiceFlow { ServiceFlowReference 1; QualityOfServiceParameterSetType 07; }
DownstreamServiceFlow { ServiceFlowReference 2; QualityOfServiceParameterSetType 07; }
}"""
binary = encode(text, config_type=config_type, shared_secret="public-example-key")
restored = decode(binary, config_type=config_type)
assert encode(restored, config_type=config_type,
              shared_secret="public-example-key") == binary
```

The four public signatures are:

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

Without a secret, encode returns the existing Java importer's **unfinalized**
bytes. This supports TLV fragments and exact public-fixture preservation; it
neither runs complete-file requiredness checks nor generates integrity fields.
Supplying a string invokes `ConfigurationFile.commit()` and the existing engine's
family-specific validation/finalization. An empty key fails where the engine
requires a nonempty CMTS key. PacketCable hashes and DPoG behavior remain Java-owned.
For PacketCable and DPoG, `shared_secret=""` requests their existing unkeyed
finalization; no fabricated CMTS key is needed. Decoding does not authenticate MICs. Successful compilation is not full deployment
conformance, certificate trust validation or CM/CMTS interoperability evidence.

## Configuration editions

`ConfigType` is an Enum, not an integer/string selector:

| Family | Members |
| --- | --- |
| DOCSIS | DOCSIS_1_0, DOCSIS_1_1, DOCSIS_2_0, DOCSIS_3_0, DOCSIS_3_1, DOCSIS_4_0 |
| DPoE | DPOE_1_0, DPOE_2_0 |
| DPoG | DPOG_1_0 |
| PacketCable | PACKETCABLE_1_0, PACKETCABLE_1_5, PACKETCABLE_2_0 |

The exact 12-member mapping is checked against existing Java constants. `Docsis`
and `DPoE` headers cannot identify an exact edition: encode requires an explicit
ConfigType for them. Unique Docsis-4.0, DPoG and versioned PacketCable headers may
be detected by the existing Java parser. Explicit header/family conflicts fail.
All binary decoding requires a ConfigType; shared delimiters do not establish
an edition. No legacy compatibility default is silently selected.

## Files, errors and secrets

File APIs reuse memory operations, require UTF-8 text, protect source aliases
(including hard links), and refuse existing output unless overwrite=True. Output
is written to a restricted temporary sibling, flushed, and atomically published.
No-clobber publication uses a same-directory hard link; filesystems without that
operation fail explicitly rather than use an unsafe fallback. Failures retain
existing destination bytes and clean temporary resources. Inputs are never edited.

Catch OscarError, or its ConfigurationError, EncodeError, DecodeError,
OscarRuntimeError and FileOperationError subclasses for typed recovery. For example:

```python
import getpass
from oscar import ConfigType, OscarError, encode_file

try:
    encode_file("modem.txt", "modem.cm", config_type=ConfigType.DOCSIS_3_1,
                shared_secret=getpass.getpass("Shared secret: "))
except OscarError as error:
    print(type(error).__name__, str(error))
```

Secrets travel only over stdin, never argv. Child error text is not echoed;
errors use fixed categories and deliberately omit configuration values. The
headless process disables inherited Java logging without changing the ordinary
library/CLI logging behavior. Numeric dotted OIDs avoid host-specific MIB lookup.
Each operation owns an isolated, disposable working directory and SNMP cache;
no intermediate configuration files are written by memory operations.

The adapter limits input/output payloads to 4 MiB, frames to 8 MiB, secret text to
65,536 characters and the Java heap to 256 MiB. These are application resource
policies, not specification maxima. `OSCAR_TIMEOUT_SECONDS` is a finite positive
per-process timeout (default 30); discovery's version probe has the same deadline.
`OSCAR_CACHE_DIR` optionally selects an existing parent for ephemeral working
state. JVM option-injection environment variables are removed for this dedicated
process to keep diagnostics private.

## Examples and development

Complete executable examples are under `python/examples/`: roundtrip_memory.py,
encode_file.py, decode_file.py and families_memory.py. The family example covers
DPoE, DPoG and PacketCable explicitly, including unkeyed finalization. Run them using the installed wheel; the file
examples use an `oscar-example` folder and intentionally refuse repeat overwrites.
The encoding example accepts `--prompt-secret`, not an argv secret. The same APIs
support the other families through their explicit ConfigType members.

From the OSCAR root, create an optional build environment:

```bash
python3 -m venv .venv-python-build
.venv-python-build/bin/python -m pip install -r python/build-requirements.txt
.venv-python-build/bin/python tools/python/build_wheel.py
```

On Windows use `.venv-python-build\Scripts\python.exe` instead. Maven packages
Java first; the Python build copies the POM version, shaded JAR and notices into
ignored staging. Existing wheel files are not overwritten. No source-package
version literal or new Java build dependency is introduced.

Validation commands and the exact Java-to-Python coverage mapping are in
[round-trip testing](api-roundtrip-tests.md#python-public-api-parity).
Canonical decisions and task status live in [architecture](architecture.md#py-a1),
[requirements](wiki/Requirements.md#py-r1) and the
[checklist](development/checklist.md#py-t1). Actual evidence and limitations are
recorded in [Python validation](development/python/validation.md).

## Troubleshooting and limits

Missing Java/JAR errors require correcting discovery or reinstalling a complete
wheel. Java versions below 21 are rejected. Protocol/timeouts/process failures
produce OscarRuntimeError without raw child diagnostics. ConfigurationError often
means an ambiguous/mismatched edition; parsing failures are EncodeError and
unsupported/truncated binary exports are DecodeError. Do not repair text between
round-trip iterations. DPoE content that the legacy exporter would filter is
rejected rather than silently returned as a successful partial configuration.

The wrapper inherits Java's supported catalogs, validation limits, opaque vendor
handling and deferred protocol fields. Representative binary parity is not full
specification coverage. Local wheels are portable candidates by code/dependency
inspection; Windows/macOS/hosted runtime and release lifecycle acceptance requires
actual CI results, not the presence of workflow YAML. Source installation through
pip is not the supported Java-artifact assembly path; use the wheel build helper.
