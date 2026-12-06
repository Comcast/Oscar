# SPDX-License-Identifier: NOASSERTION
"""Own language-component inventory, discovery and deterministic prerequisite order."""

from __future__ import annotations

import os
import re
from dataclasses import replace
from pathlib import Path

from contracts import Language, Policy, PolicyError, Tool, local, mapping, python_policy, strings

# Discovery never enables checks and ignores third-party/generated component trees.
EXCLUDED = frozenset(
    {
        "archive",
        "vendor",
        "vendored",
        "third-party",
        "node_modules",
        "templates",
        "examples",
        "build",
        "target",
        ".git",
        ".venv",
        ".gradle",
        "__pycache__",
    }
)
MARKERS = {
    "pyproject.toml": ("python", "python"),
    "pom.xml": ("java", "maven"),
    "build.gradle": ("java", "gradle"),
    "build.gradle.kts": ("java", "gradle"),
    "build.xml": ("java", "ant"),
    "Cargo.toml": ("rust", "cargo"),
}


def discover_components(root: Path) -> list[dict[str, object]]:
    """Report candidate native manifests without making them enforcement policy."""
    result: list[dict[str, object]] = []
    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED and not (Path(directory) / d).is_symlink())
        for marker, (language, build) in MARKERS.items():
            if marker in files:
                path = Path(directory) / marker
                if path.is_symlink():
                    continue
                result.append(
                    {
                        "path": str(path.parent.relative_to(root)),
                        "language": language,
                        "build": build,
                        "marker": marker,
                        "workspace": marker == "Cargo.toml" and "[workspace]" in path.read_text(),
                        "toolchain": (path.parent / "rust-toolchain.toml").exists(),
                    }
                )
    return result


def optional_strings(entry: dict[str, object], key: str) -> tuple[str, ...]:
    """Accept an absent/empty optional argv or require a proper string array."""
    value = entry.get(key, [])
    return () if value == [] else strings(value)


def combine(root: Path, config: dict[str, object]) -> Policy | None:
    """Merge legacy Python obligations with explicit language components.

    Native settings remain in their own manifests. Duplicate identities, invalid
    dependency graphs and unknown policy fields fail closed before execution.
    """
    legacy = python_policy(mapping(config["python_qa"])) if "python_qa" in config else None
    if "qa" not in config:
        return legacy
    section = mapping(config["qa"])
    if (
        set(section) != {"version", "components"}
        or type(section["version"]) is not int
        or section["version"] != 1
    ):
        raise PolicyError("qa requires version=1 and components")
    components = section["components"]
    if not isinstance(components, list):
        raise PolicyError("qa.components must be an array")
    tools = list(legacy.tools) if legacy else []
    identities: set[str] = set()
    for raw in components:
        component = mapping(raw)
        if set(component) != {"name", "language", "path", "enabled", "reason", "tools"}:
            raise PolicyError("Component requires name, language, path, enabled, reason and tools")
        name, language, path = component["name"], component["language"], component["path"]
        if (
            not isinstance(name, str)
            or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", name)
            or name in identities
        ):
            raise PolicyError("Component names must be unique identifiers")
        identities.add(name)
        if language not in ("python", "java", "rust") or not isinstance(path, str):
            raise PolicyError("Unsupported language or component path")
        local(root, path)
        enabled, reason = component["enabled"], component["reason"]
        if not isinstance(enabled, bool) or not isinstance(reason, str) or not reason:
            raise PolicyError("Component enablement requires a boolean and reason")
        raw_tools = component["tools"]
        if not isinstance(raw_tools, list) or not raw_tools:
            raise PolicyError("Component must declare tools explicitly")
        for raw_tool in raw_tools:
            fields = mapping(raw_tool)
            extra = {
                k: fields[k]
                for k in ("dependencies", "provision", "environment", "version_pattern")
                if k in fields
            }
            base = {k: v for k, v in fields.items() if k not in extra}
            parsed = python_policy({"version": 1, "python": ".venv/qa/bin/python", "tools": [base]}).tools[0]
            env = mapping(extra.get("environment", {}))
            if not all(isinstance(v, str) for v in env.values()):
                raise PolicyError("Environment values must be strings")
            pattern = extra.get("version_pattern")
            if pattern is not None:
                if not isinstance(pattern, str) or not pattern:
                    raise PolicyError("Version pattern must be nonempty text")
                re.compile(pattern)
            dependencies = optional_strings(extra, "dependencies")
            tools.append(
                replace(
                    parsed,
                    name=f"{name}/{parsed.name}",
                    language=Language(str(language)),
                    component=name,
                    directory=path,
                    enabled=enabled and parsed.enabled,
                    reason=parsed.reason if enabled else reason,
                    dependencies=tuple(d if "/" in d else f"{name}/{d}" for d in dependencies),
                    provision=optional_strings(extra, "provision"),
                    environment=tuple((k, str(v)) for k, v in env.items()),
                    version_pattern=pattern,
                )
            )
    return Policy(legacy.python if legacy else ".venv/qa/bin/python", ordered(tools))


def ordered(tools: list[Tool]) -> tuple[Tool, ...]:
    """Topologically order all checks and reject missing/cyclic prerequisite owners."""
    by_name = {tool.name: tool for tool in tools}
    if len(by_name) != len(tools):
        raise PolicyError("Duplicate check identity")
    pending: set[str] = set()
    complete: set[str] = set()
    result: list[Tool] = []

    def visit(name: str) -> None:
        """Retain source order among unrelated checks while visiting dependencies first."""
        if name in complete:
            return
        if name in pending or name not in by_name:
            raise PolicyError(f"Cyclic or missing prerequisite: {name}")
        pending.add(name)
        tool = by_name[name]
        for dependency in tool.dependencies:
            visit(dependency)
        pending.remove(name)
        complete.add(name)
        result.append(tool)

    for tool in tools:
        visit(tool.name)
    return tuple(result)
