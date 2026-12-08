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

The seven verified timeout/frequency leaves under TLV 41 accept explicit
`decimal:30` input. Bare digit strings retain legacy hexadecimal meaning:
`DefaultScanning 0030;` stores 48 seconds; `DefaultScanning decimal:30;` stores
30 seconds (`00:1E`). Leading zeros are retained in the fixed two/four-octet
wire payload. Negative, malformed, overflowing and wrong-width values fail with
field name and TLV path. Containers, existing channel-type enums and opaque data
are excluded from numeric editors.

Hexadecimal remains the default export. For reimportable decimal text:

```java
exporter.setNumericRepresentation(
    com.comcast.oscar.datatype.NumericRepresentation.DECIMAL);
String decimalText = exporter.toPrettyPrint(false, true);
```

The setting is typed, rejects null, and persists for subsequent text/file output.
`EmbeddedCodec.decode(bytes, edition, NumericRepresentation.DECIMAL)` exposes the
same capability; the original two-argument overload preserves hex output.
`EmbeddedCodec.definitions(edition)` or `TlvRegistry.metadata()` exposes immutable
`TlvMetadata` definitions and optional `NumericFormat`. UI consumers can discover
eligibility, units, range, width, conditional alignment and instance counts there;
they need no TLV 41 path/conversion/range tables. No OSCAR-UI code changes are made.
CLI decompilation accepts `-d decimal` (or `--decompile decimal`), combined with
existing `s`/`d`/`v` options. Python usage is documented in [the API guide](python.md).

Repeated 41, 41.1, 41.2 and 41.3 retain their source order and separate wire
boundaries. Singleton attributes are counted inside each actual parent. Frequencies
explicitly marked SC-QAM must align to 62500 Hz; this is separate from storage
range and device capability. A 6 MHz minimum *supported device step* does not forbid
smaller configured steps. Omitted optional timeouts are not inserted.

**Descending ranges are an explicit OSCAR extension.** Both pinned MULPI issues
require start < end; accepting descending input does not establish standards
conformance or modem support. [Source audit and examples](../development/tlv41/design.md)
distinguish that exception, storage vectors and operational constraints.

The earlier general numeric-display proposal is implemented only for these seven
verified unsigned 16/32-bit fields. Other byte-array fields, 8/24-bit activation,
signed values and additional units remain deferred until their protocol semantics
are independently verified. Width alone never enables numeric presentation.
