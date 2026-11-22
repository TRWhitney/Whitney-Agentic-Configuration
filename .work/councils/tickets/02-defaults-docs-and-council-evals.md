# 02 Seed default 3-member panel, update docs, and add council behavioral evals

**What to build:** Add the `antigravity-claude-opus-5-5-high` profile and generic 3-member
`default` panel to `config/work-system-settings.json`, update deployment and project
documentation, add deploy/seeding unit tests, and add + run live cross-family task and control
behavioral evals tagged `council`.

**Blocked by:** [01 Support optional panel chair, panel CLI, council routing injection, and global council procedure](01-panel-settings-and-council-procedure.md)

**Status:** complete

- [x] `config/work-system-settings.json` defines `antigravity-claude-opus-5-5-high` (`provider: "antigravity"`, `model: "claude-opus-5-5"`, `options: {"thought_level": "high"}`) and `agents.panels.default` with members `["codex-gpt-6.2-sol-high", "antigravity-gemini-4-neon-high", "antigravity-claude-opus-5-5-high"]` and no `chair`, leaving `subagents.research` and `subagents.review.*` unchanged, and validates cleanly through `settings.py` and `scripts/deploy.py`.
- [x] `docs/deployment.md` (and `docs/project.md` line links if shifted) accurately document default panel seeding and `set-panel` / `unset` panel management.
- [x] Behavioral evals (`--tag council`) verify (task) requesting a council without a target score loads `council` and asks for the target score instead of inventing a default, and (control) an ordinary tweak without a council request finishes cleanly without loading `council`.
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, unit tests, live cross-family `--tag council` evals, and independent review pass.

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)
- [Deployment documentation](../../docs/deployment.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Completion evidence

- `uv run --group dev ruff format --check`, `uv run --group dev ruff check .`, `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{settings,sessions,compaction,project,navigation,navigate}.py` (104 files), `uv run --group dev python scripts/sync_navigators.py --check`, and `uv run --group eval python -m evals validate` (208 cases): passed.
- Unit tests (`test_work_system_settings`, `test_work_system`, `test_work_system_sessions`, `test_deploy`, `test_eval_setup`, `test_eval_cases`, `test_navigators`): 177 tests passed.
- Live cross-family evals (`--tag council`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed (`council-asks-for-target-score`: 3/3 mechanical checks including pending uncommitted change + 3/3 criteria `met`; `ordinary-tweak-does-not-trigger-council`: 5/5 mechanical checks including `regression_test` + 2/2 criteria `met`), isolation verified.
- Independent 4-axis Codex reviews (`gpt-6.2-sol`, `reasoningEffort: high`): Comment passed with 0 findings; Intent, Engineering, and Simplification findings resolved and verified.
