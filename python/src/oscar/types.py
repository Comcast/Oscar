# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Strong finite domains for the Python API and embedded Java boundary."""
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import NamedTuple, NewType, TypeAlias


class ConfigType(Enum):
    """Explicit engine edition, with stable wire names independent of ordinal values.

    These are selectors, not assertions of complete specification conformance.
    Membership is validated against ConfigurationFileTypeConstants by integration tests.
    """

    DOCSIS_1_0 = "docsis-1.0"
    DOCSIS_1_1 = "docsis-1.1"
    DOCSIS_2_0 = "docsis-2.0"
    DOCSIS_3_0 = "docsis-3.0"
    DOCSIS_3_1 = "docsis-3.1"
    DOCSIS_4_0 = "docsis-4.0"
    DPOE_1_0 = "dpoe-1.0"
    DPOE_2_0 = "dpoe-2.0"
    DPOG_1_0 = "dpog-1.0"
    PACKETCABLE_1_0 = "packetcable-1.0"
    PACKETCABLE_1_5 = "packetcable-1.5"
    PACKETCABLE_2_0 = "packetcable-2.0"


class ErrorCategory(Enum):
    """Closed redacted Java failure categories; never match raw diagnostic text."""

    CONFIGURATION = "configuration"
    ENCODE = "encode"
    DECODE = "decode"
    RUNTIME = "runtime"


class CpuArchitecture(Enum):
    """Reviewed native 64-bit JVM architectures; independent of Python's OS host name."""

    X64 = "x86_64"
    ARM64 = "aarch64"


class JvmState(Enum):
    """Closed process lifecycle; failed/shut-down JVMs are never restarted."""

    NEW = "new"
    INITIALIZING = "initializing"
    READY = "ready"
    FAILED = "failed"


# Stable Java configuration-edition wire name; NewType adds static identity only.
# Membership is established by the synchronized Java/Python manifest validation.
ConfigurationWireName = NewType("ConfigurationWireName", str)
# Original Java ConfigurationFileTypeConstants code, never an Enum ordinal.
# Java owns the values; this static wrapper does not invent numeric bounds.
JavaConfigurationCode = NewType("JavaConfigurationCode", int)
# One wire-name/code association as emitted by the existing Java edition enum.
ConfigurationTypeEntry: TypeAlias = tuple[ConfigurationWireName, JavaConfigurationCode]
# An owned snapshot of the complete wire-name -> Java-code registry correspondence.
ConfigurationTypeManifest: TypeAlias = dict[ConfigurationWireName, JavaConfigurationCode]


# Immutable bytes produced by the Java importer/compiler, with original wire encoding.
EncodedConfiguration = NewType("EncodedConfiguration", bytes)
# Importable Unicode text produced by the Java exporter, with original formatting.
ConfigurationText = NewType("ConfigurationText", str)
# Owned bytes read from a configuration input file; they may be UTF-8 text or binary.
ConfigurationFileContent = NewType("ConfigurationFileContent", bytes)
# Resolved existing input file; source bytes remain owned by the caller.
SourceConfigurationPath = NewType("SourceConfigurationPath", Path)
# Absolute output destination with a validated parent and overwrite/alias policy.
DestinationConfigurationPath = NewType("DestinationConfigurationPath", Path)
# Destination successfully published atomically; the caller owns the resulting file.
PublishedConfigurationPath = NewType("PublishedConfigurationPath", Path)
# Supported native CPU identities discovered in one JVM library's container header.
CpuArchitectures: TypeAlias = set[CpuArchitecture]
# Resolved source JAR proving a Java class's complete engine/dependency provenance.
EngineJarPath = NewType("EngineJarPath", Path)
# Owned set of defining source JARs; an empty set is rejected by provenance validation.
EngineJarOrigins: TypeAlias = set[EngineJarPath]
# An opaque generated Java class; class resolution owns validation and JVM linkage.
JavaClassHandle = NewType("JavaClassHandle", object)
# Readiness of the process-local accepted JVM; false never initiates startup.
JvmReadiness: TypeAlias = bool
# Probe existing Python-thread attachment without attaching it as a side effect.
JvmAttachmentProbe: TypeAlias = Callable[[], JvmReadiness]
# Release this Python thread's JNI attachment; the operation returns no value.
JvmDetachOperation: TypeAlias = Callable[[], None]
# Frozen callback ordering: attachment probe followed by detach, both Python-owned.
JvmAttachmentMethods: TypeAlias = tuple[JvmAttachmentProbe, JvmDetachOperation]


class ValidatedConfigurationPaths(NamedTuple):
    """Immutable source/destination roles after _paths validates filesystem policy.

    source is the existing resolved input and destination is the absolute output
    location. Construction alone does not validate paths; the codec path owner does.
    Members remain ordinary Path objects and tuple unpacking remains supported.
    """

    source: SourceConfigurationPath
    destination: DestinationConfigurationPath


