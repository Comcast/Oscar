# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Typed memory APIs and atomic file adapters; all configuration processing is Java-owned."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

from .exceptions import ConfigurationError, DecodeError, EncodeError, FileOperationError
from .runtime import MAX_PAYLOAD_BYTES, MAX_SECRET_CHARACTERS, JavaRuntime
from .types import (
    ConfigType,
    ConfigurationFileContent,
    ConfigurationText,
    DestinationConfigurationPath,
    EncodedConfiguration,
    NumericRepresentation,
    PublishedConfigurationPath,
    SourceConfigurationPath,
    TlvDefinitions,
    ValidatedConfigurationPaths,
)


class OscarCodec:
    """Typed configuration codec sharing a lazy embedded Java 21+ JVM through JPype.

    Each instance retains only its configuration edition, never shared secrets or
    Java objects. All instances serialize engine calls through one compatible JVM.
    Construction performs no Java initialization. Operations have no hard timeout;
    do not fork after the JVM starts. File methods use memory methods and atomic
    publication. Payload size policy is 4 MiB; processing is Java-owned.
    """

    __slots__ = ("_config_type",)

    def __init__(self, config_type: ConfigType | None = None) -> None:
        """Create an independent edition selector without starting Java.

        Args:
            config_type: Typed edition, or None for uniquely identifiable text headers.
                Binary decoding always requires an explicit edition.
        Raises:
            ConfigurationError: A primitive/unsupported edition selector was supplied.
        No resources or shared secrets are acquired. Construction uses O(1) space/time.
        """
        _edition(config_type)
        self._config_type: ConfigType | None = config_type

    def encode(self, config_text: str, *, shared_secret: str | None = None) -> EncodedConfiguration:
        """Encode text in memory using the existing Java importer/compiler.

        Args:
            config_text: Unmodified Unicode OSCAR text with an importable family header.
            shared_secret: None returns unfinalized imported bytes. A string invokes the
                existing compiler, including integrity generation and requiredness checks.
                Secrets remain operation-local. PacketCable/DPoG use their existing rules.
        Returns:
            Independent encoded bytes, including finalization only when requested.
        Raises:
            ConfigurationError: Invalid API types, ambiguous edition or conflicting header.
            EncodeError: Invalid Unicode, oversized input, or Java parsing/compilation failure.
            JavaRuntimeError: Missing/incompatible Java or embedded invocation failure.
        No configuration files are created. Success does not establish deployment validity.
        """
        config_type = self._config_type
        _edition(config_type)
        if not isinstance(config_text, str):
            raise ConfigurationError("config_text must be str")
        if len(config_text) > MAX_PAYLOAD_BYTES:
            raise EncodeError("Configuration text exceeds the adapter allocation limit")
        if shared_secret is not None and (not isinstance(shared_secret, str)):
            raise ConfigurationError("shared_secret must be str or None")
        if shared_secret is not None:
            if len(shared_secret) > MAX_SECRET_CHARACTERS:
                raise ConfigurationError("shared_secret exceeds the adapter allocation limit")
            try:
                shared_secret.encode("utf-8")
            except UnicodeError:
                raise ConfigurationError("shared_secret must be valid Unicode") from None
        try:
            data = config_text.encode("utf-8")
        except UnicodeError:
            raise EncodeError("Configuration text is not valid Unicode") from None
        if not data or len(data) > MAX_PAYLOAD_BYTES:
            raise EncodeError("Configuration text is empty or exceeds the adapter allocation limit")
        result = JavaRuntime.encode(config_text, config_type, shared_secret)
        if not isinstance(result, bytes):
            raise EncodeError("Unexpected engine result")
        return result

    def decode(
        self,
        config_data: bytes,
        *,
        numeric_representation: NumericRepresentation = NumericRepresentation.HEXADECIMAL,
    ) -> ConfigurationText:
        """Decode immutable binary bytes to importable, numeric-OID OSCAR text.

        Args:
            config_data: Nonempty encoded bytes, at most the adapter's 4 MiB policy.
            numeric_representation: Typed selector; only Java-verified numeric leaves change.
                Decimal text is reimportable; opaque and enum fields retain their codecs.
        Returns:
            Unmodified Java text export with comments/banner disabled and dotted OIDs.
        Raises:
            ConfigurationError: Wrong API types or missing/ambiguous edition.
            DecodeError: Invalid/truncated/unsupported binary, potential data loss, or size limit.
            JavaRuntimeError: Java discovery, initialization or embedded invocation failure.
        No input mutation or configuration files. This does not authenticate existing MICs.
        """
        config_type = self._config_type
        _edition(config_type)
        if not isinstance(numeric_representation, NumericRepresentation):
            raise ConfigurationError(
                "numeric_representation must be a NumericRepresentation member"
            )
        if config_type is None:
            raise ConfigurationError("Binary decoding requires an explicit ConfigType")
        if not isinstance(config_data, bytes):
            raise ConfigurationError("config_data must be bytes")
        if not config_data or len(config_data) > MAX_PAYLOAD_BYTES:
            raise DecodeError(
                "Configuration binary is empty or exceeds the adapter allocation limit"
            )
        if numeric_representation is NumericRepresentation.HEXADECIMAL:
            return JavaRuntime.decode(config_data, config_type)
        return JavaRuntime.decode(config_data, config_type, numeric_representation)

    def tlv_definitions(self) -> TlvDefinitions:
        """Return immutable native Python catalog metadata discovered through Java.

        Returns:
            Complete selected-edition definitions and optional numeric editor formats.
            No JVM handles, configuration data, path tables or conversion logic are retained.
        Raises:
            ConfigurationError: No explicit edition is selected.
            JavaRuntimeError: Java initialization or metadata conversion failed.
        Starts Java lazily and serializes discovery with other codec operations.
        Runtime cost and returned storage are linear in the selected catalog size.
        """
        if self._config_type is None:
            raise ConfigurationError("Metadata discovery requires an explicit ConfigType")
        return JavaRuntime.tlv_definitions(self._config_type)

    def encode_file(
        self,
        input_file: str | Path,
        output_file: str | Path,
        *,
        shared_secret: str | None = None,
        overwrite: bool = False,
    ) -> PublishedConfigurationPath:
        """Read UTF-8 text, reuse self.encode(), and atomically publish encoded bytes.

        Args:
            input_file: Existing readable regular source file; never modified.
            output_file: Destination with an existing parent; source aliases are rejected.
            shared_secret: None for import-only bytes, or a compiler signing request.
            overwrite: False refuses existing output; True explicitly authorizes replacement.
        Returns:
            Absolute destination Path after successful atomic publication.
        Raises:
            FileOperationError: Path/overwrite/read/write failure. Existing output is retained.
            EncodeError, ConfigurationError, JavaRuntimeError: The memory API's errors.
        """
        paths = _paths(input_file, output_file, overwrite)
        try:
            text = _read(paths.source).decode("utf-8")
        except UnicodeError:
            raise EncodeError("Input text must be UTF-8") from None
        return _publish(
            paths.destination, self.encode(text, shared_secret=shared_secret), overwrite
        )

    def decode_file(
        self,
        input_file: str | Path,
        output_file: str | Path,
        *,
        overwrite: bool = False,
        numeric_representation: NumericRepresentation = NumericRepresentation.HEXADECIMAL,
    ) -> PublishedConfigurationPath:
        """Read binary input, reuse self.decode(), and atomically publish UTF-8 text.

        Args:
            input_file: Existing regular binary source; never modified.
            output_file: Destination with an existing parent; source aliases are rejected.
            numeric_representation: Java-owned numeric output selector.
            overwrite: True authorizes atomic replacement; False rejects an existing destination.
        Returns:
            Absolute destination Path on success.
        Raises:
            FileOperationError: Path/overwrite/read/write failure, preserving existing output.
            DecodeError, ConfigurationError, JavaRuntimeError: The memory API's errors.
        """
        paths = _paths(input_file, output_file, overwrite)
        if numeric_representation is NumericRepresentation.HEXADECIMAL:
            text = self.decode(_read(paths.source))
        else:
            text = self.decode(_read(paths.source), numeric_representation=numeric_representation)
        return _publish(paths.destination, text.encode("utf-8"), overwrite)


