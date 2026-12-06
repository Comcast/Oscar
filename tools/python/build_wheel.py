#!/usr/bin/env python3
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Stage the POM-versioned Python wheel with the complete existing shaded Java engine."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from email.parser import Parser
from pathlib import Path

from packaging.requirements import Requirement
from tool_types import BuiltWheelPath

ROOT = Path(__file__).resolve().parents[2]


def build(output: Path, skip_java_build: bool = False) -> BuiltWheelPath:
    """Build a wheel with pinned build tools and dependency notices in isolated staging.

    Args:
        output: Directory for the wheel; existing same-version files are not overwritten.
        skip_java_build: Reuse the already packaged same-version JAR; still inspect dependencies.
    Returns:
        Wheel path. The Python version is derived exclusively from pom.xml.
    Raises:
        RuntimeError: Missing JAR, incomplete contents or invalid wheel metadata.
        CalledProcessError/OSError: Build-tool or file-operation failure.
    This optional tool never runs as part of a normal Java Maven build.
    """
    version = ET.parse(ROOT / "pom.xml").findtext("{*}version")
    if (
        not version
        or any(not part.isdigit() for part in version.split("."))
        or len(version.split(".")) != 3
    ):
        raise RuntimeError("POM must contain a stable three-component version")
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    destination = output / f"oscar-{version}-py3-none-any.whl"
    if destination.exists():
        raise RuntimeError(
            "Wheel destination already exists; select a fresh output directory"
        )
    wrapper = str(ROOT / ("mvnw.cmd" if os.name == "nt" else "mvnw"))
    if not skip_java_build:
        subprocess.run([wrapper, "-q", "-DskipTests", "package"], cwd=ROOT, check=True)
    dependency_file = ROOT / "target/python-dependencies.txt"
    subprocess.run(
        [
            wrapper,
            "-q",
            "dependency:build-classpath",
            "-DincludeScope=runtime",
            "-Dmdep.outputFile=" + str(dependency_file),
        ],
        cwd=ROOT,
        check=True,
    )
    jar = ROOT / "target" / f"oscar-{version}-all.jar"
    if not jar.is_file():
        raise RuntimeError("Build the matching shaded engine JAR first")
    with zipfile.ZipFile(jar) as archive:
        names = archive.namelist()
        if "com/comcast/oscar/python/EmbeddedCodec.class" not in names:
            raise RuntimeError("Engine JAR lacks the embedded safety facade")
        if any(name.endswith((".dll", ".so", ".dylib", ".exe")) for name in names):
            raise RuntimeError(
                "Native dependencies require a platform-specific packaging review"
            )
    staging_parent = ROOT / "local/python-build"
    staging_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="wheel-", dir=staging_parent) as temporary:
        stage = Path(temporary)
        shutil.copytree(
            ROOT / "python/src",
            stage / "src",
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        shutil.copy2(ROOT / "python/pyproject.toml", stage / "pyproject.toml")
        # Wheel metadata must remain meaningful outside a source checkout.
        (stage / "README.md").write_text(
            "# OSCAR Python\n\nOscarCodec invokes the bundled Java 21+ engine through JPype1.\n"
            "Requires standard CPython 3.10+ and matching 64-bit Python/Java architectures.\n"
            "Install the declared JPype1 dependency using --only-binary=:all: to avoid native compilation.\n"
            "No Maven or compiler is required with compatible dependency wheels.\n"
            "See https://github.com/Comcast/Oscar/blob/master/docs/user/python.md for installation and lifecycle guidance.\n",
            encoding="utf-8",
        )
        (stage / "VERSION").write_text(version + "\n", encoding="utf-8")
        for name in ("LICENSE", "NOTICE"):
            shutil.copy2(ROOT / name, stage / name)
        bundled = stage / "src/oscar/_java"
        bundled.mkdir()
        shutil.copy2(jar, bundled / "oscar-all.jar")
        dependencies = []
        for dependency in dependency_file.read_text().strip().split(os.pathsep):
            path = Path(dependency)
            if not path.is_file():
                raise RuntimeError("Missing runtime dependency archive")
            license_files = []
            with zipfile.ZipFile(path) as archive:
                for name in archive.namelist():
                    filename = Path(name).name
                    if filename and any(
                        token in filename.upper()
                        for token in ("LICENSE", "NOTICE", "COPYING")
                    ):
                        relative = Path("licenses") / path.stem / filename
                        target = bundled / relative
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(archive.read(name))
                        license_files.append(str(relative).replace(os.sep, "/"))
            pom = path.with_suffix(".pom")
            if pom.exists():
                target = bundled / "licenses" / path.stem / "pom.xml"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(pom.read_bytes())
                license_files.append(
                    str(target.relative_to(bundled)).replace(os.sep, "/")
                )
            for notice in (ROOT / "python/licenses").glob(path.stem + "-*.txt"):
                relative = Path("licenses") / path.stem / notice.name
                target = bundled / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(notice, target)
                license_files.append(str(relative).replace(os.sep, "/"))
            if not any(
                notice != "pom.xml" and not notice.endswith("/pom.xml")
                for notice in license_files
            ):
                raise RuntimeError(
                    "Runtime dependency requires an explicit license/notice review: "
                    + path.name
                )
            dependencies.append(
                {
                    "artifact": path.name,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "notices": sorted(set(license_files)),
                }
            )
        (bundled / "dependencies.json").write_text(
            json.dumps(dependencies, indent=2) + "\n", encoding="utf-8"
        )
        (stage / "THIRD-PARTY-NOTICES.txt").write_text(
            "JPype1 is separately resolved from package metadata (Apache-2.0).\n"
            "The bundled shaded OSCAR JAR includes its Java runtime dependencies.\n"
            "Original dependency notices and POM license declarations are retained\n"
            "under oscar/_java/licenses/; dependencies.json pins the input archives.\n"
            "OSCAR source/test fixtures and PDE governance tools are not included.\n",
            encoding="utf-8",
        )
        subprocess.run(
            [
                sys.executable,
                "-m",
                "build",
                "--wheel",
                "--no-isolation",
                "--outdir",
                str(stage / "dist"),
                str(stage),
            ],
            check=True,
            cwd=ROOT,
        )
        wheel = stage / "dist" / destination.name
        with zipfile.ZipFile(wheel) as archive:
            names = archive.namelist()
            metadata = archive.read(f"oscar-{version}.dist-info/METADATA").decode()
            parsed = Parser().parsestr(metadata)
            requirements = [
                Requirement(value) for value in parsed.get_all("Requires-Dist", [])
            ]
            if (
                parsed["Version"] != version
                or len(requirements) != 1
                or requirements[0].name.lower() != "jpype1"
                or str(requirements[0].specifier) != "<1.8,>=1.7.1"
            ):
                raise RuntimeError("Unexpected wheel metadata/JPype runtime dependency")
            if "oscar/_java/oscar-all.jar" not in names or any(
                "tests/" in name for name in names
            ):
                raise RuntimeError(
                    "Wheel inventory is incomplete or contains test fixtures"
                )
        shutil.copyfile(wheel, destination)
    destination.with_suffix(destination.suffix + ".sha256").write_text(
        hashlib.sha256(destination.read_bytes()).hexdigest()
        + "  "
        + destination.name
        + "\n",
        encoding="utf-8",
    )
    print(f"Built {destination.name} ({destination.stat().st_size} bytes)")
    return BuiltWheelPath(destination)


def main() -> int:
    """Build an optional Python release asset without committing or publishing anything."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/python")
    parser.add_argument("--skip-java-build", action="store_true")
    args = parser.parse_args()
    build(args.output, args.skip_java_build)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
