# Minimal release assets

[CI/CD skill](../SKILL.md) · [Source primer](../../../docs/references/desktop-delivery.md)

Define an explicit asset allowlist by consumer, not a wildcard over a build folder.
For a desktop-only product the baseline is one installer per supported OS/architecture,
plus the integrity file(s) and update metadata actually consumed. Separate CLI or
language packages belong only if they are supported deliverables or installed dependencies.

Keep logs, test reports, dependency inventories, debug symbols and intermediate
archives in restricted/retained Actions artifacts unless a specific user/support
contract requires distribution. Required notices belong inside packages; required
signatures/provenance/update feeds are not discarded merely to minimize file count.
GitHub's automatic source archives are not desktop downloads or evidence of an
extra supported binary package.

Standalone consumer examples:

- A desktop application with one Linux DEB, one Windows MSI and two native Mac
  DMGs needs those four installers plus its required integrity/update metadata.
- A Linux UI depending on a separate same-version CLI DEB needs both DEBs. A
  desktop-only summary must not erase that dependency from the release allowlist.
- A product exposing a standalone CLI or Python package adds those intentional
  deliverables; they are not redundant just because a GUI exists.
- An incremental updater may consume patch files, a full fallback installer and
  a versioned feed. Determine which files installed clients consume before removing
  them. Draft replacement is not permission to overwrite published bytes.

Verify exact names/version/target, hashes, byte sizes, archive members and a
nonempty complete expected set. Test rejection of missing/extra/wrong-version
assets. State budget per package type; never trim required runtimes/licenses or
silently omit a platform to hit an arbitrary ceiling. Dependency caching and a
small public asset list solve different problems.

Use the [asset inventory](../../../templates/workflows/release-assets.md).
