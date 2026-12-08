# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Internal lazy JPype JVM manager; no Java subprocesses, shutdown or configuration files."""
from __future__ import annotations

import atexit
import hashlib
import importlib.metadata
import importlib.resources
import os
import platform
import shutil
import struct
import sys
import tempfile
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from threading import RLock, current_thread, main_thread
from typing import Any, ClassVar, Final

import jpype

from .exceptions import ConfigurationError, DecodeError, EncodeError, JavaRuntimeError, OscarError
from .types import (
    ConfigType,
    ConfigurationText,
    ConfigurationTypeEntry,
    ConfigurationTypeManifest,
    ConfigurationWireName,
    CpuArchitectures,
    EncodedConfiguration,
    EngineJarOrigins,
    EngineJarPath,
    ErrorCategory,
    InstanceLimit,
    JavaClassHandle,
    JavaConfigurationCode,
    JvmAttachmentMethods,
    JvmReadiness,
    LengthFieldOctets,
    NumericAlignment,
    NumericByteOrder,
    NumericFormat,
    NumericRepresentation,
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
    TlvType,
)
from .types import CpuArchitecture as CpuArchitecture
from .types import JvmState as JvmState

# Adapter allocation policies, preserved from the accepted subprocess implementation.
MAX_PAYLOAD_BYTES = 4 * 1024 * 1024
MAX_SECRET_CHARACTERS = 65536
JAVA_MINIMUM_MAJOR = 21
JAVA_MAXIMUM_HEAP = "-Xmx256m"
EMBEDDED_CONTRACT_VERSION = 1
_CACHE_PROPERTY = "oscar.snmp.cache.path"
_EMBEDDED_PROPERTY = "oscar.python.embedded"
_FACADE = "com.comcast.oscar.python.EmbeddedCodec"
_TYPE_CLASS = "com.comcast.oscar.python.ConfigurationType"


# Supported process ABI: matching 64-bit Python and JVM pointers.
_SUPPORTED_POINTER_BYTES: Final = 8
# Existing adapter inspection budgets; these are not format maxima.
_NATIVE_HEADER_READ_BYTES: Final = 4096
_MAX_PE_HEADER_OFFSET_BYTES: Final = 1024 * 1024
# Native container signatures and field dimensions, measured in bytes.
_ELF_MAGIC: Final = b"\x7fELF"
_ELF_CLASS_INDEX: Final = 4
_ELF_CLASS_64: Final = 2
_ELF_DATA_ENCODING_INDEX: Final = 5
_ELF_DATA_LITTLE_ENDIAN: Final = 1
_ELF_DATA_BIG_ENDIAN: Final = 2
_ELF_MACHINE_OFFSET_BYTES: Final = 18
_PE_DOS_MAGIC: Final = b"MZ"
_PE_SIGNATURE: Final = b"PE\x00\x00"
_PE_HEADER_POINTER_OFFSET_BYTES: Final = 0x3C
_PE_SIGNATURE_AND_MACHINE_BYTES: Final = 6
_PE_MACHINE_OFFSET_BYTES: Final = 4
_MACHO_64_MAGIC_LITTLE_ENDIAN: Final = b"\xcf\xfa\xed\xfe"
_MACHO_64_MAGIC_BIG_ENDIAN: Final = b"\xfe\xed\xfa\xcf"

# Apple's mach-o/fat.h defines FAT_MAGIC/FAT_CIGAM and their 64-bit variants:
# https://github.com/apple-oss-distributions/cctools/blob/main/include/mach-o/fat.h
# FAT_CIGAM is the byte-swapped spelling; the entry layout width is independent
# of the CPU bit width stored in each architecture record.
_MACHO_FAT_MAGIC: Final = b"\xca\xfe\xba\xbe"
_MACHO_FAT_CIGAM: Final = b"\xbe\xba\xfe\xca"
_MACHO_FAT_MAGIC_64: Final = b"\xca\xfe\xba\xbf"
_MACHO_FAT_CIGAM_64: Final = b"\xbf\xba\xfe\xca"
_MACHO_FAT_ARCH_BYTES: Final = 20  # fat_arch: five 32-bit fields.
_MACHO_FAT_ARCH_64_BYTES: Final = 32  # fat_arch_64: two 64-bit and four 32-bit fields.
_MACHO_FAT_HEADER_BYTES: Final = 8  # magic and nfat_arch, each 32 bits.
_MACHO_THIN_CPU_TYPE_OFFSET_BYTES: Final = 4  # cpu_type in mach_header_64.
_MACHO_FAT_COUNT_OFFSET_BYTES: Final = 4  # nfat_arch in fat_header.
# Existing adapter admission cap, not a Mach-O specification maximum.
_MAX_MACHO_ARCHITECTURES: Final = 32
_ELF_ARCHITECTURES: Final = {62: CpuArchitecture.X64, 183: CpuArchitecture.ARM64}
_PE_ARCHITECTURES: Final = {0x8664: CpuArchitecture.X64, 0xAA64: CpuArchitecture.ARM64}
_MACHO_ARCHITECTURES: Final = {0x01000007: CpuArchitecture.X64, 0x0100000C: CpuArchitecture.ARM64}


