# Packaging and release recovery

[Skill](../SKILL.md)

Define one naming/version owner consumed by package builders, checksums, download
matching, user guides and updater logic. A filename rename does not rename installed
package identity or installer upgrade identity. When older installed clients need
an alias, test exact bytes/checksums and define retirement policy. Do not hide
malformed canonical metadata behind a compatibility fallback.

Build a complete version candidate, including derived documentation and separate
adapter manifests/locks. Edit templates for generated guides, validate output drift,
and do not fabricate publication status or hashes. Check-only/dry-run paths must
not silently regenerate tracked documents.

For automated combined release workflows, validate the exact candidate and reject
unrelated/staged/partial recovery state. Record whether failure occurred before
commit, after tag, or during upload. Retry the same candidate/tag when valid;
do not bump again reflexively. Push exact intended refs atomically when the remote
supports the workflow. Never use blanket tag pushes or move published tags.
PDE's current helpers remain separate operations; this guidance does not add these
combined modes or authorize running them.

Shared CI gates must report missing/skipped/canceled required targets as incomplete.
If a product explicitly allows partial prereleases, define included targets,
failed overall status and exclusion from stable updater eligibility. Prior task
authorization for partial publishing does not transfer to another product.

Inspect packaged resources and versions, install/reinstall/upgrade/remove on
appropriate disposable native systems, and verify final uploaded bytes when
publication is authorized. Linux XML or asset checks cannot prove native installer
interaction. Keep source build, installed lifecycle, signing and interactive update
evidence separate. Use [fixture hygiene](../../data-fixture-hygiene/SKILL.md) for
curated sample payloads and [desktop updates](../SKILL.md) for handoff.

## Complete desktop and independent command-line packages

When the product offers a complete desktop installer, bundle its required
same-version command-line tools and manuals; do not require a second application
package download. A separately offered CLI-only package must work without the
desktop. Keep package-owned paths disjoint so the two installations can coexist,
upgrade and uninstall independently. A private desktop tool path avoids global
command and manual ownership collisions. Document how users invoke each copy.

Update download instructions, updater plans and installed lifecycle checks as
one packaging-contract change. Preserve older installed-client compatibility
when changing the required asset set; define the exact version boundary rather
than silently accepting missing assets or guessing package names. Continue
validating digests, expected package identities and monotonic update versions.
Test desktop-only installation with no standalone CLI, CLI-only installation with
no desktop, coexistence, independent removal and a desktop upgrade that preserves
the separately installed CLI version. Local archive inspection does not prove
native installed or interactive behavior.
