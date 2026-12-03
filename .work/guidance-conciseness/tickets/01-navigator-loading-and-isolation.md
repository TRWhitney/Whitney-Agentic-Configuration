# 01 Navigator loading and conditional isolation

**What to build:** Reduce per-state navigator payload by stopping static context reloads on same-workflow transitions, splitting GitHub record guidance by workflow type, and isolating conditional validation, delivery, and interface-design guidance into triggered procedures and formats.

**Blocked by:** none

**Status:** complete

- [x] `navigate.py` emits full `project-agreements.md` and active tracker record guidance on `start`, `resume` (including compaction and named-location resume), and cross-workflow `move`, and emits only compact record paths on same-workflow `move` and `substate` calls.
- [x] `project-agreements.md` body is omitted from `question.answer` and `subagent-handoff`.
- [x] `github/provider.json` maps `tweak` and `fix` to a lean `record.md` (without multi-feature planning, consolidation, or planning-PR sections) and maps `novel-work` to `planning-record.md`; damaged-state recovery guidance resolves valid paths for both.
- [x] GUI visual verification is extracted from `validation.md` into a triggered `visual-verification` procedure available in `validation` for `novel-work`, `fix`, and `tweak` (and rejected in other states).
- [x] Rule-table maintenance is extracted from `documentation.md` into a `rule-table` format attached to `documentation` in `delivery` for `novel-work`, `fix`, and `tweak`.
- [x] `interface-design.md` is split by phase into `interface-design` (triggered in `novel-work.planning` and related to `wayfinding` and `prototype`) and `interface-implementation` (triggered in `implementation` for `novel-work`, `fix`, and `tweak`).
- [x] Unit tests (`test_work_system.py`, `test_work_system_sessions.py`, `test_work_system_compaction.py`, `test_project_context.py`), `evals validate`, lint, formatting, and strict typing pass.
- [x] Targeted behavioral evals pass for compaction (`explicit-compaction`, `pending-evidence-through-compaction`, `seeded-wayfinding-recovery`), GUI (`gui-state-selection`, `gui-state-changes`, `gui-layout-and-wrapping`, `gui-clean-audit`, `new-interface-design`), recurrence (`recurrence-csv-validation`, `recurrence-weight-implementation`), and GitHub planning (`github-planning-edit-persists`, `planning-pr-merged`, `planning-without-document-pr`).
- [x] Measured rendered word counts for local and GitHub workflows show the expected drop on same-workflow moves, GitHub `tweak`/`fix`, and non-GUI `validation`.

## Accepted sources

- [Specification](../spec.md)
- [Project record](../../../docs/project.md)
- [Agent workflow evaluations](../../../docs/agent-evaluations.md)

## Continuation

- Pickup command: `python3 <skill-directory>/scripts/navigate.py adopt novel-work implementation --record .work/guidance-conciseness/tickets/01-navigator-loading-and-isolation.md`
- Next action: Ticket complete; continue with Ticket 02.

## Completion evidence

- Unit and static checks: 98 focused tests (`test_work_system`, `test_work_system_sessions`, `test_work_system_compaction`, `test_project_context`), 90 harness/deploy/GUI tests, 3 isolation tests, `evals validate` (190 cases), `ruff check`, `ruff format --check`, `mypy`, and `sync_navigators.py --check` passed.
- Targeted evals (`gpt-6.1-sol` candidate and blinded judge): 13/13 passed (`explicit-compaction`, `pending-evidence-through-compaction`, `seeded-wayfinding-recovery`, `recurrence-csv-validation`, `recurrence-weight-implementation`, `github-planning-edit-persists`, `planning-pr-merged`, `planning-without-document-pr`, `gui-clean-audit`, `gui-layout-and-wrapping`, `gui-state-changes`, `gui-state-selection`, and `new-interface-design` after restoring the structural-read continuation sentence in `interface-design.md`).
- Rendered 4-state workflow word counts vs `0626c5e` baseline (first state with static context, subsequent same-workflow moves compact):
  - Local `tweak`: 5,839w -> 4,951w (same-workflow moves: `implementation` 775w, `validation` 738w, `delivery` 2,926w).
  - Local `fix`: 6,527w -> 5,639w (`discovery` 797w, `implementation` 1,178w, `validation` 738w, `delivery` 2,926w).
  - Local `novel-work`: 8,875w -> 6,544w (-26.3%; `planning` 1,667w, `implementation` 1,180w, `validation` 749w, `delivery` 2,948w).
  - GitHub `tweak`: 11,634w -> 6,762w (-41.9%; `discovery` 1,028w, `implementation` 775w, `validation` 738w, `delivery` 4,221w).
  - GitHub `fix`: 12,322w -> 7,450w (-39.5%; `discovery` 1,313w, `implementation` 1,178w, `validation` 738w, `delivery` 4,221w).
  - GitHub `novel-work`: 12,807w -> 8,509w (-33.6%; `planning` 2,337w, `implementation` 1,180w, `validation` 749w, `delivery` 4,243w).
- Affected file word counts (`0626c5e` -> Ticket 01): `validation.md` 937w -> 575w (`visual-verification.md` 430w), `documentation.md` 545w -> 436w (`rule-table.md` 139w), `interface-design.md` 1,031w -> 805w (`interface-implementation.md` 456w), `github/record.md` 1,122w -> 513w (`github/planning-record.md` 1,087w).
- Independent intent, engineering, and comment reviews completed with no blocking code defects (record/status updates applied in delivery; pre-existing `navigate.py:603` comment/rerouting noted as nonblocking follow-up).
