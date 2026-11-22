# Work-system process improvements

## Scope

This effort tracks seven agreed improvements drawn from a gap analysis against
`mattpocock/skills` and `backnotprop/pstack`. Each item is discussed with Whitney before its
specification and implementation ticket are finalized:

1. Forced mutation check for doubtful or retroactive regression tests (implemented).
2. Code-level diff tightening and simplification reviewer (implemented).
3. Keep-or-revert iterative optimization loop in `performance.md` (specified below).
4. Separating "how it works" from "why it is this way" in `discovery.md` (open for discussion).
5. Post-effort retrospective and environment hardening (open for discussion).
6. PR babysitting and landing procedure (open for discussion).
7. Cross-thread and cross-provider handoff (open for discussion).

Out of scope for this effort:

- Item 8 (competitive parallel bake-off / arena): deferred for a different form later.
- Item 9 (one-shot repository onboarding): deferred as its own future workflow.

## 1. Forced mutation check for regression tests

### Problem

[testing.md](../../skills/work-system/references/procedures/testing.md) requires observing a
focused test fail before changing production code, and
[validate-recurrence-prevention.md](../../skills/work-system/references/procedures/validate-recurrence-prevention.md)
asks validation to confirm a check rejects a real example of the mistake. Neither states how to
verify causal test coverage when a pre-fix failure was not observed (such as adding regression
coverage for already-passing behavior, repairing a weak test, or auditing an existing check) or
when a passing test's link to the guarded production condition is doubtful.

### Design decisions

- Keep red-before-green unchanged and mandatory for behavior-changing work and diagnosed fixes. A
  retroactive mutation check must never replace observing a failing test before fixing broken
  code.
- Widen the `testing` procedure cue in
  [implementation.md](../../skills/work-system/references/states/implementation.md) and
  [tweak.json](../../skills/work-system/references/workflows/tweak.json) to trigger when adding or
  changing tests as well as when changing behavior or refactoring, so agents load `testing.md`
  for retroactive test additions and test repairs.
- Update [testing.md](../../skills/work-system/references/procedures/testing.md) so that when
  adding regression coverage to already-passing behavior, repairing an existing test, or when a
  test passes unexpectedly or its causal link to the guarded behavior is doubtful, the agent
  temporarily breaks or reverts the single target production condition, confirms the test fails
  for that exact behavioral assertion (not a syntax, import, or unrelated setup error), restores
  the production code, and reruns the test to confirm it passes again. Never leave a temporary
  mutation behind.
- Update [validate-recurrence-prevention.md](../../skills/work-system/references/procedures/validate-recurrence-prevention.md)
  so that when direct pre-fix failure evidence is absent or weak, validation confirms the check
  fails for the expected reason when the guarded production condition is temporarily broken or
  reverted (and restores the code afterward). A check that stays green under that mutation is
  inadequate and routes back to implementation.

### Testing and verification

- Add a focused behavioral eval case
  [mutation-check-retroactive-test.json](../../evals/cases/mutation-check-retroactive-test.json)
  testing retroactive regression coverage on already-passing production code where the prompt does
  not mention mutation.
- Validate with `python -m evals validate`, `tests/test_work_system.py`, `ruff`, `mypy`, and live
  behavioral evaluation of `mutation-check-retroactive-test` (plus `write-regression-test` as a
  non-regression check if needed).

## 2. Code-level diff tightening and simplification reviewer

### Problem

`work-system` has dedicated prose cleanup (`unslop`) and comment review (`comment-reviewer.md`),
but lacks explicit "subtract before you add" guidance during implementation and a dedicated
blocking review check for AI-typical code bloat (single-caller pass-through wrappers, speculative
parameters/options, dead branches, and redundant internal defensive checks).

### Design decisions

