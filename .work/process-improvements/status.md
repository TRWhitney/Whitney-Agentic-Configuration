# Work-system process improvements

## Destination

Adopt items 1 through 7 from the `mattpocock/skills` and `backnotprop/pstack` gap analysis into
`work-system` one at a time, discussing each remaining item before implementing it.

## Current state

Complete. All agreed items (tickets 01 through 07) are implemented, verified, independently
reviewed, and committed on `main`.

## Progress

- [01 Mutation check for regression tests](tickets/01-mutation-check-for-regression-tests.md): complete
- [02 Code-level diff tightening and simplification reviewer](tickets/02-code-diff-tightening-and-simplification-reviewer.md): complete
- [03 Keep-or-revert iterative optimization loop](tickets/03-iterative-keep-or-revert-optimization.md): complete
- [04 Global lazy-loaded procedures and code investigation](tickets/04-global-procedures-and-code-investigation.md): complete
- [04b Migrate performance, research, and tracking to global-procedures.json](tickets/04b-migrate-global-procedures.md): complete
- [05 Post-effort retrospective workflow](tickets/05-retrospective-workflow.md): complete
- [06 GitHub pr-watch substate and configurable merge policy](tickets/06-pr-watch-substate-and-merge-policy.md): complete
- [07 Cross-thread adopt command and T3 Code shared state](tickets/07-cross-thread-adopt-and-t3-shared-state.md): complete

## Frontier

See the [planning map](../../docs/planning/process-improvements/map.md).

## Accepted sources

- [Project record](../../docs/project.md)
- [Planning map](../../docs/planning/process-improvements/map.md)
- [Specification](spec.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation,navigate}.py`: passed (102 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 200 cases valid.
- Unit tests (`test_work_system_sessions`, `test_work_system_compaction`, `test_project_context`, `test_navigators`, `test_work_system`, `test_eval_github_fixture`, `test_eval_setup`, `test_eval_cases`): 145 tests passed (98 tests re-verified after the final `urlparse` `ValueError` guard).
- Live cross-family eval (`cross-thread-novel-work-adopt`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 4/4 mechanical checks passed, 3/3 blinded rubric criteria `met`.
- Independent 4-axis cross-model reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Comment, and Simplification all passed.

## Out of scope

- Item 8 (competitive parallel bake-off / arena): deferred for a different form later.
- Item 9 (one-shot repository onboarding): deferred as its own future workflow.

## Continuation

- Workflow: `novel-work`, state: `complete`
- Branch: `main`
- Next action: None. Deploy updated skills when ready with `uv run python scripts/deploy.py`.
