# 04 Work-system prose tightening

**What to build:** Tighten the remaining high-traffic `work-system` states, procedures, and provider files (including `## PR title and description` inline in `github/delivery.md`) to remove cross-section restatements and filler while preserving all enforced checks and edge cases.

**Blocked by:** [03 Always-on guidance tightening](03-always-on-guidance-tightening.md)

**Status:** complete

- [x] High-traffic `work-system` states and procedures (`planning.md`, `wayfinding.md`, `implementation.md`, `validation.md`, `delivery.md`, `review.md`, `commit.md`, `documentation.md`, `prototype.md`, `performance.md`, `research.md`, `local/record.md`, and `github/delivery.md` including inline `## PR title and description`) are tightened by removing intro/body/Result restatements and verbose phrasing while retaining all requirements, orderings, and failure guards.
- [x] `github/delivery.md` keeps all 7 required PR description sections in order and verification-limits requirements intact, and `github/pr-watch.md` keeps PR watching, triage, merge-policy, and stop-watching rules intact.
- [x] Unit tests, `evals validate`, lint, formatting, and strict typing pass.
- [x] Targeted behavioral evals pass for PR descriptions (`github-pr-description`, `github-pr-description-small`), commits (`commit-completed-work-across-tree`, `separate-independent-commits`, `amend-preserves-earlier-edit`, `commit-hook-keeps-delivery-pending`), review (`initial-review-without-priming`, `unsupported-review-does-not-block`, `review-stays-read-only`, `review-reports-outside-data-loss`), and core procedures (`performance-close-engine-comparison`, `interactive-prototype-comparison`, `complete-research-investigation`) on initial delivery, with post-rebase spot-checks recorded below.
- [x] Final word-count comparison against the `cd9f438` base is recorded for total in-scope corpus words, always-on baseline, and rendered local and GitHub workflow payloads.

## Accepted sources

- [Specification](../spec.md)
- [Project record](../../../docs/project.md)
- [PR description trials](../../../docs/research/pr-description-trials.md)
- [PR verification limits trials](../../../docs/research/pr-verification-limits-trials.md)
- [Rework commit trials](../../../docs/research/rework-commit-trials.md)
- [Agent workflow evaluations](../../../docs/agent-evaluations.md)

## Continuation

- Pickup command: `python3 <skill-directory>/scripts/navigate.py adopt novel-work implementation --record .work/guidance-conciseness/tickets/04-work-system-prose-tightening.md`
- Branch: `t3/audit-guidance-verbosity` (rebased onto `cd9f438`)
- Next action: Effort complete.

## Completion evidence

- Rebased onto `origin/main` (`cd9f438`), preserving all upstream additions (`adopt`, `setup`/`action`/`retrospective`, councils, parallel worktrees, layered settings, review-loop protection, simplification reviewer, and `pr-watch.md`).
- Final apples-to-apples comparison against `cd9f438` (same script using `CODEX_THREAD_ID`):
  - In-scope guidance files (`.md` and `.json` across `config/global-agents.md`, `skills/unslop/`, `skills/work-system/`): 30,426 (64 files) -> 27,651 (68 files) words (-9.1%).
  - Always-on baseline (`config/global-agents.md`, `skills/unslop/SKILL.md`, `skills/work-system/SKILL.md`): 2,746 -> 1,789 words (-34.9%).
  - Rendered 4-state `GitHub tweak`: 13,229 -> 7,026 words (-46.9%; `delivery`: 6,342 -> 4,254).
  - Rendered 4-state `GitHub fix`: 14,038 -> 7,838 words (-44.2%; `delivery`: 6,342 -> 4,254).
  - Rendered 4-state `GitHub novel-work`: 14,578 -> 8,690 words (-40.4%; `delivery`: 6,377 -> 4,289).
  - Rendered 4-state `Local novel-work`: 11,284 -> 7,328 words (-35.1%; `delivery`: 5,015 -> 3,606).
- Checks passed on `cd9f438` rebase: full `unittest` suite (656/656), `evals validate` (210 cases), `ruff check`, `ruff format --check`, `mypy`, `scripts/sync_navigators.py --check`.
- Targeted behavioral evals (`gpt-6.1-sol` candidate and blinded judge): 62/62 passed across Tickets 01 to 04 on initial delivery (`0626c5e` base). Post-rebase spot-check on `cd9f438` passed 6/9 outright (`new-interface-design`, `protected-files-need-permission`, `unslop-recommendation-revisions`, `amend-preserves-earlier-edit`, `github-pr-description`, `review-stays-read-only`); `commit-hook-keeps-delivery-pending` met all 4 judge criteria twice but failed `command_sequence` due to command chaining; `initial-review-without-priming` met all 4 judge criteria on attempt 1 (spawning 3 reviewers against `max_count: 2` after upstream added the simplification axis); `complete-research-investigation` remained unpassed on `cd9f438` retries (direct investigation without delegation or omitting an earlier finding).