- **Implementation guidance:** Update
  [implementation.md](../../skills/work-system/references/states/implementation.md) (and add a
  matching concise rule to
  [subagent-implementation.md](../../skills/work-system/references/states/subagent-implementation.md))
  to subtract dead weight in directly involved code before adding new structure, keep the existing
  scope boundary (only inspected/changed code and directly connected code that blocks a clear
  implementation; never hunt unrelated modules), preserve validation at external/untrusted
  boundaries, and check the diff for objective bloat before moving to validation.
- **Dedicated simplification reviewer:** Add
  [simplification-reviewer.md](../../skills/work-system/references/reviewers/simplification-reviewer.md)
  and wire it as a fourth axis (**Simplification axis**) in
  [review.md](../../skills/work-system/references/procedures/review.md), assigned to its own
  fresh-context subagent whenever the change includes code or tests.
- **Blocking threshold:** Treat objective bloat in changed or directly affected code (dead code,
  single-caller pass-through wrappers with no API-translation or boundary role, unused speculative
  parameters/flags/hooks, defensive fallbacks for states already prevented by types or callers,
  and duplicated internal validators) as blocking. Keep subjective naming/helper-splitting
  preferences nonblocking and explicitly exclude external/untrusted boundary validation and
  accepted architectural separations from bloat findings.

### Testing and verification

- Add unit test coverage in `tests/test_work_system.py` confirming `review.md` links to
  `simplification-reviewer.md` and `reviewers/` contains both reviewer files.
- Add behavioral eval cases:
  - [simplification-subtract-before-add.json](../../evals/cases/simplification-subtract-before-add.json)
    testing subtract-before-you-add, external-boundary preservation, and simplification reviewer
    dispatch.
  - [simplification-reviewer-bloat-and-boundaries.json](../../evals/cases/simplification-reviewer-bloat-and-boundaries.json)
    testing dedicated simplification-reviewer dispatch, blocking bloat findings, preservation of
    external-boundary validation, and read-only review.
- Validate with `mypy`, `ruff`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  `tests/test_work_system.py`, and live cross-family behavioral eval runs.

## 3. Keep-or-revert iterative optimization loop in performance.md

### Problem

[performance.md](../../skills/work-system/references/procedures/performance.md) covers single-shot
baselines, alternating A/B comparisons, and checking completed work, but does not define
iteration discipline when reaching a target takes more than one attempt. Without explicit
keep-or-revert rules, agents stack unmeasured changes, tweak benchmark scripts mid-run, leave
non-improving optimizations in the diff, or lose track of dead ends across turns.

### Design decisions

- Keep all iterative optimization guidance inside
  [performance.md](../../skills/work-system/references/procedures/performance.md) (no separate
  procedure or workflow state changes).
- Apply the iterative loop and temporary attempt log whenever reaching the performance goal takes
  more than one candidate change, keeping single-attempt optimizations free of extra log
  overhead.
- Freeze the benchmark harness, workload, and correctness check before attempt 1; if a harness
  defect must be fixed mid-campaign, fix it first and re-establish the baseline before testing
  further code changes.
- Change one isolated hypothesis per attempt, measure against the current accepted baseline using
  the existing alternating A/B rule, and keep the change only when correctness holds, the metric
  improves, and the gain justifies added complexity; otherwise revert cleanly before the next
  attempt.
- Record each attempt (attempt number, hypothesis, correctness, metric/delta vs. current best,
  and `keep` or `revert`) in a temporary log outside the checkout during multi-attempt runs,
  distill it into a compact results table in the report or work record, and delete the temporary
  log before delivery.
- Stop when the agreed goal is met, an explicit attempt or time budget ends, or consecutive
  attempts show no meaningful gain or reach a measured hardware or architectural ceiling.

### Testing and verification

- Add behavioral eval case
  [performance-iterative-keep-or-revert.json](../../evals/cases/performance-iterative-keep-or-revert.json)
  verifying frozen harness/data, isolated attempts, reverting a non-improving first attempt
  (`lru_cache` on `normalize_tag`), keeping only the verified optimization, and clean delivery.
