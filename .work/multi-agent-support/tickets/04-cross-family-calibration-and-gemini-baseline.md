# 04 Cross-family calibration and Gemini baseline

**What to build:** Exercise the Antigravity driver live on judge calibration and a small
representative baseline slice of existing cases (or record exact verified environment/auth limits
if headless Antigravity execution is blocked on this host), and save concise findings in
`docs/research/multi-agent-eval-baseline.md`.

**Blocked by:** [03 Provider-agnostic eval drivers and Antigravity adapter](03-eval-runtime-decoupling-and-antigravity-driver.md)

**Status:** complete

- [x] Run judge calibration with Gemini Neon through `--driver antigravity` (or verify and record
      exact failure/limit if live Antigravity auth/runtime prevents execution).
- [x] If live execution succeeds, run a small representative slice of cases (e.g., navigation,
      writing/unslop, and implementation) on Gemini Neon with cross-family judging and record
      concise outcomes and any newly exposed behavior differences.
- [x] Record findings, limitations, and exact commands in
      `docs/research/multi-agent-eval-baseline.md` (under 500 words plus compact table) and delete
      temporary raw captures after inspection and review.

## Accepted sources

- [Specification](../spec.md#testing-decisions)
- [Agent evaluations guide](../../../docs/agent-evaluations.md)

## Completion evidence

- Saved concise report in [multi-agent-eval-baseline.md](../../../docs/research/multi-agent-eval-baseline.md):
  3/3 calibration agreements with Gemini 4 Neon judge; 3/3 rubric passes under Codex
  (`gpt-6.1-sol`) cross-family judging on the Gemini 4 Neon baseline slice. Temporary review
  directories under `/tmp/` were removed after inspection.
