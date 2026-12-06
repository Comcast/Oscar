# Python coding standards

[Canonical coding-style skill](../SKILL.md) · [QA procedure](../../build-validation/references/python-qa.md) ·
[Review record](../../../templates/project/coding-review.md)

This is the authoritative Python specialization of shared style. Apply it to new
and materially changed code, with reviewed incremental adoption for existing
repositories. Existing compatibility contracts and original ARC records remain
authoritative. Do not mass-format unrelated modules or create a second type owner.
The logical PY-STYLE identifiers below are governed by
[PYS-R1](../../../docs/wiki/Requirements.md#pys-r1).

## PY-STYLE-01 — Readable exports

Keep large `__all__` declarations multiline, approximately two exported names per
line when line length and existing formatter allow it. Preserve ordering, names,
re-exports and API identity. A narrow formatter exclusion around this declaration
may be reviewed when needed; do not disable formatting globally. For example:

```python
__all__ = [
    "FrequencyHz", "Measurement",
    "MeasurementState", "decode_measurement",
]
```

Review layout manually: generic line-length or export-sorting tools cannot decide
public ordering/compatibility. Do not force a formatter to repeatedly undo an
accepted convention.

## PY-STYLE-02 — Meaningful documentation

Every authored module, class, dataclass, enum, function and method MUST have a
meaningful docstring, including private helpers, tests, constructors, properties
and async functions. Public contracts document applicable parameters, returns,
units, valid ranges, constraints, exceptions, side effects and state transitions.
Private helpers may be concise. Never add placeholder or identifier-repeating
text merely to pass a diagnostic. Native bindings and signature-only stubs reuse
the authoritative implementation semantics; document any generator exemption and
its owner. Existing undocumented code is adoption debt, not proof of compliance.

Ruff/Pylint documentation checks cover only their supported categories; explicitly
review private functions and generated signatures rather than claiming public-only
diagnostics enforce this whole rule. Retain project SPDX and verified ownership
banners independently of docstrings.

## PY-STYLE-03 — Public API discipline

Every public symbol has an identifiable responsibility or compatibility purpose.
Prefer private implementation helpers; do not accidentally export imported names.
Before removal inspect internal/external callers, callbacks, subclass overrides,
serialization, native integrations and published contracts. No internal callers is
not evidence that an extension point is unused. Preserve compatible re-exports
when moving a type; test installed-package imports, not only source-tree imports.

## PY-STYLE-04 — Strict typing

Annotate parameters and returns, including constructors (`-> None`), private and
test helpers. Type attributes, generic collections and structured results precisely.
Use syntax supported by the declared minimum interpreter. Choose NewType,
TypeAlias, TypedDict, Protocol, unions, enums and dataclasses for their semantics.
Run configured strict mypy or Pyright; if both are enabled both MUST execute.
Keep strictness in native configuration. Do not widen annotations, insert unchecked
casts, `type: ignore` or change policy merely to hide a real error. Reviewed
boundary exceptions need narrow scope, reason and regression coverage.

## PY-STYLE-05 — Attribute contracts

Declare each class/instance attribute's type and initialization contract. Use
ClassVar for genuinely shared class state. A required attribute always exists;
nullable means always present but legitimately None. A specialized variant owns
its specialized attributes. Prefer explicit variant types over undocumented
`setattr`/`hasattr` flows. Constructors, dataclass defaults, runtime behavior,
`.pyi` declarations and serialization must agree. Do not make a required field
nullable simply because initialization order is unclear.

## PY-STYLE-06 — Semantic domain types

Use meaningful types for distinct IDs, units, indices, measurements and protocol
values. NewType adds static distinction but no runtime validation; TypeAlias gives
a shared name, not nominal separation. Dataclasses/validated models own structured
invariants. Document each reusable type's meaning and units. Ordinary counters,
local temporaries and unrestricted text need not gain artificial wrappers.

Domain function/method return annotations MUST use meaningful named semantic
results under the [shared return contract](contracts-and-domain-types.md#semantic-return-types-and-typed-collections).
`def read_channel_power() -> dict[str, int]` is not compliant; naming a local
`channel_power` variable does not fix its return contract. Even
`dict[ChannelId, PowerDbmv]` belongs in one reusable composite definition rather
than being repeated across signatures.

Define these once in `app/types.py` (or its existing domain type package):

```python
from typing import NewType, TypeAlias

# Opaque channel identifier; case is significant and transport spelling is retained.
ChannelId = NewType("ChannelId", str)
# Signed whole dBmV for this illustrative contract; not watts or fractional dBmV.
# No extra range constraint is imposed here; the input owner validates actual limits.
PowerDbmv = NewType("PowerDbmv", int)
# Mutable channel-to-power snapshot; missing key means no observation, not zero.
ChannelPowerMap: TypeAlias = dict[ChannelId, PowerDbmv]
```

Use the authoritative types in the return signature, not a generic collection:

```python
from app.types import ChannelId, ChannelPowerMap, PowerDbmv


def channel_power(channel_id: ChannelId, power: PowerDbmv) -> ChannelPowerMap:
    """Return a new one-channel snapshot from an already validated observation.

    The caller owns the returned mutable dictionary. This performs no I/O and
    does not reinterpret units, normalize the identifier or validate input ranges.
    """
    return {channel_id: power}
```

`return {"channel-1": 4}` in that function must fail strict typing: the key and
value lack the declared static identities. A `NewType` call is an explicit static
conversion, not proof of runtime validity. TypeAlias preserves structural identity
and cannot distinguish two aliases with identical constituents; use a dataclass or
other nominal wrapper when the composite itself needs distinct identity/invariants.
For read-only results, deliberately choose a named `Mapping[ChannelId, PowerDbmv]`
contract rather than silently changing mutable behavior. Use named semantic field
records/TypedDicts for structured results instead of position-dependent primitive
tuples. Preserve existing support baselines and use the supported alias syntax.

Comments document alias/NewType assignments, which cannot carry class/function
docstrings. The whole-unit example is not a recommendation to round real measured
power: reuse the project's actual precision and representation.

## PY-STYLE-07 — Dynamic and missing values

Avoid Any in public/reusable contracts, bare generic containers, `Any | None` and
`Optional[Any]`. A necessary dynamic boundary is isolated, documented and narrowed
through validation before entering typed code. Prefer object for genuinely unknown
input until checked. Nullable types express legitimate absence only. Missing,
invalid, unknown and valid measurements are different states: never manufacture
zero or an empty collection to disguise an unavailable observation.

## PY-STYLE-08 — Central ownership

Each reusable domain type has one authoritative definition in package `types.py`
or focused `types/` domain modules. Keep lower-level types free of dependencies on
UI/services; avoid circular imports and a giant universal type file. Equivalent
quantities share the same owner across adapters, tools, examples and tests. Private
file-local types are fine when not reused. Reuse compatible public re-exports.

## PY-STYLE-09 — String-backed finite choices

For new standardized configuration/application choices prefer StrEnum on supported
Python versions, or `class Name(str, Enum)` on older baselines. Use explicit stable
values and validate raw input at boundaries. Preserve accepted capitalization and
wire values; do not close extensible names or vendor identifiers. Preserve an
existing Enum contract when changing string comparison behavior would break it.
The [shared enum policy](enumerations.md) owns wire compatibility, unknown states,
parameterized variants and exhaustive handling; this is its Python specialization.

```python
from enum import Enum

class MeasurementState(str, Enum):
    """Distinguish an available measurement from an explicitly unavailable one."""

    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
```

## PY-STYLE-10 — Validated external contracts

Prefer Pydantic v2 where runtime validation, JSON configuration, FastAPI schemas
or structured external payloads justify the dependency. Use precise field types,
descriptions, units/ranges and explicit coercion, default, alias and schema policy.
For closed schemas prefer `extra="forbid"`; extension protocols need an explicit
preservation policy instead. Use TypeAdapter when validating a type without a
separate model is sufficient. Do not replace every class, native scientific object
or public structure with Pydantic. Constructor typing is not a guarantee of runtime
strictness; test JSON and Python-input behavior separately.

Illustrative model; the example range is an application policy, not a scientific law:

```python
from pydantic import BaseModel, ConfigDict, Field

class RetryPolicy(BaseModel):
    """Bound service retry attempts; zero disables retries after the first call."""

    model_config = ConfigDict(extra="forbid", strict=True)
    retry_count: int = Field(ge=0, le=5, description="Additional attempts, count")
```

This is a documentation example, not a PDE runtime dependency. Preserve supported
JSON and native defaults before changing a downstream model.

## PY-STYLE-11 — Semantic readability

Names communicate domain meaning, responsibility, units, coordinate system,
source/destination, ownership and lifetime. Avoid ambiguous `data`, `obj`, `value`,
`result`, `item` or `manager` when the role is unclear; these names are acceptable
when context makes their meaning unambiguous. Avoid tautology, obscure abbreviations
and clever expressions. A variable may resemble its type when that states its role.
Comments explain reasoning, numerical assumptions and constraints, not obvious code.
Semantic readability requires engineering review; a naming linter cannot prove it.

## PY-STYLE-12 — Complexity and lifetime

For substantive algorithms document input dimensions, worst/expected time and
auxiliary/output memory. Inspect nested growth, temporary allocations, copies,
cache bounds, retained references, resource cleanup and cross-language ownership.
State who allocates, retains and releases each major buffer. Appropriate nested
loops are not forbidden; reading n values already costs at least O(n). Preserve
behavior with independent regression evidence when optimizing. Benchmark a
representative workload and record environment; do not claim universal O(log n).

## PY-STYLE-13 — Reuse first

Search before introducing a type, parser, validator, model, helper or abstraction.
Identify the owner, compare units, failure behavior and compatibility, and extend
it when semantics match. Record why an apparently similar implementation cannot
be reused. Prefer focused code over duplicate logic or abstraction without useful
reuse. Keep changes within the authorized ARC scope.

## Review and acceptance

Read architecture and these standards before implementing. Review semantic naming,
public surface, type ownership, runtime/stub parity and memory ownership manually.
Execute [centralized QA](../../build-validation/references/python-qa.md), fix new
violations, reconcile ARC and record actual results. Unresolved mandatory checks
prevent completion. Agents may bypass only with explicit user authorization or a
policy covering that specific case; SKIPPED never satisfies acceptance.

## Official references and refresh

Reviewed 2026-12-05: [Python enum](https://docs.python.org/3/library/enum.html),
[Pydantic strict validation](https://docs.pydantic.dev/latest/concepts/strict_mode/),
[Pydantic TypeAdapter](https://docs.pydantic.dev/latest/concepts/type_adapter/).
Recheck supported interpreter/tool versions, coercion behavior and schema output
when dependencies change, then update the local guidance and fixtures. Documentation
review is distinct from executing an installed consumer model.
