# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Exercise wheel validation paths without installing packages or launching Java."""
from contextlib import redirect_stdout
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "oscar_wheel_validation", ROOT / "tools/python/validate.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class WheelValidationPathTest(unittest.TestCase):
    """Keep native dependency paths separate from Unicode data/JAR/cache coverage."""

    def test_windows_installation_is_ascii_and_keeps_all_tests_and_examples(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            wheel = root / "candidate.whl"
            wheel.touch()
            wheels = root / "wheels"
            wheels.mkdir()
            with (
                patch.object(MODULE, "ROOT", root),
                patch.object(MODULE.sys, "platform", "win32"),
                patch.object(MODULE.venv, "EnvBuilder"),
                patch.object(MODULE.subprocess, "run") as run,
                redirect_stdout(io.StringIO()),
            ):
                MODULE.validate(wheel, wheelhouse=wheels, offline=True)
            working_directory = run.call_args_list[0].kwargs["cwd"]
            self.assertTrue(str(working_directory).isascii())
            commands = [call.args[0] for call in run.call_args_list]
            discovery = next(command for command in commands if "unittest" in command)
            self.assertIn(str(root / "python/tests"), discovery)
            self.assertNotIn("-k", discovery)
            for name in (
                "roundtrip_memory.py",
                "encode_file.py",
                "decode_file.py",
                "families_memory.py",
            ):
                self.assertTrue(
                    any(str(root / "python/examples" / name) in c for c in commands)
                )

    def test_windows_unicode_parent_fails_before_download_or_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve() / "checkout ü"
            root.mkdir()
            wheel = root / "candidate.whl"
            wheel.touch()
            with (
                patch.object(MODULE, "ROOT", root),
                patch.object(MODULE.sys, "platform", "win32"),
                patch.object(MODULE.venv, "EnvBuilder") as builder,
                patch.object(MODULE.subprocess, "run") as run,
            ):
                with self.assertRaisesRegex(ValueError, "ASCII"):
                    MODULE.validate(wheel)
            run.assert_not_called()
            builder.assert_not_called()
            self.assertFalse((root / "local").exists())

    def test_posix_retains_unicode_installation_probe(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            wheel = root / "candidate.whl"
            wheel.touch()
            wheels = root / "wheels"
            wheels.mkdir()
            with (
                patch.object(MODULE, "ROOT", root),
                patch.object(MODULE.sys, "platform", "darwin"),
                patch.object(MODULE.venv, "EnvBuilder"),
                patch.object(MODULE.subprocess, "run") as run,
                redirect_stdout(io.StringIO()),
            ):
                MODULE.validate(
                    wheel,
                    MODULE.TestCategory.PACKAGING,
                    wheelhouse=wheels,
                    offline=True,
                )
            self.assertIn("installed ü-", str(run.call_args_list[0].kwargs["cwd"]))
