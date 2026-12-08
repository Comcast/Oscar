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
from .types import (
    ConfigType,
    InstanceLimit,
    LengthFieldOctets,
    NumericAlignment,
    NumericByteOrder,
    NumericFormat,
    NumericRepresentation,
    NumericRepresentations,
    NumericSignedness,
    NumericUnit,
    NumericValue,
    PayloadOctets,
    SupportedVersionLabel,
    TlvCodec,
    TlvDefinition,
    TlvDefinitions,
    TlvDescription,
    TlvName,
    TlvPath,
    TlvType,
)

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
    "NumericRepresentation", "NumericFormat",
    "NumericAlignment", "NumericUnit",
    "NumericSignedness", "NumericByteOrder",
    "TlvDefinition", "TlvDefinitions",
    "TlvCodec", "TlvType",
    "TlvPath", "TlvName",
    "TlvDescription", "PayloadOctets",
    "LengthFieldOctets", "InstanceLimit",
    "SupportedVersionLabel", "NumericValue",
    "NumericRepresentations",
]
# fmt: on
