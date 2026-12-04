# Define domain limits and explain opaque values

[Style skill](../SKILL.md) · [Procedure](procedure.md#naming-and-magic-values) ·
[Review record](../../../templates/project/coding-review.md)

Use this procedure for numeric validation ranges, masks, seeds, sentinels,
defaults and resource bounds. It applies across languages and products; the
illustrative numbers below are not recommended values for a real system.

## Establish the contract

1. Find the owner that understands the quantity. Inspect its callers, adapters,
   serialization and existing acceptance tests before replacing a literal.
2. Identify the quantity and units, signedness, finite/missing behavior, lower and
   upper endpoints, endpoint inclusion, authority and failure category. Distinguish
   protocol/physical constraints, application safety policy, defaults and user
   settings. A chosen default is not automatically the maximum valid value.
3. Define named bounds or a validated domain type in that owner. Derive a bound
   from an existing width/unit contract only when the relationship is required.
   Keep an explicit policy value when the value is an independent choice.
4. Reuse the same definition at adapters enforcing that same domain. Do not copy
   numbers into a UI, file loader or binding. If the meanings differ, use separate
   names and validation even when the endpoints currently match.
5. Preserve values, inclusive/exclusive checks, finite handling, errors and
   accepted behavior during a naming refactor. Changes to the accepted domain
   require their own justification and targeted compatibility acceptance.

For example, an illustrative application accepts finite gain ratios within a
documented inclusive interval:

```rust
// Illustrative application policy, dimensionless; not a physical or protocol limit.
const MIN_ACCEPTED_GAIN_RATIO: f64 = 0.25;
const MAX_ACCEPTED_GAIN_RATIO: f64 = 4.0;

let valid = gain_ratio.is_finite()
    && (MIN_ACCEPTED_GAIN_RATIO..=MAX_ACCEPTED_GAIN_RATIO).contains(&gain_ratio);
```

Shared definitions belong in an accessible common constants module with cohesive
domain sections or submodules. Keep layer/dependency direction intact: a generic
leaf owns fixed shared definitions; application policies stay with their own
layer. Local-only definitions remain beside admission. Do not create an unrelated
global collection merely to remove literal syntax. A maximum tilt and a maximum notch depth need separate names and rationale
if they control separate decisions, regardless of equal numeric values.

## Opaque literals and comments

Decimal, hexadecimal and binary are representations, not explanations. A mask
needs its field width and bit meaning; a seed needs its generator/state role and
selection rationale. A frame size needs its format or policy authority. An
adjacent remark can suffice for an isolated literal whose exact role is clear.
Repeated shared meaning requires a named authoritative definition.

For an illustrative five-bit register, an all-ones initialization can derive from
the register width. Document the intentional relationship. Keep valid-state
range, selected initialization, feedback polynomial and sequence period distinct;
do not reuse a period constant as a default merely because the values coincide.
Similarly, a payload generator, fill generator and noise generator may select
the same numeric seed while retaining independent policies and names.

Ordinary zero origins and obvious mathematical identities need no artificial
constants. Do not disguise a magic value with a name such as `VALUE_4` or
`DEFAULT_NUMBER`; the name must explain the decision it controls.

## Review and acceptance

Inspect complete changed functions and their production defaults, examples and
tests. Include negative/floating-point ranges and one-off hexadecimal values in
the audit, not only repeated decimal integers. Record each non-obvious value's
meaning, units, authority and reason for sharing or separation.

Reuse relevant existing domain and regression tests for a pure naming change.
Where behavior changes, test endpoints, just-outside values, nonfinite/missing
inputs and failure atomicity as applicable. Keep independent expected vectors
literal and explained; do not calculate every expected result from the production
constant being checked. Run the target's formatter/linter and focused acceptance,
and report what actually ran. A metadata or comment review is not runtime proof.

Reject changes that silently widen a range, change an error, couple independent
policies, copy adapter bounds, remove independent anchors or export product-specific
numbers as universal defaults. The rule must remain usable in a new repository
with only the adopted local skill bundle.
