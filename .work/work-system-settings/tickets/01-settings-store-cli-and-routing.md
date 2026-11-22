# 01 Add layered work-system settings, CLI, routing injection, and global settings procedure

**What to build:** Implement the layered settings store and validator (`settings.py`, keeping
`project.py` compatibility), deterministic `navigate.py settings` CLI subcommands with atomic
writes, scoped rendering of merge policy and agent/model routing into `publish`/`pr-watch`,
`research`, `delegate`, `review`, and workflow states, and the global triggered `settings`
procedure (`global-procedures.json` + `procedures/settings.md`) with comprehensive unit tests.

**Blocked by:** none

**Status:** complete

- [x] Layered resolution (`defaults < user settings.json < repositories.<repo-key> < .git/work-system.json`) with normalized remote/worktree repository keys, deep merge, `null` clearing, and strict schema/cross-reference validation works and preserves existing file bytes on failed writes.
- [x] `navigate.py settings` supports `show`, `set-merge-policy`, `set-profile`, `remove-profile`, `set-route`, `set-primary-mode`, `set-review-cross-family`, and `unset` across user and `--repo` scopes using atomic writes.
- [x] `navigate.py` injects scoped routing blocks into `research`, `delegate`, `review`, and workflow states (when `primary.mode != "off"` and configured), stating exact provider/model/options pinning, no coarse native tier substitution, automatic switching or advice per `primary.mode`, and explicit warnings on usage-limit fallback or stop when no approved profile is available.
- [x] Global `settings` procedure is declared in `global-procedures.json` (triggered only for work-system settings, excluded from `subagent-implementation`) with clear guidance in `procedures/settings.md`, and `review.md`/`delegate.md`/`research.md` align with injected routing.
- [x] `ruff`, `mypy`, `sync_navigators --check`, and unit tests pass covering precedence, validation, atomic writes, CLI commands, rendering boundaries, and global procedure scoping.

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)

## Completion evidence

- `uv run --group dev ruff format --check`, `uv run --group dev ruff check .`, `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{settings,sessions,compaction,project,navigation,navigate}.py` (104 files), and `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- Unit tests (`tests.test_work_system_settings`, `tests.test_work_system`, `tests.test_work_system_sessions`, `tests.test_navigators`): passed as part of the 175-test run (covering concurrent locked updates, replace-failure preservation, recursive repo-override deep-merge for profile options and panel chairs, coarse alias and non-finite float rejection, separate-git-dir repo keys, `ValueError`/UTF-8 legacy JSON error handling, and `prefer_cross_family` rendering).
- Independent 4-axis Codex reviews (`gpt-6.2-sol`, `reasoningEffort: high`) completed across Intent, Engineering, Comment, and Simplification with all findings resolved.
