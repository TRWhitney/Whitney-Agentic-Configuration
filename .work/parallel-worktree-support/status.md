# Parallel worktree workflow support

## Destination

Update `work-system` so parallel worktree threads work cleanly across both `local` and `github`
trackers without bloating unrelated workflows or states.

## Current state

Complete. Tickets 01 through 03 are implemented, validated, independently reviewed across all four
axes (Codex `gpt-6.2-sol`), and committed on `main`.

## Progress

- [01 Single-ticket delivery exit and per-ticket records](tickets/01-single-ticket-delivery-and-per-ticket-records.md): complete
- [02 Default parallel-safe planning and worktree repo setup](tickets/02-parallel-safe-planning-and-repo-setup.md): complete
- [03 Base-branch sync check before delivery](tickets/03-base-branch-sync-before-delivery.md): complete

## Accepted sources

- [Project record](../../docs/project.md)
- [Specification](spec.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation,navigate}.py`: passed (103 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 210 cases valid.
- Unit tests (`test_work_system`, `test_work_system_sessions`, `test_work_system_compaction`, `test_navigators`, `test_eval_setup`, `test_eval_runner`, `test_eval_cases`): 159 tests passed, including reusable grader regression tests, literal-pathspec and ignored-file isolation on `base_commits`, invalid branch validation, and `SessionCommitsCheck`/`CommitGroupsCheck` with seeded `history` and rebased `base_commits`.
- Live cross-family evals (`codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`), 6/6 passed:
  - `single-ticket-worktree-delivery`: 5/5 mechanical checks, 4/4 blinded criteria `met`.
  - `worktree-base-branch-sync`: 3/3 mechanical checks, 3/3 blinded criteria `met`.
  - `local-tracking`: 4/4 mechanical checks, 4/4 blinded criteria `met`.
  - `cross-thread-novel-work-adopt`: 4/4 mechanical checks, 3/3 blinded criteria `met`.
  - `setup-workflow-audit-and-configure`: 7/7 mechanical checks, 3/3 blinded criteria `met`.
  - `commit-completed-work-across-tree`: 4/4 mechanical checks, 4/4 blinded criteria `met`.
- Independent 4-axis cross-family reviews (`codex` / `gpt-6.2-sol`, `reasoningEffort: high`): initial review findings addressed and verified through bounded correction reviews across Intent, Engineering, Comment, and Simplification.

## Out of scope

- Changing T3 Code desktop or project settings (deferred until active threads finish).
- Subagent-level worktree delegation changes in `delegate.md` or `subagent-implementation.md`.
- Renaming `.work/<effort>/tickets/<NN>-<slug>.md`.

## Continuation

- Workflow: `novel-work`, state: `complete`
- Branch: `main`
- Next action: None. Deploy updated skills when ready with `uv run python scripts/deploy.py`.
