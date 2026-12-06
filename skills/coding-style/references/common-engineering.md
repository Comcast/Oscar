# Common engineering requirements

[Canonical skill](../SKILL.md) · [Existing procedure](procedure.md) ·
[Python](python.md) · Java · Rust

This index makes ENG-STYLE-01..13 explicit under the existing coding-style owner;
it does not replace or duplicate its detailed contracts. Apply each rule to new or
materially changed code and review compatible adoption for existing repositories.
[PYS-R1](../../../docs/wiki/Requirements.md#pys-r1) owns
traceability; language interpretation belongs in the linked language reference.

| Logical requirement | Required engineering decision and existing owner |
| --- | --- |
| ENG-STYLE-01 Modularity | Focus modules/packages/classes/crates on cohesive responsibilities, explicit dependency direction and minimal coupling. Reject circular dependencies, duplicated implementations, monoliths and fragmentation without value. File/function length is a review signal, not an arbitrary universal limit. See [organization](procedure.md). |
| ENG-STYLE-02 Magic values | Give meaningful thresholds, units, protocol constants, retry/time limits, buffers, configuration/wire/error strings an authoritative named owner. State units/ranges/specification; do not create meaningless constants for obvious local arithmetic/indexing. See [limits](domain-limits.md) and [enums](enumerations.md). |
| ENG-STYLE-03 Strict typing | Use strongest practical native type checks, precise public/generic data contracts and checked conversion. Narrow external/dynamic input before core use. Preserve supported API semantics. See [domain contracts](contracts-and-domain-types.md). |
| ENG-STYLE-04 Semantic types | Distinguish IDs, units, counts, coordinates and measurements where identity prevents invalid operations. Aliases name structures; newtypes/value classes provide different identity. Do not wrap every local counter. Domain return signatures use named semantic results; compose collections from semantic constituents under the [return contract](contracts-and-domain-types.md#semantic-return-types-and-typed-collections). |
| ENG-STYLE-05 Ownership | One owner for each reusable type, constant, enum and data contract, partitioned by domain. Foundational definitions cannot depend on UI/application layers; preserve compatible re-exports. |
| ENG-STYLE-06 Documentation | Explain purpose, inputs/outputs, units, ranges, constraints, failures, side effects, thread safety, ownership/lifetime and safety/math assumptions where applicable. No placeholders or tautological commentary. Language documentation rules refine public/private expectations. |
| ENG-STYLE-07 Naming | Communicate role, units, origin/destination, ownership and coordinate system with idiomatic names. Generic names are acceptable when context is unambiguous. Review semantic readability manually. |
| ENG-STYLE-08 API discipline | Use narrow visibility; inspect external users, callbacks, extension/inheritance/trait contracts, serialization and FFI before deleting a seemingly unused public symbol. |
| ENG-STYLE-09 Complexity | Account for time, auxiliary/output memory, nested growth, allocation/copying, cache behavior, precision and justified parallelism. Appropriate nested loops remain valid; no universal O(log n) claim. Require equivalence and measured evidence for optimizations. |
| ENG-STYLE-10 Resource lifecycle | Name allocator/owner, retention bounds, release paths and foreign ownership. GC does not close files, stop executors or prevent unbounded caches. Use context managers, try-with-resources, borrowing/RAII/Drop appropriately. |
| ENG-STYLE-11 Reuse | Search first, compare semantics and compatibility, then extend the authoritative owner or document why a focused new implementation is needed. No speculative abstraction or unrelated cleanup. See [reuse-first](../../reuse-first-changes/SKILL.md). |
| ENG-STYLE-12 Data/errors | Distinguish required, absent, invalid, unknown, failed and valid zero/empty states. Preserve meaningful errors, validate boundaries and avoid fabricated defaults. |
| ENG-STYLE-13 Compatibility | Preserve APIs, persisted formats, protocol/scientific behavior, native bindings and supported OS/language versions. Lint compliance never implicitly authorizes breaking behavior. Test explicitly approved migrations. |

Review these decisions with the [coding record](../../../templates/project/coding-review.md),
run the [shared QA gate](../../build-validation/references/python-qa.md), and
retain actual acceptance evidence. Passing tools does not prove architectural,
scientific or semantic correctness.
