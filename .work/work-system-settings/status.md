# Work-system layered settings and agent routing

## Destination

Add a unified, validated settings layer to `work-system` with repo-keyed overrides inside
`~/.config/work-system/settings.json`, exact-pinned agent profiles and workflow/subagent routing
(council-ready via `panels`), a global triggered `settings` procedure + `navigate.py settings` CLI,
and seed-if-missing starter defaults in `scripts/deploy.py`.

## Current state

Delivered. Both tickets are complete and verified by static checks, 175 unit tests, 2/2 live
cross-family behavioral evals, and 4-axis independent Codex reviews.

## Progress

- [01 Add layered work-system settings, CLI, routing injection, and global settings procedure](tickets/01-settings-store-cli-and-routing.md): complete
- [02 Add deploy seed-if-missing defaults, documentation updates, and behavioral evals](tickets/02-deploy-seed-and-behavioral-evals.md): complete

## Accepted sources

- [Project record](../../docs/project.md)
- [Specification](spec.md)
- [Deployment documentation](../../docs/deployment.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed (107 files formatted, 0 findings).
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{settings,sessions,compaction,project,navigation,navigate}.py`: passed (104 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 206 cases valid.
- Unit tests (`test_work_system_settings`, `test_work_system`, `test_work_system_sessions`, `test_deploy`, `test_eval_setup`, `test_eval_cases`, `test_navigators`): 175 tests passed (covering concurrent locked updates, replace-failure preservation, recursive repo-override deep-merge for profile options and panel chairs, coarse alias and non-finite float rejection, separate-git-dir repo keys, pre- and post-`fsync` directory-identity/symlink/containment checks, and atomic create-if-absent deploy seeding).
- Grader self-checks: task grader rejects fallback-position `review.engineering` routing; control grader rejects a dummy passing test that ignores the configured port.
- Live cross-family evals (`--tag settings`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed, all 11 mechanical checks and 5/5 blinded rubric criteria `met`, isolation verified.
- 4-axis Codex reviews (`gpt-6.2-sol`, `reasoningEffort: high`): Comment passed with 0 findings; Intent, Engineering, and Simplification verified all substantive findings resolved across rounds 1-4, and the remaining round-4 follow-ups (post-`fsync` `dir_fd` identity recheck, `ValueError` catch in `read_json_object`, and removing duplicate `project.read_json`) were applied and re-validated.

## Out of scope

- Multi-machine settings sync or committed per-repository settings files.
- State-level primary overrides (`workflow.state`).
- Council execution workflow (only the `panels` schema slot is reserved).

## Continuation

- Workflow: `novel-work`, state: `complete`
- Branch: `main`
- Next action: Run `uv run python scripts/deploy.py` when ready to deploy the updated skill and seed `~/.config/work-system/settings.json` if absent.
