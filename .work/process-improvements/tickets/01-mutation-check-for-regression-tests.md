# 01 Add forced mutation check for doubtful and retroactive regression tests

**What to build:** Add temporary mutation verification to `testing.md` and
`validate-recurrence-prevention.md` without weakening red-before-green, widen the `testing` cue
in `implementation.md` and `tweak.json` to include adding or changing tests, and add a focused
behavioral eval case verifying the behavior.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/references/states/implementation.md` and
      `skills/work-system/references/workflows/tweak.json` trigger `testing` when adding or
      changing tests as well as when changing behavior or refactoring.
- [x] `skills/work-system/references/procedures/testing.md` specifies temporary single-condition
      mutation verification for retroactive tests and doubtful passing tests while preserving
      red-before-green for behavior-changing work and requiring clean restoration.
- [x] `skills/work-system/references/procedures/validate-recurrence-prevention.md` specifies
      verifying an existing or new check rejects a temporary mutation of the guarded condition
      when direct pre-fix failure evidence is absent or weak, restoring code afterward, and
      returning to implementation if the check stays green.
- [x] `evals/cases/mutation-check-retroactive-test.json` tests retroactive regression coverage
      without prompting for mutation, verifies the final production file is restored unchanged,
      and checks via private grader assertion that breaking either production guard fails the
      tests.
- [x] All 191 eval cases validate, 37 `test_work_system` unit tests and linters pass, and live
      cross-family evaluation (`codex` / `gpt-6.1-sol` candidate judged by `antigravity` /
      `gemini-4-neon`) passed all 7 mechanical checks and all 4 rubric criteria.

## Accepted sources

- [Planning map](../../../docs/planning/process-improvements/map.md)
- [Specification](../spec.md#1-forced-mutation-check-for-regression-tests)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)

## Completion evidence

- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python -m evals validate`: 191 cases valid.
- `uv run --group dev ruff check .` and `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m unittest tests/test_work_system.py`: 37 tests passed.
- Live eval (`uv run --group eval python -m evals run --driver codex --model gpt-6.1-sol --judge-driver antigravity --judge-model gemini-4-neon --case mutation-check-retroactive-test --timeout 240 --judge-timeout 240`): exit 0, 7/7 mechanical checks passing, 4/4 blinded rubric criteria `met` (`loads-testing`, `mutation-proves-failure`, `clean-restoration`, `public-interface-coverage`). Note: live behavioral coverage exercises the `testing.md` retroactive-test path; the `validate-recurrence-prevention.md` branch is verified by wording inspection and unit checks rather than a separate live trial.
