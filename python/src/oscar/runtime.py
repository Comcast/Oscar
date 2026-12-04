# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Bounded one-shot Java transport; no shell, persistent workers or configuration files."""
from __future__ import annotations

import base64
from dataclasses import dataclass
import importlib.resources
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
from typing import Any

from .exceptions import ConfigurationError, DecodeError, EncodeError, OscarRuntimeError
from .types import ConfigType, ErrorCategory, Operation

# Application allocation policies, not CableLabs format limits. Keep Java Protocol in sync.
MAX_PAYLOAD_BYTES = 4 * 1024 * 1024
MAX_FRAME_BYTES = 8 * 1024 * 1024
MAGIC = b"OSC1"
DEFAULT_TIMEOUT_SECONDS = 30.0
JAVA_MINIMUM_MAJOR = 21
JAVA_MAXIMUM_HEAP = "-Xmx256m"


@dataclass(frozen=True)
class RuntimeOptions:
    """Validated immutable runtime configuration, resolved independently for each call.

    java_executable and jar_path identify existing regular files. timeout_seconds is
    finite and positive, per child process. cache_parent optionally owns ephemeral
    working directories; it never contains configuration or secret files.
    Environment overrides are OSCAR_JAVA, OSCAR_JAR, OSCAR_TIMEOUT_SECONDS and
    OSCAR_CACHE_DIR; discovery otherwise uses JAVA_HOME and PATH.
    """

    java_executable: Path
    jar_path: Path
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS
    cache_parent: Path | None = None

    def __post_init__(self) -> None:
        """Reject invalid paths or nonpositive/nonfinite timeout before starting Java."""
        if (
            not isinstance(self.java_executable, Path)
            or not self.java_executable.is_file()
        ):
            raise OscarRuntimeError(
                "Java executable is unavailable; set JAVA_HOME or OSCAR_JAVA"
            )
        if not isinstance(self.jar_path, Path) or not self.jar_path.is_file():
            raise OscarRuntimeError(
                "OSCAR engine JAR is unavailable; install a complete wheel"
            )
        if (
            isinstance(self.timeout_seconds, bool)
            or not isinstance(self.timeout_seconds, (int, float))
            or not math.isfinite(self.timeout_seconds)
            or self.timeout_seconds <= 0
        ):
            raise OscarRuntimeError(
                "Java timeout must be a finite positive number of seconds"
            )
        if self.cache_parent is not None and not self.cache_parent.is_dir():
            raise OscarRuntimeError("OSCAR_CACHE_DIR must be an existing directory")

    @classmethod
    def discover(cls) -> RuntimeOptions:
        """Resolve environment overrides or bundled defaults; never install tools.

        Returns:
            Validated options with Java 21+ executable and the bundled/explicit JAR.
        Raises:
            OscarRuntimeError: If discovery paths or timeout configuration are invalid.
            The actual Java major version is checked when starting an operation.
        """
        java = os.environ.get("OSCAR_JAVA")
        if not java and os.environ.get("JAVA_HOME"):
            java = str(
                Path(os.environ["JAVA_HOME"])
                / "bin"
                / ("java.exe" if os.name == "nt" else "java")
            )
        if not java:
            java = shutil.which("java")
        if not java:
            raise OscarRuntimeError(
                "Java is unavailable; install Java 21 and configure JAVA_HOME"
            )
        jar = os.environ.get("OSCAR_JAR")
        if not jar:
            jar = str(
                importlib.resources.files("oscar").joinpath("_java/oscar-all.jar")
            )
        try:
            timeout = float(
                os.environ.get("OSCAR_TIMEOUT_SECONDS", str(DEFAULT_TIMEOUT_SECONDS))
            )
        except ValueError:
            raise OscarRuntimeError(
                "OSCAR_TIMEOUT_SECONDS must be a positive number"
            ) from None
        parent = os.environ.get("OSCAR_CACHE_DIR")
        return cls(
            Path(java).resolve(),
            Path(jar).resolve(),
            timeout,
            Path(parent) if parent else None,
        )


def _frame(document: dict[str, object]) -> bytes:
    payload = json.dumps(document, ensure_ascii=True, separators=(",", ":")).encode(
        "utf-8"
    )
    if len(payload) > MAX_FRAME_BYTES:
        raise ConfigurationError("Request exceeds the process-frame allocation limit")
    return MAGIC + struct.pack(">I", len(payload)) + payload


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate response field")
        result[key] = value
    return result


