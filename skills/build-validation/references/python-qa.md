# Python software quality assurance

[Skill](../SKILL.md) · [Python style owner](../../coding-style/references/python.md) ·
[Runner](../../../tools/sw-qa.sh) · [OSCAR policy](../../../.foundation.json)

## Owners and adoption

`tools/sw-qa.sh` delegates to typed `tools/dev-scripts/qa/runner.py`. The foundation's optional
`python_qa` section owns enabled checks; native tool files own diagnostic rules.
Do not duplicate tool command lists in save, push or CI. Installed tools are not
implicitly enabled. No policy means NOT_APPLICABLE. The additive
optional multi-language policy can coexist with legacy Python settings.
Adopt the complete runner directory and Git adapter with the existing integration
procedure; merge configuration without overwriting project policy.

OSCAR enables pinned Ruff, strict mypy and Black in the declared scope. This is incremental
scope, not certification that legacy Python meets every new style rule. Existing
repository validation still runs all regressions. Tools are installed explicitly
into `.venv-python-build`, separately from runtime dependencies. No global tool fallback is
used. A missing managed interpreter or enabled tool is BLOCKED.

## Tool roles

| Tool | Policy |
| --- | --- |
| Pylint | Substantive correctness, references, imports/cycles, duplication, documentation and maintainability. A docstring-only command is not comprehensive Pylint QA. Run when enabled. |
| Ruff | Review F, E/W, I, B, UP, N, ANN, SIM and PERF for value/overlap; select deliberate rules, never ALL indiscriminately. Documentation families cover only supported visibility/categories. |
| mypy / Pyright | Strict static checking in native configuration; when both are enabled both run. Test negative typing cases, stubs, defaults and installed-package discovery where applicable. |
| Pylance | Editor diagnostics/productivity, not a headless CI authority; align with repository typing policy without requiring VS Code. |
| pytest / unittest / coverage | Meaningful behavioral tests and representative baseline before thresholds. Separate Python, native, integration, numerical and platform coverage. |

Do not globally suppress correctness rules or weaken strictness to get green.
Semantic naming, private documentation, `__all__` layout, modeling and complexity
also require human/agent review. Prefer established linters over a homegrown AST
checker. Packaging stays with its existing setuptools/Hatchling/maturin owner;
retain runtime/development separation, `.pyi`/`py.typed` and installed-package tests.

## Actual command interface

From the target root:

```bash
tools/sw-qa.sh --help
tools/sw-qa.sh --list
tools/sw-qa.sh --check-only
tools/sw-qa.sh
tools/sw-qa.sh --evidence build/python-qa/review.json
```

`--root PATH` selects a target explicitly; otherwise the nearest foundation/Git
root from cwd is used. `--list` reports configured enabled/disabled checks.
`--check-only` probes versions and inputs without full QA or evidence writes.
Neither inspection mode claims PASS. Execution runs every enabled check even after
an earlier check fails. Default execution covers the comprehensive configured scope;
no changed-file filter silently omits a mandatory tool. Configure focused scope
explicitly and review it in ARC rather than relying on filename guesses.

Tool argv is executed without a shell, using the documented shared placeholders `{python}`, `{root}`, `{environment}` and `{path}`. A command may select its native config file. `scope` identifies
required files/directories; `configs` identifies required native settings. Missing
scope is BLOCKED, not automatic inapplicability. Disabled entries require a reason.
`timeout` is 1..3600 seconds, with an 8 MiB retained-output bound; process groups
are terminated on timeout/overflow. Commands must be read-only and must not alter
Git state. Configuration is trusted executable project policy, not a sandbox.

The optional schema is exactly `version: 1`, `python` (repository-relative managed
interpreter) and nonempty `tools`. Every tool declares unique `name`, Boolean
`enabled`, `reason`, argv `command`, argv `version`, nonempty `scope`, `configs`
(array, may be empty), and integer `timeout`. Optional `diagnostics` is `exit-code`,
`ruff` or `normalized-v1`; optional `baseline` is an owned relative file. Unknown
keys, malformed/duplicate keys and invalid baseline identities block execution.

## Results and evidence

