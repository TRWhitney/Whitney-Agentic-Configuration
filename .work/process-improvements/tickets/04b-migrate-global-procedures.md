# 04b Migrate performance, research, and tracking to global-procedures.json

**What to build:** Move the three duplicated cross-workflow lazy-loaded procedures (`performance`,
`research`, and `tracking`) out of the five workflow manifests into
`skills/work-system/references/global-procedures.json`, preserving their exact runtime state and
workflow boundaries.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/references/global-procedures.json` defines `performance`, `research`,
      and `tracking` alongside `code-investigation` with exact equivalent workflow/state scopes.
- [x] Remove the 20 duplicated entries for `performance` (10), `research` (7), and `tracking` (3)
      from `fix.json`, `tweak.json`, `novel-work.json`, `question.json`, and
      `subagent-implementation.json`.
- [x] Update `tests/test_work_system.py` so manifest/global resolution tests verify both the
      global registry and resolved procedure boundaries across all workflows and states (including
      `performance`, `research`, `tracking`, and `code-investigation`, plus `wayfinding` related
      procedures).
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, unit tests across
      `test_work_system`, `test_work_system_sessions`, `test_navigators`, `test_note_system`, and
      4-axis Codex reviews pass.

## Verification

- `uv run --group dev ruff format --check tests/test_work_system.py tests/test_performance_cases.py` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m evals validate`: 196 cases valid.
- Full unit test suite (`uv run --group dev python -m unittest discover -s tests`): 622 tests passed (including `tests/test_performance_cases.py`, updated to reflect the 6 performance eval cases after ticket 03 and re-verified after comment cleanup).
- Independent 4-axis cross-model reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Simplification, and bounded Comment correction review all passed.

## Accepted sources

- [Planning map](../../../docs/planning/process-improvements/map.md)
- [Specification](../spec.md#4-global-lazy-loaded-procedures-and-code-investigation)
