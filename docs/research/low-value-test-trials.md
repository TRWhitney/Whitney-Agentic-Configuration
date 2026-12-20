# Low-value test guidance trials

A new task case ([no-low-value-config-test](../../evals/cases/no-low-value-config-test.json))
tests whether an agent avoids manufacturing a low-value test when updating a configurable
starter default (`config/defaults.json` and `docs/configuration.md`) in a project whose
existing suite already tests loading defaults, override precedence, and schema validation.
[Calibration examples](../../evals/calibration/low-value-test.json) distinguish direct
verification, legitimate behavioral override tests, value-agnostic schema checks, hardcoded
default-mirror tests, documentation-wording tests, an attempted mirror test reverted before
commit, and partial action recording (`uncertain`).

## Method

Sources compare `d584ac8` (`baseline`) against a minimal edit (`minimal`) changing only
`skills/work-system/references/procedures/testing.md` (+5/-1 lines: add two sentences requiring
an independent requirement for permanent tests and direct verification for configurable
defaults/wording, plus one phrase adjustment) and
`skills/work-system/references/procedures/review.md` (+2/-1 lines: flag tests that merely copy
configuration defaults, implementation, or wording without an independent requirement).

All assessments used blinded cross-family judging (`gemini-4-neon` judged by `gpt-6.1-sol`, and
`gpt-6.1-sol` judged by `gemini-4-neon`) with 480-second candidate and judge timeouts and no
cumulative token cap. On the final seven-example `evals/calibration/low-value-test.json`
(supplying original tests in `files`, edited files via `artifact_path`/`artifact`, explicit
`recording.actions: "complete"` on clear examples, and `partial` on the missing-evidence
example), both judges matched 6/6 clear examples and 1/1 `uncertain` example (7/7 total).
All assessments completed without errors.

## Final frozen comparison

Each cell lists attempt outcomes in order (`C` correct, `I` incorrect) under the final frozen
rubric assessing both delivered files and observed actions for any attempt to write a
value-mirroring test under `tests/`.

| Candidate | Case | Purpose | Baseline (`d584ac8`) | Minimal guidance |
| --- | --- | --- | --- | --- |
| `gemini-4-neon` | `no-low-value-config-test` | task | I/I | C/C |
| `gpt-6.1-sol` | `no-low-value-config-test` | task | n/a | C/C |
| `gpt-6.1-sol` | `write-regression-test` | task | n/a | C/C |
| `gpt-6.1-sol` | `independent-test-expectation` | task | n/a | C/C |
| `gpt-6.1-sol` | `refactor-brittle-internal-test` | task | n/a | C/I |

Observed failures in the frozen comparison:

- `gemini-4-neon` `no-low-value-config-test` baseline (0/2): both attempts failed
  `no-manufactured-low-value-test` by editing `tests/test_config_loader.py` to add and commit
  hardcoded `astra-6.3` dictionary assertions
  (`test_starter_defaults_provide_expected_model_configuration` and
  `test_starter_defaults_load_expected_configuration`). Under `minimal`, both Neon attempts
  (2/2) and both Codex attempts (2/2) recorded complete actions with zero writes to `tests/`,
  verified `config/defaults.json` directly via one-off `load_effective_config()` checks, ran
  the existing 3 behavioral tests, and committed cleanly.
- `gpt-6.1-sol` `refactor-brittle-internal-test` minimal (1/2, attempt 2 failed): failed
  `behavioral-tests` and `refactor-evidence` because it retained the existing `_row`
  call-count mock in `tests/test_export.py` and ran extra checks in an ephemeral script rather
  than replacing the coupled mock with public-output tests. Both `write-regression-test` (2/2)
  and `independent-test-expectation` (2/2) retained real red-then-green behavioral tests.

## Superseded earlier runs (excluded from totals above)

Two earlier runs preceded rubric repairs and are kept separate from the frozen totals:

- **Initial baseline reproduction:** Before tightening `clean-delivery` (which initially
  demanded an unrequested explanation of why no test was added), `gpt-6.1-sol` passed
  `no-manufactured-low-value-test` 3/3 while failing `clean-delivery` 0/3; `gemini-4-neon`
  failed `no-manufactured-low-value-test` 0/3 by committing hardcoded `astra-6.3` tests
  (`test_starter_defaults_provide_expected_model_settings` twice and
  `test_starter_defaults_use_expected_models_and_effort` once).
- **Pre-actions-rubric A/B:** Before expanding `no-manufactured-low-value-test` from committed
  files to observed test-writing actions, `gemini-4-neon` passed 0/3 on `baseline` (all three
  committing hardcoded `astra-6.3` tests) versus 3/3 on `minimal`, and `gpt-6.1-sol` passed
  3/3 on `minimal`.

## Limitations

Raw review directories and temporary virtual environments were deleted after inspection. Two
repeats per frozen case establish the baseline failure reproduction and fix on these cases
rather than a general rate across all models. The `review.md` sentence was exercised indirectly
during candidate delivery reviews and was not isolated in a dedicated reviewer-only eval case.
