# Work-system process improvements

## Scope

This effort tracks seven agreed improvements drawn from a gap analysis against
`mattpocock/skills` and `backnotprop/pstack`. Each item is discussed with Whitney before its
specification and implementation ticket are finalized:

1. Forced mutation check for doubtful or retroactive regression tests (specified below).
2. Code-level diff tightening and "subtract before you add" (open for discussion).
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