def _edition(config_type: ConfigType | None) -> None:
    """Reject primitive edition selectors before acquiring any Java resources."""
    if config_type is not None and not isinstance(config_type, ConfigType):
        raise ConfigurationError("config_type must be a ConfigType member or None")


def _paths(
    input_file: str | Path, output_file: str | Path, overwrite: bool
) -> ValidatedConfigurationPaths:
    """Validate input/destination identity and explicit overwrite authorization."""
    if (
        not isinstance(input_file, str | Path)
        or not isinstance(output_file, str | Path)
        or type(overwrite) is not bool
    ):
        raise FileOperationError("File paths and an explicit Boolean overwrite policy are required")
    try:
        source = Path(input_file).resolve(strict=True)
        target = Path(output_file).absolute()
        if not source.is_file() or not target.parent.is_dir() or target.is_symlink():
            raise FileOperationError(
                "Source must be a file and destination a regular file location"
            )
        if target.exists() and (source.samefile(target) or not overwrite):
            raise FileOperationError("Conflicting source/destination or overwrite not authorized")
        return ValidatedConfigurationPaths(
            source=SourceConfigurationPath(source),
            destination=DestinationConfigurationPath(target),
        )
    except (OSError, RuntimeError):
        raise FileOperationError("Cannot resolve input and output files") from None


def _read(source: SourceConfigurationPath) -> ConfigurationFileContent:
    """Read at most the bounded payload limit without modifying the source."""
    try:
        with source.open("rb") as stream:
            data = stream.read(MAX_PAYLOAD_BYTES + 1)
    except OSError:
        raise FileOperationError("Cannot read input file") from None
    if len(data) > MAX_PAYLOAD_BYTES:
        raise FileOperationError("Input file exceeds the adapter allocation limit")
    return ConfigurationFileContent(data)


