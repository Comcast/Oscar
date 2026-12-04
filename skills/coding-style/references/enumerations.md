# Strongly typed enumerations and JSON representation

[Canonical skill](../SKILL.md) · [Domain contracts](contracts-and-domain-types.md) ·
[Saved data and bindings](../../api-contracts/references/saved-data-and-bindings.md) ·
[Review template](../../../templates/project/coding-review.md)

## Scope and mandatory decisions

For new code and materially changed interfaces, a finite set of mutually exclusive
semantic choices MUST have one domain-owned enum or discriminated union. Examples
include processing modes, window functions, export formats and lifecycle states.
Do not use arbitrary strings, undocumented integer constants, multiple booleans
for one multi-state choice, or scattered string comparisons. A genuinely binary
predicate may remain boolean. Preserve supported interfaces during incremental
adoption; do not refactor unrelated code merely to adopt this rule.

Names, paths, user labels, plugin/vendor identifiers and extension keys are open
domains: do not close them into an enum. A registry, validated identifier or
known/unknown union may fit better. Explain the decision in the coding review.
An enum does not replace domain validation or authorize unsupported behavior.

Before implementation, record the owner, variants, parameters, wire names, field
paths, missing/null/unknown policy, version compatibility, UI mapping and tests in
the original ARC records. New projects choose these contracts; existing projects
first inventory accepted payloads, API signatures, defaults and historical fixtures.
Reuse their owner and format. Any migration needs explicit approval and fixtures.

## Wire contract

JSON MUST use explicit stable strings for enum choices, never declaration order,
implicit ordinals, localized labels or implementation-derived names. For example:

```json
{"mode":"automatic"}
```

An external protocol may explicitly standardize numeric codes. Keep those codes
in a documented boundary conversion table with checked unknown handling; never
cast an ordinal or assume changing declaration order preserves protocol semantics.
Renaming an internal member or UI label MUST NOT rename a persisted value.

For a NEW parameterized format, prefer one nested tagged object:

```json
{"window":{"type":"hann"}}
```

```json
{"window":{"type":"kaiser","beta":8.6}}
```

The tag and its parameters form one coherent domain value. Do not create two
competing formats or independently mutable fields that admit invalid combinations.
An existing flat format such as `{"window":"kaiser","beta":8.6}` remains the
contract when already supported; use an explicit compatibility adapter if moving
it to an internal tagged union. Define supported read versions and exactly one
write representation per version; migration must not silently change defaults.

For the illustrative tagged schema, Hann permits only `type`; Kaiser requires
`type` and `beta`. Reject irrelevant fields, missing parameters, wrong types,
booleans masquerading as numbers, and nonfinite values. The actual domain owner
MUST define beta's units, finite range and endpoint inclusion; 8.6 here is a
serialization illustration, not a mandated default or physical bound. Every
additional variant defines its own permitted/required fields and constraints.
Reject unknown fields for this closed example. If a real extension schema must
preserve them, explicitly retain raw data and test lossless roundtrip instead.

Deserialize untrusted JSON into validated types before passing it to core APIs.
Specify duplicate-key handling, input bounds and JSON parser strictness at the
boundary. Errors should identify the field (for example `window.type`) and rejected
value when safe and practical; truncate oversized input and redact secrets.

## Defaults, unknown values and compatibility

An omitted OPTIONAL field may select only an approved, documented compatibility
default. Missing, explicit null, malformed input and an unknown string are distinct
cases. Do not implement `lookup(value, default)` or catch-all parse-to-default.
Required omissions fail. Null is allowed only when the schema gives it a meaning.

Illustrative policy: an older document with no `mode` means Automatic. Existing
calls that omit mode keep that behavior. `{"mode":null}`, `{"mode":"AUTO"}` and
`{"mode":7}` fail. Changing the missing-field default requires a compatibility
decision, not merely changing a constant. Capture fixtures before any migration;
assert semantic equivalence as well as read success.

Reject unknown variants in a closed execution contract. Forward-compatible editors
may instead retain `Unknown(raw_value)` or `Unsupported(raw_object)` separately,
including parameters/extensions necessary for exact preservation. They MUST NOT
execute it as a known mode, substitute a default, or drop it on save. Surface an
unsupported state; retain the original data until the user explicitly changes it.
A new enum member can be a breaking change for older readers and exhaustive APIs.

## Language patterns

These are original documentation fragments, not complete libraries or tested
bindings. Add the project's file banners, public API documentation, validated
constructors and selected serialization library when implementing them. Language
syntax differs; semantics and one shared domain owner MUST remain consistent.

### Rust

Use a plain enum for a simple choice and data-bearing variants for parameters:

```rust
enum Mode { Automatic, Manual }
enum Window { Hann, Kaiser { beta: f64 } }

fn mode_wire(mode: Mode) -> &'static str {
    match mode {
        Mode::Automatic => "automatic",
        Mode::Manual => "manual",
    }
}
```

Decode with an explicit string match returning `Result`; unknown names return a
field-specific error. Match every Window variant and validate beta through the
same domain-owned constructor used by direct APIs. An f64 alone does not enforce
finiteness/range. If using a derive serializer, pin explicit wire names and the
nested `type` tag in its configuration, validate parameters after decoding, and
test the actual emitted JSON. Do not assume default derives match this contract.
Avoid wildcard arms for closed enums so new variants require deliberate handling.

