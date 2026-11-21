# Work-system process improvements

## Destination

Adopt items 1 through 7 from the `mattpocock/skills` and `backnotprop/pstack` gap analysis into
`work-system` one at a time, discussing each remaining item before implementing it.

## Current state

Planning item 2. Ticket 01 (forced mutation check for regression tests) is implemented,
validated, reviewed across models, and committed. Items 2 through 7 remain documented in the
planning map for per-item discussion before specifying or implementing them.

## Progress

- [01 Mutation check for regression tests](tickets/01-mutation-check-for-regression-tests.md): complete
- Items 2 through 7: open for discussion in the [planning map](../../docs/planning/process-improvements/map.md#not-yet-specified)

## Frontier

See the [planning map](../../docs/planning/process-improvements/map.md).

## Accepted sources

- [Project record](../../docs/project.md)
- [Planning map](../../docs/planning/process-improvements/map.md)
- [Specification](spec.md)
- [Guide to writing agent evals](../../docs/eval-authoring.md)

## Verification

- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python -m evals validate`: 191 cases valid.
- `uv run --group dev ruff check .`: passed.
- `uv run --group dev python scripts/sync_navigators.py --check`: passed.
- `uv run --group dev python -m unittest tests/test_work_system.py`: 37 tests passed.
- Live cross-family eval (`mutation-check-retroactive-test`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 7/7 mechanical checks passed, 4/4 blinded rubric criteria `met`.

## Out of scope

- Item 8 (competitive parallel bake-off / arena): deferred for a different form later.
- Item 9 (one-shot repository onboarding): deferred as its own future workflow.

## Continuation

- Workflow: `novel-work`, state: `planning`
- Resume command: `python3 /home/whitney-white/.gemini/config/skills/work-system/scripts/navigate.py resume --conversation 15bc0d0e-ccce-497e-8953-c24e373f5ee9`
- Branch: `main`
- Next action: Discuss item 2 (code-level diff tightening and subtract-before-you-add) before specifying and implementing it.
