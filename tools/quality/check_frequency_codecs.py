#!/usr/bin/env python3
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Read-only registry check: Frequency/Freq scalar leaves must use the integer codec."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import NewType, TypeAlias

# Catalog file inspected without modification or dependency on the optional Python API.
CatalogPath = NewType("CatalogPath", Path)
# One numeric component of an absolute or service-relative catalog identity.
TlvType = NewType("TlvType", int)
# Ordered numeric identity inside one catalog.
TlvPath: TypeAlias = tuple[TlvType, ...]
# Registry identifier, whose original capitalization is retained in diagnostics.
TlvName = NewType("TlvName", str)
# Declared codec; unknown spellings remain visible as errors rather than coerced.
CodecName = NewType("CodecName", str)


@dataclass(frozen=True)
class RegistryEntry:
    """Minimal typed catalog identity and structural reference for this standalone check."""

    path: TlvPath
    name: TlvName
    codec: CodecName
    reference: bool


@dataclass(frozen=True)
class CodecFinding:
    """One offending scalar; no configuration values are loaded or reported."""

    catalog: CatalogPath
    entry: RegistryEntry


# Ordered immutable violations; an empty result means the inspected catalog passed.
CodecFindings: TypeAlias = tuple[CodecFinding, ...]
# Immutable definitions needed to distinguish scalar leaves from containers.
RegistryEntries: TypeAlias = tuple[RegistryEntry, ...]


def _entries(catalog: CatalogPath) -> RegistryEntries:
    """Validate the minimal JSON shape before inspecting names and parent relationships."""
    document: object = json.loads(catalog.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or not isinstance(document.get("definitions"), list):
        raise ValueError("catalog must contain a definitions array")
    entries: list[RegistryEntry] = []
    for row in document["definitions"]:
        if not isinstance(row, dict):
            raise ValueError("definition must be an object")
        path, name, codec = row.get("path"), row.get("name"), row.get("codec")
        if (
            not isinstance(path, list)
            or not path
            or not all(type(part) is int and 0 <= part <= 255 for part in path)
            or not isinstance(name, str)
            or not isinstance(codec, str)
        ):
            raise ValueError("definition requires a valid path, name and codec")
        entries.append(
            RegistryEntry(
                tuple(TlvType(part) for part in path),
                TlvName(name),
                CodecName(codec),
                "reference" in row,
            )
        )
    if not entries:
        raise ValueError("catalog has no definitions")
    return tuple(entries)


def check_catalog(catalog: CatalogPath) -> CodecFindings:
    """Return all case-insensitive Freq leaf violations without opening any file for writing."""
    entries = _entries(catalog)
    parents = {entry.path[:-1] for entry in entries}
    return tuple(
        CodecFinding(catalog, entry)
        for entry in entries
        if "freq" in entry.name.casefold()
        and entry.path not in parents
        and not entry.reference
        and entry.codec != "integer"
    )


def main() -> int:
    """Report every violation and fail closed on unreadable or malformed catalogs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="frequency-codec-check 1")
    parser.add_argument(
        "--catalog-dir", type=Path, default=Path(__file__).resolve().parents[2] / "res/tlv-registry"
    )
    arguments = parser.parse_args()
    catalogs = sorted(arguments.catalog_dir.glob("*.json"))
    if not catalogs:
        print("Frequency codec check: no catalogs found")
        return 2
    findings: list[CodecFinding] = []
    for path in catalogs:
        try:
            findings.extend(check_catalog(CatalogPath(path)))
        except (OSError, ValueError) as failure:
            print(f"{path}: cannot check catalog: {failure}")
            return 2
    for finding in findings:
        entry = finding.entry
        path = ".".join(str(part) for part in entry.path)
        print(f"{finding.catalog}: TLV {path} {entry.name}: codec={entry.codec}; expected integer")
    if findings:
        print(f"Frequency codec check: FAIL ({len(findings)} scalar violations)")
        return 1
    print(
        f"Frequency codec check: PASS ({len(catalogs)} catalogs; containers excluded by structure)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