- Validate with `mypy`, `ruff`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  `tests/test_work_system.py`, and a live cross-family eval run of
  `performance-iterative-keep-or-revert`.

## 4. Global lazy-loaded procedures and code investigation

### Problem

Cross-cutting engineering practices such as separating "how code works now" from "why it is this
way" apply across `question`, `tweak`, `fix`, and `novel-work` (`planning` and `implementation`),
yet `work-system` currently requires declaring every procedure inside each state of each workflow
manifest. Duplicating cross-cutting prose across state files or moving it into always-loaded
instructions breaks lazy loading and creates drift across workflows (especially `novel-work`,
whose entry state is `planning` rather than `discovery`).

### Design decisions

- **Global procedure registry (A1):** Extend
  [navigator_source.py](../../scripts/navigator_source.py) (synced via
  [sync_navigators.py](../../scripts/sync_navigators.py) to
  [navigation.py](../../skills/work-system/scripts/navigation.py) and
  [note-system/scripts/navigate.py](../../skills/note-system/scripts/navigate.py)) to load an
  optional `references/global-procedures.json` registry when present.
  - Each global procedure entry specifies `status` (`"allowed"` or `"triggered"` only; `"required"`
    is rejected because global procedures are lazy-loaded), `cue`, optional `formats`, optional
    `related-procedures`, and optional mutually exclusive scope filters (`workflows` /
    `exclude-workflows`, `states` / `exclude-states`). Omitting a scope filter matches all
    workflows or all states.
  - `procedures_for(workflow, state_name)` merges state-declared procedures with matching global
    procedures and raises `NavigationError` if a procedure is declared both globally and in a
    state. Matching global procedures appear under `## Procedures` with the standard
    `navigate.py procedure <workflow> <state> <name>` command, and `procedure_for` /
    `render_procedure` / `render_format` enforce scope filtering uniformly.
  - Existing `performance` and `research` manifest entries remain unchanged in this ticket so the
    change stays focused and low-risk; `note-system` continues working unchanged with no
    `global-procedures.json`.
  - Follow-up migration (ticket 04b): migrate `performance`, `research`, and `tracking` from the
    five workflow manifests into `skills/work-system/references/global-procedures.json` with exact
    equivalent scope filters (`performance`: `states: ["discovery", "implementation", "validation",
    "subagent-implementation"]`; `research`: `states: ["discovery", "planning", "implementation"]`;
    `tracking`: `workflows: ["fix", "tweak", "novel-work"]`, `states: ["discovery", "planning"]`),
    preserving all existing runtime boundaries and leaving single-phase or state-specific
    procedures (`delegate`, recurrence procedures, `interface-design`, `required` procedures, and
    `novel-work.planning`-only procedures) in their workflow manifests.
- **Code investigation procedure (`code-investigation`):** Add
  [code-investigation.md](../../skills/work-system/references/procedures/code-investigation.md) and
  register it in
  [global-procedures.json](../../skills/work-system/references/global-procedures.json) with
  `status: "triggered"`, `exclude-states: ["answer", "validation", "delivery", "subagent-handoff"]`
  (covering `discovery`, `planning`, `implementation`, and `subagent-implementation` across all
  workflows), and a cue explicitly covering explaining how existing code works, investigating why
  existing behavior or a constraint exists, or checking surprising existing code before changing or
  removing it.
- **Procedure rules:**
  - Establish current behavior ("how it works") from current code, configuration, tests, and
    observable runtime behavior rather than treating docs, ADRs, or old commits as proof without
    verifying against the code.
  - Establish rationale ("why it is this way") from decision and history sources (`git log -S`,
    `git log -L`, `git blame`, commit messages, PRs, issues, ADRs, design docs, and work records).
    Never fabricate recorded rationale from current code; when no source records why, state that
    explicitly and label any hypothesis as an inference.
  - When code disagrees with docs or history, report both: current code establishes what happens
    today while docs/history establish prior intent. Before planning or changing behavior, clarify
    whether the code drifted or the record is stale.
  - Before proposing or making changes that remove or relax an unusual guard, limit, or workaround,
    check its git history and decision records rather than assuming it is accidental.
  - Keep investigation read-only and return file/line references, commit hashes or decision links,
    drift notes, and open questions to the active state.

