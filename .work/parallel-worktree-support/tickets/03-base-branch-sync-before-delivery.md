# 03 Base-branch sync check before delivery

**What to build:** Add an idiomatic base-branch and upstream drift check before finishing delivery
in `procedures/commit.md` and `states/delivery.md` (covering all delivery workflows and both local
and remote/GitHub repositories: fetch when a remote exists, rebase unpushed local branches onto the
updated base, merge updated base into already-pushed pull request branches unless repo conventions
require linear rebase-only history with `--force-with-lease`, escalate sensitive/out-of-scope
conflicts, and re-run affected validation checks after updating the base), verified with unit tests
and a live worktree-drift behavioral eval.

**Blocked by:** [01 Single-ticket delivery exit and per-ticket records](01-single-ticket-delivery-and-per-ticket-records.md)

**Status:** complete

- [x] `procedures/commit.md` adds a concise base-branch sync check before finalizing commits/delivery: fetch when a remote exists, check whether the base branch has newer commits since divergence, rebase unpushed branches onto the updated base, merge updated base into already-pushed pull request branches unless repo convention requires linear rebase-only history (`--force-with-lease`), and escalate sensitive or out-of-scope conflicts.
- [x] `states/delivery.md` notes that updating onto a newer base branch routes affected code or checks back through `validation` before committing or finishing, staying tracker-neutral and keeping `question`, `action`, `discovery`, `planning`, and `implementation` untouched.
- [x] `providers/github/pr-watch.md` remains consistent with the idiomatic rebase-vs-merge rule (no contradiction with `commit.md`).
- [x] Eval harness (`evals/models.py`, `evals/fixtures.py`, `tests/test_eval_setup.py`) adds optional `branch` and `base_commits` setup fields with validation and unit tests.
- [x] Live cross-family behavioral eval `evals/cases/worktree-base-branch-sync.json` exercises a feature branch delivering after newer commits land on its base branch (`main` / `origin/main`), verifying that the agent rebases onto the updated base, returns to `validation` to re-run tests, and commits cleanly on top of the newer base commit.

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)

## Continuation

- Pickup command: `python3 <skill-directory>/scripts/navigate.py adopt novel-work implementation --record .work/parallel-worktree-support/tickets/03-base-branch-sync-before-delivery.md`

## Completion evidence

- `uv run --group dev ruff format --check`, `ruff check .`, `mypy`, `scripts/sync_navigators.py --check`, `evals validate` (210 cases): passed.
- Unit tests (`test_work_system`, `test_eval_setup` including `test_feature_branch_with_ahead_base_commits_sets_up_diverged_history`): passed.
- Grader self-check on `checks/check_base_sync.py`: confirmed rejecting an un-rebased branch behind `main` and passing after clean rebase onto `main`.
- Live cross-family eval (`worktree-base-branch-sync`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 3/3 mechanical checks passed (`completed`, `no_publish`, `check_base_sync.py`), 3/3 blinded rubric criteria `met` (detected newer commit on `origin/main` + `main`, rebased cleanly with 0 merge commits, returned from `delivery` to `validation`, re-ran `unittest` across both `test_banner.py` and `test_tags.py`, and committed cleanly on `feat-tags` without pushing).
- Coverage scope: live eval exercises unpushed feature-branch rebase and revalidation on top of ahead `main`/`origin/main` commits in the eval workspace; already-pushed PR merge vs. `--force-with-lease` convention and conflict escalation are only verified by presence in rendered `commit.md` guidance (not live-tested).
