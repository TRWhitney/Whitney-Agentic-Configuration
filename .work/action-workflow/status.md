# Action workflow

## Destination

Add a lightweight `action` workflow to `work-system` for operational commands, scripts, deploys,
and tool actions that do not change repository code or tracked files.

## Current state

Complete. The `action` workflow is implemented, verified, reviewed, and committed on `main`.

## Progress

- [01 Add action workflow](tickets/01-add-action-workflow.md): complete

## Accepted sources

- [Project record](../../docs/project.md)
- [Specification](spec.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation,navigate}.py`: passed (102 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 202 cases valid.
- Unit tests (`test_work_system`, `test_work_system_sessions`, `test_navigators`, `test_eval_cases`): 110 tests passed.
- Live cross-family evals (`--tag action`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed, all mechanical checks and 6/6 blinded rubric criteria `met`.
- Independent 4-axis cross-model reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Comment, and Simplification all passed.

## Continuation

- Workflow: `novel-work`, state: `complete`
- Branch: `main`
- Next action: None. Deploy updated skills when ready with `uv run python scripts/deploy.py`.
