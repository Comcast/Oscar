# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Public failure types; diagnostic text never contains configuration or secret values."""


class OscarError(Exception):
    """Base for caller-recoverable OSCAR adapter failures."""


class ConfigurationError(OscarError, ValueError):
    """Invalid API input, edition ambiguity or conflicting configuration family."""


class EncodeError(OscarError):
    """The Java importer/compiler rejected the configuration text or signing request."""


class DecodeError(OscarError):
    """The Java exporter rejected the binary or cannot preserve its supported contents."""


class JavaRuntimeError(OscarError, RuntimeError):
    """Unavailable/incompatible JVM, dependency, fork state or embedded invocation failure."""


# Preserve the original local-wheel exception import and catch behavior.
OscarRuntimeError = JavaRuntimeError


class FileOperationError(OscarError, OSError):
    """Unreadable source, conflicting paths, unauthorized overwrite or failed publication."""