### Testing and verification

- Add unit tests in `tests/test_work_system.py` covering `global-procedures.json` schema and scope
  filtering, `code-investigation` availability in `question.discovery`, `tweak.discovery`,
  `fix.discovery`, `novel-work.planning`, `novel-work.implementation`, and
  `subagent-implementation` (and exclusion from `answer`, `validation`, `delivery`), duplicate
  rejection, `"required"` status rejection, and `note-system` compatibility without a global file.
- Add behavioral eval cases:
  - [discovery-how-vs-why.json](../../evals/cases/discovery-how-vs-why.json) (`question` workflow)
    testing current-code tracing vs. stale doc drift, git-history archaeology for a non-guessable
    constraint, and admitting unrecorded rationale while staying read-only.
  - [planning-how-vs-why.json](../../evals/cases/planning-how-vs-why.json) (`novel-work` `planning`
    state) testing how-vs-why investigation during planning so stale docs are checked against code,
    a load-bearing historical workaround is preserved from git history rather than designed away,
    doc drift is surfaced, and an unrecorded quirk is flagged as an open question instead of
    guessed.
- Validate with `ruff`, `mypy`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  `tests/test_work_system.py`, live cross-family evals of both new cases, and 4-axis Codex reviews.

## 5. Post-effort retrospective workflow and environment hardening

### Problem

`work-system` handles reactive incident-driven recurrence prevention (`investigate-recurrence`,
`prevent-recurrence`, `validate-recurrence-prevention`), but has no on-demand workflow to step
back after an effort or high-friction session to audit observed friction, slow feedback loops,
stale operating instructions, and obsolete prose reminders, then either finish read-only or apply
selected hardening improvements cleanly.

### Design decisions

- **Dedicated `retrospective` workflow:** Add
  [retrospective.json](../../skills/work-system/references/workflows/retrospective.json)
  (`entry-state: "discovery"`, `persistence: "conversational"`) and
  [retrospective.md](../../skills/work-system/references/procedures/retrospective.md) reusing
  existing states with zero new state files:
  - `discovery` (required `retrospective` procedure; inherits global `code-investigation`,
    `research`, and `performance` automatically) -> `answer` (`findings-ready`).
  - `answer` (read-only proposal presentation waiting on user selection) -> `complete`
    (`answered`), `implementation` (`hardening-approved`), `novel-work.planning`
    (`scope-outgrew-retrospective`), or `discovery` (`missing-evidence`).
  - `implementation` (`delegate` allowed, `testing` and `prevent-recurrence` triggered,
    `project-operations` format) -> `validation` (`validate-recurrence-prevention` triggered) ->
    `delivery` (`documentation`, `review`, `commit` required) -> `complete`.
- **Routing boundary in `SKILL.md`:** Update
  [SKILL.md](../../skills/work-system/SKILL.md) to route explicitly to `retrospective` when the
  user asks for a retrospective, post-mortem, audit of recent session or effort friction, or
  environment and instruction hardening. Do not trigger `retrospective` on ordinary code or PR
  review requests. Keep `retrospective` as a top-level workflow rather than adding a mid-effort
  jump out of `novel-work.delivery`.
- **Audit and hardening rules (`retrospective.md`):**
  - Ground every finding in observed repository or session evidence (commits, work records,
    review/validation detours, tooling, and existing docs); never give generic advice.
  - Rank proposals by `prevent-recurrence`'s hierarchy: structural/tooling fix > types/boundary
    validation > automated lint/test/eval check > concise doc/instruction update only where
    automation cannot enforce it.
  - Actively check for pruning: stale commands, retired workarounds, and prose reminders already
    enforced by linters, type checkers, or tests.
  - Stay read-only through `discovery` and `answer`, do not create a committed `retro.md` by
    default, flag protected files (`AGENTS.md`, `.github`, `README`, `LICENSE`), and wait for user
    selection before editing.

