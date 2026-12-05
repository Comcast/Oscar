# Create a discoverable repository baseline

## Establish purpose and ownership

Name the product, audience, maturity and non-goals. Choose private/public visibility
separately from license/usage terms. Identify version source, supported targets and
whether the repository supplies a library, CLI, desktop app or knowledge/tools.
Start from [README starter](../../../templates/project/readme-starter.md) and
[AGENTS template](../../../templates/project/AGENTS.md); replace examples with
actual owners and commands rather than leaving instructions as product claims.

## Required navigation

README is an entrypoint: purpose/status, clickable contents, installation/use,
examples, developer setup, architecture/checklist, validation, release/update policy,
license/usage and contribution links. Put detailed instructions in maintained local
guides. Include a software-facts index and searchable skill catalog. Use relative
links and stable heading anchors; folder indexes let users navigate on GitHub.

Use a structure appropriate to the codebase, for example src or crates/apps,
tests, docs/user, docs/development/features, skills, templates and tools/dev-scripts.
Do not force an existing project to move working modules just to match a starter.
Ignore generated artifacts, local evidence and secrets; identify any intentional
tracked fixture exceptions with provenance. Document what a fresh clone contains.

## Badge implementation

Use [badge patterns](../../../templates/project/badges.md). Baseline signals are
status, canonical/source version, actual CI, release workflow, security coverage,
license/usage, platform targets and toolchain when meaningful. Every badge links
to its owning evidence. Avoid duplicate CI badges. Missing CI is 'not configured',
not a hardcoded passing shield. A platform target badge must link to tested/pending
status, not imply runtime certification.

For private repositories prefer GitHub-authenticated workflow links or local static
metadata badges; external services cannot safely be given private tokens. A source
version and latest published release may differ and should be labeled accordingly.
Update static version metadata through the same documented version maintenance path.

## Rounded logo presentation

1. Inspect the supplied artwork, dimensions, alpha and any light/dark variants.
   Reuse its original bytes and preserve attribution; avoid stretching, cropping
   meaningful artwork or regenerating the logo just to round the corners.
2. Put the logo above the title, centered at a bounded display width. Use rounded
   outer corners as the standard presentation unless explicit brand constraints
   require another treatment. Existing suitably rounded assets can be reused.
3. When rounding is missing, create a separate SVG presentation wrapper with a
   rounded-rectangle clip and embed the original raster bytes as a data URI.
   Keep the source raster unchanged. Choose a radius proportional to the artwork;
   around 6% of its shorter edge is a starting point, subject to visual review.
   Do not rely solely on inline CSS border-radius in a hosted README renderer.
4. Match the wrapper viewBox/image dimensions to the source. A native SVG logo
   can use the same clipping approach without rasterizing its vectors. Keep SVGs
   self-contained: no scripts, remote fonts or external image dependencies.
5. Select light/dark wrappers with a picture element and retain an img fallback
   with descriptive alt text and width. Each variant retains its own aspect ratio.

Example wrapper for a fictional 1200 × 600 raster (replace the dimensions,
radius, accessible label and base64 payload with the actual asset):

```xml
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     width="1200" height="600" viewBox="0 0 1200 600"
     role="img" aria-label="Project logo, light theme">
  <defs>
    <clipPath id="rounded"><rect width="1200" height="600" rx="36" ry="36"/></clipPath>
  </defs>
  <image width="1200" height="600" clip-path="url(#rounded)"
         xlink:href="data:image/png;base64,REPLACE_WITH_ORIGINAL_PNG_BASE64"/>
</svg>
```

Acceptance: source hashes remain unchanged; embedded bytes match their source;
SVG XML parses; dimensions/aspect ratios match; rendered corners have transparent
exteriors and the complete logo remains legible in light/dark surroundings at the
README display size. Check both variants and fallback paths, not only Markdown
links. Record hosted preview separately from local rendering. Missing variants
use the available artwork; unreadable or clipped content requires correcting the
presentation, not claiming visual acceptance from a valid XML file alone.

GitHub's [image quickstart](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github)
documents picture/theme selection. [Shields static badges](https://shields.io/badges/static-badge)
documents label/message/color encoding. Reviewed 2026-11-19; local asset rendering
and hosted GitHub preview remain separate evidence. Rounded corners are a
foundation presentation convention, not a GitHub requirement.

## First handoff

Verify the README works from a fresh clone: links, copy/paste commands, referenced
tools/templates, ignored data boundaries and actual validation commands. Do not add
a release badge if no release workflow exists. Record native/runtime limits and
any pending policy choice (including license) plainly. Follow the canonical PDE
learning/adoption process for subsequent improvements.


[Skill](../SKILL.md)

## Foundational governance gate

Apply [ARC governance](../../development-workflow/references/arc-governance.md).
Initialization registers original authorities; task execution uses their IDs and
gates; handoffs reconcile scope and captured evidence through the integration lead.
A legacy staged result is not full compliance. Never create a competing ARC.
