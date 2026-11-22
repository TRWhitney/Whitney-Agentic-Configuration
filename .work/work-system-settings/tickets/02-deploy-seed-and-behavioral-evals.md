# 02 Add deploy seed-if-missing defaults, documentation updates, and behavioral evals

**What to build:** Add the starter defaults file (`config/work-system-settings.json`), update
`scripts/deploy.py` to validate and seed `${XDG_CONFIG_HOME:-~/.config}/work-system/settings.json`
only when missing (preserving existing user settings across deploys), update deployment and
provider docs, and add + run live cross-family task and control behavioral evals.

**Blocked by:** [01 Add layered work-system settings, CLI, routing injection, and global settings procedure](01-settings-store-cli-and-routing.md)

**Status:** complete

- [x] `config/work-system-settings.json` contains Whitney's agreed starter defaults and passes `settings.py` validation.
- [x] `scripts/deploy.py` seeds `~/.config/work-system/settings.json` (or `WORK_SYSTEM_SETTINGS` / `XDG_CONFIG_HOME`) atomically when missing, respects `--dry-run`, and leaves an existing settings file untouched.
- [x] Deployment and provider documentation (`docs/deployment.md`, `skills/work-system/references/providers/github/setup.md`, and `docs/project.md` line links if shifted) accurately describe layered settings, repo-keyed overrides, and deploy seeding.
- [x] Behavioral evals verify (task) conversational work-system settings update via the global `settings` procedure and `navigate.py settings` without modifying the repo, and (control) ordinary application config changes do not load `settings` or modify `WORK_SYSTEM_SETTINGS`.
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, unit tests, live cross-family evals, and 4-axis Codex reviews pass.

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)
- [Deployment documentation](../../../docs/deployment.md)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)

## Completion evidence

- `uv run --group dev ruff format --check`, `uv run --group dev ruff check .`, `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{settings,sessions,compaction,project,navigation,navigate}.py` (104 files), `uv run --group dev python scripts/sync_navigators.py --check`, and `uv run --group eval python -m evals validate` (206 cases): passed.
- Unit tests (`test_work_system_settings`, `test_work_system`, `test_work_system_sessions`, `test_deploy`, `test_eval_setup`, `test_eval_cases`, `test_navigators`): 175 tests passed (including pre- and post-`fsync` directory-identity/symlink/containment checks, fail-closed missing-validator check, and atomic create-if-absent deploy seeding).
- Grader self-checks: task grader rejects fallback-position `review.engineering` routing; control grader rejects a dummy passing test that ignores the configured port.
- Live cross-family evals (`--tag settings`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed (`work-system-settings-conversational-update`: 6/6 mechanical checks + 3/3 criteria `met`; `app-config-tweak-does-not-trigger-work-system-settings`: 5/5 mechanical checks + 2/2 criteria `met`), isolation verified.
- Coverage scope: live evals verify conversational work-system settings update via the global `settings` procedure + `navigate.py settings` CLI + repo-scoped `merge_policy` isolation without repo edits, and control restraint on app config changes; deploy seeding, worktree/separate-git-dir/remote repo-key normalization, validation failures, concurrent writes, scoped routing injection (rendered output rather than live primary switch/fallback execution), and `panels` schema validation are verified by unit tests.
- Independent 4-axis Codex reviews (`gpt-6.2-sol`, `reasoningEffort: high`) completed across Intent, Engineering, Comment, and Simplification with all findings resolved.
