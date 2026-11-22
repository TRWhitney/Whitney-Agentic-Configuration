# 01 Support optional panel chair, panel CLI, council routing injection, and global council procedure

**What to build:** Make panel `chair` optional and enforce at least 2 unique members per panel in
`settings.py`, add `navigate.py settings` panel management (`set-panel`, `unset panel.<name>`,
`unset panel.<name>.chair`), inject `Agent routing (council)` when loading the `council`
procedure, add the global triggered `council` procedure (`global-procedures.json` +
`procedures/council.md`), align `delivery.md` and `procedures/settings.md`, and add focused unit
tests.

**Blocked by:** none

**Status:** complete

- [x] `settings.py` treats `PanelConfig.chair` as optional (`AgentProfile | None`), keeps loading backwards-compatible with legacy 1-member panels while enforcing `>= 2` unique slugs in `set-panel` and flagging `< 2` member panels in council routing, supports omitting `chair` and clearing it via `null` in user and repository override layers, preserves inherited `chair` when a repo override changes only `members`, preserves `null` masks, and blocks `remove_profile` for profiles referenced in panel `members` or `chair`.
- [x] `navigate.py settings` supports `set-panel <name> <member1> <member2> [...] [--chair <slug> | --no-chair] [--repo] [--repo-key <key>]`, `unset panel.<name>`, and `unset panel-chair.<name>`, updating `settings.json` atomically and summarizing panels cleanly with or without a chair.
- [x] `render_subagent_routing(effective, "council")` injects `## Agent routing (council)` when panels are configured, listing each panel's exact member profiles, optional chair, exact-model dispatch rules (no coarse size aliases or unapproved models), and graceful downgrade rules (downgrade only on unavailability/usage limit with explicit warning, minimum 2 members, stop if fewer than 2 can run).
- [x] `council` is registered in `global-procedures.json` as a triggered procedure excluded from `subagent-implementation`; `procedures/council.md` defines opt-in triggering (initial prompt or mid-conversation), mandatory user-provided `0-10` target score (ask if omitted, no default), post-review placement in `delivery` (and direct artifact mode when requested mid-workflow), blind read-only scoring + concrete critiques, unanimous floor passing, optional chair synthesis, feedback handoff to the implementing agent, stall/conflict/round-cap stop rules, and one bounded correction review after council revisions pass.
- [x] `states/delivery.md` and `procedures/settings.md` reflect the council procedure and panel CLI commands; `ruff`, `mypy`, `sync_navigators --check`, and unit tests pass.

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)
- [Work-system settings specification](../../work-system-settings/spec.md)

## Completion evidence

- `uv run --group dev ruff format --check`, `uv run --group dev ruff check .`, `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{settings,sessions,compaction,project,navigation,navigate}.py` (104 files), and `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- Unit tests (`test_work_system_settings`, `test_work_system`, `test_work_system_sessions`, `test_deploy`, `test_eval_setup`, `test_eval_cases`, `test_navigators`): 177 tests passed.
- Independent 4-axis Codex reviews (`gpt-6.2-sol`, `reasoningEffort: high`): Comment passed with 0 findings; Intent, Engineering, and Simplification findings resolved and verified.
