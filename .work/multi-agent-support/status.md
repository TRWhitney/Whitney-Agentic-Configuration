# Multi-agent support across Codex, Claude, and Gemini

## Destination

The configuration, deployment tool, skills, workflow navigator, and evaluation suite work
regardless of which agents a user has installed across Codex, Claude Code, and Gemini
(Gemini CLI and Antigravity), without requiring Codex when running another agent.

## Current state

Delivered. All five tickets are implemented, validated, and passed independent cross-model
intent, engineering, and comment reviews on Codex (`gpt-6.1-sol`). Global installation
(`scripts/deploy.py` without `--dry-run`) has not been run against live user homes.

## Progress

- [01 Multi-agent deployment and navigator state](tickets/01-deploy-and-navigator-multi-agent.md): complete
- [02 Agent-agnostic instructions and project docs](tickets/02-agent-agnostic-instructions.md): complete
- [03 Provider-agnostic eval drivers and Antigravity adapter](tickets/03-eval-runtime-decoupling-and-antigravity-driver.md): complete
- [04 Cross-family calibration and Gemini baseline](tickets/04-cross-family-calibration-and-gemini-baseline.md): complete
- [05 Cross-model review and harness-aware GitHub tracking](tickets/05-cross-model-review-and-github-tools.md): complete

## Accepted sources

- [Project record](../../docs/project.md)
- [Specification](spec.md)
- [Deployment documentation](../../docs/deployment.md)
- [Agent evaluations guide](../../docs/agent-evaluations.md)
- [Multi-agent evaluation baseline](../../docs/research/multi-agent-eval-baseline.md)
- [Commit procedure](../../skills/work-system/references/procedures/commit.md)

## Verification

- `uv run --group dev ruff check .`: passed.
- `uv run --group dev ruff format --check` on changed Python files: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m evals validate`: 190 cases valid.
- `uv run python scripts/deploy.py --dry-run`: updates all four targets and removes obsolete managed `~/.gemini/AGENTS.md`.
- Focused and regression tests: 16 tests (`test_eval_antigravity`, `test_eval_drivers`) passed after adding deadline-aware non-blocking stdin writes and escaped-descendant timeout regressions; `test_deploy` (42 tests), `test_work_system_sessions` and `test_work_system_compaction` (50 tests), and 53 eval regression tests (`test_eval_cli`, `test_eval_setup`, `test_eval_assessment`, `test_eval_gui`, `test_eval_unslop`) passed.
- Live evals: 3/3 clear agreements on `evals/calibration/ticket-readiness.json` with `antigravity` / `gemini-4-neon`; 3-case Gemini 4 Neon baseline judged by `codex` / `gpt-6.1-sol` and a post-fix runtime-verified-isolation smoke run on `seeded-wayfinding-recovery` (`isolation_status: verified`, 4/4 mechanical checks passing) recorded in [multi-agent-eval-baseline.md](../../docs/research/multi-agent-eval-baseline.md). Temporary `/tmp/` outputs deleted after inspection.

## Continuation

- Workflow: `novel-work`, state: `complete`
- Branch: `main`
- Next action: Run `uv run python scripts/deploy.py` against live user homes when ready to apply the updated global instructions and remove obsolete `~/.gemini/AGENTS.md`.