### Python

Use Enum with explicit values on supported older Python baselines. StrEnum is an
option only when the project's supported interpreter provides it and string-like
behavior is intentional. Type hints alone do not validate incoming objects.

```python
from enum import Enum

class Mode(Enum):
    AUTOMATIC = "automatic"
    MANUAL = "manual"


def decode_mode(document: dict[str, object]) -> Mode:
    """Decode mode using the example's approved missing-field policy.

    Missing mode means Automatic; null, unknown and non-string values fail.
    No input is mutated. ValueError identifies the invalid field.
    """
    if "mode" not in document:
        return Mode.AUTOMATIC
    value = document["mode"]
    if not isinstance(value, str):
        raise ValueError("mode: expected a string")
    try:
        return Mode(value)
    except ValueError as error:
        raise ValueError(f"mode: unknown value {value!r}") from error
```

After validating that parsed JSON is an object, decode with `decode_mode(payload)`;
encode with `json.dumps({"mode": mode.value})`. This is explicit wire conversion,
not a generic object's repr. The small example assumes already bounded, nonsecret
input; production diagnostics follow the boundary rules above.
For parameters, use immutable Hann and Kaiser dataclasses joined as a union, with
Kaiser's constructor validating beta. A single dataclass is acceptable only if its
constructor enforces all tag/parameter invariants. Python does not guarantee
exhaustive runtime dispatch: use the project's type checker and explicit branches,
an unreachable assertion for programmer errors, and tests covering every variant.

### C++

Use scoped enum class rather than unscoped enums or integers:

```cpp
enum class Mode { Automatic, Manual };
struct Hann {};
struct Kaiser { double beta; }; // Production constructor validates domain bounds.
using Window = std::variant<Hann, Kaiser>;
```

Use an explicit switch to map Mode to `"automatic"`/`"manual"`, never
`static_cast<int>` for JSON. Decode names through checked conversion returning the
project's error type. Use std::visit with a handler for each Window alternative;
keep parameters validated before construction. Enable exhaustive-switch diagnostics
in the project's supported toolchain; do not hide added members behind default.
Reject invalid enum values at foreign/protocol boundaries, including unchecked casts.

### TypeScript

Use a literal union for simple choices and a discriminated union for parameters:

```typescript
type Mode = "automatic" | "manual";
type Window = { type: "hann" } | { type: "kaiser"; beta: number };
```

Parse JSON as unknown and validate shape, tag, allowed keys and finite domain
parameters before returning Window. `as Window` is not validation. Dispatch with
explicit cases and a never-based exhaustiveness assertion; adding a variant must
force review of each closed operation. Static unions disappear at runtime.
Java may use an enum and sealed hierarchy where its baseline supports them; C
needs a tagged union with checked constructors because its enum is not strongly
typed. Neither language justifies persisting implicit ordinals.

## APIs and UI adapters

Core operations accept domain values, not dropdown positions or display strings.
Keep a single owner for legal variants, parameter validation and capabilities;
bindings translate into it and preserve errors and defaults. A Python wrapper
around a native owner must not implement a divergent second validator.

A UI item is a pair such as `(Mode.AUTOMATIC, "Automatic")`. Store the typed value
or stable wire identifier in item data. The visible label may change or translate
without altering saved JSON. Selection passes through an explicit adapter to the
domain owner. Restore by identifier, never index. Show parameter controls only for
the selected variant and build one validated value when applying edits. Retain
invalid drafts visibly rather than committing partial configuration. Show an
unsupported saved variant without automatically selecting the first valid item.
For a new variant review serializers, all operations, bindings, UI capability
lists, defaults, documentation and old-reader compatibility together.

## Required behavioral evidence

Implement these tests in the adopting project, not merely tests that search this
policy's wording. Run actual bindings where they exist; document absent bindings.

| Case | Required result |
| --- | --- |
| Every plain and parameterized variant | Exact stable JSON fixture and semantic encode/decode roundtrip |
| Reordered/renamed internal members or translated labels | Existing wire strings and UI restoration unchanged |
| Unknown tag/name/ordinal | Explicit error, or lossless unsupported preservation with execution refused |
| Missing optional/required field; explicit null | Approved default only for optional absence; distinct validation otherwise |
| Missing/irrelevant parameters, wrong type, nonfinite/out-of-range value | Same rejection through direct API, JSON and bindings |
| Historical document and omitted API argument | Same approved behavior, not only successful parsing |
| Every closed operation and UI item | Exhaustive handling, stable identifier mapping; no wildcard default |
| Binding roundtrip | Same variants, parameter units/ranges, defaults and error meaning |
| Existing flat format or external numeric protocol | Explicit compatibility fixture and checked conversion; no silent rewrite |

## Review and maintenance

Record justified exceptions (open domains, standardized numeric protocols,
forward-compatible preservation, existing formats) with the contract owner and
fixtures in the [coding review](../../../templates/project/coding-review.md).
Apply this policy incrementally to changed/new code; broad migrations require
their own ARC scope. Follow [knowledge freshness](../../knowledge-freshness/SKILL.md)
when selecting/changing serialization tooling or language baselines. Recheck wire
behavior against the supported toolchain and update this local guidance when a
verified change invalidates it; do not let a library upgrade silently rewrite data.
