---
name: python-coding-style
description: Apply copied PDE Python coding standards, validated domain types and public documentation to OSCAR Python implementation.
---

# Python coding style

Copied on 2026-12-04 from local PDE coding-style, including its Python examples,
enumeration contract and common coding procedure. PDE revision:
`cf8273f985c7512f008db0ea6977d42800b51e13`.
This skill contains the operative guidance; it requires no PDE checkout.
OSCAR-specific protocol and licensing rules remain applicable.

## Python conventions

Annotate public and changed interfaces, keep CLI/API adapters thin, isolate
environments and use project-owned test/lint configuration. Use standard-library
unittest with named cases or subTest. Finite domains use Enum, validated records
or discriminated unions, not bare strings, Boolean tags or numeric API selectors.
Runtime validation is required in addition to annotations. Keep meaningful numeric
quantities numeric and name their units; do not wrap payload bytes or every count.

## Formatting and comments

Use the checked-in formatter as the mechanical authority; record the version and
check command. For a new project select indentation, line width, import ordering,
newline policy and formatter once in configuration. Do not invent a universal
line width across languages. Use consistent whitespace, a final newline, no
trailing whitespace and no mixed indentation. Separate logical steps with blank
lines; do not align columns manually where the formatter will undo them.

Use multiline if/else bodies, including guard returns and error branches. Use
braces in brace-based languages. Do not hide side effects in ternaries or Boolean
short-circuit chains. Keep match/switch alternatives explicit and preserve unknown
cases. Prefer guard clauses when they reduce nesting without changing cleanup.

Put one blank line before standalone explanatory comments; keep each comment
block intact. If formatting removes that separation, move the comment above its
owning statement. Comments explain intent, invariants and non-obvious decisions,
not a paraphrase of the code. Document regex intent, synthetic input/output,
capture groups, anchoring, flags and exclusions. Explain extraction versus validation.
Keep TODOs actionable with the owning issue/checklist ID; remove stale claims.


## Naming and magic values

Apply the domain limit procedure before defining range checks
or opaque literals. Establish quantity/units, authority, finite/missing behavior,
endpoints and inclusion in the actual owner. Reuse a true common domain; keep
independent equal-valued policies separate. An isolated literal may have a precise
adjacent remark; repeated shared meanings need a named authoritative definition.

Use descriptive domain names, explicit units and bounds: `timeout_ms`,
`payload_length_bytes`, `end_exclusive`, `records_by_id`. Name types by meaning,
not just width. Use unit wrappers/newtypes where mixing values is a correctness
risk; aliases alone may not enforce identity. Avoid Boolean parameter puzzles;
use named options or enums when call sites otherwise hide intent.

Name protocol signatures, offsets, sentinels, conversion factors, tolerances,
retry budgets, resource limits and repeated configuration defaults. Define each
constant with its unit, meaning and evidence or rationale. Distinguish protocol
requirements, application safety policy, defaults and user settings. Validate
configurable values at the boundary. Do not make every constant user-configurable.

Ordinary zero origins, increments and obvious mathematical identities need no
artificial names. Equal values do not imply shared semantics: an unavailable-byte
sentinel and an unsigned maximum can both be 255 and need separate owners.
Name constants by the decision they control, not their current value or broad
numeric type. For example, `MAX_RETRY_ATTEMPTS = 3` and
`DEFAULT_WORKER_COUNT = 3` need separate definitions, rationale and validation:
changing retry policy must not change scheduling. Do not reuse a timeout,
capacity or iteration constant merely because its number matches another setting.
Before sharing, verify purpose, units, valid range, authority and change lifecycle.
Document intentional equality or derive from the actual common owner when the
relationship is required by the contract.

During review, inventory unexplained literals and repeated numbers in changed
functions, defaults, examples and tests. Classify each as a protocol dimension,
application safety limit, default, conversion, tolerance or independent test
anchor. Replace production magic values with purpose-specific names or an
existing domain derivation; record why equal-valued settings are shared or kept
separate. Keep independent expected test values independent of production
constants, with named fixture roles and evidence explaining the literal anchors.