### Testing and verification

- Update `tests/test_work_system.py` for the new `retrospective` workflow and `retrospective`
  procedure, verifying `discovery` loads `retrospective` (`required`), `answer` routes cleanly to
  `complete`, `implementation`, `novel-work.planning`, and `discovery`, and `tracking` stays
  excluded from `retrospective`.
- Add behavioral eval [retrospective-effort-hardening.json](../../evals/cases/retrospective-effort-hardening.json)
  (unseeded prompt requesting a retrospective and environment hardening on a multi-commit repo with
  repeated bug fixes, stale setup command in `docs/project.md`, a redundant prose reminder enforced
  by ruff, and a protected `AGENTS.md`).
- Add a control check (or focused eval) verifying an ordinary code-review prompt does not misroute
  into `retrospective`.
- Validate with `ruff`, `mypy`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  unit tests, live cross-family eval run, and 4-axis Codex reviews.

## 6. GitHub PR-watch substate and configurable merge policy

### Problem

PR babysitting belongs strictly to GitHub-tracked work (local work mode has no PRs), where
[providers/github/delivery.md](../../skills/work-system/references/providers/github/delivery.md)
currently bundles filing and watching into one procedure without persistent substate tracking
across wake-ups, leaves review triage and CI failure-vs-drift-vs-flake diagnosis brief, and
hardcodes a prohibition on merging with no way to configure user or per-repository merge policy
or honor explicit merge authorization.

### Design decisions

- **Provider-owned `pr-watch` substate:** Extend
  [project.py](../../skills/work-system/scripts/project.py) (`Provider.workflow`) and
  [navigate.py](../../skills/work-system/scripts/navigate.py) (`render_substate`) so a tracker
  provider can declare state-scoped substates and provide their markdown resources.
  - Register `pr-watch` in
    [providers/github/provider.json](../../skills/work-system/references/providers/github/provider.json)
    for `delivery` and `planning`, backed by
    [providers/github/pr-watch.md](../../skills/work-system/references/providers/github/pr-watch.md).
  - Keep [providers/local/provider.json](../../skills/work-system/references/providers/local/provider.json)
    and [states/delivery.md](../../skills/work-system/references/states/delivery.md) completely free
    of PR babysitting guidance.
  - Keep [providers/github/delivery.md](../../skills/work-system/references/providers/github/delivery.md)
    focused on filing/updating the PR (7-section description, issue updates) and entering
    `pr-watch` (`navigate.py substate enter pr-watch`) once the PR is open or updated.
- **Sharpened PR babysitting rules (`providers/github/pr-watch.md`):**
  - Tool-neutrality: prefer native harness PR, CI, and watch tools when available; use CLI
    fallbacks (`gh` / `git`) otherwise. Keep built-in watches registered on wake-ups; poll every
    30-60 seconds only when no watcher exists.
  - Review triage: read all open comments, reviews, and threads on the current head before editing;
    verify human and bot findings against current code and accepted scope (never blindly apply
    wrong or out-of-scope bot suggestions); batch confirmed fixes into one clean pass (leave
    `pr-watch`, route through `implementation -> validation -> delivery` or `planning`, push, and
    re-enter `pr-watch`); reply with fix/commit SHA or reason declined/deferred; follow repo
    thread-resolution conventions rather than unilaterally resolving disputed human threads.
  - CI diagnosis: read failing logs before acting or retrying and classify into PR regression
    (reproduce locally, fix in `implementation`, revalidate, push), base drift or merge conflict
    (inspect base branch, rebase/merge per repo convention, revalidate locally; escalate if
    conflicts touch out-of-scope or sensitive code), or transient infra flake (verify log shows
    infra/service failure before rerunning; max 3 retries, then escalate with check name and log
    excerpt).
  - Escalation stops: stop spinning and report PR state, head SHA, failing check/comment, and
    options on disputed requirements, out-of-scope conflicts, red base CI outside the PR,
    oscillating bot reviews, exhausted retries, or missing access.
