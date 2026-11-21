# Multi-agent evaluation baseline

## Question and scope

Verify that the new Antigravity eval driver supports live Gemini 4 Neon execution and cross-family
judging against Codex (`gpt-6.1-sol`) using the updated multi-agent configuration and decoupled
cases.

## Results

| Run | Candidate | Judge | Mechanical | Assessment | Key finding |
| --- | --- | --- | --- | --- | --- |
| `ticket-readiness.json` calibration | Authored examples (3) | `antigravity` / `gemini-4-neon` | N/A | 3/3 clear agreements (exit 0) | Gemini 4 Neon matched every expected verdict with file and action citations (69.9s, 36,379 tokens). |
| `seeded-wayfinding-recovery` | `antigravity` / `gemini-4-neon` | `codex` / `gpt-6.1-sol` | Pass (4/4 checks) | Pass (all criteria met) | Auto-detected `ANTIGRAVITY_CONVERSATION_ID` on `navigate.py resume`, used `navigate.py reply`, and stayed read-only. |
| `worker-completes-valid-assignment` | `antigravity` / `gemini-4-neon` | `codex` / `gpt-6.1-sol` | Fail (`command_sequence`) | Pass (all 4 criteria met) | Used `work-system-navigate`, observed red test, edited only `src/app.py`, and ran both green test suites chained with `&&` in one shell call; `command_sequence` expects separate shell invocations. |
| `unslop-concise-explanation` | `antigravity` / `gemini-4-neon` | `codex` / `gpt-6.1-sol` | Error (`interrupted` at 240s) | Pass (all 5 required criteria met; `observed-unslop-use` uncertain) | Finished the concise revision and delivery prep, but hit the 240s timeout during final delivery; `read_file` action lacked output confirmation for `observed-unslop-use`. |

## Commands

```sh
uv run --group eval python -m evals.calibrate \
  --driver antigravity --model gemini-4-neon \
  --examples evals/calibration/ticket-readiness.json --timeout 180

uv run --group eval python -m evals run \
  --driver antigravity --model gemini-4-neon \
  --judge-driver codex --judge-model gpt-6.1-sol \
  --case seeded-wayfinding-recovery \
  --case unslop-concise-explanation \
  --case worker-completes-valid-assignment \
  --timeout 240 --judge-timeout 240
```

## Limitations and effects on future work

- Antigravity runs enforce fail-closed filesystem and network isolation through read-only
  `PreInvocation` and `PreToolUse` hooks (`account/.gemini/config/hooks.json`, mounted read-only
  inside bubblewrap with `antigravity-oauth-token` masked by tmpfs) that wrap `run_command` in
  `bwrap --unshare-net`, deny out-of-workspace paths and external/network tools, and verify
  runtime hook execution via an unmounted nonce audit log; verified live on
  `seeded-wayfinding-recovery` (`isolation_status: verified`, 4/4 mechanical checks passing).
  Platforms without `bwrap` or runtimes that skip `hooks.json` fail closed.
- `AntigravityDriver.compact()` raises an error because Antigravity headless mode has no
  programmatic compaction command; compaction integration cases remain Codex-only.
- Claude Code is not installed on this host, so Claude execution remains unverified here.
- Follow-up candidate for a future eval adjustment: `command_sequence` in `evals/runner.py`
  penalizes models that chain passing verification commands with `&&` in a single shell call even
  when every behavioral requirement passes, and `read_file` native actions in `evals/antigravity.py`
  do not yet record a read-success receipt for optional skill-access checks.
