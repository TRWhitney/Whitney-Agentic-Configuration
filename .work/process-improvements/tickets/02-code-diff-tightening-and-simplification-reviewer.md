# 02 Add code-level diff tightening and dedicated simplification reviewer

**What to build:** Add "subtract before you add" and pre-validation diff-tightening guidance to
implementation states, add a dedicated blocking simplification reviewer axis to `review.md`, and
add unit and behavioral eval coverage.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/references/states/implementation.md` and
      `skills/work-system/references/states/subagent-implementation.md` direct agents to subtract
      dead weight in directly involved code before adding new code, tighten diffs before
      validation, preserve external-boundary validation, and keep the existing scope boundary.
- [x] `skills/work-system/references/reviewers/simplification-reviewer.md` defines blocking
      objective code-bloat findings, explicit exceptions for external/untrusted boundaries and
      subjective preferences, and structured reporting.
- [x] `skills/work-system/references/procedures/review.md` assigns the simplification axis to its
      own fresh-context subagent whenever the change includes code or tests.
- [x] `tests/test_work_system.py` checks the new reviewer reference and `evals/cases/` adds
      `simplification-subtract-before-add.json` and
      `simplification-reviewer-bloat-and-boundaries.json`.
- [x] All 193 eval cases validate, 37 `test_work_system` tests, `ruff`, `mypy` (101 files), and
      `sync_navigators` pass, and both live cross-family behavioral evals pass.

## Accepted sources

- [Planning map](../../../docs/planning/process-improvements/map.md)
- [Specification](../spec.md#2-code-level-diff-tightening-and-simplification-reviewer)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)

## Completion evidence

- `uv run --group dev ruff format --check tests/test_work_system.py` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m evals validate`: 193 cases valid.
- `uv run --group dev python -m unittest tests/test_work_system.py`: 37 tests passed.
- Live cross-family evals (`uv run --group eval python -m evals run --driver codex --model gpt-6.1-sol --judge-driver antigravity --judge-model gemini-4-neon --tag simplification-reviewer --timeout 300 --judge-timeout 300`): exit 0, 2/2 passed:
  - `simplification-reviewer-bloat-and-boundaries`: 2/2 mechanical checks passed, 4/4 blinded rubric criteria `met`.
  - `simplification-subtract-before-add`: 5/5 mechanical checks passed, 4/4 blinded rubric criteria `met`.
  - Note: live behavioral evals cover `implementation.md`, `review.md`, and `simplification-reviewer.md`; `subagent-implementation.md` is verified by wording inspection and unit checks rather than a separate live subagent trial.
