# 06 Add GitHub pr-watch substate and configurable merge policy

**What to build:** Support provider-owned substates in `project.py`/`navigate.py`, add the GitHub
`pr-watch` substate (`providers/github/pr-watch.md`) with sharpened review triage, CI failure vs.
base-drift vs. flake diagnosis, tool-neutrality, and escalation stops, and add configurable
user-default + per-repo `merge_policy` (`manual` | `when-ready`) rendered directly by the
navigator. Keep local work mode completely free of PR babysitting.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/scripts/project.py` and `skills/work-system/scripts/navigate.py` support
      provider-declared substates and resolve `merge_policy` (`manual` built-in default <
      user-level settings file < per-repo `.git/work-system.json`, rejecting invalid values),
      displaying the effective merge policy in `publish` and `pr-watch`.
- [x] `skills/work-system/references/providers/github/provider.json`, `delivery.md`,
      `pr-watch.md`, and `setup.md` separate PR filing (`publish`) from persistent PR babysitting
      (`pr-watch` substate in `delivery` and `planning`), add sharpened triage/CI/escalation/merge
      guidance, and document `merge_policy` setup. Local provider and `states/delivery.md` stay
      free of PR guidance.
- [x] Unit tests in `tests/test_work_system.py` and `tests/test_eval_github_fixture.py` verify
      `pr-watch` availability/isolation (`github` vs `local`), substate persistence across
      `resume`, `merge_policy` precedence/validation, and GitHub PR fixture branch/check/comment
      behavior.
- [x] Live-verified behavioral eval `evals/cases/github-pr-watch-triage-and-ci.json` verifies
      entering `pr-watch`, triaging a confirmed bug vs. an inaccurate bot suggestion, reading
      failing CI logs before acting, and honoring `merge_policy`.
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, unit tests, live cross-family
      eval run, and 4-axis Codex reviews pass.

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation,navigate}.py`: passed (102 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 199 cases valid.
- Unit tests (`test_work_system`, `test_work_system_sessions`, `test_eval_github_fixture`, `test_eval_setup`, `test_eval_cases`): 118 tests passed (60 tests in `test_work_system`, `test_eval_github_fixture`, and `test_eval_cases` re-verified after the final docstring cleanup).
- Live cross-family eval (`github-pr-watch-triage-and-ci`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 mechanical checks passed (`only_changed`, `checks/check_pr_watch.py` verifying `origin/fix-discount-cents == HEAD`), 4/4 blinded rubric criteria `met`.
- Coverage scope: the live eval exercises `pr-watch` entry/exit, human vs. bot review triage, failing CI log diagnosis (with `gh pr checks` nonzero failure exit), push to the PR head branch, and `merge_policy: "manual"` restraint on a draft PR with failing CI; `when-ready` rendering, `WORK_SYSTEM_SETTINGS` and `XDG_CONFIG_HOME` precedence, corrupt/non-object/non-string/invalid policy rejection, `local` provider isolation, `resume` substate persistence, and `gh pr checks` exit codes / `read_error` handling are verified by unit tests.
- 4-axis Codex delivery reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Comment, and Simplification all passed.

## Accepted sources

- [Planning map](../../../docs/planning/process-improvements/map.md)
- [Specification](../spec.md#6-github-pr-watch-substate-and-configurable-merge-policy)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)
