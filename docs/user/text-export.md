# Configuration text export

`ConfigurationFileExport` decodes binary configuration entries and renders them
as configuration text. `PrettyPrint` owns final indentation: one tab per nesting
level, LF line endings, and a trailing LF. Nested/repeated entries and quoted
values retain their decoded order and content. Leaf annotations show the full
TLV path, for example `/* TLV: [202.2.2]*/`.

```java
var exporter = new ConfigurationFileExport(builder,
    ConfigurationFileTypeConstants.DOCSIS_31_CONFIGURATION_TYPE);
exporter.setDotTextOIDOutputFormat(ConfigurationFileExport.DOTTED_OID_FORMAT);
String text = exporter.toPrettyPrint(false, false);
```

The first boolean includes valueless reference-template entries when true.
Incomplete SNMP objects remain omitted because they lack an OID/type/value.
The second boolean suppresses TLV comments when true; the license/help banner
remains present unless its level is `DISABLE`. Comment-like text inside quoted values is preserved. This
setting persists for subsequent single-argument `toPrettyPrint` calls.

Pass an explicit family/revision. A binary's first byte cannot identify the
DOCSIS or PacketCable edition. Deprecated automatic detection distinguishes only
DOCSIS from PacketCable; it retains `PacketCable-X.X` for an unknown edition.
The deprecated integer formatting overload retains its historical raw output,
including internal block markers; use the boolean overloads for normal output.

`writeToDisk(file)` writes the formatted found-TLV output as UTF-8. It replaces
an existing file and returns false on an I/O failure. Rendering completes before
the file is opened; malformed decoded entries throw rather than producing
partial text. This is not an atomic-write guarantee if an I/O failure occurs
after opening the destination. Empty binary inputs and unsupported families
produce `IllegalArgumentException`; unreadable files produce
`UncheckedIOException`. Reference templates remain available through the
explicit-type constructor.

`getTlvDefintion(path)` retains its historical spelling. It accepts decimal
paths such as `25.1`, supports container definitions, and fails promptly for
missing or malformed paths instead of repeatedly searching an absent child.

## Banner level

New exporters default to `TemplateBannerLevel.FULL`, preserving the existing
version, copyright, SPDX, authors, and format instructions. Select a compact
banner explicitly:

```java
exporter.setTemplateBannerLevel(TemplateBannerLevel.SPDX_AUTHOR);
String text = exporter.toPrettyPrint(true, false);
```

`DISABLE` omits the entire leading banner, including the comment delimiters.
The output starts directly with the configuration header. TLV annotations remain
controlled by the separate comment-suppression option.

`SPDX` includes copyright and the SPDX license identifier. `SPDX_AUTHOR` also
includes both authors. Neither compact level includes the version or format
instructions. The selection persists on that exporter for text and file output,
independently of template contents and TLV comment suppression. Passing null
throws `NullPointerException` without changing the current selection. Set `FULL`
to restore the historical banner. This is a library API option; it does not add
a CLI flag or change OSCAR-UI's selection automatically.

## Output regression tests

```bash
mvn -B -Dtest=ConfigurationFileExportTextTest test
mvn -B test
```

Fixed synthetic fixtures under `src/test/resources/export-text/` were captured
before the refactor. Tests compare the entire body character for character;
only the versioned help/license banner is excluded, with its presence checked
separately. Do not regenerate expected output merely to make a failing test pass.

Coverage includes nested and repeated eRouter entries, SNMP 11/64, quote-safe
comment suppression, certificate text, full leaf paths, all family template
headers, eight-level indentation, constructor consistency, UTF-8 file bytes,
invalid lookups, malformed decoded entries and failed writes. Existing API and
CVC round-trip tests independently check binary preservation, including
fragmented certificates. See [API round trips](../development/testing/api-roundtrip-tests.md).

<a id="todo-optional-numeric-display-for-short-byte-arrays"></a>

## Numeric TLV 41 input and output

The seven numeric timeout/frequency leaves under TLV 41 use the `integer` codec.
Ordinary decimal input and output is the default: `DefaultScanning 30;` stores
30 seconds as the fixed two-octet payload `00:1E`. Four-octet frequencies are
unsigned and retain their entire range through 4294967295. The registry payload
width supplies leading zero bytes. `decimal:30` remains an input compatibility
alias. Negative, malformed, overflowing and wrong-width values fail with the
field name and TLV path.

**Text migration:** bare digit-only integer input means decimal. `0030` now means
30; use `[0030]` or `00:30` for the hexadecimal value 48. Legacy bare hex such as
`001E` must become `[001E]`. Explicit hex always supplies the full payload width.
The published hex examples have been updated; binary fixtures are unchanged.

To select bracketed hexadecimal instead of the default decimal text:

```java
exporter.setNumericRepresentation(
    com.comcast.oscar.datatype.NumericRepresentation.HEXADECIMAL);
String hexText = exporter.toPrettyPrint(false, true);
```

The typed setting rejects null and persists for subsequent text/file output.
`EmbeddedCodec.decode(bytes, edition)` uses decimal; the three-argument overload
accepts either representation. `EmbeddedCodec.definitions(edition)` and
`TlvRegistry.metadata()` expose immutable `TlvMetadata` with optional
`NumericFormat`. Consumers discover units, ranges, width, alignment and instance
limits without maintaining conversion tables. CLI `-d hex` selects hexadecimal;
`-d decimal` remains accepted. Existing `s`/`d`/`v` options compose with either.
See the [Python guide](python.md#numeric-presentation-and-metadata-discovery).

All frequency scalar names across the registry now use integer codecs. Containers
and opaque payloads retain their own codecs. Deprecated FrequencyOffset remains
deprecated; changing its storage codec does not claim operational support.

Repeated 41, 41.1, 41.2 and 41.3 retain their source order and separate wire
boundaries. Singleton attributes are counted inside each actual parent. Frequencies
explicitly marked SC-QAM must align to 62500 Hz; this is separate from storage
range and device capability. A 6 MHz minimum *supported device step* does not forbid
smaller configured steps. Omitted optional timeouts are not inserted.

**Descending ranges are an explicit OSCAR extension.** Both pinned MULPI issues
require start < end; accepting descending input does not establish standards
conformance or modem support. [Source audit and examples](../development/tlv41/design.md)
distinguish that exception, storage vectors and operational constraints.

Other byte-array fields and signed formats require independently verified semantics;
width alone never enables numeric presentation. The standalone, read-only
[frequency gate](../development/frequency-integers.md) enforces the naming rule
through `sw-qa` without modifying catalogs.