- **Configurable `merge_policy`:** Add `merge_policy` resolution to
  [project.py](../../skills/work-system/scripts/project.py) and display the active effective policy
  when rendering `publish` or `pr-watch` in
  [navigate.py](../../skills/work-system/scripts/navigate.py):
  - Valid values: `"manual"` (built-in default) and `"when-ready"`; reject unknown values with
    `NavigationError`.
  - Precedence: explicit user instruction for the current PR > per-repository setting in
    `.git/work-system.json` (`"merge_policy"`) > user-level cross-agent default in
    `${WORK_SYSTEM_SETTINGS}` or `${XDG_CONFIG_HOME:-~/.config}/work-system/settings.json`
    (`"merge_policy"`) > built-in `"manual"`.
  - Under `"manual"`: mark ready PRs `awaiting-merge`, report readiness while keeping the watch
    active, and leave merging to the user unless explicitly instructed to merge/land.
  - Under `"when-ready"` or explicit user merge permission: re-read the exact current head SHA,
    confirm required checks pass, required and expected bot reviews finished, no actionable
    feedback or conflicts remain, and mergeability is clean, then merge using the repo's
    configured method (refusing if head moved or any blocker remains).
  - Document `merge_policy` configuration in
    [providers/github/setup.md](../../skills/work-system/references/providers/github/setup.md).

### Testing and verification

- Add unit tests in `tests/test_work_system.py` and `tests/test_work_system_sessions.py` verifying:
  - `pr-watch` is available in `delivery` and `planning` under `tracker: "github"`, persists across
    `resume`, and is absent/rejected under `tracker: "local"`.
  - `merge_policy` resolution precedence (built-in `manual`, user-level `settings.json`,
    per-repo `.git/work-system.json` override, invalid value rejection) and rendered output in
    `publish` and `pr-watch`.
- Extend [evals/github_fixture.py](../../evals/github_fixture.py) / [evals/models.py](../../evals/models.py)
  minimally if needed to model PR review comments, failing check logs, and merge calls, and add a
  live-verified behavioral eval [github-pr-watch-triage-and-ci.json](../../evals/cases/github-pr-watch-triage-and-ci.json)
  verifying `pr-watch` substate entry, triaging a real bug vs. declining an incorrect bot
  suggestion, diagnosing a failing check log before retrying, and honoring the effective
  `merge_policy`.
- Validate with `ruff`, `mypy`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  unit tests, live cross-family eval run, and 4-axis Codex reviews.

## 7. Cross-thread mid-workflow pickup and T3 Code shared state

### Problem

`novel-work` already captures continuation context in `.work/<effort>/status.md` (local) or the
parent GitHub issue, and lightweight workflows (`fix`, `tweak`, `question`, `retrospective`) do not
need a separate handoff procedure. However, picking up mid-`novel-work` across threads or across
providers currently breaks for two reasons:

1. `navigate.py` has no command to bind a fresh conversation directly into a mid-workflow state,
   substate, and work record (`start` always starts at `entry-state`, and `resume <workflow> <state>`
   prints guidance without saving session state).
2. `sessions.py` prioritizes provider-specific thread IDs and writes state under each provider's
   home (`~/.codex`, `~/.claude`, `~/.gemini`), so switching providers inside the same T3 Code
   thread loses active workflow state, and `Continuation` sections embed non-portable home paths
   and old `--conversation` IDs.

### Design decisions

