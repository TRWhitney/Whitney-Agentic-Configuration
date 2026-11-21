# 03 Provider-agnostic eval drivers and Antigravity adapter

**What to build:** Decouple the evaluation corpus and fixtures from `$CODEX_HOME`, introduce a
provider-agnostic driver registry supporting `--driver` and `--judge-driver` across `evals` CLI
entry points without requiring `openai-codex` when another driver is selected, and implement
`evals/antigravity.py` with full unit-test coverage.

**Blocked by:** [01 Multi-agent deployment and navigator state](01-deploy-and-navigator-multi-agent.md), [02 Agent-agnostic instructions and project docs](02-agent-agnostic-instructions.md)

**Status:** complete

- [x] The 6 eval cases that previously referenced `$CODEX_HOME` use runtime-neutral commands and
      environment variables while keeping existing Codex runs passing.
- [x] `evals/fixtures.py` exposes `WORK_SYSTEM_EVAL_HOME`, `WORK_SYSTEM_STATE_DIR`,
      `delegate-fixture`, and `work-system-navigate` on `PATH` and installs instructions cleanly
      for the active driver layout without duplicate Antigravity rules.
- [x] `evals/drivers.py` resolves `codex` and `antigravity` drivers (extensible to future `claude`
      drivers) and `evals/__main__.py`, `evals/calibrate.py`, `evals/repair.py`, `evals/runner.py`,
      and `evals/assessment.py` support independent `--driver` and `--judge-driver` selection
      without importing `openai-codex` when not used.
- [x] `evals/antigravity.py` implements `AntigravityDriver` (headless JSON-stream execution,
      multi-turn conversation tracking, isolated workspace/home/auth handling, tool/command/file/
      agent/token observation, structured JSON-schema judge output, and explicit rejection of
      unsupported programmatic compaction).
- [x] All 190 eval cases validate and unit tests cover driver selection, event parsing,
      structured judging, isolation probes, and decoupled fixture checks.

## Accepted sources

- [Specification](../spec.md#4-provider-agnostic-evaluation-framework-and-antigravity-driver-evals)
- [Agent evaluations guide](../../../docs/agent-evaluations.md)

## Completion evidence

- `tests.test_eval_drivers` and `tests.test_eval_antigravity` pass, covering driver selection,
  event parsing, fail-closed `bwrap` + read-only `hooks.json` isolation preflight and unforgeable
  runtime hook-enforcement checks, process-group timeout escalation (including `SIGTERM`-ignoring
  processes and stdout-holding descendants), partial observation retention on timeout and
  premature EOF, and end-to-end read-only structured judge execution via
  `evals.assessment.assess(..., driver="antigravity")`.
- All 190 eval cases validate via `python -m evals validate`.
- Live `seeded-wayfinding-recovery` smoke run with `--driver antigravity --model gemini-4-neon`
  completed with `isolation_status: verified` and 4/4 mechanical checks passing.
- Also resolved `evals/gui.py` Chromium `SingletonSocket` failure under long `TMPDIR` values in
  Antigravity and the stale `CASE_IDS` assertion in `tests/test_eval_unslop.py`.