PASS means checks actually executed; FAIL means execution found violations;
BLOCKED means invalid policy, missing inputs/tools, mutation or execution failure;
NOT_APPLICABLE means no adopted policy or an explicitly disabled check;
SKIPPED means an explicit bypass or inspection without execution.
Exit codes: 0 successful checks/no applicable checks/explicit skip, 1 failed checks,
2 blocked validation, 3 CLI misuse. Always read the state, not only zero exit status.
Tool-specific return codes remain in the report. Version probes are not full QA.

Fresh JSON evidence defaults to `build/python-qa/<unique timestamp>.json`; explicit
paths refuse overwrite. It includes command, version, scope, UTC timestamps,
output/status, actual source hashes and observed HEAD. Source hashes distinguish
uncommitted work from HEAD. Git helpers additionally record the exact candidate
Git tree and retain reports under the Git directory's `python-qa/`. No receipt is
reused as a pass cache. Source mutation blocks acceptance. Evidence may contain
private diagnostics; review it before tracking or sharing. Generated environments,
caches, ARC execution logs/receipts and build outputs are not source evidence. Declared inputs must not depend
on ignored/generated outputs; package/native validation must explicitly build its
required inputs in the tested checkout and report that separate acceptance scope.

## Reviewed historical diagnostics

Use native clean gates first. To adopt existing debt, configure structured output:
Ruff `--output-format=json` uses the built-in `ruff` adapter. Other tools may use a
repository-owned adapter emitting `normalized-v1` JSON objects with exact `path`,
`code`, `message`, positive `line`. Preserve paths relative to the project and
stable tool ownership. Never parse arbitrary text loosely or accept malformed JSON.
Only normal 0/1 diagnostic exits can satisfy a reviewed baseline; tool crashes
cannot become passing debt. A nonzero exit with no diagnostics fails.

Baseline schema example:

```json
{"version":1,"tool":"ruff","findings":[
  {"diagnostic":{"path":"src/legacy.py","code":"F401","message":"example diagnostic","line":8},
   "count":1,"owner":"maintainer","disposition":"debt","reason":"Reviewed incremental cleanup"}
]}
```

Copy the exact diagnostic from reviewed output; this example is not a ready-made
suppression. `disposition` is debt or false-positive. Multiplicity is counted per
tool/path/code/message/line. New identities or extra occurrences fail; resolved
entries are reported for removal. Line movement requires a reviewed rebaseline,
not fuzzy matching. Keep review issue/date/expiry in the owning ARC record; reduce
debt incrementally. No auto-baseline command exists. Ordinary lint commands with
no structured adapter cannot silently acquire a baseline exemption.

## OSCAR Git, setup and CI integration

Use tools/git/git-save.sh --commit-msg and tools/git/git-push.sh --master.
Their existing syntax and validation remain authoritative. The copied
tools/dev-scripts/qa/git_candidate.py validates the exact staged/HEAD tree with
the same policy and the original managed interpreter, then the helpers verify
HEAD/index stability. No bypass is authorized. Other source validation remains
active; isolated tests use temporary Git repositories only.

Use ./install.sh --python --development to provision .venv-python-build with
python/build-requirements.txt, or --check/--dry-run for read-only inspection.
The full --development profile includes this closure. Ruff is development-only;
JPype remains the only direct Python runtime dependency. Native configs and
.foundation.json own tool scope and commands. scripts/ci-verify.sh and the wheel
producer invoke tools/sw-qa.sh rather than maintaining separate lint command lists.

The initial scope and remaining adoption debt are recorded in
[Python standards adoption](../../../docs/development/python/standards.md).
Historical scientific evidence remains unchanged. Full Java/Python regressions
and installed-wheel/native delivery acceptance remain separate required gates.

## References and refresh

Reviewed 2026-12-05: [Ruff rules/configuration](https://docs.astral.sh/ruff/configuration/),
[mypy strict options](https://mypy.readthedocs.io/en/stable/command_line.html),
[Pylint configuration](https://pylint.readthedocs.io/en/latest/user_guide/usage/run.html),
[Pyright configuration](https://github.com/microsoft/pyright/blob/main/docs/configuration.md).
PDE's selected pins are a tested baseline, not a claim to be the latest releases.
Refresh pins, native settings, baseline identities and execution evidence together;
never upgrade by weakening accepted rules. See the
[OSCAR adoption evidence](../../../docs/development/python/standards.md).