Keep format constants beside the format; share conversions only when semantics
match. Never create a catch-all constants module merely to remove literals.
Use checked arithmetic for input-controlled lengths/offsets and explicit conversion
or rounding rules. Floating-point comparisons need a domain-derived tolerance,
not an unexplained epsilon copied from another calculation.


## Classes, members and responsibility

Document every public class/type/interface with purpose, invariants, lifecycle,
ownership, mutability and concurrency rules where relevant. Prefer cohesive classes
and composition; introduce inheritance only for a real substitutable contract.
Keep fields private by default; expose public data when the API deliberately
represents a value/DTO and document its constraints. Do not generate accessors
solely to add banners. Do not expose mutable internal collections accidentally.

Place constants/types before implementation, constructors/factories before public
operations, then private helpers, retaining related operations together. Keep
interface/trait implementations cohesive. Never reorder initialized fields or
statements when order affects behavior. Constructors establish valid state or
fail explicitly; document cleanup/disposal, callback ownership and cancellation.
Do not invoke overridable behavior on incompletely constructed objects.


## Required public documentation banners

Every explicitly declared public/exported constructor, method, function, accessor,
override and trait/interface implementation needs a multiline documentation banner.
Public fields/properties need documented meaning, units, valid range and mutability
where relevant. A repeated name or bare inherited-doc reference is insufficient.
Summarize the contract locally and link shared details without duplicating essays.

Cover purpose; every parameter/type parameter; preconditions and units; return and
empty/missing semantics; intentional failures; side effects and state changes;
ownership/borrowing; cancellation and threading where applicable. Include complexity
for collection, computational or potentially expensive operations, defining input
sizes. Include examples when correct use is not obvious. Omit inapplicable sections
rather than inventing guarantees. Update banners with signatures and behavior.

Use rustdoc, Javadoc, Doxygen, Python docstrings, JSDoc/TSDoc or shell comment
banners as appropriate. Keep attributes/decorators attached to their declarations;
Python docstrings belong inside the definition. Private helpers need explanations
when behavior is non-obvious, not mandatory copied public boilerplate.


## Errors, resources and boundaries

Represent expected failures explicitly with the project's typed errors or exception
model. Preserve causes and useful scalar context; never turn an error into an
apparently successful empty result. Missing, zero, unsupported and invalid are
separate states. Validate untrusted inputs before allocation or mutation. Use RAII,
context managers or try/finally for resources. Avoid broad exception swallowing,
production unwrap/panic on external input, and unbounded retries.

Log a terminal failure once at its responsible application boundary. Libraries
return errors and do not configure global logging. Keep secrets, payloads and large
arrays out of logs. Keep stdout suitable for intended data output. Do not make
behavior depend on the log level. Bound files, queues, allocations, work and retry
time. Keep blocking work off the UI thread; cancel cooperatively and reject stale
completions. Shared business calculations and serialization have one owner reused
by CLI/UI/API adapters. Presentation formats values rather than reimplementing rules.


## Python public contracts


```python
class PayloadPolicy:
    """Validate byte counts against an application allocation policy.

    Instances retain only an integer limit and perform no I/O. The limit is
    application policy, not a claim about a file format's permitted size.
    """

    def __init__(self, maximum_bytes: int) -> None:
        """Create a policy with a positive maximum.

        Args:
            maximum_bytes: Largest allowed byte count.
        Raises:
            ValueError: If the maximum is not positive.
        """
        if maximum_bytes <= 0:
            raise ValueError("maximum_bytes must be positive")
        self._maximum_bytes = maximum_bytes

    def accepts(self, length_bytes: int) -> bool:
        """Check whether a byte count fits without allocating a payload.

        Args:
            length_bytes: Candidate count; negative counts are rejected.
        Returns:
            True for counts from zero through the configured maximum.
            False otherwise. Does not mutate the policy.
        """
        return 0 <= length_bytes <= self._maximum_bytes
```

Annotations are not runtime validation of untrusted types; validate external
input in the adapter. Use project-selected formatting/linting, snake_case
functions and UpperCamelCase classes; docstrings live inside definitions.


## Python finite choices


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