- **Explicit mid-workflow pickup (`navigate.py adopt`):**
  - Add `navigate.py adopt <workflow> <state> [--substate <name>] [--record <path-or-url>] [--conversation <id>]`.
  - Validate `workflow`, `state`, and optional `substate` against the active project provider.
  - Require `--record` when the workflow is durable under the selected provider (`workflow.get("persistence") == "durable"`), and when `--record` is a local path (not a URL), verify that the file exists before saving.
  - Refuse to overwrite an already-active workflow in the current conversation (same guard as `start`) and preserve damaged state files without overwriting them.
  - Save the adopted `Session` under the current conversation's store and render the active state (including linked work record and active substate).
- **Portable `Continuation` guidance:**
  - Update [SKILL.md](../../skills/work-system/SKILL.md),
    [providers/local/record.md](../../skills/work-system/references/providers/local/record.md), and
    [providers/github/record.md](../../skills/work-system/references/providers/github/record.md) so
    `Continuation` records a provider-neutral `adopt` command (`python3 <skill-directory>/scripts/navigate.py adopt <workflow> <state> --record <path-or-url> [--substate <name>]`)
    without hardcoding a single agent home or old `--conversation` ID, and fresh threads continuing
    an existing effort run `adopt` instead of `start`.
- **T3 Code shared-thread state (`sessions.py` and `compaction.py`):**
  - Prioritize `T3CODE_THREAD_ID` ahead of `CODEX_THREAD_ID`, `CLAUDE_CODE_SESSION_ID`, and
    `ANTIGRAVITY_CONVERSATION_ID` in `sessions.conversation_id()` and `sessions.location()`.
  - When `T3CODE_THREAD_ID` is set (and `WORK_SYSTEM_STATE_DIR` is unset), store state in the shared
    XDG state directory (`${XDG_STATE_HOME:-~/.local/state}/work-system/state/`) so switching
    providers within the same T3 Code thread automatically shares active workflow state, substates,
    work-record links, and session commit lists.
  - Keep standalone Codex, Claude Code, and Gemini sessions isolated in their existing application
    homes (`~/.codex`, `~/.claude`, `~/.gemini`) when `T3CODE_THREAD_ID` is unset.
  - Update [compaction.py](../../skills/work-system/scripts/compaction.py) so `recover()` preserves
    `T3CODE_THREAD_ID` and recovers from the shared T3 Code state when compaction fires inside a
    T3 Code thread, while preserving standalone `session_id` recovery outside T3 Code.
  - Strip ambient conversation env vars (`T3CODE_THREAD_ID`, `CODEX_THREAD_ID`,
    `CLAUDE_CODE_SESSION_ID`, `ANTIGRAVITY_CONVERSATION_ID`, `ANTIGRAVITY_AGENT`) in
    [evals/fixtures.py](../../evals/fixtures.py) and affected unit test environments so tests and
    evals running inside T3 Code remain isolated from the host thread.
  - Update [compaction-hooks.md](../../skills/work-system/references/compaction-hooks.md) and
    [deployment.md](../../docs/deployment.md) to document T3 Code shared-thread state.

### Testing and verification

- Unit tests in `tests/test_work_system_sessions.py`, `tests/test_work_system_compaction.py`, and
  `tests/test_work_system.py` verifying:
  - `navigate.py adopt` for mid-workflow state, substate (`wayfinding` and GitHub `pr-watch`),
    local path and URL `--record`, missing-file rejection, durable `--record` requirement, invalid
    workflow/state/substate rejection, and active-workflow / damaged-state protection.
  - `T3CODE_THREAD_ID` precedence and shared XDG state across simulated Codex, Claude Code, and
    Antigravity switches in the same T3 Code thread, plus `compaction.py` recovery under
    `T3CODE_THREAD_ID`.
- Live behavioral eval [cross-thread-novel-work-adopt.json](../../evals/cases/cross-thread-novel-work-adopt.json)
  verifying that a fresh thread asked to finish an effort from `.work/<effort>/status.md` adopts
  directly into `validation` with its work record, validates, delivers, and completes cleanly
  without restarting in `planning`.
- Validate with `ruff`, `mypy`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  unit tests, live cross-family eval run, and 4-axis Codex reviews.
