# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Real fresh-JVM tests; worker processes isolate JPype's non-restartable lifecycle."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import unittest


class LifecycleTest(unittest.TestCase):
    def _worker(self, mode: str) -> subprocess.CompletedProcess[str]:
        """Retain each probe's files until its process releases all JVM/JAR handles."""
        worker = Path(__file__).with_name("lifecycle_worker.py")
        with tempfile.TemporaryDirectory(prefix="oscar-lifecycle-") as directory:
            environment = dict(os.environ, OSCAR_LIFECYCLE_ROOT=directory)
            result = subprocess.run(
                [sys.executable, str(worker), mode],
                env=environment,
                capture_output=True,
                text=True,
                timeout=120,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertFalse(Path(directory).exists())
        return result

    def test_import_and_codec_construction_are_lazy(self) -> None:
        self._worker("lazy")

    def test_concurrent_first_calls_start_once_and_share_independent_codecs(self) -> None:
        self._worker("concurrent")

    def test_compatible_application_owned_jvm_is_reused(self) -> None:
        self._worker("compatible")

    def test_native_path_startup_remains_compatible(self) -> None:
        """Retain the original filesystem-path startup form alongside file URIs."""
        self._worker("compatible_native")

    def test_incompatible_application_owned_jvm_is_rejected(self) -> None:
        self._worker("incompatible")

    def test_missing_engine_dependencies_fail(self) -> None:
        self._worker("missing_dependencies")

    def test_late_cache_properties_do_not_establish_startup_compatibility(self) -> None:
        self._worker("late_cache")

    def test_unicode_classpath_verifies_engine_identity_with_jpype_loader(self) -> None:
        self._worker("unicode_engine")

    def test_conflicting_engine_classpath_is_rejected(self) -> None:
        self._worker("conflicting_engine")

    def test_host_accept_filter_is_rejected_without_global_log_changes(self) -> None:
        self._worker("unsafe_logging")

    def test_private_cache_uses_unicode_parent_and_is_removed_at_process_exit(self) -> None:
        with tempfile.TemporaryDirectory(prefix="oscar cache ü space-") as directory:
            with patch.dict(os.environ, {"OSCAR_CACHE_DIR": directory}):
                self._worker("cache")
            self.assertEqual([], list(Path(directory).iterdir()))

    def test_external_shutdown_never_triggers_restart(self) -> None:
        self._worker("no_restart")

    @unittest.skipUnless(hasattr(os, "fork"), "POSIX fork guard; spawn is portable")
    def test_forked_child_is_rejected_before_entering_jvm(self) -> None:
        self._worker("fork")

    def test_spawned_workers_have_independent_jvms(self) -> None:
        self._worker("spawn")

    def test_debug_logging_does_not_expose_inputs_or_change_host_streams(self) -> None:
        result = self._worker("logging")
        output = result.stdout + result.stderr
        self.assertIn("HOST-LOG-BEFORE", output)
        self.assertIn("HOST-LOG-AFTER", output)
        self.assertIn("HOST-LOG-DURING", output)
        self.assertNotIn("QUIET-ENGINE-MARKER", output)
        for sensitive in ("PRIVATEKEY", "PRIVATECONFIG", "UnknownPRIVATEVALUE"):
            self.assertNotIn(sensitive, output)
