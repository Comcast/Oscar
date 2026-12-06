# SPDX-License-Identifier: NOASSERTION
"""Own validated software QA policy, diagnostic identity and source fingerprints."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from collections import Counter
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import cast

# Policy intake limit bounds accidental giant configuration documents.
MAX_POLICY_BYTES = 4 * 1024 * 1024


class State(str, Enum):
    """Describe execution honestly without equating omission with success."""

    PASS = "PASS"
    FAIL = "FAIL"
    BLOCKED = "BLOCKED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    SKIPPED = "SKIPPED"


class Language(str, Enum):
    """Identify an adopted native language without arbitrary policy values."""

    PYTHON = "python"
    JAVA = "java"
    RUST = "rust"


class PolicyError(ValueError):
    """Report invalid configuration or an unavailable required input."""


def mapping(value: object) -> dict[str, object]:
    """Narrow decoded JSON to a string-keyed object.

    Args:
        value: Untrusted decoded JSON value; no input is mutated.
    Returns:
        The checked object retaining all original members.
    Raises:
        PolicyError: If the value is not a string-keyed mapping.
    """
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise PolicyError("Expected a JSON object")
    return cast(dict[str, object], value)


def strings(value: object) -> tuple[str, ...]:
    """Require a nonempty array of nonempty strings without shell parsing."""
    if not isinstance(value, list) or not value or not all(isinstance(v, str) and v for v in value):
        raise PolicyError("Expected a nonempty string array")
    return tuple(cast(list[str], value))


def local(root: Path, name: str) -> Path:
    """Resolve an owned path, rejecting traversal and symlink escapes."""
    path = Path(name)
    if not name or path.is_absolute() or ".." in path.parts:
        raise PolicyError(f"Expected repository-relative path: {name}")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise PolicyError(f"Path escapes repository: {name}")
    return resolved


def read_json(path: Path) -> object:
    """Read bounded policy JSON and reject ambiguous duplicate keys."""

    def pairs(items: list[tuple[str, object]]) -> dict[str, object]:
        """Preserve unique object members instead of silently overwriting them."""
        result: dict[str, object] = {}
        for key, value in items:
            if key in result:
                raise PolicyError(f"Duplicate key: {key}")
            result[key] = value
        return result

    if path.stat().st_size > MAX_POLICY_BYTES:
        raise PolicyError(f"Policy exceeds {MAX_POLICY_BYTES} bytes: {path}")
    return cast(object, json.loads(path.read_text(), object_pairs_hook=pairs))


@dataclass(frozen=True)
class Tool:
    """Own one explicitly enabled command and its complete declared input scope."""

    name: str
    enabled: bool
    reason: str
    command: tuple[str, ...]
    version: tuple[str, ...]
    scope: tuple[str, ...]
    configs: tuple[str, ...]
    timeout: int
    baseline: str | None
    diagnostics: str
    language: Language = Language.PYTHON
    component: str = "python"
    directory: str = "."
    dependencies: tuple[str, ...] = ()
    provision: tuple[str, ...] = ()
    environment: tuple[tuple[str, str], ...] = ()
    version_pattern: str | None = None


@dataclass(frozen=True)
class Policy:
    """Own repository-selected interpreter and QA tools without choosing linters implicitly."""

    python: str
    tools: tuple[Tool, ...]


def load_policy(root: Path) -> Policy | None:
    """Validate the foundation's optional QA section; absence means no adopted policy."""
    foundation = root / ".foundation.json"
    if not foundation.exists():
        return None
    config = mapping(read_json(foundation))
    from components import combine

    return combine(root, config)


def python_policy(section: dict[str, object]) -> Policy:
    """Parse the preserved version-one Python policy without changing its semantics."""
    if (
        set(section) != {"version", "python", "tools"}
        or type(section["version"]) is not int
        or section["version"] != 1
    ):
        raise PolicyError("python_qa requires version=1, python and tools only")
    interpreter = section["python"]
    if not isinstance(interpreter, str) or not interpreter:
        raise PolicyError("python_qa.python must name the managed interpreter")
    entries = section["tools"]
    if not isinstance(entries, list) or not entries:
        raise PolicyError("python_qa.tools must be a nonempty array")
    tools: list[Tool] = []
    for raw in entries:
        entry = mapping(raw)
        required = {"name", "enabled", "reason", "command", "version", "scope", "configs", "timeout"}
        if not required <= set(entry) or set(entry) - required - {"baseline", "diagnostics"}:
            raise PolicyError("Tool has missing or unknown fields")
        name, enabled, reason = entry["name"], entry["enabled"], entry["reason"]
        timeout = entry["timeout"]
        if not isinstance(name, str) or not name or any(t.name == name for t in tools):
            raise PolicyError("Tool names must be unique and nonempty")
        if not isinstance(enabled, bool) or not isinstance(reason, str) or not reason.strip():
            raise PolicyError(f"{name}: enabled must be boolean; reason is required")
        if type(timeout) is not int or not 1 <= timeout <= 3600:
            raise PolicyError(f"{name}: timeout must be 1..3600 seconds")
        configs = entry["configs"]
        if not isinstance(configs, list) or not all(isinstance(p, str) for p in configs):
            raise PolicyError(f"{name}: configs must be an array of paths")
        baseline, diagnostics = entry.get("baseline"), entry.get("diagnostics", "exit-code")
        if baseline is not None and not isinstance(baseline, str):
            raise PolicyError(f"{name}: baseline must be a path")
        if diagnostics not in ("exit-code", "normalized-v1", "ruff"):
            raise PolicyError(f"{name}: unsupported diagnostic adapter")
        if baseline and diagnostics == "exit-code":
            raise PolicyError(f"{name}: baseline requires structured diagnostics")
        tools.append(
            Tool(
                name,
                enabled,
                reason,
                strings(entry["command"]),
                strings(entry["version"]),
                strings(entry["scope"]),
                tuple(cast(list[str], configs)),
                timeout,
                baseline,
                str(diagnostics),
            )
        )
    return Policy(interpreter, tuple(tools))