class NumericRepresentation(str, Enum):
    """Explicit text presentation for Java-verified numeric byte-array leaves."""

    HEXADECIMAL = "hexadecimal"
    DECIMAL = "decimal"


class NumericSignedness(str, Enum):
    """Numeric sign convention declared by the authoritative Java registry."""

    UNSIGNED = "unsigned"


class NumericByteOrder(str, Enum):
    """Wire octet order independent of the Python interpreter's architecture."""

    BIG_ENDIAN = "big-endian"


class NumericUnit(str, Enum):
    """Physical unit of a registry-verified numeric leaf, without unit conversion."""

    SECONDS = "seconds"
    HERTZ = "hertz"


class TlvCodec(str, Enum):
    """Existing Java registry codecs; presentation does not replace a wire codec."""

    INTEGER = "integer"
    UNSIGNED_INTEGER = "unsigned_integer"
    STRING = "string"
    STRING_BITS = "string_bits"
    STRING_NULL_TERMINATED = "string_null_terminated"
    BYTE_ARRAY = "byte_array"
    DOUBLE_BYTE_ARRAY = "double_byte_array"
    MULTI_TLV_BYTE_ARRAY = "multi_tlv_byte_array"
    OID = "oid"
    OID_ASN1_OBJECT6 = "oid_asn1_object6"
    IPV4_ADDRESS = "byte_array_ipv4_address"
    IPV6_ADDRESS = "byte_array_ipv6_address"
    BYTE = "byte"
    MAC_ADDRESS = "mac_address"
    IPV4_TRANSPORT_ADDRESS = "transport_address_ipv4_address"
    IPV6_TRANSPORT_ADDRESS = "transport_address_ipv6_address"
    INET_TRANSPORT_ADDRESS = "byte_array_inet_transport_address"
    INET_ADDRESS = "byte_array_inet_address"


# One wire type component; registry loading validates its 0..255 domain.
TlvType = NewType("TlvType", int)
# Absolute root-to-leaf numeric identity, immutable and independent of field names.
TlvPath: TypeAlias = tuple[TlvType, ...]
# Catalog-owned identifier used in configuration text, not a configuration value.
TlvName = NewType("TlvName", str)
# Descriptive source/capability text; not a claim of device interoperability.
TlvDescription = NewType("TlvDescription", str)
# Payload size measured in octets, not text characters.
PayloadOctets = NewType("PayloadOctets", int)
# Count of octets used to encode a payload length, not the payload itself.
LengthFieldOctets = NewType("LengthFieldOctets", int)
# Maximum occurrences per parent; -1 denotes repeatable within the wire capacity.
InstanceLimit = NewType("InstanceLimit", int)
# Historical registry support label; not an OSCAR release or conformance assertion.
SupportedVersionLabel = NewType("SupportedVersionLabel", str)
# Unsigned integer in the declared format's units; Java owns range/alignment validation.
NumericValue = NewType("NumericValue", int)
# Supported presentation selectors from the immutable registry snapshot.
NumericRepresentations: TypeAlias = tuple[NumericRepresentation, ...]


@dataclass(frozen=True)
class NumericAlignment:
    """Conditional multiple-of rule applied by Java within one actual parent instance."""

    multiple_of: NumericValue
    selector_path: TlvPath
    selector_value: NumericValue


@dataclass(frozen=True)
class NumericFormat:
    """Immutable Java-validated numeric editor metadata; construction does not encode values.

    Ranges/defaults use the declared unit. Required means operational presence;
    omitted defaults are never injected. None alignment means no declared rule.
    """

    signedness: NumericSignedness
    byte_order: NumericByteOrder
    unit: NumericUnit
    width_bytes: PayloadOctets
    minimum: NumericValue
    maximum: NumericValue
    required: bool
    default_value: NumericValue | None
    representations: NumericRepresentations
    alignment: NumericAlignment | None


@dataclass(frozen=True)
class TlvDefinition:
    """Owned selected-edition snapshot; no Java references or configuration values escape.

    A null display_format excludes numeric editors. Existing INTEGER codecs retain
    their enum behavior. Catalog paths/counts are discovered rather than inferred.
    """

    path: TlvPath
    name: TlvName
    codec: TlvCodec
    length_min: PayloadOctets
    length_max: PayloadOctets
    length_bytes: LengthFieldOctets
    supported_version: SupportedVersionLabel
    max_instances: InstanceLimit
    description: TlvDescription
    display_format: NumericFormat | None


# Immutable edition-specific catalog inventory returned by OscarCodec.
TlvDefinitions: TypeAlias = tuple[TlvDefinition, ...]
