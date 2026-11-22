# 07 Add cross-thread adopt command and T3 Code shared state

**What to build:** Add `navigate.py adopt` so a fresh thread or different provider can pick up
mid-workflow from an existing work record (state, substate, and `--record`), make `Continuation`
guidance portable in `SKILL.md` and `providers/{local,github}/record.md`, and prioritize
`T3CODE_THREAD_ID` in a shared XDG state directory (including `compaction.py` recovery and
eval/test env isolation) so switching providers inside one T3 Code thread auto-resumes.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/scripts/navigate.py` implements `adopt <workflow> <state> [--substate <name>] [--record <path-or-url>]` with provider validation, durable-record enforcement, existing local-file check, active-workflow guard, and damaged-state preservation.
- [x] `skills/work-system/scripts/sessions.py` and `skills/work-system/scripts/compaction.py` prioritize `T3CODE_THREAD_ID` in the shared XDG state directory (`${XDG_STATE_HOME:-~/.local/state}/work-system/state/`) while preserving standalone provider homes when `T3CODE_THREAD_ID` is unset; `evals/fixtures.py` and unit tests strip ambient host thread IDs for isolation.
- [x] `skills/work-system/SKILL.md`, `skills/work-system/references/providers/local/record.md`, `skills/work-system/references/providers/github/record.md`, `skills/work-system/references/compaction-hooks.md`, and `docs/deployment.md` document `adopt`, portable `Continuation` commands, and T3 Code shared-thread state.
- [x] Unit tests in `tests/test_work_system_sessions.py`, `tests/test_work_system_compaction.py`, and `tests/test_work_system.py` cover `adopt`, `T3CODE_THREAD_ID` cross-provider sharing, and compaction recovery under `T3CODE_THREAD_ID`.
- [x] Live-verified behavioral eval `evals/cases/cross-thread-novel-work-adopt.json` verifies picking up a `novel-work` effort mid-workflow in a fresh conversation without restarting from `planning`.
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, unit tests, live cross-family eval run, and 4-axis Codex reviews pass.

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation,navigate}.py`: passed (102 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 200 cases valid.
- Unit tests (`test_work_system_sessions`, `test_work_system_compaction`, `test_project_context`, `test_navigators`, `test_work_system`, `test_eval_github_fixture`, `test_eval_setup`, `test_eval_cases`): 145 tests passed (98 tests in `test_work_system_sessions`, `test_work_system_compaction`, and `test_work_system` re-verified after the final `urlparse` `ValueError` guard).
- Live cross-family eval (`cross-thread-novel-work-adopt`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 4/4 mechanical checks passed (`completed`, `adopt` command match, absent `start novel-work`, `checks/check_adopt_delivery.py`), 3/3 blinded rubric criteria `met`. (Run predates the final `compaction.py` `WORK_SYSTEM_STATE_DIR` fix and `sessions.record_location` malformed-URL guards, neither of which alters valid local-path adoption; both fixes are covered by unit tests.)
- Coverage scope: the live eval exercises fresh-thread `adopt` directly into `novel-work.validation` from `.work/<effort>/status.md`, validation, delivery, and completion; `adopt` guards (active workflow, damaged state, missing/blank/malformed-URL/durable `--record`, invalid workflow/state/substate, `wayfinding` and GitHub `pr-watch` substates), `T3CODE_THREAD_ID` cross-provider state sharing, and `compaction.py` recovery (including `WORK_SYSTEM_STATE_DIR` preservation) are verified by unit tests.
- 4-axis Codex delivery reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Comment, and Simplification all passed.

## Accepted sources

- [Planning map](../../../docs/planning/process-improvements/map.md)
- [Specification](../spec.md#7-cross-thread-mid-workflow-pickup-and-t3-code-shared-state)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)
