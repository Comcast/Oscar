# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Verify preserved local gate and wheel identities without rerunning tests."""
import json, hashlib, zipfile
from pathlib import Path

root = Path.cwd()
s = json.loads(
    Path(".arc/evidence/jpype-final-java-summary-2026-12-04.json").read_text()
)
assert (s["tests"], s["passed"], s["skipped"], s["errors"], s["failures"]) == (
    777,
    775,
    2,
    0,
    0,
)
log = Path(".arc/evidence/jpype-final-regression-2026-12-04.log").read_text()
for count in [30, 16, 21, 26]:
    assert f"Ran {count} tests" in log
assert log.count("\nOK\n") == 4
assert "BUILD SUCCESS" in log and "FAILED (" not in log
assert (
    "Ran 18 tests"
    in Path(".arc/evidence/jpype-git-helper-regressions-2026-12-04.log").read_text()
)
receipt = json.loads(
    Path(".arc/evidence/jpype-installed-numeric-2026-12-04.json").read_text()
)
assert receipt["exit_code"] == 0
assert "Ran 149 tests" in Path(receipt["output"]).read_text()
p = Path("dist/python-jpype-numeric/oscar-3.7.9-py3-none-any.whl")
assert p.stat().st_size == 6816601
assert (
    hashlib.sha256(p.read_bytes()).hexdigest()
    == "0752346949218e4f21f0a15c243c127e5fe837bfdd28eec37340a5817e7b7c66"
)
with zipfile.ZipFile(p) as z:
    assert (
        hashlib.sha256(z.read("oscar/_java/oscar-all.jar")).hexdigest()
        == "6a9a14146a923a590193639dcedc8ac421c2904d4607c80025646f5b33d493ce"
    )
print(
    "Verified preserved full-gate log, current Java summary, Git helper run and accepted wheel identity; no tests are re-executed by this artifact check."
)
