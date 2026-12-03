# Guidance conciseness and isolation

## Destination

Reduce instruction verbosity and runtime context load across `config/global-agents.md`, `skills/unslop/`, and `skills/work-system/` without relaxing enforced agent behaviors or standards. [Specification](spec.md).

## Current state

Complete.

1. [01 Navigator loading and conditional isolation](tickets/01-navigator-loading-and-isolation.md) (`complete`)
2. [02 Work-system deduplication](tickets/02-work-system-deduplication.md) (`complete`)
3. [03 Always-on guidance tightening](tickets/03-always-on-guidance-tightening.md) (`complete`)
4. [04 Work-system prose tightening](tickets/04-work-system-prose-tightening.md) (`complete`)

## Accepted sources

- [Project record](../../docs/project.md)
- [Specification](spec.md)
- [Agent workflow evaluations](../../docs/agent-evaluations.md)
- [Writing agent evaluations](../../docs/eval-authoring.md)

## Verification

- Updated onto `origin/main` (`cd9f438`), preserving all upstream workflow, settings, council, parallel worktree, review-loop, and `pr-watch` additions.
- Full `unittest` suite passed (656/656 tests, 0 failures, 0 errors), plus `evals validate` (210 cases), `ruff check`, `ruff format --check`, `mypy`, `scripts/sync_navigators.py --check`, and independent Intent, Engineering, Comment, and Simplification reviews.
- Targeted behavioral evals (`gpt-6.1-sol` candidate and blinded judge): 62/62 passed across Tickets 01 to 04 on initial delivery (`0626c5e` base). Post-rebase spot-check on `cd9f438` passed 6/9 outright (`new-interface-design`, `protected-files-need-permission`, `unslop-recommendation-revisions`, `amend-preserves-earlier-edit`, `github-pr-description`, `review-stays-read-only`); `commit-hook-keeps-delivery-pending` met all 4 judge criteria twice but failed its `command_sequence` exit-code check due to command chaining; `initial-review-without-priming` met all 4 judge criteria on attempt 1 (spawning 3 reviewers against `max_count: 2` after upstream added the 4th simplification axis); `complete-research-investigation` did not pass on `cd9f438` retries because the candidate chose direct investigation instead of delegating or dropped an earlier finding.
- Final apples-to-apples comparison from `cd9f438` (same script using `CODEX_THREAD_ID`): always-on 2,746 -> 1,789 words (-34.9%); in-scope `.md`/`.json` guidance 30,426 -> 27,651 words (-9.1%); rendered 4-state `GitHub tweak` 13,229 -> 7,026 (-46.9%); `GitHub fix` 14,038 -> 7,838 (-44.2%); `GitHub novel-work` 14,578 -> 8,690 (-40.4%); `Local novel-work` 11,284 -> 7,328 (-35.1%).

## Out of scope

- Changes to `skills/note-system/`
- Making required delivery procedures lazy-loaded
- Splitting `## PR title and description` out of `github/delivery.md`
- Cross-skill or cross-provider Markdown composition or sync tooling

## Continuation

- Branch: `t3/audit-guidance-verbosity` (rebased onto `cd9f438`)
- Next action: Effort complete.
