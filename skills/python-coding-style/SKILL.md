---
name: python-coding-style
description: Apply the copied PDE Python standards and mandatory OSCAR native QA to Python code, tests, examples and tools.
---

# Python coding style

Read the complete local [Python standards](../coding-style/references/python.md),
PY-STYLE-01..13, and [central QA](../build-validation/references/python-qa.md).
These are copied resources inside OSCAR; no PDE checkout is required. Preserve
OSCAR's JPype-only Java delegation, typed ConfigType/validated records, Python
3.10 minimum, error redaction, installed-package contracts and independent vectors.

Document modules, classes, every function/private helper and changed tests.
Annotate interfaces and attributes precisely, using ClassVar for shared state.
Keep shared domain types in types.py and preserve existing imports, Enum identity
and wire values. Avoid Any outside the documented private JPype/reflection boundary.
Use object for unknown inputs until validation; never hide errors with casts,
ignores, widened annotations or manufactured empty observations. Review names,
complexity, buffer ownership and cleanup as well as tool output.

Run tools/sw-qa.sh with the managed project environment before completion.
Missing tools or failed checks block acceptance; SKIPPED is not PASS. New and
materially changed code enters the reviewed policy scope. Unchanged legacy code
remains recorded adoption debt. See the [scope and exceptions](../../docs/development/python/standards.md).

No Pydantic runtime dependency is justified for the current Java-delegating codec;
existing validated dataclasses own its structured path contracts. Use unittest and
retain behavioral, serialization, secret-isolation and installed-wheel regressions.
