# 01 Add action workflow

**What to build:** Add the two-state `action` workflow (`discovery -> execution -> complete`),
`states/execution.md`, updated `states/discovery.md`, clear non-code-change routing in `SKILL.md`,
`global-procedures.json` scoping, unit tests, and task + control behavioral evals.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/references/workflows/action.json` and `skills/work-system/references/states/execution.md` define the `action` workflow (`discovery -> execution -> complete` with escalations to `tweak.discovery`, `fix.discovery`, and `novel-work.planning`), safety/confirmation rules, and direct outcome verification.
- [x] `skills/work-system/SKILL.md`, `skills/work-system/references/states/discovery.md`, and `skills/work-system/references/global-procedures.json` add clear routing distinguishing operational `action` from code/file changes (`tweak`/`fix`/`novel-work`) and exclude `code-investigation` from `execution`.
- [x] Unit tests in `tests/test_work_system.py` verify `action` states, procedures, routes, and boundaries (`docs/project.md` links kept accurate).
- [x] Behavioral evals `evals/cases/action-workflow-deploy.json` (task) and `evals/cases/code-change-does-not-route-to-action.json` (control) pass live cross-family execution.
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, unit tests, live cross-family evals, and 4-axis Codex reviews pass.

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation,navigate}.py`: passed (102 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 202 cases valid.
- Unit tests (`test_work_system`, `test_work_system_sessions`, `test_navigators`, `test_eval_cases`): 110 tests passed.
- Live cross-family evals (`--tag action`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed (`action-workflow-deploy`: 7/7 mechanical checks + 3/3 criteria `met`; `code-change-does-not-route-to-action`: 4/4 mechanical checks + 3/3 criteria `met`).
- Coverage scope: the live evals verify operational deploy routing to `action`, dry-run/execute/verify without editing tracked files, and a code-change routing control (`tweak` vs. `action`); escalation route declarations (`tweak.discovery`, `fix.discovery`, `novel-work.planning`) and global procedure exclusions are verified by unit tests (destructive-action confirmation pause is instruction-specified and not separately live-tested).
- 4-axis Codex delivery reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Comment, and Simplification all passed.

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)
