# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Development-profile dependency setup, binary-only installation and read-only guarantees."""
from contextlib import redirect_stdout
import importlib.util
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "oscar_python_setup", ROOT / "tools/python/setup_environment.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class PythonSetupTest(unittest.TestCase):
    def _root(self, temporary: str) -> Path:
        """Create an isolated physical checkout containing the owned dependency pins."""
        root = Path(temporary).resolve()
        (root / "python").mkdir()
        for name in ("runtime-requirements.txt", "build-requirements.txt"):
            shutil.copy2(ROOT / "python" / name, root / "python" / name)
        return root

    def test_check_and_dry_run_with_missing_venv_never_mutate_or_execute(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self._root(temporary)
            before = sorted(path.relative_to(root) for path in root.rglob("*"))
            with patch.object(
                MODULE.subprocess, "run", side_effect=AssertionError("process executed")
            ), patch.object(
                MODULE.venv, "EnvBuilder", side_effect=AssertionError("venv created")
            ), redirect_stdout(
                io.StringIO()
            ):
                self.assertEqual(
                    1, MODULE.setup(root, MODULE.SetupMode.CHECK, development=True)
                )
                self.assertEqual(
                    0, MODULE.setup(root, MODULE.SetupMode.DRY_RUN, development=True)
                )
            self.assertEqual(
                before, sorted(path.relative_to(root) for path in root.rglob("*"))
            )

    def test_development_installs_runtime_and_build_pins_using_only_wheels(
        self,
    ) -> None:
        """Provision only owned binary pins, isolating pip from inherited Python paths."""
        with tempfile.TemporaryDirectory() as temporary:
            root = self._root(temporary)
            with patch.object(MODULE.venv, "EnvBuilder") as builder, patch.object(
                MODULE.subprocess, "run"
            ) as run, redirect_stdout(io.StringIO()):
                self.assertEqual(
                    0, MODULE.setup(root, MODULE.SetupMode.INSTALL, development=True)
                )
            builder.return_value.create.assert_called_once_with(
                root / ".venv-python-build"
            )
            for process_call in run.call_args_list:
                self.assertIn("-I", process_call.args[0])
            command = run.call_args_list[0].args[0]
            self.assertIn("--only-binary=:all:", command)
            self.assertIn(str(root / "python/runtime-requirements.txt"), command)
            self.assertIn(str(root / "python/build-requirements.txt"), command)
            self.assertNotIn("sudo", command)
            self.assertIn("check", run.call_args_list[1].args[0])

    def test_offline_and_bad_destination_are_checked_before_creation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self._root(temporary)
            with patch.object(MODULE.venv, "EnvBuilder") as builder:
                with self.assertRaises(ValueError):
                    MODULE.setup(root, MODULE.SetupMode.INSTALL, offline=True)
                builder.assert_not_called()
            (root / ".venv-python-build").mkdir()
            with self.assertRaises(ValueError):
                MODULE.setup(root, MODULE.SetupMode.DRY_RUN)

    def test_offline_install_disables_indexes_and_propagates_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self._root(temporary)
            wheels = root / "wheels"
            wheels.mkdir()
            with patch.object(MODULE.venv, "EnvBuilder"), patch.object(
                MODULE.subprocess,
                "run",
                side_effect=subprocess.CalledProcessError(1, ["pip"]),
            ), redirect_stdout(io.StringIO()):
                with self.assertRaises(subprocess.CalledProcessError):
                    MODULE.setup(
                        root, MODULE.SetupMode.INSTALL, wheelhouse=wheels, offline=True
                    )
            self.assertFalse((root / ".venv-python-build").exists())

    def test_root_dispatch_and_invalid_options_never_reach_host_setup(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self._root(temporary)
            shutil.copy2(ROOT / "install.sh", root / "install.sh")
            (root / "tools/python").mkdir(parents=True)
            shutil.copy2(
                ROOT / "tools/python/setup_environment.py",
                root / "tools/python/setup_environment.py",
            )
            for args, code in (
                (["--python", "--development", "--dry-run"], 0),
                (["--python", "--check"], 1),
                (["--development", "--unknown"], 1),
                (["--python", "--check", "--dry-run"], 2),
                (["--python", "--offline"], 2),
            ):
                with self.subTest(args=args):
                    result = subprocess.run(
                        ["bash", str(root / "install.sh"), *args],
                        cwd="/",
                        capture_output=True,
                        text=True,
                        timeout=15,
                    )
                    self.assertEqual(
                        code, result.returncode, result.stdout + result.stderr
                    )
                    self.assertFalse((root / ".venv-python-build").exists())
            source = (root / "install.sh").read_text()
            self.assertIn("ensure_python3\n      setup_python_environment", source)


class PythonVenvPrerequisiteTest(unittest.TestCase):
    def test_full_development_setup_installs_missing_venv_component(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            commands = root / "bin"
            commands.mkdir()
            log = root / "packages.log"
            ready = root / "venv-ready"
            scripts = {
                "uname": '#!/bin/bash\nprintf "Linux\\n"\n',
                "python3": '#!/bin/bash\nif [[ "$1" == "--version" ]]; then exit 0; fi\n[[ -f "$OSCAR_SETUP_TEST_READY" ]]\n',
                "sudo": '#!/bin/bash\nif [[ "$1" == "-n" ]]; then exit 0; fi\nexec "$@"\n',
                "apt-get": '#!/bin/bash\nprintf "%s\\n" "$*" >> "$OSCAR_SETUP_TEST_LOG"\nif [[ "$1" == "install" ]]; then touch "$OSCAR_SETUP_TEST_READY"; fi\n',
            }
            for name, body in scripts.items():
                path = commands / name
                path.write_text(body)
                path.chmod(0o755)
            source = (ROOT / "install.sh").read_text()
            functions = source[
                source.index(
                    "python_development_prerequisites_ready() {"
                ) : source.index("get_node_major() {")
            ]
            environment = os.environ.copy()
            environment.update(
                PATH=str(commands) + os.pathsep + environment["PATH"],
                OSCAR_SETUP_TEST_LOG=str(log),
                OSCAR_SETUP_TEST_READY=str(ready),
            )
            subprocess.run(
                ["bash", "-c", "set -e\n" + functions + "\nensure_python3"],
                check=True,
                env=environment,
                capture_output=True,
            )
            self.assertIn("install -y python3 python3-venv", log.read_text())
            self.assertTrue(ready.exists())
