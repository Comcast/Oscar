# TLV 41 decimal presentation and ordered instances

Historical checkpoint at c338ac3. The user-directed
[integer codec migration](../frequency-integers.md) supersedes the byte-array,
bare-hex and default-hex decisions below. Original findings and executed evidence
are retained; ordering, metadata, MIC and JPype regressions remain active.

Approved 2026-12-08. Scope: OSCAR Java and its JPype Python API; no UI changes.
Canonical authority: [N41-A1](../../architecture.md#n41-a1),
[N41-R1–R5](../../wiki/Requirements.md#n41-r1),
[N41-T1–T5](../checklist.md#n41-t1). Execution evidence and acceptance are in
[validation](validation.md). This feature record does not replace the ARC baseline.

## Source audit

Pinned CM-SP-MULPIv3.1-I25-230419 §C.1.1.22 (printed pp.609–612),
Table 108, and CM-SP-MULPIv4.0-I12-261014 §C.1.1.22 (pp.708–711),
Table 117, define configuration-file/REG applicability. Exact bundled text and
provenance are owned by the [3.1 source map](../../../skills/oscar-docsis-31-config-tlvs/references/source-map.md)
and [4.0 source map](../../../skills/oscar-docsis-40-config-tlvs/references/source-map.md).

| Path | Meaning / section suffix | Octets | Units | Storage range | Presence / default | Instances per parent |
| --- | --- | --- | --- | --- | --- | --- |
| 41 | Ordered scan list / 22 | container | — | — | optional | repeatable |
| 41.1 | Single channel / 22.1 | 6,10,13 | — | — | optional | repeatable |
| 41.1.1 | Timeout / 22.1.1 | 2 | seconds | 0–65535 | optional / 0 | 1 |
| 41.1.2 | Frequency / 22.1.2 | 4 | Hz | 0–4294967295 | required operationally | 1 |
| 41.1.3 | Channel type / 22.1.3 | 1 | enum | 0 OFDM, 1 SC-QAM | optional / scan both | 1 |
| 41.2 | Frequency range / 22.2 | 18,22,25 | — | — | optional | repeatable |
| 41.2.1 | Timeout / 22.2.1 | 2 | seconds | 0–65535 | optional / 0 | 1 |
| 41.2.2 | Start / 22.2.2 | 4 | Hz | 0–4294967295 | required operationally | 1 |
| 41.2.3 | End / 22.2.3 | 4 | Hz | 0–4294967295 | required operationally | 1 |
| 41.2.4 | Step / 22.2.4 | 4 | Hz | 0–4294967295 | required operationally | 1 |
| 41.2.5 | Channel type / 22.2.5 | 1 | enum | 0 OFDM, 1 SC-QAM | optional / scan both | 1 |
| 41.3 | Default scanning / 22.3 | 2 | seconds | 0–65535 | optional / no injected value | repeatable |

Numeric fields are unsigned fixed-width values serialized most significant octet
first (§C.1 in both pinned issues explicitly requires network-byte order). Independent byte vectors establish the implementation contract. Storage
ranges do not establish RF capability or operational suitability. Missing required
frequency attributes cause CM ignore behavior; preserve draft fragments and
valueless templates rather than fabricating defaults. Timeout zero requests one
attempt/full scan as defined by the respective section.

Frequency/start/end must be multiples of 62500 Hz for explicitly selected SC-QAM
(channel type 1). OFDM has distinct PLC semantics. No blanket alignment is imposed
on unspecified/both channel types. The step-size minimum *device support* of 6 MHz
(Annex B), 8 MHz (Annex A), or 1 MHz OFDM is not an absolute configuration minimum.
No source requirement was found that every step divides the range exactly.

The container tables list 6/10/13 and 18/22/25 octets, but the explicit optional
leaf descriptions allow omitting the timeout even with a channel-type selector
(9/21 octets). OSCAR follows those omission/default rules and preserves existing
3.1 behavior; it does not inject timeouts to satisfy the incomplete table list.
This source inconsistency is retained as documentation debt, not a claim of
modem interoperability or an invented requirement to send optional attributes.

**Descending ranges are an OSCAR extension.** Both pinned issues explicitly require
start < end in §C.1.1.22.2.2–.3. The user approved accepting descending input despite
that restriction. Examples preserve the requested 550→450 MHz range with 6 MHz
steps, label the extension and make no MULPI-conformance or device-support claim. Equal endpoints remain invalid.

Both issues allow repeated 41 and repeated 41.1/41.2/41.3. Children form a scan
sequence in configuration order across roots; retain original wire boundaries.
Minimum CM support for 16 sub-TLVs is not a universal 16-entry maximum. One-octet
length framing still bounds each container payload to 255 octets.

The shared DOCSIS registry already exposes type 41 to older selections. Version
annexes date type 41 and numeric leaves to DOCSIS 2.0, channel type selectors to
3.1. Keep legacy selection behavior without claiming 1.0/1.1 conformance. DOCSIS
4.0 currently lacks these definitions and needs the independently audited group.

## Ownership and migration

1. N41-T1: optional `displayFormat` on existing catalog definitions; typed
   `NumericFormat`/`TlvMetadata` views, unchanged nine-field `TlvDefinition`, common
   schema and strict loading. Correct 41.3 cardinality and container maxima only
   after a failing regression. Preserve unrelated catalog entries.
2. N41-T2: grammar accepts explicit `decimal:30`; digit-only legacy input remains
   hex. `NumericTlvValue` reuses `HexString.parseHex`, `HexDump` and fixed-width
   unsigned arithmetic; Java owns conversions. `DownstreamChannelList` owns
   per-parent counts and conditional protocol validation. No new wire codec.
3. N41-T3: typed `NumericRepresentation` in exporter/EmbeddedCodec; default hex,
   decimal leaf output reimportable. CLI `-d decimal`. Preserve opaque/enum output.
4. N41-T4: strong Python domain records/enums in `types.py`; `OscarCodec` delegates
   presentation and immutable metadata to the existing JPype boundary. No second
   encoder or path/range tables in Python or consuming UI.
5. N41-T5: synchronized lab fragments, customer fixtures, independent signed MIC
   tests, Java/Python four-way byte identity, documentation and full validation.

General hex parsing stays in existing utilities. Byte-array conversion currently
uses a permissive utility; eligible numeric leaves need strict width/errors while
unrelated opaque fields retain compatibility. Existing unsigned codec demonstrates
wide integer handling but changing the TLV wire codec would change legacy text.

No dependencies, packaging modes or runtime algorithms outside these owners are
planned. Existing enum behavior, signing, private JVM lifecycle and default API
signatures remain intact. Generated ANTLR code is regenerated by its existing
pinned helper, never hand-edited.

## Acceptance scope

The repository-wide milestone already fails `ADOPTION` because legacy ARC adoption
is staged. The user explicitly selected feature-scoped acceptance while retaining
that status. New task prepare/complete gates and full repository tests must pass;
run and report the milestone limitation, never label it fully compliant. Receipts
stay ignored under `.arc/evidence/`; public summaries remain tracked here. Native
hosted tests cannot be claimed without execution. Local commits authorized; no
push, tag, release or publication authorized.
