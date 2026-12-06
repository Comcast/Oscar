# Contracts and domain types

[Skill](../SKILL.md)

Use public documentation to specify behavior: purpose, arguments/units, ownership,
returns/missing values, errors, side effects and concurrency. Include only applicable
sections; do not invent panic-free/thread-safe guarantees or generate accessors
just to document them. Translate conventions into the target language's idiom.

Name types for meaning rather than width. Aliases improve vocabulary but may not
prevent identity mixing; use validated wrappers/newtypes when that distinction is
required. Do not change wire widths, overflow behavior or accepted values just to
introduce names. Centralize constants only when semantics match; equal numeric
values are not sufficient. Keep format-specific sentinels with their format.

Name Rust lifetimes for the data they borrow when it clarifies relationships.
Keep constants/types, constructors and public/private operations in a coherent
order without changing initialization behavior. Explain regular expressions with
an example, whole-input/submatch behavior and important exclusions; distinguish
extraction from validation.

Apply conventions incrementally to touched code. Preserve upstream/generated
sources and licenses. A private repository does not authorize relabeling copied
code, inventing copyright owners or discarding notices. Exact banner syntax and implementation-language choices remain project policy.

## Finite-choice contracts

Apply the canonical [typed enumerations and JSON rules](enumerations.md)
for closed domains, tagged parameters, explicit wire names, defaults and unknown
handling. Core APIs, persistence, bindings and UI adapters share the same owner;
preserve existing schemas and historical fixture semantics.

## Semantic return types and typed collections

For domain functions and methods, return signatures MUST name the domain result.
Do not return generic primitive-based declarations such as `dict[str, int]`,
`list[float]`, `tuple[str, int]`, Java `Map<String, Integer>`, or Rust
`HashMap<String, i32>` when the values have domain meaning. A scalar domain power return must likewise
name `PowerDbmv`, not merely `int`. Merely adding a named
local variable inside the function does not satisfy this requirement. Do not
repeat even a correctly typed composite inline in return signatures: define and
reuse its meaningful domain name. Apply the same owner to parameters, fields and
collections that carry that result through adapters and callers.

- Define meaningful identifiers, quantities, units and values with distinct types
  where substitution would be a domain error. Reuse existing definitions first.
- Compose maps, sequences, sets, tuples and nested structures from those semantic
  constituents; use a named record/model when fields have independent meanings or
  coupled invariants. Name domain-specific optional/fallible results as well when
  exposing them as reusable return contracts; preserve error and absence semantics.
- Give each scalar and composite one authoritative domain owner. In Python use a
  package-local `types.py` or focused `types/` modules, not a top-level module that
  shadows the standard library. Java uses a cohesive domain package; Rust uses
  domain modules. Avoid a universal dumping ground, duplicate aliases, circular
  imports, and UI/service dependencies in foundational types. Preserve compatible
  re-exports and import the same definitions in callers, adapters and tests.
- Names MUST explain meaning (`ChannelPowerMap`, not `Type1`, `Type2`, `Data` or a
  renamed `StringIntMap`). Document units, representation/precision, key identity,
  valid ranges, missing/empty semantics, mutability and ownership as applicable.
- Static identity, reusable naming and runtime validation are separate decisions.
  An alias is not a new nominal type; a semantic wrapper is not automatically a
  validator. Preserve existing wire representations, numeric precision and public
  compatibility. Validate external inputs at the existing boundary owner.
- Ordinary, unambiguous local loop counters, temporary indices and generic library
  machinery need no invented domain wrappers. This is not an exemption for domain
  return signatures or permission to erase type parameters from reusable utilities.

The [Python](python.md#py-style-06--semantic-domain-types),
Java and
Rust specializations own idiomatic examples.
These extend ENG-STYLE-04/05, PY-STYLE-06/08, JAVA-STYLE-05 and RUST-STYLE-05;
[PYS-R1](../../../docs/wiki/Requirements.md#pys-r1)
adds return/composite acceptance without replacing previous requirements.

### Review and enforcement

Inspect the declared return type, constituent types and defining module, not only
local annotations. Search for existing owners and repeated inline composites before
adding a definition. Strict mypy/Pyright must reject wrong-domain keys, values and
returns; Java compiler/analyzer and Rust compiler/Clippy provide equivalent native
checks. Never use casts, raw generics, Any/object erasure or suppressions to defeat
semantic distinctions. Test representative positive and wrong-domain return cases.
Native tools can check declared identities; they cannot infer missing domain meaning
or require an alias when a structurally identical inline type is legal. Reviewers
must enforce meaningful return naming and one-owner reuse explicitly. Record
exceptions/adoption scope and actual results in the [coding review](../../../templates/project/coding-review.md).
