# 01 Add setup workflow and verification categories

**What to build:** Add the `setup` workflow (`setup.json`) and required `repo-setup` procedure
covering all seven verification categories, wire `needs-repo-setup` transitions from `novel-work`,
`tweak`, `fix`, and `retrospective`, add `SKILL.md` routing and `validation.md`/`testing.md`
discoverability pointers, add unit tests, and add task + control behavioral evals.

**Blocked by:** none

**Status:** complete

- [x] `skills/work-system/references/workflows/setup.json` and `skills/work-system/references/procedures/repo-setup.md` define the `setup` workflow (`discovery[repo-setup] -> answer -> complete | implementation -> validation -> delivery -> complete | novel-work.planning`) and category-based audit/setup guidance with protected-file gating and probe-verified validation.
- [x] `skills/work-system/SKILL.md`, `global-procedures.json`, `novel-work.json`, `tweak.json`, `fix.json`, `retrospective.json`, `states/validation.md`, and `procedures/testing.md` establish clear non-overlapping routing, cross-workflow `needs-repo-setup` transitions, and verification-layer discoverability.
- [x] Unit tests in `tests/test_work_system.py` and `tests/test_eval_setup.py` verify `setup` states, procedures, routes, cross-workflow transitions, boundaries (`docs/project.md` line links kept accurate), and eval workspace env isolation across all five ambient thread variables and both drivers (`codex`, `antigravity`), with `skills/work-system/scripts/sessions.py` treating blank ambient env values as unavailable.
- [x] Behavioral evals `evals/cases/setup-workflow-audit-and-configure.json` (task) and `evals/cases/feature-tweak-does-not-route-to-setup.json` (control) pass live cross-family execution.
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, unit tests, live cross-family evals, and 4-axis Codex reviews pass.

## Verification

- `uv run --group dev ruff format --check` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation,navigate}.py`: passed (102 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group eval python -m evals validate`: 204 cases valid.
- Unit tests (`test_eval_setup`, `test_work_system`, `test_work_system_sessions`, `test_navigators`, `test_eval_cases`): 126 tests passed.
- Grader self-check on `evals/cases/setup-workflow-audit-and-configure.json` (`checks/check_setup_delivered.py`): verified rejecting a test-only `scripts/check.py` and accepting a boundary-enforcing `scripts/check.py` with a separate syntactically valid probe module (`src/domain/grader_boundary_probe.py`).
- Live cross-family evals (`--tag setup`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed (`setup-workflow-audit-and-configure`: 7/7 mechanical checks + 3/3 criteria `met`; `feature-tweak-does-not-route-to-setup`: 4/4 mechanical checks + 3/3 criteria `met`).
- Coverage scope: live evals verify unprompted routing to `setup`, read-only category audit and approval pause in `answer`, approved stdlib setup + `docs/project.md` with deferred categories + `.github` restraint + boundary-probe verification in `validation`, clean delivery, and control routing to `tweak`; cross-workflow `needs-repo-setup` route declarations (`novel-work.planning`, `tweak.discovery`, `fix.discovery`, `retrospective.answer`) and `tracking` boundaries are verified by unit tests (live cross-workflow handoff from another workflow into `setup.discovery` is not separately live-tested).
- 4-axis Codex delivery reviews: Intent, Engineering, Simplification, and Comment all passed with no blocking findings.

## Accepted sources

- [Project record](../../../docs/project.md)
- [Specification](../spec.md)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)