def fingerprint(root: Path) -> dict[str, str]:
    """Hash actual source bytes and link identities, including uncommitted inputs.

    Generated environments/caches and default evidence output are excluded.
    Runtime and memory cost grow with total source bytes and file count.
    """
    excluded = {".git", ".venv", "build", "target", "__pycache__", ".mypy_cache", ".ruff_cache"}
    hashes: dict[str, str] = {}
    if (root / ".git").exists():
        tracked = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root
        )
        paths = [root / name.decode() for name in tracked.split(b"\0") if name]
    else:
        paths = []
        for directory, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in excluded)
            paths.extend(Path(directory) / name for name in files)
            paths.extend(Path(directory) / name for name in dirs if (Path(directory) / name).is_symlink())
    for path in sorted(set(paths)):
        relative = path.relative_to(root).as_posix()
        if relative.startswith(".arc/evidence/") or relative in {".arc/write.lock", ".arc/assignments.json"}:
            continue
        if any(part in excluded for part in path.relative_to(root).parts):
            continue
        if path.is_symlink():
            hashes[relative] = hashlib.sha256(os.readlink(path).encode()).hexdigest()
        elif path.is_file():
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            hashes[relative] = digest.hexdigest()
    return hashes


def git_identity(root: Path) -> str:
    """Return the observed HEAD only when root is itself a Git checkout."""
    if not (root / ".git").exists():
        return "unversioned snapshot"
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 else "unborn"


def diagnostic_counts(output: str, adapter: str, tool: str) -> Counter[str]:
    """Normalize supported JSON diagnostics with stable ownership and multiplicity.

    Args:
        output: Complete diagnostic JSON; path normalization precedes this call.
        adapter: Validated structured format name.
        tool: Stable configured diagnostic owner.
    Returns:
        Counts preserving duplicate occurrences, paths, codes and locations.
    Raises:
        ValueError: If JSON or diagnostic fields are invalid.
        KeyError: If a native adapter field is missing.
    """
    decoded: object = json.loads(output)
    if not isinstance(decoded, list):
        raise PolicyError("Diagnostics must be a JSON array")
    counts: Counter[str] = Counter()
    for raw in decoded:
        entry = mapping(raw)
        if adapter == "ruff":
            entry = {
                "path": entry["filename"],
                "code": entry["code"],
                "message": entry["message"],
                "line": mapping(entry["location"])["row"],
            }
        if set(entry) != {"path", "code", "message", "line"}:
            raise PolicyError("Diagnostic requires path, code, message and line")
        if any(not isinstance(entry[key], str) or not entry[key] for key in ("path", "code", "message")):
            raise PolicyError("Diagnostic identity fields must be nonempty strings")
        if type(entry["line"]) is not int or entry["line"] < 1:
            raise PolicyError("Diagnostic line must be positive")
        counts[json.dumps(dict(entry, tool=tool), sort_keys=True)] += 1
    return counts


def baseline_counts(root: Path, path: str, tool: str) -> Counter[str]:
    """Load reviewed findings without manufacturing exemptions from current failures.

    Args:
        root: Owning repository checkout.
        path: Repository-relative reviewed baseline file.
        tool: Exact configured diagnostic owner.
    Returns:
        Occurrence counts keyed by full diagnostic identity.
    Raises:
        PolicyError: If identity, ownership or multiplicity is invalid.
        OSError: If the baseline cannot be read.
    """
    content = mapping(read_json(local(root, path)))
    if content.get("version") != 1 or content.get("tool") != tool:
        raise PolicyError("Baseline version/tool mismatch")
    findings = content.get("findings")
    if not isinstance(findings, list):
        raise PolicyError("Baseline findings must be an array")
    result: Counter[str] = Counter()
    for raw in findings:
        finding = mapping(raw)
        if (
            finding.get("disposition") not in ("debt", "false-positive")
            or not finding.get("owner")
            or not finding.get("reason")
        ):
            raise PolicyError("Baseline finding needs disposition, owner and reason")
        count = finding.get("count")
        if type(count) is not int or count < 1:
            raise PolicyError("Baseline multiplicity must be positive")
        diagnostic = diagnostic_counts(json.dumps([finding["diagnostic"]]), "normalized-v1", tool)
        for key in diagnostic:
            result[key] += count
    return result
