# 02 Default parallel-safe planning and worktree repo setup

**What to build:** Build parallel-safe ticket decomposition directly into default `novel-work`
planning (early shared-contract ticket, serializing heavy overlapping edits with `Blocked by`, and
including a portable `adopt` pickup command on every implementation ticket) and add a worktree and
parallel execution readiness category to `procedures/repo-setup.md`, verified with unit tests and
isolation checks.

**Blocked by:** [01 Single-ticket delivery exit and per-ticket records](01-single-ticket-delivery-and-per-ticket-records.md)

**Status:** complete

- [x] `states/planning.md` and `formats/planning-artifacts.md` include concise default rules to isolate shared types, schemas, or interfaces in an early foundation ticket when downstream tickets depend on them, serialize tickets that heavily modify the same core area using `Blocked by`, and attach a portable `adopt` pickup command to every implementation ticket.
- [x] `providers/local/planning-artifacts.md` and `providers/github/planning-artifacts.md` match those ticket defaults cleanly without adding extra procedures or bloating non-planning states.
- [x] `procedures/repo-setup.md` evaluates worktree and parallel execution readiness (automatic fresh-worktree bootstrap such as fast lockfile install, untracked config handling, and worktree setup script recommendation, plus isolated or dynamic ports, temp directories, and local databases for concurrent test and server runs).
- [x] All shared guidance stays tracker-neutral and passes `tests/test_work_system.py` isolation and allowlist tests (`ruff`, `mypy`, `sync_navigators --check`, `evals validate`).

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)

## Continuation

- Pickup command: `python3 <skill-directory>/scripts/navigate.py adopt novel-work implementation --record .work/parallel-worktree-support/tickets/02-parallel-safe-planning-and-repo-setup.md`

## Completion evidence

- `uv run --group dev ruff format --check`, `ruff check .`, `mypy`, `scripts/sync_navigators.py --check`, `evals validate` (210 cases): passed.
- Unit tests (`test_work_system` including `test_parallel_worktree_guidance_is_scoped_and_tracker_neutral`, `test_unselected_provider_is_not_read_or_advertised`, and `test_prototype_and_testing_are_isolated`): passed.
- Coverage scope: planning decomposition defaults, per-ticket `Continuation` formats across both providers, `repo-setup.md` worktree readiness category, and non-delivery isolation are verified by unit tests (no separate live planning/setup behavioral eval added for these prose additions).
