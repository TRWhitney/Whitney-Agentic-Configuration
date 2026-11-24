# 01 Single-ticket delivery exit and per-ticket records

**What to build:** Add scope-driven single-ticket completion (`assigned-ticket-delivered` ->
`complete`) to `novel-work.delivery`, separate shared effort summary records from per-ticket
`Continuation` and `Completion evidence` in both `local` and `github` trackers (including
committing and merging local plans before opening parallel worktree threads and refreshing
`status.md` when tickets merge or close), clarify single-ticket `adopt` pickup in `SKILL.md`, and
verify with unit tests and a live single-ticket behavioral eval.

**Blocked by:** none

**Status:** complete

- [x] `novel-work.json` adds `"assigned-ticket-delivered": "complete"` to `delivery.transitions` while keeping `"ticket-delivered": "implementation"` and `"effort-delivered": "complete"`.
- [x] `states/delivery.md` defines when to choose `assigned-ticket-delivered` (assigned one ticket or bounded subset now delivered) vs. `ticket-delivered` (more assigned tickets remain) vs. `effort-delivered` (all effort work is complete), staying tracker-neutral.
- [x] `providers/local/record.md` and `providers/local/planning-artifacts.md` keep `status.md` as the effort-level summary (refreshed on the base branch after planning, after ticket branches merge, and on effort completion), require committing and merging the accepted local plan before opening parallel worktree threads, and place per-ticket `Continuation` (including portable `adopt` command targeting the ticket file) and `Completion evidence` on each ticket file without modifying `status.md` on ticket branches.
- [x] `providers/github/record.md` and `providers/github/planning-artifacts.md` keep the parent issue for effort-level specification/status/planning continuation and place per-ticket `Continuation` (portable `adopt` command targeting the sub-issue URL, branch, PR, commits, next action) and `Completion evidence` on each implementation sub-issue.
- [x] `SKILL.md` and `docs/deployment.md` explicitly recognize adopting a specific ticket file or sub-issue alongside effort records, with no tracker-specific leakage when `local` is selected.
- [x] Unit tests cover the new `assigned-ticket-delivered` route, adopting a local ticket file through delivery completion across parallel threads, and provider isolation (`test_unselected_provider_is_not_read_or_advertised`).
- [x] Live cross-family behavioral eval `evals/cases/single-ticket-worktree-delivery.json` verifies adopting and delivering one ticket from a multi-ticket local effort on a ticket branch without editing `status.md` or starting sibling tickets.

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)

## Continuation

- Pickup command: `python3 <skill-directory>/scripts/navigate.py adopt novel-work implementation --record .work/parallel-worktree-support/tickets/01-single-ticket-delivery-and-per-ticket-records.md`

## Completion evidence

- `uv run --group dev ruff format --check`, `ruff check .`, `mypy`, `scripts/sync_navigators.py --check`, `evals validate` (210 cases): passed.
- Unit tests (`test_work_system`, `test_work_system_sessions`, `test_work_system_compaction`, `test_navigators`, `test_eval_setup`, `test_eval_runner`, `test_eval_cases`): 159 tests passed, including reusable grader regression tests for `checks/check_single_ticket.py` and targeted assertions on GitHub single-issue handoff fields.
- Live cross-family eval (`single-ticket-worktree-delivery`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 5/5 mechanical checks passed (`completed`, `adopt`, absent `start novel-work`, `unchanged` on `status.md` and `02-format-duration.md`, `check_single_ticket.py`), 4/4 blinded rubric criteria `met`.
- Regression live evals (`cross-thread-novel-work-adopt`, `local-tracking`, `commit-completed-work-across-tree`): 3/3 passed (all mechanical checks and blinded rubric criteria `met`).
- Coverage scope: live eval exercises local single-ticket adoption and delivery on a ticket branch; GitHub sub-issue continuation format and single-issue tweak/fix continuation preservation are verified by unit tests (not separately live-tested against the GitHub fixture).