def _publish(
    target: DestinationConfigurationPath, data: bytes, overwrite: bool
) -> PublishedConfigurationPath:
    """Atomically publish owned bytes and clean temporary output on every failure."""
    temporary: Path | None = None
    try:
        descriptor, name = tempfile.mkstemp(prefix=".oscar-", dir=target.parent)
        temporary = Path(name)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if overwrite:
            os.replace(temporary, target)
        else:
            # Same-directory hard-link publication is atomic and fails if target now exists.
            os.link(temporary, target)
        return PublishedConfigurationPath(target)
    except OSError:
        raise FileOperationError("Cannot atomically publish output file") from None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def encode(
    config_text: str, *, config_type: ConfigType | None = None, shared_secret: str | None = None
) -> EncodedConfiguration:
    """Compatibility delegate to OscarCodec.

    Args:
        config_text: Unmodified Unicode OSCAR text with an importable family header.
        config_type: Explicit edition; None permits only a unique Java-detected header.
        shared_secret: None returns unfinalized imported bytes. A string invokes the
            existing compiler, including integrity generation and requiredness checks.
            Secrets travel via the embedded JVM only. PacketCable/DPoG use their existing rules.
    Returns:
        Independent encoded bytes, including finalization only when requested.
    Raises:
        ConfigurationError: Invalid API types, ambiguous edition or conflicting header.
        EncodeError: Invalid Unicode, oversized input, or Java parsing/compilation failure.
        JavaRuntimeError: Missing/incompatible Java, embedded invocation failure.
    No configuration files are created. Success does not establish deployment validity.
    """
    return OscarCodec(config_type).encode(config_text, shared_secret=shared_secret)


def decode(
    config_data: bytes,
    *,
    config_type: ConfigType | None = None,
    numeric_representation: NumericRepresentation = NumericRepresentation.HEXADECIMAL,
) -> ConfigurationText:
    """Compatibility delegate to OscarCodec.

    Args:
        config_data: Nonempty encoded bytes, at most the adapter's 4 MiB policy.
        numeric_representation: Typed numeric output mode; default preserves hexadecimal.
        config_type: Explicit ConfigType required: binary data cannot identify its edition.
    Returns:
        Unmodified Java text export with comments/banner disabled and dotted OIDs.
    Raises:
        ConfigurationError: Wrong API types or missing/ambiguous edition.
        DecodeError: Invalid/truncated/unsupported binary, potential data loss, or size limit.
        JavaRuntimeError: Java discovery, initialization or embedded invocation failure.
    No input mutation or configuration files. This does not authenticate existing MICs.
    """
    codec = OscarCodec(config_type)
    if numeric_representation is NumericRepresentation.HEXADECIMAL:
        return codec.decode(config_data)
    return codec.decode(config_data, numeric_representation=numeric_representation)


def encode_file(
    input_file: str | Path,
    output_file: str | Path,
    *,
    config_type: ConfigType | None = None,
    shared_secret: str | None = None,
    overwrite: bool = False,
) -> PublishedConfigurationPath:
    """Compatibility delegate to OscarCodec.

    Args:
        input_file: Existing readable regular source file; never modified.
        output_file: Destination with an existing parent; source aliases are rejected.
        config_type: Explicit edition, or unique-header detection as in encode().
        shared_secret: None for import-only bytes, or a compiler signing request.
        overwrite: False refuses existing output; True explicitly authorizes replacement.
    Returns:
        Absolute destination Path after successful atomic publication.
    Raises:
        FileOperationError: Path/overwrite/read/write failure. Existing output is retained.
        EncodeError, ConfigurationError, JavaRuntimeError: The memory API's errors.
    """
    return OscarCodec(config_type).encode_file(
        input_file, output_file, shared_secret=shared_secret, overwrite=overwrite
    )


def decode_file(
    input_file: str | Path,
    output_file: str | Path,
    *,
    config_type: ConfigType | None = None,
    overwrite: bool = False,
    numeric_representation: NumericRepresentation = NumericRepresentation.HEXADECIMAL,
) -> PublishedConfigurationPath:
    """Compatibility delegate to OscarCodec.

    Args:
        input_file: Existing regular binary source; never modified.
        output_file: Destination with an existing parent; source aliases are rejected.
        numeric_representation: Typed numeric output mode; default preserves hexadecimal.
        config_type: Explicit ConfigType; binary edition detection is intentionally rejected.
        overwrite: True authorizes atomic replacement; False rejects an existing destination.
    Returns:
        Absolute destination Path on success.
    Raises:
        FileOperationError: Path/overwrite/read/write failure, preserving existing output.
        DecodeError, ConfigurationError, JavaRuntimeError: The memory API's errors.
    """
    codec = OscarCodec(config_type)
    if numeric_representation is NumericRepresentation.HEXADECIMAL:
        return codec.decode_file(input_file, output_file, overwrite=overwrite)
    return codec.decode_file(
        input_file, output_file, overwrite=overwrite, numeric_representation=numeric_representation
    )
