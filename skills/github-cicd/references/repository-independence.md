# Single-checkout application source contract

[Skill](../SKILL.md) · [Reuse and notices](../../third-party-reuse/SKILL.md) ·
[Development setup](../../modular-bootstrap/SKILL.md)

## When to apply

Apply when the product requires standalone or single-checkout delivery. This is
an application source boundary, not a ban on ordinary locked registry packages,
OS prerequisites or reviewed development toolchain downloads. An explicitly
approved external integration keeps its own documented boundary.

## Source ownership and reuse

1. Inspect the complete dependency closure for every supported consumer, including
   command-line, desktop, language bindings, test fixtures and packaging tools.
   Find Git dependencies, sibling paths/symlinks, developer-machine SDK paths and
   runtime subprocesses or services supplied by another project checkout.
2. Keep required application source in the consuming repository, or use an
   approved immutable registry release that satisfies the standalone contract.
   Private-source credentials and warm caches are not a repair for an unwanted
   cross-repository dependency. Do not change another repository's visibility,
   publish its source or provision keys without the required authorization.
3. Before importing code, resolve reuse permission and license compatibility.
   Preserve original copyrights, full licenses, notices, exact source revision,
   imported-file hashes, independent tests and required fixtures. Import only the
   needed licensed closure; exclude unrelated applications and private inputs.
   Describe local manifest/build adaptations without relabeling unchanged source.
4. Use repository-relative dependency paths. Keep imported component versions
   separate from application version synchronization. Preserve public contracts,
   scientific behavior and independent expected values. Include third-party path
   dependencies in package notices even when the package manager classifies them
   as local packages. Prevent checkout line-ending conversion from changing
   hash-pinned source, vectors or legal material.
5. Reconcile setup, build wrappers, CI, package inventories, skills and user guides.
   Keep provenance URLs as evidence; they must not become executable fetch steps.
   If an external dependency is unavoidable, record the explicit product decision
   and acceptance gap rather than silently widening the standalone claim.

## Acceptance

Extract the actual source delivery into a fresh directory. Use empty dependency
and Git caches, disable Git network transports and remove credentials and sibling
checkout paths. Permit normal registry downloads if those are in scope. Resolve
every supported dependency graph, build the affected consumers and test the
installed package from outside the source tree. Inspect the unpacked deliverables
for complete licenses, notices, resources and exact independent vectors.

Add an automated boundary check that rejects new Git application dependencies or
paths escaping the checkout. Test missing/changed imported source and lost notice
material. Keep platform-specific installed and hosted checks separate; local
mocked success and a warmed cache do not establish fresh-machine acceptance.

## Example and failure review

A desktop application and a native language binding share a decoder. If the
decoder comes from a private Git repository, one warmed desktop job may pass
while a clean binding job fails before compilation. Resolve the source ownership
once for both consumers, retain the decoder's original test closure and notices,
and exercise both graphs with Git fetching unavailable. Do not add a hidden token
or skip the failed binding target to make the release appear complete.
