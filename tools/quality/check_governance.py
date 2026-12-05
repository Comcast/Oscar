#!/usr/bin/env python3
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Validate project-local ARC, skill discovery and maintained documentation links."""
from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def problems(root: Path) -> list[str]:
    """Return broken local references/discovery without modifying the checkout.

    Args:
        root: OSCAR checkout containing its registered original ARC documents.
    Returns:
        Diagnostics for missing files, anchors or discovery targets; empty on success.
        Generated ARC records remain optional under OSCAR's local storage policy.
    """
    errors: list[str] = []
    sys.path.insert(0, str(root / "tools/dev-scripts/arc"))
    from model import EvidenceStorage, anchors

    config = json.loads((root / ".foundation.json").read_text())
    try:
        storage = EvidenceStorage(
            config["arc"].get("evidence_storage", EvidenceStorage.TRACKED.value)
        )
    except (ValueError, TypeError):
        return [".foundation.json: evidence_storage must be tracked or local"]
    docs = set((root / "docs").rglob("*.md"))
    docs.update((root / "skills").rglob("*.md"))
    docs.update((root / "examples").rglob("*.md"))
    docs.update(
        root / name
        for name in (
            "README.md",
            "AGENTS.md",
            "python/README.md",
            "res/README.md",
            "THIRD_PARTY_NOTICES.md",
        )
        if (root / name).is_file()
    )
    for guide in (root / "docs").glob("*.md"):
        if guide.name not in {"README.md", "architecture.md"}:
            errors.append(f"{guide.relative_to(root)}: place guides in a topic folder")
    for skill in (root / "skills").glob("*/SKILL.md"):
        if f"name: {skill.parent.name}\n" not in skill.read_text():
            errors.append(f"{skill}: invalid skill name")
        for discovery in (".agents", ".claude"):
            target = root / discovery / "skills" / skill.parent.name
            if not target.is_symlink() or target.resolve() != skill.parent:
                errors.append(
                    f"{target}: discovery must resolve to the local canonical skill"
                )
    for doc in sorted(docs):
        if "sources" in doc.parts:
            continue
        text = doc.read_text(encoding="utf-8")
        # Exclude fenced example links and external/mail targets.
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if "://" in link or link.startswith("mailto:"):
                continue
            path, _, anchor = link.partition("#")
            target = (doc.parent / path).resolve() if path else doc
            if storage is EvidenceStorage.LOCAL and target.is_relative_to(
                root / ".arc"
            ):
                continue
            if not target.exists():
                errors.append(f"{doc.relative_to(root)}: missing {link}")
            elif (
                anchor
                and target.suffix == ".md"
                and anchor not in anchors(target.read_text())
            ):
                errors.append(f"{doc.relative_to(root)}: missing anchor {link}")
    return errors


def main() -> int:
    """Run read-only staged ARC and local resource checks; return nonzero on errors."""
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools/dev-scripts/arc/arc.py"),
            "check",
            "--allow-staged",
        ],
        check=False,
    )
    errors = problems(ROOT)
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(result.returncode or errors))


if __name__ == "__main__":
    raise SystemExit(main())
