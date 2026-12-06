# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Fresh-process JPype lifecycle probes; never imported by production code."""
from concurrent.futures import ThreadPoolExecutor
import importlib.resources
import multiprocessing
import os
from pathlib import Path
import sys
import tempfile
import zipfile
from unittest.mock import patch

TEXT = 'Docsis { NetworkAccess 1; Snmp11 1.3.6.1.2.1.1.5.0 OctetString "synthetic-lab"; }'


def child_codec() -> None:
    """Exercise an independent spawned interpreter's own JVM and byte result."""
    from oscar import ConfigType, OscarCodec

    assert OscarCodec(ConfigType.DOCSIS_3_1).encode(TEXT).startswith(b"\x03\x01\x01")


def run(mode: str) -> None:
    """Execute one isolated lifecycle probe, raising on any contract failure.

    Args:
        mode: Test harness scenario, never a production backend selector.
    Raises:
        AssertionError: Observed startup, isolation or failure behavior is incorrect.
    """
    import jpype
    import oscar
    from oscar import ConfigType, JavaRuntimeError, OscarCodec
    from oscar.runtime import JavaRuntime

    jar = os.environ.get("OSCAR_JAR") or str(
        importlib.resources.files("oscar").joinpath("_java/oscar-all.jar")
    )
    if mode == "lazy":
        assert not jpype.isJVMStarted()
        for kind in ConfigType:
            OscarCodec(kind)
        assert not jpype.isJVMStarted()
        assert not JavaRuntime.is_started()
    elif mode == "concurrent":
        original_start = jpype.startJVM
        starts = []

        def counted(*args: object, **kwargs: object) -> None:
            starts.append(1)
            original_start(*args, **kwargs)

        def operation(index: int) -> bytes:
            kind = ConfigType.DOCSIS_3_1 if index % 2 else ConfigType.DOCSIS_4_0
            codec = OscarCodec(kind)
            header = "Docsis" if kind is ConfigType.DOCSIS_3_1 else "Docsis-4.0"
            text = header + " { NetworkAccess 1; }"
            binary = codec.encode(text)
            assert not JavaRuntime._attachment_methods[0]()
            assert codec.encode(codec.decode(binary)) == binary
            assert not JavaRuntime._attachment_methods[0]()
            assert not hasattr(codec, "shared_secret")
            return binary

        with patch.object(jpype, "startJVM", side_effect=counted):
            with ThreadPoolExecutor(max_workers=8) as pool:
                result = list(pool.map(operation, range(32)))
        print("CONCURRENT-OPERATIONS-COMPLETE", flush=True)
        assert len(starts) == 1
        assert all(result[0] == item for item in result)
    elif mode in (
        "compatible",
        "compatible_native",
        "incompatible",
        "missing_dependencies",
        "late_cache",
        "conflicting_engine",
        "unsafe_logging",
        "unicode_engine",
    ):
        prefix = "app-owned-" if mode == "compatible_native" else "app owned ü space %25 #-"
        with tempfile.TemporaryDirectory(prefix=prefix) as temporary:
            cache = Path(temporary) / "oid-cache.json"
            cache_location = str(cache) if mode == "compatible_native" else cache.as_uri()
            flags = []
            if mode in (
                "compatible",
                "compatible_native",
                "missing_dependencies",
                "conflicting_engine",
                "unsafe_logging",
                "unicode_engine",
            ):
                flags = [
                    "-Doscar.python.embedded=true",
                    "-Doscar.snmp.cache.path=" + cache_location,
                ]
            engine = jar
            if mode in ("conflicting_engine", "unicode_engine"):
                import shutil

                engine = str(Path(temporary) / "different-engine.jar")
                shutil.copy2(jar, engine)
                if mode == "conflicting_engine":
                    with zipfile.ZipFile(engine, "a") as archive:
                        archive.writestr(
                            "different-engine-identity.txt", "conflicting application classpath"
                        )
            jpype.startJVM(
                *flags,
                classpath=[] if mode == "missing_dependencies" else [engine],
                convertStrings=False,
            )
            try:
                if mode == "late_cache":
                    system = jpype.JClass("java.lang.System")
                    system.setProperty("oscar.python.embedded", "true")
                    system.setProperty("oscar.snmp.cache.path", str(Path(temporary) / "oids.json"))
                if mode == "unsafe_logging":
                    configuration = (
                        jpype.JClass("org.apache.logging.log4j.LogManager")
                        .getContext(False)
                        .getConfiguration()
                    )
                    threshold = jpype.JClass("org.apache.logging.log4j.core.filter.ThresholdFilter")
                    result = jpype.JClass("org.apache.logging.log4j.core.Filter$Result")
                    level = jpype.JClass("org.apache.logging.log4j.Level")
                    configuration.addFilter(
                        threshold.createFilter(level.ALL, result.ACCEPT, result.NEUTRAL)
                    )
                if mode in ("compatible", "compatible_native", "unicode_engine"):
                    assert (
                        OscarCodec(ConfigType.DOCSIS_3_1).encode(TEXT).startswith(b"\x03\x01\x01")
                    )
                    assert jpype.isJVMStarted()
                    system = jpype.JClass("java.lang.System")
                    assert str(system.getProperty("oscar.snmp.cache.path")) == cache_location
                    assert cache.is_file()
                else:
                    try:
                        OscarCodec(ConfigType.DOCSIS_3_1).encode(TEXT)
                    except JavaRuntimeError as error:
                        if mode == "missing_dependencies":
                            assert "classes/dependencies" in str(error)
                        if mode == "conflicting_engine":
                            assert "conflicting" in str(error)
                    else:
                        raise AssertionError("Incompatible application JVM accepted")
            finally:
                # This fresh-process fixture owns the host JVM. Release JAR locks
                # before TemporaryDirectory removes the copied engine on Windows.
                jpype.shutdownJVM()
    elif mode == "cache":
        parent = Path(os.environ["OSCAR_CACHE_DIR"]).resolve()
        child_codec()
        cache = JavaRuntime._cache_directory
        assert cache is not None and cache.parent == parent
        assert (cache / "oid-cache.json").is_file()
        if os.name != "nt":
            assert cache.stat().st_mode & 0o077 == 0
    elif mode == "no_restart":
        child_codec()
        jpype.shutdownJVM()
        with patch.object(jpype, "startJVM", side_effect=AssertionError("restart attempted")):
            try:
                child_codec()
            except JavaRuntimeError:
                pass
            else:
                raise AssertionError("Shut-down JVM accepted")
    elif mode == "fork":
        child_codec()
        child = os.fork()
        if child == 0:
            try:
                child_codec()
            except JavaRuntimeError:
                os._exit(0)
            except BaseException:
                os._exit(2)
            os._exit(1)
        _, status = os.waitpid(child, 0)
        assert os.waitstatus_to_exitcode(status) == 0
        child_codec()
    elif mode == "spawn":
        child_codec()
        worker = multiprocessing.get_context("spawn").Process(target=child_codec)
        worker.start()
        worker.join(60)
        if worker.is_alive():
            worker.terminate()
            worker.join()
            raise AssertionError("Spawned codec timed out")
        assert worker.exitcode == 0
        child_codec()
    elif mode == "logging":
        JavaRuntime.ensure_started()
        Configurator = jpype.JClass("org.apache.logging.log4j.core.config.Configurator")
        Level = jpype.JClass("org.apache.logging.log4j.Level")
        LogManager = jpype.JClass("org.apache.logging.log4j.LogManager")
        system = jpype.JClass("java.lang.System")
        out, err = system.out, system.err
        Configurator.setRootLevel(Level.DEBUG)
        logger = LogManager.getLogger("oscar-host-test")
        logger.error("HOST-LOG-BEFORE")
        codec = OscarCodec(ConfigType.DOCSIS_3_1)
        binary = codec.encode(TEXT.replace("synthetic-lab", "PRIVATECONFIG"))
        assert "PRIVATECONFIG" in codec.decode(binary)
        try:
            codec.encode(
                'Docsis { UnknownPRIVATEVALUE "PRIVATECONFIG"; }', shared_secret="PRIVATEKEY"
            )
        except oscar.EncodeError as error:
            assert "PRIVATE" not in str(error)
            assert error.__cause__ is None
        else:
            raise AssertionError("Invalid configuration accepted")
        context = jpype.JClass("org.apache.logging.log4j.ThreadContext")
        context.put("oscar.python.embedded.operation", "true")
        try:
            logger.error("QUIET-ENGINE-MARKER")

            def host_log() -> None:
                try:
                    logger.error("HOST-LOG-DURING")
                finally:
                    jpype.JClass("java.lang.Thread").detach()

            with ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(host_log).result()
        finally:
            context.remove("oscar.python.embedded.operation")
        logger.error("HOST-LOG-AFTER")
        assert system.out == out and system.err == err
        assert LogManager.getRootLogger().getLevel() == Level.DEBUG
    else:
        raise AssertionError("Unknown lifecycle test mode")


if __name__ == "__main__":
    run(sys.argv[1])
