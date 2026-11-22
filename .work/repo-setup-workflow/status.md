# Repo setup workflow

## Destination

Add a `setup` workflow to `work-system` for bootstrapping new repositories or establishing and
upgrading a repository's engineering and validation foundation across deterministic static,
testing, runtime, and opt-in invariant/formal verification categories, callable directly or from
other workflows as needed.

## Current state

Delivered. Ticket 01 (`setup` workflow, verification categories, cross-workflow transitions, and
eval/session ambient-thread isolation) passed validation and all four independent Codex reviews.

## Progress

- [01 Add setup workflow and verification categories](tickets/01-add-setup-workflow.md): complete

## Accepted sources

- [Project record](../../docs/project.md)
- [Specification](spec.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation,navigate}.py`: passed (102 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 204 cases valid.
- Unit tests (`test_eval_setup`, `test_work_system`, `test_work_system_sessions`, `test_navigators`, `test_eval_cases`): 126 tests passed.
- Grader self-check on `evals/cases/setup-workflow-audit-and-configure.json` (`checks/check_setup_delivered.py`): rejects a test-only `scripts/check.py` and accepts a boundary-enforcing `scripts/check.py` using a separate syntactically valid probe module.
- Live cross-family evals (`--tag setup`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed, all 11 mechanical checks and 6/6 blinded rubric criteria `met`.
- Independent 4-axis cross-model reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Simplification, and Comment all passed with no blocking findings.

## Continuation

- Branch: `main`
- Status: Complete. Run `uv run python scripts/deploy.py` when ready to deploy the updated skill to local tool directories.