def _python_architecture() -> CpuArchitecture:
    """Identify the current 64-bit interpreter ABI, including Windows emulation."""
    machine = platform.machine().lower()
    if struct.calcsize("P") != _SUPPORTED_POINTER_BYTES:
        raise JavaRuntimeError("OSCAR requires matching 64-bit Python and Java")
    if sys.platform == "win32":
        # Windows ARM hosts can report the host CPU for an emulated x64 Python.
        # Match the interpreter's PE image, not the physical host architecture.
        architectures = _library_architectures(Path(sys.executable))
        if len(architectures) != 1:
            raise JavaRuntimeError("Cannot establish the Python process architecture")
        return next(iter(architectures))
    if machine in ("x86_64", "amd64"):
        return CpuArchitecture.X64
    if machine in ("aarch64", "arm64"):
        return CpuArchitecture.ARM64
    raise JavaRuntimeError("Python architecture is outside the reviewed x64/ARM64 targets")


def _library_architectures(path: Path) -> CpuArchitectures:
    """Read bounded ELF, PE or Mach-O headers without loading native code."""
    # CPU IDs come from ELF e_machine, PE COFF Machine and Mach-O cpu_type.
    # This is JVM discovery, not configuration parsing.
    try:
        with path.open("rb") as stream:
            header = stream.read(_NATIVE_HEADER_READ_BYTES)
            cpu_codes: list[int] = []
            architecture_by_cpu_id: dict[int, CpuArchitecture] = {}
            if (
                header[: len(_ELF_MAGIC)] == _ELF_MAGIC
                and header[_ELF_CLASS_INDEX] == _ELF_CLASS_64
            ):
                if header[_ELF_DATA_ENCODING_INDEX] == _ELF_DATA_LITTLE_ENDIAN:
                    endian = "<"
                elif header[_ELF_DATA_ENCODING_INDEX] == _ELF_DATA_BIG_ENDIAN:
                    endian = ">"
                else:
                    raise ValueError()
                architecture_by_cpu_id = _ELF_ARCHITECTURES
                cpu_codes.append(
                    struct.unpack_from(endian + "H", header, _ELF_MACHINE_OFFSET_BYTES)[0]
                )
            elif header[: len(_PE_DOS_MAGIC)] == _PE_DOS_MAGIC:
                offset = struct.unpack_from("<I", header, _PE_HEADER_POINTER_OFFSET_BYTES)[0]
                if not 0 < offset <= _MAX_PE_HEADER_OFFSET_BYTES:
                    raise ValueError()
                stream.seek(offset)
                coff = stream.read(_PE_SIGNATURE_AND_MACHINE_BYTES)
                if coff[: len(_PE_SIGNATURE)] != _PE_SIGNATURE:
                    raise ValueError()
                architecture_by_cpu_id = _PE_ARCHITECTURES
                cpu_codes.append(struct.unpack_from("<H", coff, _PE_MACHINE_OFFSET_BYTES)[0])
            else:
                architecture_by_cpu_id = _MACHO_ARCHITECTURES
                magic = header[: len(_MACHO_FAT_MAGIC)]
                if magic in (_MACHO_64_MAGIC_LITTLE_ENDIAN, _MACHO_64_MAGIC_BIG_ENDIAN):
                    endian = "<" if magic == _MACHO_64_MAGIC_LITTLE_ENDIAN else ">"
                    cpu_codes.append(
                        struct.unpack_from(endian + "I", header, _MACHO_THIN_CPU_TYPE_OFFSET_BYTES)[
                            0
                        ]
                    )
                elif magic in (
                    _MACHO_FAT_MAGIC,
                    _MACHO_FAT_CIGAM,
                    _MACHO_FAT_MAGIC_64,
                    _MACHO_FAT_CIGAM_64,
                ):
                    endian = ">" if magic in (_MACHO_FAT_MAGIC, _MACHO_FAT_MAGIC_64) else "<"
                    count = struct.unpack_from(endian + "I", header, _MACHO_FAT_COUNT_OFFSET_BYTES)[
                        0
                    ]
                    if not 1 <= count <= _MAX_MACHO_ARCHITECTURES:
                        raise ValueError()
                    architecture_entry_bytes = (
                        _MACHO_FAT_ARCH_64_BYTES
                        if magic in (_MACHO_FAT_MAGIC_64, _MACHO_FAT_CIGAM_64)
                        else _MACHO_FAT_ARCH_BYTES
                    )
                    for index in range(count):
                        cpu_codes.append(
                            struct.unpack_from(
                                endian + "I",
                                header,
                                _MACHO_FAT_HEADER_BYTES + index * architecture_entry_bytes,
                            )[0]
                        )
            architectures = {
                architecture_by_cpu_id[code] for code in cpu_codes if code in architecture_by_cpu_id
            }
            if not architectures:
                raise ValueError()
            return architectures
    except (OSError, ValueError, IndexError, struct.error):
        raise JavaRuntimeError("Cannot identify a supported JVM library architecture") from None


