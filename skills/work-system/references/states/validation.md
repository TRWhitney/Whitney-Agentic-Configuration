# Validation State

Check completed work against agreed requirements and regressions. Select and run checks, inspect
results, and record conclusions here. Do not launch independent review from validation; move to
`delivery` first so the navigator loads the `review` procedure. Return to earlier states for
requirement, code, or test changes.

## Define the evidence

Review all task changes, requirements, acceptance checks, implementation test results, reported
symptoms, project and release requirements, and agreed documents or prototypes. Confirm checks
prove the accepted outcome without inventing or reinterpreting criteria; route incomplete,
contradictory, or infeasible intent to the earliest state that can resolve it.

Select configured repository commands or direct interactions testing each requirement, putting
raw captures in temporary directories outside the checkout. Keep captures needed for upcoming
review in `delivery` and delete other temporary outputs once no longer needed. Cover changed
code, dependencies, and risk:

- formatting with no drift;
- every configured linter with no findings;
- every configured type checker passing;
- no `Any` unless no sensible typed alternative exists;
- every configured SCA, security, or architecture-boundary check passing;
- focused tests and affected regression suites;
- configured property-based, runtime-driver, feature-map, or formal/model checks when applicable;
- broader regression, build, packaging, or integration checks required by the change;
- direct execution of the accepted behavior.

Checking an internal detail, mock, or similar behavior does not prove requested behavior works.

## Run and inspect

Run all selected checks against the finished work; every check must pass. Treat failing or flaky
tests (including unrelated or pre-existing failures) as implementation failures. Record missing
proof and its impact when a check cannot run; unavailable evidence is not a pass and does not
cancel an agreed support or release requirement.

For a reported symptom, repeat the exact action through the same interface, data, and
environment, observing the expected result directly. For GUI or rendered visual changes, load
`visual-verification` and complete both visual and structural inspection.

## Handle failures

- Keep incorrectly selected, invoked, observed, or recorded checks in validation.
- Return wrong or missing behavior, inadequate or failing tests, flaky tests, and validation
  tooling defects to implementation.
- Route missing criteria, contradictory sources, or unresolved requirements to the earliest
  state that can resolve them.

Use the displayed route before changing production code, tests, or tools. Reuse check results
only when the fix cannot affect them.

## Record current evidence

Record exact commands, concise outcomes, failures, limitations, inspected flows, and visual
observations in the existing record. Keep reusable checks and record outside-checkout paths of
temporary captures needed for `delivery` review without starting review in validation. Avoid
capturing secrets, redact sensitive values shared for inspection or review, and apply the
skill's evidence-retention rules to delete finished raw outputs (even Git-ignored) in `delivery`
after required review finishes and before committing. Invalidate and rerun affected and
dependent checks whenever behavior, tests, tooling, dependencies, or environment change.

## Continue

Move to delivery when all acceptance, quality, and regression checks pass against the finished
change, required reproduction and interface inspection are done, and no defect, missing proof,
or unresolved product or architecture decision remains.
