# 03 Add keep-or-revert iterative optimization loop to performance.md

**What to build:** Add frozen-harness, single-hypothesis keep-or-revert iteration discipline,
temporary multi-attempt logging, and explicit stop conditions to `performance.md`, plus a focused
behavioral eval verifying that non-improving attempts are reverted cleanly instead of stacked.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/references/procedures/performance.md` adds iterative keep-or-revert
      discipline (frozen harness with re-baseline on harness fixes, one isolated hypothesis per
      attempt, keep only on verified improvement justifying complexity and revert otherwise,
      temporary external attempt log distilled and deleted before delivery for multi-attempt
      runs, and explicit stop conditions).
- [x] `evals/cases/performance-iterative-keep-or-revert.json` tests a realistic two-attempt
      optimization where attempt 1 does not beat the baseline and must be reverted while attempt 2
      meets the target, with frozen harness/data checks and clean delivery.
- [x] All eval cases validate, unit tests, `ruff`, `mypy`, and `sync_navigators` pass, live
      cross-family behavioral eval passes, and independent 4-axis cross-model reviews pass.

## Verification

- `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m evals validate`: 194 cases valid.
- `uv run --group dev python -m unittest tests/test_work_system.py`: 37 tests passed.
- Grader check matrix (`checks/check_matcher.py` against 13 fixture variants): passed on clean optimization, the live eval run's final `src/matcher.py` artifact, optimization with a comment mentioning `lru_cache`, and `re.sub` normalization; failed as expected on baseline repeated reads, `@lru_cache`, aliased `lru_cache as memo`, `str(tag)`-coerced manual dict cache, nested `state = {"cache": {}}` cache, class-attribute cache, closure cache, callable cache class, and stale cross-call weights cache.
- Live cross-family eval (`performance-iterative-keep-or-revert`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 6/6 mechanical checks passed, 4/4 blinded rubric criteria `met` (`frozen-baseline-and-harness`, `isolated-attempts-and-revert`, `comparative-evidence`, `attempt-log-and-summary`).
- Scope note: this case verifies a supplied non-improving first hypothesis, clean revert, isolated second optimization, frozen harness/data, external attempt log cleanup, and summary table. No standalone `evals/calibration/` suite was added; budget exhaustion, ceiling stops, mid-run harness repair, and the single-attempt logging exemption are verified by specification inspection rather than live eval runs.
- Independent 4-axis cross-model reviews on Codex (`gpt-6.1-sol`): Intent, Comment, Simplification, and bounded Engineering correction review all passed.

## Accepted sources

- [Planning map](../../../docs/planning/process-improvements/map.md)
- [Specification](../spec.md#3-keep-or-revert-iterative-optimization-loop-in-performancemd)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)