@dataclass(frozen=True)
class RuntimeOptions:
    """Validated discovery results; no JVM is started by construction.

    jvm_path is a matching native library, jar_path is the complete shaded engine,
    and cache_parent is an existing optional parent for a process-private cache.
    All quantities are paths, never executable command strings. Options freeze at
    first operation; later environment changes do not reconfigure a running JVM.
    """

    jvm_path: Path
    jar_path: Path
    cache_parent: Path | None = None

    def __post_init__(self) -> None:
        """Validate immutable discovery paths without initializing Java.

        Raises:
            JavaRuntimeError: A JVM/JAR file is absent, native architectures differ,
                or the optional cache parent is not an existing directory.
        No resources are acquired and no environment or filesystem state is changed.
        """
        if not isinstance(self.jvm_path, Path) or not self.jvm_path.is_file():
            raise JavaRuntimeError("JVM library unavailable; set JAVA_HOME or OSCAR_JVM")
        if _python_architecture() not in _library_architectures(self.jvm_path):
            raise JavaRuntimeError("Python and JVM library architectures do not match")
        if not isinstance(self.jar_path, Path) or not self.jar_path.is_file():
            raise JavaRuntimeError("OSCAR engine JAR unavailable; install a complete wheel")
        if self.cache_parent is not None and (
            not isinstance(self.cache_parent, Path) or not self.cache_parent.is_dir()
        ):
            raise JavaRuntimeError("OSCAR_CACHE_DIR must be an existing directory")

    @classmethod
    def discover(cls) -> RuntimeOptions:
        """Locate the JVM library using OSCAR_JVM or JPype's JAVA_HOME/platform search.

        Returns:
            Validated options using OSCAR_JAR or the wheel's complete shaded engine.
        Raises:
            JavaRuntimeError: Missing JVM, mismatched architecture or invalid paths.
        No Java process, JVM initialization, installation or download occurs here.
        """
        if platform.python_implementation() != "CPython":
            raise JavaRuntimeError("OSCAR's JPype adapter requires CPython")
        if os.environ.get("OSCAR_JAVA"):
            raise JavaRuntimeError(
                "OSCAR_JAVA is retired; use JAVA_HOME or the native OSCAR_JVM library path"
            )
        if os.environ.get("OSCAR_TIMEOUT_SECONDS"):
            raise JavaRuntimeError(
                "Embedded Java has no safe hard timeout; use application process isolation"
            )
        try:
            library = os.environ.get("OSCAR_JVM") or jpype.getDefaultJVMPath()
            jar = os.environ.get("OSCAR_JAR") or str(
                importlib.resources.files("oscar").joinpath("_java/oscar-all.jar")
            )
            parent = os.environ.get("OSCAR_CACHE_DIR")
            return cls(
                Path(library).resolve(),
                Path(jar).resolve(),
                Path(parent).resolve() if parent else None,
            )
        except (OSError, ValueError):
            raise JavaRuntimeError(
                "Cannot discover a compatible JVM; configure JAVA_HOME or OSCAR_JVM"
            ) from None


