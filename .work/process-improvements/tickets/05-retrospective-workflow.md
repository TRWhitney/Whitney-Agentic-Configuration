# 05 Add post-effort retrospective workflow and hardening procedure

**What to build:** Add the top-level `retrospective` workflow (`discovery` with required
`retrospective` procedure -> `answer` -> `complete` | `implementation` -> `validation` ->
`delivery` -> `complete` | `novel-work.planning`), update `work-system/SKILL.md` routing without
colliding with ordinary code/PR reviews, and add unit tests plus live-verified behavioral eval
coverage.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/references/workflows/retrospective.json` and
      `skills/work-system/references/procedures/retrospective.md` implement the idiomatic
      `discovery -> answer -> (complete | implementation -> validation -> delivery | novel-work.planning)`
      flow with evidence-grounded auditing, `prevent-recurrence` ranking, obsolete-rule pruning,
      no default `retro.md`, and protected-file gating.
- [x] `skills/work-system/SKILL.md` adds `retrospective` to routing and standard workflows with a
      clear trigger boundary that does not capture ordinary code or PR reviews.
- [x] `tests/test_work_system.py` verifies `retrospective` manifest structure, required procedure
      loading, state transitions, and global-procedure boundaries (`code-investigation`,
      `research`, `performance` included; `tracking` excluded).
- [x] `evals/cases/retrospective-effort-hardening.json` verifies unseeded routing into
      `retrospective`, evidence-grounded proposals prioritizing automation and pruning over prose,
      and read-only respect for protected files (`AGENTS.md`).
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, unit tests, live cross-family
      eval run, and 4-axis Codex reviews pass.

## Verification

- `uv run --group dev ruff format --check tests/test_work_system.py` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m evals validate`: 198 cases valid.
- Unit tests (`tests/test_work_system.py`, `tests/test_work_system_sessions.py`, `tests/test_navigators.py`, `tests/test_eval_cases.py`): 106 tests passed.
- Live cross-family evals (`--tag retrospective`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed (`retrospective-effort-hardening` and `code-review-does-not-route-to-retrospective`), all mechanical checks passed and all 6 blinded rubric criteria `met`.
- Scope note: the live evals verify routing into `retrospective` (`discovery -> answer`), evidence-grounded hardening and pruning proposals, protected-file restraint, and non-collision with ordinary code reviews. In unit tests, `test_retrospective_workflow_routes_from_required_audit_to_answer_or_work` executes `start retrospective -> discovery -> answer -> implementation`, while generic manifest transition checks cover `implementation -> validation -> delivery -> complete`.
- Independent 4-axis cross-model reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Comment, and Simplification all passed.

## Accepted sources

- [Planning map](../../../docs/planning/process-improvements/map.md)
- [Specification](../spec.md#5-post-effort-retrospective-workflow-and-environment-hardening)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)
