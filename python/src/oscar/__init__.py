# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""OSCAR configuration encode/decode API; uses JPype1 and the bundled Java 21 engine."""
from .codec import OscarCodec, decode, decode_file, encode, encode_file
from .exceptions import (
    ConfigurationError,
    DecodeError,
    EncodeError,
    FileOperationError,
    JavaRuntimeError,
    OscarError,
    OscarRuntimeError,
)
from .types import ConfigType

# Public ordering and compatibility exports are deliberate; retain paired layout.
# fmt: off
__all__ = [
    "OscarCodec", "ConfigType",
    "encode", "decode",
    "encode_file", "decode_file",
    "OscarError", "ConfigurationError",
    "EncodeError", "DecodeError",
    "JavaRuntimeError", "OscarRuntimeError",
    "FileOperationError",
]
# fmt: on
