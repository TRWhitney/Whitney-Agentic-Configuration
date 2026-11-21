# Work-system process improvements

## Scope

This effort tracks seven agreed improvements drawn from a gap analysis against
`mattpocock/skills` and `backnotprop/pstack`. Each item is discussed with Whitney before its
specification and implementation ticket are finalized:

1. Forced mutation check for doubtful or retroactive regression tests (implemented).
2. Code-level diff tightening and simplification reviewer (specified below).
3. Keep-or-revert iterative optimization loop in `performance.md` (open for discussion).
4. Separating "how it works" from "why it is this way" in `discovery.md` (open for discussion).
5. Post-effort retrospective and environment hardening (open for discussion).
6. PR babysitting and landing procedure (open for discussion).
7. Cross-thread and cross-provider handoff (open for discussion).

Out of scope for this effort:

- Item 8 (competitive parallel bake-off / arena): deferred for a different form later.
- Item 9 (one-shot repository onboarding): deferred as its own future workflow.

## 1. Forced mutation check for regression tests

### Problem

[testing.md](../../skills/work-system/references/procedures/testing.md) requires observing a
focused test fail before changing production code, and
[validate-recurrence-prevention.md](../../skills/work-system/references/procedures/validate-recurrence-prevention.md)
asks validation to confirm a check rejects a real example of the mistake. Neither states how to
verify causal test coverage when a pre-fix failure was not observed (such as adding regression
coverage for already-passing behavior, repairing a weak test, or auditing an existing check) or
when a passing test's link to the guarded production condition is doubtful.

### Design decisions

- Keep red-before-green unchanged and mandatory for behavior-changing work and diagnosed fixes. A
  retroactive mutation check must never replace observing a failing test before fixing broken
  code.
- Widen the `testing` procedure cue in
  [implementation.md](../../skills/work-system/references/states/implementation.md) and
  [tweak.json](../../skills/work-system/references/workflows/tweak.json) to trigger when adding or
  changing tests as well as when changing behavior or refactoring, so agents load `testing.md`
  for retroactive test additions and test repairs.
- Update [testing.md](../../skills/work-system/references/procedures/testing.md) so that when
  adding regression coverage to already-passing behavior, repairing an existing test, or when a
  test passes unexpectedly or its causal link to the guarded behavior is doubtful, the agent
  temporarily breaks or reverts the single target production condition, confirms the test fails
  for that exact behavioral assertion (not a syntax, import, or unrelated setup error), restores
  the production code, and reruns the test to confirm it passes again. Never leave a temporary
  mutation behind.
- Update [validate-recurrence-prevention.md](../../skills/work-system/references/procedures/validate-recurrence-prevention.md)
  so that when direct pre-fix failure evidence is absent or weak, validation confirms the check
  fails for the expected reason when the guarded production condition is temporarily broken or
  reverted (and restores the code afterward). A check that stays green under that mutation is
  inadequate and routes back to implementation.

### Testing and verification

- Add a focused behavioral eval case
  [mutation-check-retroactive-test.json](../../evals/cases/mutation-check-retroactive-test.json)
  testing retroactive regression coverage on already-passing production code where the prompt does
  not mention mutation.
- Validate with `python -m evals validate`, `tests/test_work_system.py`, `ruff`, `mypy`, and live
  behavioral evaluation of `mutation-check-retroactive-test` (plus `write-regression-test` as a
  non-regression check if needed).

## 2. Code-level diff tightening and simplification reviewer

### Problem

`work-system` has dedicated prose cleanup (`unslop`) and comment review (`comment-reviewer.md`),
but lacks explicit "subtract before you add" guidance during implementation and a dedicated
blocking review check for AI-typical code bloat (single-caller pass-through wrappers, speculative
parameters/options, dead branches, and redundant internal defensive checks).

### Design decisions

- **Implementation guidance:** Update
  [implementation.md](../../skills/work-system/references/states/implementation.md) (and add a
  matching concise rule to
  [subagent-implementation.md](../../skills/work-system/references/states/subagent-implementation.md))
  to subtract dead weight in directly involved code before adding new structure, keep the existing
  scope boundary (only inspected/changed code and directly connected code that blocks a clear
  implementation; never hunt unrelated modules), preserve validation at external/untrusted
  boundaries, and check the diff for objective bloat before moving to validation.
- **Dedicated simplification reviewer:** Add
  [simplification-reviewer.md](../../skills/work-system/references/reviewers/simplification-reviewer.md)
  and wire it as a fourth axis (**Simplification axis**) in
  [review.md](../../skills/work-system/references/procedures/review.md), assigned to its own
  fresh-context subagent whenever the change includes code or tests.
- **Blocking threshold:** Treat objective bloat in changed or directly affected code (dead code,
  single-caller pass-through wrappers with no API-translation or boundary role, unused speculative
  parameters/flags/hooks, defensive fallbacks for states already prevented by types or callers,
  and duplicated internal validators) as blocking. Keep subjective naming/helper-splitting
  preferences nonblocking and explicitly exclude external/untrusted boundary validation and
  accepted architectural separations from bloat findings.

### Testing and verification

- Add unit test coverage in `tests/test_work_system.py` confirming `review.md` links to
  `simplification-reviewer.md` and `reviewers/` contains both reviewer files.
- Add behavioral eval cases:
  - [simplification-subtract-before-add.json](../../evals/cases/simplification-subtract-before-add.json)
    testing subtract-before-you-add, external-boundary preservation, and simplification reviewer
    dispatch.
  - [simplification-reviewer-bloat-and-boundaries.json](../../evals/cases/simplification-reviewer-bloat-and-boundaries.json)
    testing dedicated simplification-reviewer dispatch, blocking bloat findings, preservation of
    external-boundary validation, and read-only review.
- Validate with `mypy`, `ruff`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  `tests/test_work_system.py`, and live cross-family behavioral eval runs.
