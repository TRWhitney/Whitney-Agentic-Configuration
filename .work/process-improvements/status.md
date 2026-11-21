# Work-system process improvements

## Destination

Adopt items 1 through 7 from the `mattpocock/skills` and `backnotprop/pstack` gap analysis into
`work-system` one at a time, discussing each remaining item before implementing it.

## Current state

Tickets 01 through 05 are complete and committed. Items 6 and 7 remain documented in the planning
map for per-item discussion before specifying or implementing them.

## Progress

- [01 Mutation check for regression tests](tickets/01-mutation-check-for-regression-tests.md): complete
- [02 Code-level diff tightening and simplification reviewer](tickets/02-code-diff-tightening-and-simplification-reviewer.md): complete
- [03 Keep-or-revert iterative optimization loop](tickets/03-iterative-keep-or-revert-optimization.md): complete
- [04 Global lazy-loaded procedures and code investigation](tickets/04-global-procedures-and-code-investigation.md): complete
- [04b Migrate performance, research, and tracking to global-procedures.json](tickets/04b-migrate-global-procedures.md): complete
- [05 Post-effort retrospective workflow](tickets/05-retrospective-workflow.md): complete
- Items 6 and 7: open for discussion in the [planning map](../../docs/planning/process-improvements/map.md#not-yet-specified)

## Frontier

See the [planning map](../../docs/planning/process-improvements/map.md).

## Accepted sources

- [Project record](../../docs/project.md)
- [Planning map](../../docs/planning/process-improvements/map.md)
- [Specification](spec.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev ruff format --check tests/test_work_system.py` and `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m evals validate`: 198 cases valid.
- Unit tests (`test_work_system`, `test_work_system_sessions`, `test_navigators`, `test_eval_cases`): 106 tests passed.
- Live cross-family evals (`--tag retrospective`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed (`retrospective-effort-hardening`, `code-review-does-not-route-to-retrospective`), all mechanical checks passed and 6/6 blinded rubric criteria `met`.
- Independent 4-axis cross-model reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Comment, and Simplification all passed.

## Out of scope

- Item 8 (competitive parallel bake-off / arena): deferred for a different form later.
- Item 9 (one-shot repository onboarding): deferred as its own future workflow.

## Continuation

- Workflow: `novel-work`, state: `planning`
- Resume command: `python3 /home/whitney-white/.gemini/config/skills/work-system/scripts/navigate.py resume --conversation 15bc0d0e-ccce-497e-8953-c24e373f5ee9`
- Branch: `main`
- Next action: Discuss item 6 (PR babysitting and landing procedure) with Whitney before specifying and implementing it.
