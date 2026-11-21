# 04 Add global lazy-loaded procedures and code-investigation

**What to build:** Add optional `references/global-procedures.json` support to the shared navigator
(`scripts/navigator_source.py`, synced to `work-system` and `note-system`) and ship a lazy-loaded
`code-investigation` global procedure separating current runtime mechanics ("how") from historical
rationale ("why"), doc-vs-code drift, and pre-change workaround checks across `discovery`,
`planning`, and `implementation`.

**Blocked by:** none

**Status:** complete

- [x] `scripts/navigator_source.py` (synced via `scripts/sync_navigators.py`) supports optional
      `references/global-procedures.json` with `allowed`/`triggered` status validation, mutually
      exclusive `workflows`/`exclude-workflows` and `states`/`exclude-states` filters, duplicate
      detection against state procedures, and seamless merging into `procedures_for` /
      `procedure_for` / `render_state` / `render_procedure` / `render_format`.
- [x] `skills/work-system/references/global-procedures.json` registers `code-investigation`
      (`status: "triggered"`, `exclude-states: ["answer", "validation", "delivery", "subagent-handoff"]`),
      and `skills/work-system/references/procedures/code-investigation.md` defines the how-vs-why,
      unrecorded-rationale, doc-vs-code drift, and pre-change history check rules.
- [x] `tests/test_work_system.py` verifies `global-procedures.json` structure, scope filtering,
      error cases (`required` status, duplicate declaration, invalid mutually exclusive filters),
      and `note-system` compatibility without a global procedures file.
- [x] `evals/cases/discovery-how-vs-why.json` (`question` workflow) and
      `evals/cases/planning-how-vs-why.json` (`novel-work` `planning` state) verify lazy-loaded
      `code-investigation` behavior in both `discovery` and `novel-work` `planning`.
- [x] `ruff`, `mypy`, `sync_navigators --check`, `evals validate`, `tests/test_work_system.py`,
      live cross-family behavioral evals of both new cases, and 4-axis Codex reviews pass.

## Verification

- `uv run --group dev ruff check .` and `ruff format`: passed.
- `uv run --group dev mypy scripts evals tests skills/work-system/scripts/{sessions,compaction,project,navigation}.py`: passed (101 source files).
- `uv run --group dev python scripts/sync_navigators.py --check`: passed (`skills/work-system/scripts/navigation.py` and `skills/note-system/scripts/navigate.py` current).
- `uv run --group dev python -m evals validate`: 196 cases valid.
- Unit tests (`tests/test_work_system.py`, `tests/test_navigators.py`, `tests/test_note_system.py`, `tests/test_eval_setup.py`, `tests/test_eval_cases.py`, `tests/test_deploy.py`): all passed (90 tests re-verified across navigator, work-system, note-system, and eval setup/case suites after the `HistoryCommit` validation and directory-cleanup fixes).
- Live cross-family evals (`--tag code-investigation`, `codex` / `gpt-6.1-sol` candidate judged by `antigravity` / `gemini-4-neon`): exit 0, 2/2 cases passed (`discovery-how-vs-why` and `planning-how-vs-why`), all mechanical checks passed and all 8 blinded rubric criteria `met`.
- Independent 4-axis cross-model reviews (`codex` / `gpt-6.1-sol`): Intent, Comment, Simplification, and bounded Engineering correction review all passed.

## Accepted sources

- [Planning map](../../../docs/planning/process-improvements/map.md)
- [Specification](../spec.md#4-global-lazy-loaded-procedures-and-code-investigation)
- [Guide to writing agent evals](../../../docs/eval-authoring.md)