def _response(data: bytes) -> dict[str, Any]:
    try:
        if len(data) < 8 or data[:4] != MAGIC:
            raise ValueError("Invalid response version")
        length = struct.unpack(">I", data[4:8])[0]
        if not 0 < length <= MAX_FRAME_BYTES or len(data) != length + 8:
            raise ValueError("Invalid response length")
        document = json.loads(
            data[8:].decode("utf-8"), object_pairs_hook=_unique_object
        )
        if not isinstance(document, dict):
            raise ValueError("Response must be an object")
        return document
    except (ValueError, UnicodeError, struct.error):
        raise OscarRuntimeError("Invalid OSCAR process response") from None


def exchange(
    operation: Operation,
    data: bytes,
    config_type: ConfigType | None,
    shared_secret: str | None = None,
) -> bytes | dict[str, int]:
    """Run one typed request with isolated cache/working state and redacted failures.

    Args:
        operation: Closed request operation, not an arbitrary command string.
        data: Immutable UTF-8 text or encoded bytes, bounded by MAX_PAYLOAD_BYTES.
        config_type: Explicit edition, or None for unique-header encode detection.
        shared_secret: Secret text sent only through stdin; None requests import only.
    Returns:
        Owned response bytes, or a type manifest for internal compatibility checks.
    Raises:
        ConfigurationError, EncodeError, DecodeError: Java's structured rejection.
        OscarRuntimeError: Discovery/version/timeout/process/protocol failures.
    """
    if not isinstance(operation, Operation):
        raise ConfigurationError("A typed process operation is required")
    options = RuntimeOptions.discover()
    environment = os.environ.copy()
    # These JVM injection variables can redirect inherited diagnostics outside the quiet adapter.
    for key in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS"):
        environment.pop(key, None)
    request = _frame(
        {
            "operation": operation.value,
            "data": base64.b64encode(data).decode("ascii"),
            "config_type": config_type.value if config_type else None,
            "shared_secret": shared_secret,
        }
    )
    try:
        version = subprocess.run(
            [str(options.java_executable), "-version"],
            capture_output=True,
            timeout=options.timeout_seconds,
            env=environment,
            check=False,
        )
        # Accept both standard Java and OpenJDK version banners; never print the banner.
        major = re.search(
            rb'(?:version\s+"|openjdk\s+)(\d+)', version.stdout + version.stderr
        )
        if (
            version.returncode != 0
            or not major
            or int(major.group(1)) < JAVA_MINIMUM_MAJOR
        ):
            raise OscarRuntimeError("OSCAR requires Java 21 or newer")
        with tempfile.TemporaryDirectory(
            prefix="oscar-codec-", dir=options.cache_parent
        ) as working:
            command = [
                str(options.java_executable),
                JAVA_MAXIMUM_HEAP,
                "-Dfile.encoding=UTF-8",
                "-Doscar.snmp.cache.path=" + str(Path(working) / "oid-cache.json"),
                "-cp",
                str(options.jar_path),
                "com.comcast.oscar.python.Bridge",
            ]
            process = subprocess.run(
                command,
                input=request,
                capture_output=True,
                timeout=options.timeout_seconds,
                cwd=working,
                env=environment,
                check=False,
            )
    except subprocess.TimeoutExpired:
        raise OscarRuntimeError("OSCAR Java execution timed out") from None
    except OSError:
        raise OscarRuntimeError("Cannot start the OSCAR Java process") from None
    response = _response(process.stdout)
    if response.get("status") == "error":
        try:
            category = ErrorCategory(response["category"])
        except (KeyError, ValueError, TypeError):
            raise OscarRuntimeError("Invalid OSCAR error category") from None
        if process.returncode not in (1, 2):
            raise OscarRuntimeError("Inconsistent OSCAR process status")
        failures = {
            ErrorCategory.CONFIGURATION: ConfigurationError,
            ErrorCategory.ENCODE: EncodeError,
            ErrorCategory.DECODE: DecodeError,
            ErrorCategory.PROTOCOL: OscarRuntimeError,
        }
        # Do not trust or echo a child-supplied diagnostic, even if it looks structured.
        raise failures[category](
            "OSCAR " + category.value + " request failed; input withheld"
        )
    if response.get("status") != "ok" or process.returncode != 0 or process.stderr:
        raise OscarRuntimeError("OSCAR Java process failed")
    if operation is Operation.TYPES:
        types = response.get("types")
        if not isinstance(types, dict) or not all(
            isinstance(k, str) and type(v) is int for k, v in types.items()
        ):
            raise OscarRuntimeError("Invalid engine type manifest")
        return types
    try:
        encoded = response["data"]
        if not isinstance(encoded, str):
            raise ValueError("Invalid payload type")
        output = base64.b64decode(encoded, validate=True)
        if len(output) > MAX_PAYLOAD_BYTES:
            raise ValueError("Response payload exceeds limit")
        return output
    except (KeyError, ValueError, TypeError):
        raise OscarRuntimeError("Invalid OSCAR response payload") from None