def _cleanup_cache(owner_pid: int, directory: Path) -> None:
    """Remove the process-owned cache only in its creating interpreter."""
    if os.getpid() == owner_pid:
        shutil.rmtree(directory, ignore_errors=True)


class JavaRuntime:
    """Internal process singleton; one lazy JVM and serialized codec calls across instances.

    No shutdown/restart is attempted. Forked children fail before acquiring an
    inherited lock or entering JNI. Use multiprocessing spawn for independent JVMs.
    Required Java classes and identity are checked once; host reconfiguration while
    operations run is unsupported. No hard timeout or cancellation is available.
    Private Java handles are present but None before startup. READY requires all
    bridge/type/thread handles; FAILED forbids operations even after partial setup.
    """

    _lock: ClassVar[RLock] = RLock()
    _pid: ClassVar[int | None] = None
    _state: ClassVar[JvmState] = JvmState.NEW
    # JPype synthesizes Java classes and reflection objects at runtime. Any is
    # confined to these private handles and private reflection helpers; public
    # operations return checked Python scalars/domain types, never Java handles.
    _bridge: ClassVar[Any] = None
    _failure_class: ClassVar[Any] = None
    _types: ClassVar[Any] = None
    _thread: ClassVar[Any] = None
    _attachment_methods: ClassVar[JvmAttachmentMethods | None] = None
    _cache_directory: ClassVar[Path | None] = None

    @classmethod
    def is_started(cls) -> JvmReadiness:
        """Report whether this process has a compatible accepted running JVM.

        Returns:
            False before lazy initialization, after shutdown or in a forked child.
        Does not start, attach to, or shut down a JVM.
        """
        return (
            cls._pid == os.getpid() and cls._state is JvmState.READY and bool(jpype.isJVMStarted())
        )

    @classmethod
    def ensure_started(cls) -> None:
        """Start once or validate an explicitly compatible application-owned JVM.

        Raises:
            JavaRuntimeError: Discovery/startup/dependency/version/cache incompatibility,
                inherited fork state, prior startup failure or external JVM shutdown.
        This synchronized operation retains no secrets and never shuts down the JVM.
        """
        if cls._pid is not None and cls._pid != os.getpid():
            raise JavaRuntimeError("Inherited JVM state is unsupported; use multiprocessing spawn")
        with cls._lock:
            if cls._state is JvmState.READY:
                if not jpype.isJVMStarted():
                    raise JavaRuntimeError(
                        "JVM was shut down; restart Python instead of restarting Java"
                    )
                return
            if cls._state is JvmState.FAILED:
                raise JavaRuntimeError(
                    "JVM initialization previously failed; restart Python after correcting setup"
                )
            if cls._state is JvmState.INITIALIZING:
                raise JavaRuntimeError("Reentrant JVM initialization is unsupported")
            cls._pid = os.getpid()
            cls._state = JvmState.INITIALIZING
            failure: JavaRuntimeError | None = None
            try:
                cls._initialize(RuntimeOptions.discover())
            except JavaRuntimeError as error:
                failure = JavaRuntimeError(str(error))
            except Exception:
                failure = JavaRuntimeError(
                    "Cannot initialize OSCAR's embedded JVM; check Java, classpath and architecture"
                )
            if failure is not None:
                cls._state = JvmState.FAILED
                # Raise after leaving the handler: no Java exception or diagnostic
                # survives in the caller-visible Python exception's context.
                raise failure from None
            cls._state = JvmState.READY

    @classmethod
    def validate_runtime(cls) -> None:
        """Validate the already-running Java version and process architecture.

        Raises:
            JavaRuntimeError: Java is older than 21 or its CPU/data model differs.
        This inspection starts no JVM and does not change its configuration.
        """
        if jpype.getJVMVersion()[0] < JAVA_MINIMUM_MAJOR:
            raise JavaRuntimeError("OSCAR requires Java 21 or newer")
        system = jpype.JClass("java.lang.System")
        if str(jpype.JClass("java.nio.charset.Charset").defaultCharset().name()) != "UTF-8":
            raise JavaRuntimeError("Embedded OSCAR requires the JVM default charset UTF-8")
        architecture = str(system.getProperty("os.arch")).lower()
        aliases = {
            "amd64": CpuArchitecture.X64,
            "x86_64": CpuArchitecture.X64,
            "aarch64": CpuArchitecture.ARM64,
            "arm64": CpuArchitecture.ARM64,
        }
        if (
            aliases.get(architecture) != _python_architecture()
            or str(system.getProperty("sun.arch.data.model")) != "64"
        ):
            raise JavaRuntimeError("Python and running Java architectures do not match")

    @classmethod
    def resolve_class(cls, name: str) -> JavaClassHandle:
        """Return an opaque Java class for compatibility with internal inspectors.

        Args:
            name: Fully qualified Java class name; never a configuration value.
        Returns:
            An opaque JPype handle. Codec callers use typed encode/decode methods.
        Raises:
            JavaRuntimeError: The Java class or its linkage is unavailable.
        This method does not start a JVM or publish a dynamic Python contract.
        """
        try:
            return JavaClassHandle(jpype.JClass(name, initialize=False))
        except Exception:
            raise JavaRuntimeError(
                "Required OSCAR Java classes/dependencies are missing or incompatible"
            ) from None

    @classmethod
    def _resolve_class(cls, name: str) -> Any:
        """Use the compatibility resolver inside the private generated-Java boundary.

        Keeping this delegate preserves inspection/subclass overrides while Any
        remains confined to private bridge code; public resolution is opaque.
        """
        return cls.resolve_class(name)

    @classmethod
    def _initialize(cls, options: RuntimeOptions) -> None:
        """Connect the engine and release a worker-created JNI thread attachment."""
        existing = bool(jpype.isJVMStarted())
        try:
            cls._connect(options, existing)
        finally:
            # JNI's creator thread is a non-daemon Java thread. If startup was lazy
            # on a Python worker, detach it before that OS thread can disappear.
            if not existing and current_thread() is not main_thread() and jpype.isJVMStarted():
                jpype.JClass("java.lang.Thread").detach()

    @classmethod
    def _connect(cls, options: RuntimeOptions, existing: bool) -> None:
        """Validate startup properties, engine provenance and typed engine manifests.

        For K required classes and B total distinct JAR bytes, hashing is O(B + K)
        with O(M + K) temporary memory for largest JAR size M. Java owns its class
        loader buffers; Python retains only verified handles and scalar manifests.
        """
        if not existing:
            if any(
                os.environ.get(name)
                for name in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS")
            ):
                raise JavaRuntimeError(
                    "Unset JVM injection environment variables before embedded startup"
                )
            directory = Path(tempfile.mkdtemp(prefix="oscar-jvm-", dir=options.cache_parent))
            cls._cache_directory = directory
            atexit.register(_cleanup_cache, os.getpid(), directory)
            jpype.startJVM(
                JAVA_MAXIMUM_HEAP,
                "-Dfile.encoding=UTF-8",
                "-D" + _EMBEDDED_PROPERTY + "=true",
                # JNI options use the platform encoding. A file URI is ASCII
                # even when the actual private directory contains Unicode.
                "-D" + _CACHE_PROPERTY + "=" + (directory / "oid-cache.json").as_uri(),
                jvmpath=str(options.jvm_path),
                classpath=[str(options.jar_path)],
                convertStrings=False,
                interrupt=False,
                minimum_version="21",
            )
        cls.validate_runtime()
        system = jpype.JClass("java.lang.System")
        arguments = {
            str(item)
            for item in jpype.JClass("java.lang.management.ManagementFactory")
            .getRuntimeMXBean()
            .getInputArguments()
        }
        cache_value = system.getProperty(_CACHE_PROPERTY)
        cache_location = str(cache_value) if cache_value is not None else None
        if (
            str(system.getProperty(_EMBEDDED_PROPERTY)) != "true"
            or cache_location is None
            or "-D" + _EMBEDDED_PROPERTY + "=true" not in arguments
            or "-D" + _CACHE_PROPERTY + "=" + cache_location not in arguments
        ):
            raise JavaRuntimeError(
                "Existing JVM must opt in at startup: oscar.python.embedded=true and a private oscar.snmp.cache.path"
            )
        if cache_location.startswith("file:"):
            # Reuse the engine's java.io.File(URI) interpretation. Decode only
            # after checking exact startup identity; never repair JVM properties.
            cache_uri = jpype.JClass("java.net.URI")(cache_location)
            cache = Path(str(jpype.JClass("java.io.File")(cache_uri).getPath()))
        else:
            cache = Path(cache_location)
        if (
            not cache.is_absolute()
            or cache.is_symlink()
            or not cache.parent.is_dir()
            or cache.parent.is_symlink()
        ):
            raise JavaRuntimeError("JVM cache must use an absolute private regular-file location")
        if os.name != "nt" and cache.parent.stat().st_mode & 0o077:
            raise JavaRuntimeError("JVM cache parent must be private to its owner (mode 0700)")
        try:
            with zipfile.ZipFile(options.jar_path) as archive:
                if "com/comcast/oscar/python/EmbeddedCodec.class" not in archive.namelist():
                    raise JavaRuntimeError("OSCAR JAR lacks the embedded codec safety facade")
                properties = archive.read("oscar-build.properties").decode("utf-8")
        except (OSError, KeyError, UnicodeError, zipfile.BadZipFile):
            raise JavaRuntimeError("OSCAR engine JAR is incomplete or unreadable") from None
        expected_hash = hashlib.sha256(options.jar_path.read_bytes()).digest()
        checked: dict[Path, bytes] = {}
        required = (
            _FACADE,
            _FACADE + "$Failure",
            _TYPE_CLASS,
            "com.comcast.oscar.configurationfile.ConfigurationFile",
            "com.comcast.oscar.configurationfile.ConfigurationFileImport",
            "com.comcast.oscar.configurationfile.ConfigurationFileExport",
            "com.comcast.oscar.dictionary.TlvDictionary",
            "com.comcast.oscar.tlv.TlvBuilder",
            "com.comcast.oscar.tlv.TlvVariableBinding",
            "org.json.JSONObject",
            "org.antlr.v4.runtime.CharStreams",
            "org.snmp4j.smi.OID",
            "com.fasterxml.jackson.databind.ObjectMapper",
            "org.apache.logging.log4j.LogManager",
            "org.apache.logging.log4j.core.LoggerContext",
        )
        for name in required:
            handle = cls._resolve_class(name)
            try:
                for location in cls._origin_jars(handle, name):
                    if location not in checked:
                        checked[location] = hashlib.sha256(location.read_bytes()).digest()
                    if checked[location] != expected_hash:
                        raise JavaRuntimeError(
                            "Running JVM loaded a conflicting OSCAR engine or dependency JAR"
                        )
            except (OSError, AttributeError, TypeError):
                raise JavaRuntimeError(
                    "Cannot establish the running JVM's engine identity"
                ) from None
        try:
            package_version = importlib.metadata.version("oscar")
        except importlib.metadata.PackageNotFoundError:
            package_version = None
        jar_version = next(
            (
                line.partition("=")[2].strip()
                for line in properties.splitlines()
                if line.startswith("version=")
            ),
            None,
        )
        if package_version is not None and jar_version != package_version:
            raise JavaRuntimeError("OSCAR Python and Java engine versions differ")
        facade = cls._resolve_class(_FACADE)
        if int(facade.contractVersion()) != EMBEDDED_CONTRACT_VERSION:
            raise JavaRuntimeError("OSCAR embedded engine contract is incompatible")
        cls._failure_class = cls._resolve_class(_FACADE + "$Failure")
        cls._bridge = facade()
        cls._types = cls._resolve_class(_TYPE_CLASS)
        cls._thread = jpype.JClass("java.lang.Thread")
        # Cache the Python customizer functions: looking up a method on a Java
        # class can itself attach a thread, which would invalidate a later probe.
        cls._attachment_methods = (cls._thread.isAttached, cls._thread.detach)
        manifest = cls._configuration_manifest()
        if set(manifest) != {item.value for item in ConfigType}:
            raise JavaRuntimeError("Python and Java configuration editions differ")

    @classmethod
    def _origin_jars(cls, handle: Any, name: str) -> EngineJarOrigins:
        """Resolve every defining JAR through the required JPype reflection boundary."""
        source = handle.class_.getProtectionDomain().getCodeSource()
        location = source.getLocation() if source is not None else None
        paths = jpype.JClass("java.nio.file.Paths")
        if location is not None:
            return {EngineJarPath(Path(str(paths.get(location.toURI()))).resolve())}

        # JPype uses its system class loader for non-ASCII classpaths and omits
        # CodeSource locations. Verify every defining-loader resource's complete
        # JAR instead. Reject unknown loaders, loose classes and conflicting JARs.
        loader = handle.class_.getClassLoader()
        if loader is None or str(loader.getClass().getName()) != "org.jpype.JPypeClassLoader":
            raise JavaRuntimeError("Cannot establish engine identity for this JVM class loader")
        resources = loader.getResources(name.replace(".", "/") + ".class")
        origins: EngineJarOrigins = set()
        connection_type = jpype.JClass("java.net.JarURLConnection")
        while resources.hasMoreElements():
            connection = resources.nextElement().openConnection()
            if not isinstance(connection, connection_type):
                raise JavaRuntimeError("OSCAR classes must come from the complete engine JAR")
            origins.add(
                EngineJarPath(Path(str(paths.get(connection.getJarFileURL().toURI()))).resolve())
            )
        if not origins:
            raise JavaRuntimeError("OSCAR engine class provenance is unavailable")
        return origins

    @classmethod
    @contextmanager
    def _operation(cls) -> Iterator[None]:
        """Serialize engine calls and release only attachments acquired by this call."""
        cls.ensure_started()
        with cls._lock:
            methods = cls._attachment_methods
            if methods is None:
                raise JavaRuntimeError("JVM thread lifecycle initialization is incomplete")
            attached = methods[0]()
            try:
                yield
            finally:
                # Preserve application-owned attachments; release resources only for
                # threads auto-attached by this call, including short-lived workers.
                if not attached:
                    methods[1]()

    @staticmethod
    def _configuration_type_entry(java_constant: Any) -> ConfigurationTypeEntry:
        """Convert one generated Java enum constant to a typed scalar association."""
        return (
            ConfigurationWireName(str(java_constant.wireName())),
            JavaConfigurationCode(int(java_constant.code())),
        )

    @classmethod
    def _configuration_manifest(cls) -> ConfigurationTypeManifest:
        """Copy N Java associations into an owned manifest in O(N) time and space."""
        return ConfigurationTypeManifest(
            cls._configuration_type_entry(java_constant) for java_constant in cls._types.values()
        )

    @classmethod
    def configuration_types(cls) -> ConfigurationTypeManifest:
        """Return an owned scalar manifest for integration checks against Java constants.

        Returns:
            Stable wire names mapped to the original Java edition codes, not ordinals.
        Raises:
            JavaRuntimeError: The shared JVM cannot be initialized or validated.
        """
        with cls._operation():
            return cls._configuration_manifest()

    @classmethod
    def encode(
        cls, text: str, config_type: ConfigType | None, secret: str | None
    ) -> EncodedConfiguration:
        """Call Java encoding through JPype and return independent immutable Python bytes.

        Args:
            text: Already validated configuration text; never interpreted by Python.
            config_type: Explicit edition or None for unique-header detection.
            secret: Per-operation signing request; never retained in runtime attributes.
        Returns:
            Owned bytes copied from the Java byte[] result.
        Raises:
            ConfigurationError, EncodeError, JavaRuntimeError: Fixed, redacted failures.
        Calls across codec instances serialize; they have no hard timeout.
        """
        with cls._operation():
            try:
                selected = cls._types.valueOf(config_type.name) if config_type is not None else None
                result = EncodedConfiguration(bytes(cls._bridge.encode(text, selected, secret)))
                del selected
                return result
            except jpype.JException as error:
                failure = cls._translated_failure(error)
        raise failure from None

    @classmethod
    def decode(
        cls,
        data: bytes,
        config_type: ConfigType,
        representation: NumericRepresentation = NumericRepresentation.HEXADECIMAL,
    ) -> ConfigurationText:
        """Convert signed byte[] through JPype, invoke Java export and return native text.

        Args:
            data: Immutable validated binary; JArray(JByte) preserves all 256 octet values.
            config_type: Required typed edition; maps to the existing Java enum/constants.
            representation: Typed presentation option; Java owns formatting and reimport syntax.
        Returns:
            Native Python Unicode string copied from the Java export.
        Raises:
            ConfigurationError, DecodeError, JavaRuntimeError: Fixed, redacted failures.
        Java objects and underlying exception payloads do not escape this boundary.
        """
        with cls._operation():
            try:
                return cls._decode_text(data, config_type, representation)
            except jpype.JException as error:
                failure = cls._translated_failure(error)
        raise failure from None

    @classmethod
    def _decode_text(
        cls, data: bytes, config_type: ConfigType, representation: NumericRepresentation
    ) -> ConfigurationText:
        """Release dynamic argument handles while the caller's operation guard is still active.

        This helper returns only native text. Its Java array/enum/class locals die
        before _operation detaches a worker, preventing their destructors from
        auto-attaching that worker again after cleanup.
        """
        binary = jpype.JArray(jpype.JByte)(data)
        selected = cls._types.valueOf(config_type.name)
        if representation is NumericRepresentation.HEXADECIMAL:
            return ConfigurationText(str(cls._bridge.decode(binary, selected)))
        formats = cls._resolve_class("com.comcast.oscar.datatype.NumericRepresentation")
        return ConfigurationText(
            str(cls._bridge.decode(binary, selected, formats.valueOf(representation.name)))
        )

    @classmethod
    def tlv_definitions(cls, config_type: ConfigType) -> TlvDefinitions:
        """Copy Java-owned metadata into immutable typed native records under the shared lock.

        Args:
            config_type: Explicit validated edition; Java applies catalog filtering.
        Returns:
            Native immutable definitions without retained Java handles or configuration values.
        Raises:
            ConfigurationError, JavaRuntimeError: Fixed sanitized boundary failures.
        """
        with cls._operation():
            try:
                return tuple(
                    cls._definition(entry)
                    for entry in cls._bridge.definitions(cls._types.valueOf(config_type.name))
                )
            except jpype.JException as error:
                failure = cls._translated_failure(error)
            except (ValueError, TypeError, AttributeError):
                failure = JavaRuntimeError(
                    "OSCAR metadata contract is incompatible; details withheld"
                )
        raise failure from None

    @staticmethod
    def _definition(entry: Any) -> TlvDefinition:
        """Narrow one dynamic Java record into the package's immutable domain snapshot."""
        definition = entry.definition()
        numeric = entry.displayFormat()
        return TlvDefinition(
            path=tuple(TlvType(int(part)) for part in definition.path()),
            name=TlvName(str(definition.name())),
            codec=TlvCodec(str(definition.codec())),
            length_min=PayloadOctets(int(definition.lengthMin())),
            length_max=PayloadOctets(int(definition.lengthMax())),
            length_bytes=LengthFieldOctets(int(definition.lengthBytes())),
            supported_version=SupportedVersionLabel(str(definition.supportedVersion())),
            max_instances=InstanceLimit(int(definition.maxInstances())),
            description=TlvDescription(str(definition.description())),
            display_format=JavaRuntime._numeric_format(numeric) if numeric is not None else None,
        )

    @staticmethod
    def _numeric_format(numeric: Any) -> NumericFormat:
        """Copy validated Java quantities and enums; perform no numeric codec calculations."""
        alignment = numeric.alignment()
        default = numeric.defaultValue()
        return NumericFormat(
            signedness=NumericSignedness(str(numeric.signedness().name()).lower()),
            byte_order=NumericByteOrder(str(numeric.byteOrder().name()).lower().replace("_", "-")),
            unit=NumericUnit(str(numeric.unit().name()).lower()),
            width_bytes=PayloadOctets(int(numeric.widthBytes())),
            minimum=NumericValue(int(numeric.minimum())),
            maximum=NumericValue(int(numeric.maximum())),
            required=bool(numeric.required()),
            default_value=NumericValue(int(default)) if default is not None else None,
            representations=tuple(
                NumericRepresentation(str(mode.name()).lower())
                for mode in numeric.representations()
            ),
            alignment=(
                NumericAlignment(
                    multiple_of=NumericValue(int(alignment.multipleOf())),
                    selector_path=tuple(TlvType(int(part)) for part in alignment.selectorPath()),
                    selector_value=NumericValue(int(alignment.selectorValue())),
                )
                if alignment is not None
                else None
            ),
        )

    @classmethod
    def _translated_failure(cls, error: Any) -> OscarError:
        """Map dynamic Java exceptions to fixed Python errors without retaining input."""
        if isinstance(error, cls._failure_class):
            try:
                category = ErrorCategory(str(error.category().name()).lower())
            except (ValueError, AttributeError):
                return JavaRuntimeError("Unknown OSCAR Java failure category; diagnostics withheld")
            failures = {
                ErrorCategory.CONFIGURATION: ConfigurationError,
                ErrorCategory.ENCODE: EncodeError,
                ErrorCategory.DECODE: DecodeError,
                ErrorCategory.RUNTIME: JavaRuntimeError,
            }
            return failures[category]("OSCAR " + category.value + " failed; input withheld")
        return JavaRuntimeError("OSCAR Java invocation failed; diagnostics withheld")
