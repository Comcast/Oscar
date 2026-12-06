# Additive Python/governance reuse inventory

Existing root LICENSE/NOTICE, protocol-source manifests and public-fixture notices
remain unchanged. This inventory covers the new integration scope; it is not a
retroactive whole-repository licensing audit.

- Local PDE revision cf8273f985c7512f008db0ea6977d42800b51e13: copied generic
  standards, references and templates under skills/, templates/ and selected
  dev-scripts/. The user explicitly directed local copying/adoption on 2026-12-04.
  The copied ARC/environment tools retain their original SPDX NOASSERTION notices;
  this task assigns no new license to them. Source hashes and local adaptations
  are recorded in skills/pde-reference/provenance.json. These tools/standards are
  excluded from the Python wheel. Local adoption does not authorize publication.
- Python wheels contain OSCAR's existing shaded Java runtime dependencies. The
  builder preserves dependency LICENSE/NOTICE/COPYING material from the resolved
  archives and retains license-declaring POMs plus archive SHA-256 inventories.
  Additional source notices for JSON-java/SNMP4J and ANTLR's BSD 3-clause license
  are under python/licenses/ with exact provenance/hashes. Apache license text
  is delivered in wheel metadata. Missing dependency license/notice material
  blocks wheel assembly rather than silently shipping an incomplete inventory.
- Public PacketCable test fixtures remain unchanged in src/test/resources/packetcable-public/,
  with their existing GPLv2 COPYING, pinned upstream revision and SHA-256 record.
  Neither fixtures nor test/reference generators are included in the wheel.

- Python runtime dependency JPype1 1.7.1 is Apache-2.0 licensed; its packaging
  dependency carries Apache-2.0/BSD-2-Clause licensing. They are installed as
  separate binary wheels with their own notices, not copied into OSCAR's wheel.
  Acceptance pins and binary-only installation are documented in docs/user/python.md.

- PDE Python standards/QA refresh, revision
  2c3c056a4bc2300681e9f5c5a13f98489e1bf036, copied at the user's direction on
  2026-12-05. QA engine files under tools/dev-scripts/qa retain SPDX NOASSERTION
  and are excluded from wheels. Provenance records exact source and adapted hashes.
  Ruff 0.11.13 is a separate development-only tool with its upstream MIT notice;
  it is not bundled into the OSCAR runtime wheel.
