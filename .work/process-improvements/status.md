# Work-system process improvements

## Destination

Adopt items 1 through 7 from the `mattpocock/skills` and `backnotprop/pstack` gap analysis into
`work-system` one at a time, discussing each remaining item before implementing it.

## Current state

Tickets 01, 02, and 03 are complete and committed. Items 4 through 7 remain documented in the
planning map for per-item discussion before specifying or implementing them.

## Progress

- [01 Mutation check for regression tests](tickets/01-mutation-check-for-regression-tests.md): complete
- [02 Code-level diff tightening and simplification reviewer](tickets/02-code-diff-tightening-and-simplification-reviewer.md): complete
- [03 Keep-or-revert iterative optimization loop](tickets/03-iterative-keep-or-revert-optimization.md): complete
- Items 4 through 7: open for discussion in the [planning map](../../docs/planning/process-improvements/map.md#not-yet-specified)

## Frontier

See the [planning map](../../docs/planning/process-improvements/map.md).

## Accepted sources

- [Project record](../../docs/project.md)
- [Planning map](../../docs/planning/process-improvements/map.md)
- [Specification](spec.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev ruff check .`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m evals validate`: 194 cases valid.
- `uv run --group dev python -m unittest tests/test_work_system.py`: 37 tests passed.
- Grader check matrix (`checks/check_matcher.py` against 13 fixture variants): 4/4 positive variants passed (including the live run's final `src/matcher.py`), 9/9 negative variants rejected as expected.
- Live cross-family eval (`performance-iterative-keep-or-revert`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 6/6 mechanical checks passed, 4/4 blinded rubric criteria `met`.
- Independent 4-axis cross-model reviews (`codex` / `gpt-6.1-sol`): Intent, Engineering, Comment, and Simplification all passed.

## Out of scope

- Item 8 (competitive parallel bake-off / arena): deferred for a different form later.
- Item 9 (one-shot repository onboarding): deferred as its own future workflow.

## Continuation

- Workflow: `novel-work`, state: `planning`
- Resume command: `python3 /home/whitney-white/.gemini/config/skills/work-system/scripts/navigate.py resume --conversation 15bc0d0e-ccce-497e-8953-c24e373f5ee9`
- Branch: `main`
- Next action: Discuss item 4 (`discovery.md` how-vs-why guidance) with Whitney before specifying and implementing it.
