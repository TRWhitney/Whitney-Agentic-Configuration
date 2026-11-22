# Work-system councils

## Destination

Add an opt-in multi-model council evaluation and iteration loop to `work-system`, triggered only
when Whitney requests it (in the initial prompt or mid-conversation), running after normal review
for delivery outputs (or directly on an in-progress artifact when requested), scoring out of 10
with unanimous-floor agreement against a user-specified threshold, feeding concrete critiques back
to the implementing agent, and defaulting to a generic 3-member panel (`gpt-6.2-sol`,
`gemini-4-neon`, `claude-opus-5-5`) with graceful downgrade only when configured members are
unavailable.

## Current state

Delivered. Both tickets are complete and verified by static checks, 177 unit tests, 2/2 live
cross-family `--tag council` behavioral evals, and 4-axis independent Codex reviews.

## Progress

- [01 Support optional panel chair, panel CLI, council routing injection, and global council procedure](tickets/01-panel-settings-and-council-procedure.md): complete
- [02 Seed default 3-member panel, update docs, and add council behavioral evals](tickets/02-defaults-docs-and-council-evals.md): complete

## Accepted sources

- [Project record](../../docs/project.md)
- [Specification](spec.md)
- [Work-system settings specification](../work-system-settings/spec.md)
- [Deployment documentation](../../docs/deployment.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed (107 files formatted, 0 findings).
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{settings,sessions,compaction,project,navigation,navigate}.py`: passed (104 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 208 cases valid.
- Unit tests (`test_work_system_settings`, `test_work_system`, `test_work_system_sessions`, `test_deploy`, `test_eval_setup`, `test_eval_cases`, `test_navigators`): 177 tests passed.
- Live cross-family evals (`--tag council`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed (8/8 mechanical checks including `regression_test` and pending-uncommitted check, 5/5 blinded rubric criteria `met`, isolation verified).
- 4-axis independent Codex reviews (`gpt-6.2-sol`, `reasoningEffort: high`): Comment passed with 0 findings; Intent, Engineering, and Simplification findings resolved and verified.

## Out of scope

- Automatic or always-on council runs without an explicit request.
- Default numeric score threshold (Whitney always specifies the threshold; if omitted, the agent asks).
- Specialized domain-specific preset panels (`ui`, `design`, etc.) in starter defaults (only one generic `default` panel is seeded).

## Continuation

- Workflow: `novel-work`, state: `complete`
- Branch: `main`
- Next action: Run `uv run python scripts/deploy.py` to deploy the updated skill; if `~/.config/work-system/settings.json` already exists, add the Opus profile and `default` panel via `navigate.py settings`.
