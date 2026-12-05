# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""OSCAR configuration encode/decode API; uses JPype1 and the bundled Java 21 engine."""
from .codec import OscarCodec, decode, decode_file, encode, encode_file
from .exceptions import (
    ConfigurationError,
    DecodeError,
    EncodeError,
    FileOperationError,
    OscarError,
    OscarRuntimeError,
    JavaRuntimeError,
)
from .types import ConfigType

__all__ = [
    "OscarCodec",
    "ConfigType",
    "encode",
    "decode",
    "encode_file",
    "decode_file",
    "OscarError",
    "ConfigurationError",
    "EncodeError",
    "DecodeError",
    "JavaRuntimeError",
    "OscarRuntimeError",
    "FileOperationError",
]
