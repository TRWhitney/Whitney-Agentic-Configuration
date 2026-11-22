# Work-system process improvements

## Destination

Adopt the selected high-value engineering practices from `mattpocock/skills` and
`backnotprop/pstack` into `work-system` while keeping instructions lean, state-bounded, and backed
by behavioral evals. Discuss each item before implementing it.

## Notes

[Work record](../../../.work/process-improvements/status.md) and
[specification](../../../.work/process-improvements/spec.md).

## Decisions so far

- [Scope and sequencing](../../../.work/process-improvements/spec.md#scope): Adopt items 1 through
  7 sequentially, discussing each remaining item before implementing it, and start with item 1.
- [Mutation check for regression tests](../../../.work/process-improvements/spec.md#1-forced-mutation-check-for-regression-tests):
  Add temporary mutation verification to `testing.md` and `validate-recurrence-prevention.md`
  without weakening red-before-green for behavior-changing work.
- [Code-level diff tightening and simplification reviewer](../../../.work/process-improvements/spec.md#2-code-level-diff-tightening-and-simplification-reviewer):
  Add "subtract before you add" and pre-validation diff tightening to implementation guidance
  (preserving the existing scope boundary and external-boundary validation) and add a dedicated
  blocking simplification reviewer axis to `review.md`.
- [Keep-or-revert iterative optimization loop](../../../.work/process-improvements/spec.md#3-keep-or-revert-iterative-optimization-loop-in-performancemd):
  Add frozen-harness, single-hypothesis keep-or-revert discipline, temporary multi-attempt log
  (distilled and deleted before delivery), and explicit stop conditions inside `performance.md`.
- [Global lazy-loaded procedures and code investigation](../../../.work/process-improvements/spec.md#4-global-lazy-loaded-procedures-and-code-investigation):
  Add a shared `global-procedures.json` registry to the navigator so cross-cutting lazy-loaded
  procedures are declared once and shown in matching states across all workflows, ship
  `code-investigation` separating current runtime mechanics ("how") from historical rationale
  ("why"), doc-vs-code drift, and pre-change workaround checks, and migrate `performance`,
  `research`, and `tracking` into `global-procedures.json`.
- [Post-effort retrospective workflow and environment hardening](../../../.work/process-improvements/spec.md#5-post-effort-retrospective-workflow-and-environment-hardening):
  Add a dedicated `retrospective` workflow (`discovery` with required `retrospective` procedure ->
  `answer` -> `complete` | `implementation` -> `validation` -> `delivery` -> `complete` |
  `novel-work.planning`) that audits observed effort friction, prefers structural/automated
  hardening over prose, proposes pruning obsolete rules/docs, respects protected files, and waits
  for user approval before editing.
- [GitHub PR-watch substate and configurable merge policy](../../../.work/process-improvements/spec.md#6-github-pr-watch-substate-and-configurable-merge-policy):
  Keep PR babysitting scoped to the GitHub provider (zero leakage into local work mode) by making
  `pr-watch` a GitHub-provider substate of `delivery` and `planning` with sharpened review triage,
  CI failure vs. base-drift vs. flake diagnosis, tool-neutrality, escalation stops, and a
  configurable `merge_policy` (`manual` default vs. `when-ready`, configurable per user and per
  repository, always overridden by explicit user merge permission).

- [Cross-thread mid-workflow pickup and T3 Code shared state](../../../.work/process-improvements/spec.md#7-cross-thread-mid-workflow-pickup-and-t3-code-shared-state):
  Skip adding a separate `handoff` procedure for lightweight workflows (`novel-work` work records
  and tickets already carry handoff context). Add `navigate.py adopt` so any fresh thread or agent
  can bind directly into an existing effort's recorded workflow, state, substate, and work record,
  make `Continuation` commands in work records portable (no hardcoded provider home or old
  `--conversation` ID), and prioritize `T3CODE_THREAD_ID` with a shared XDG state directory so
  switching providers inside the same T3 Code thread auto-resumes.

## Not yet specified

None; all agreed items 1 through 7 are specified.

## Out of scope

- Competitive parallel design or implementation bake-off / arena (item 8): Deferred; Whitney wants
  this in a different form later.
- One-shot repository onboarding (item 9): Deferred; Whitney wants this as its own workflow later
  on the back burner.
- Upstream `pstack` standalone skill sprawl, principle-citation narration, autonomous overnight
  loops, formal-verification skills, and `mattpocock/skills` `/ask-matt` or fixed label taxonomies.
