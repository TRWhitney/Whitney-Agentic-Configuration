# 02 Work-system deduplication

**What to build:** Establish single canonical homes within `skills/work-system/` for repeated cross-cutting rules and shorten duplicated workflow procedure cues without losing any enforced standard or eval-proven trigger phrase.

**Blocked by:** [01 Navigator loading and conditional isolation](01-navigator-loading-and-isolation.md)

**Status:** complete

- [x] Evidence retention keeps its complete canonical rule in `work-system/SKILL.md`; downstream files (`validation.md`, `local/record.md`, `commit.md`, `research.md`, `prototype.md`, `review.md`, `documentation.md`, `delegate.md`, `performance.md`) replace multi-sentence restatements with concise phase-specific checks while preserving any locally required trigger phrases.
- [x] Feature research-and-planning ticket ownership and consolidation keeps its complete canonical rule in `states/planning.md`; duplicate paragraphs in `wayfinding.md`, `formats/wayfinding.md`, `github/planning-record.md`, `github/planning-artifacts.md`, `procedures/research.md`, and `github/setup.md` are trimmed to their unique additions.
- [x] Redundant project-agreement and link-instead-of-copy restatements are trimmed across states, procedures, and formats; the 500-word study report limit is kept only in `research.md` and `documentation.md`.
- [x] Procedure cues in `novel-work.json`, `fix.json`, and `tweak.json` are tightened without weakening trigger accuracy.
- [x] Unit tests, `evals validate`, lint, formatting, and strict typing pass.
- [x] Targeted behavioral evals pass for evidence retention (`cleanup-distinguishes-data-checks-and-captures`, `cleanup-keeps-other-conversation-evidence`, `cleanup-preserves-supplied-input`, `diagnosis-keeps-failed-attempt`, `explicit-retention-outside-git`, `results-survive-cleanup`, `review-keeps-needed-evidence`), planning and wayfinding (`combine-related-planning-records`, `related-feature-questions`, `changed-decision-tickets`, `wayfinding-counts`, `wayfinding-follow-up`), and project agreements (`project-platform-tickets-follow-agreements`, `project-work-without-release`).
- [x] Measured word counts before and after are recorded for all touched files and rendered states.

## Accepted sources

- [Specification](../spec.md)
- [Project record](../../../docs/project.md)
- [Evidence retention trials](../../../docs/research/evidence-retention-trials.md)
- [Agent workflow evaluations](../../../docs/agent-evaluations.md)

## Continuation

- Pickup command: `python3 <skill-directory>/scripts/navigate.py adopt novel-work implementation --record .work/guidance-conciseness/tickets/02-work-system-deduplication.md`
- Next action: Ticket complete; continue with Ticket 03.

## Completion evidence

- Unit and static checks: 590/591 full `unittest` tests passed (the sole failure is pre-existing `tests/test_eval_unslop.py:38`, where commit `3c96db8` added 4 `unslop-*` cases without updating `CASE_IDS`; all 98 focused work-system/project tests passed), plus `evals validate` (190 cases), `ruff check`, `ruff format --check`, and `mypy`.
- Targeted evals (`gpt-6.1-sol` candidate and blinded judge): 20/20 passed on first run (7/7 evidence retention, 3/3 planning ownership, 2/2 wayfinding, 2/2 project agreements, plus 6/6 cue/conversion verification after review corrections: `recurrence-changed-requirement-control`, `recurrence-csv-validation`, `recurrence-weight-implementation`, `architecture-shared-records`, `performance-completed-change-validation`, `tracker-converts-existing-work`).
- Touched file word counts (`22995a1` -> Ticket 02, total 11,397w -> 10,198w, -1,199w): `validation.md` 575w -> 537w, `local/record.md` 478w -> 361w, `commit.md` 1,088w -> 1,058w, `research.md` 606w -> 538w, `prototype.md` 825w -> 806w, `review.md` 890w -> 872w, `documentation.md` 436w -> 423w, `delegate.md` 420w -> 411w, `performance.md` 695w -> 684w, `substates/wayfinding.md` 818w -> 715w, `formats/wayfinding.md` 500w -> 368w, `github/planning-record.md` 1,087w -> 870w, `github/planning-artifacts.md` 472w -> 360w, `local/planning-artifacts.md` 388w -> 361w, `formats/planning-artifacts.md` 157w -> 152w, `github/setup.md` 398w -> 369w, `novel-work.json` 634w -> 519w, `fix.json` 472w -> 404w, `tweak.json` 458w -> 390w.
- Rendered 4-state workflow word counts (`22995a1` -> Ticket 02):
  - Local `tweak`: 4,951w -> 4,784w (`discovery` 512w -> 497w, `implementation` 775w -> 745w, `validation` 738w -> 688w, `delivery` 2,926w -> 2,854w).
  - Local `fix`: 5,639w -> 5,472w (`discovery` 797w -> 782w, `implementation` 1,178w -> 1,148w, `validation` 738w -> 688w, `delivery` 2,926w -> 2,854w).
  - Local `novel-work`: 6,544w -> 6,222w (`planning` 1,667w -> 1,493w, `implementation` 1,180w -> 1,154w, `validation` 749w -> 699w, `delivery` 2,948w -> 2,876w).
  - GitHub `tweak`: 6,762w -> 6,595w (`discovery` 1,028w -> 1,013w, `implementation` 775w -> 745w, `validation` 738w -> 688w, `delivery` 4,221w -> 4,149w).
  - GitHub `fix`: 7,450w -> 7,283w (`discovery` 1,313w -> 1,298w, `implementation` 1,178w -> 1,148w, `validation` 738w -> 688w, `delivery` 4,221w -> 4,149w).
  - GitHub `novel-work`: 8,509w -> 8,087w (`planning` 2,337w -> 2,063w, `implementation` 1,180w -> 1,154w, `validation` 749w -> 699w, `delivery` 4,243w -> 4,171w).
- Independent intent and engineering reviews completed; all admitted cue, setup, delegation, secret-capture, commit-exception, and evidence-breakdown findings were corrected and re-verified.
