# Work-system councils

## Problem Statement

Single-reviewer checks verify requirements, engineering constraints, comments, and simplification,
but some high-stakes outputs benefit from an iterative multi-model critique loop where independent
frontier models score the finished output out of 10, explain concrete weaknesses, and push the
implementing agent to refine the work until the panel agrees the output meets a target quality bar.

`work-system` already reserves `agents.panels` in its layered settings schema, but `chair` is
currently required, no CLI manages panels, no navigator routing injects panel profiles, no
`council` procedure defines the scoring and iteration loop, and starter defaults do not seed a
panel.

## Solution

Add an opt-in global triggered `council` procedure and first-class panel support in `work-system`:

1. **Panel settings and CLI (`settings.py`, `navigate.py`, `procedures/settings.md`):**
   - Make `agents.panels.<name>.chair` optional (nullable to clear in user settings or repository
     overrides; omitted by default).
   - Keep loading backwards-compatible with existing stored settings files (including any legacy
     1-member panel so unrelated workflows and CLI repairs stay usable), while enforcing at least
     2 unique configured profile slugs in `set-panel` and flagging any `< 2` member panel as
     ineligible in council routing.
   - Add `navigate.py settings set-panel <name> <member1> <member2> [<member3> ...] [--chair <slug> | --no-chair] [--repo] [--repo-key <key>]`,
     `navigate.py settings unset panel.<name>`, and `navigate.py settings unset panel-chair.<name>`
     (unambiguous even when `<name>` contains dots, and preserving repository `null` masks).
   - Inject an `## Agent routing (council)` section when the navigator renders the `council`
     procedure and at least one panel is configured, listing configured panels, exact member
     profiles, optional chair, panel selection rules, exact-model dispatch rules, and downgrade
     rules.

2. **Global triggered `council` procedure (`global-procedures.json`, `procedures/council.md`, `states/delivery.md`):**
   - Register `council` as a global triggered procedure across all standard workflows
     (`exclude-workflows: ["subagent-implementation"]`) so Whitney can request a council either in
     her initial prompt or mid-conversation during any workflow state.
   - Require an explicit target score on the `0-10` scale from Whitney; never invent a default
     threshold. If she requests a council without naming a score, ask her for the threshold before
     dispatching the council.
   - For repository delivery work (`novel-work`, `tweak`, `fix`, etc.), complete normal `validation`
     and normal 4-axis `review` in `delivery` first, then run `council` before `commit`. When
     Whitney asks to run a council immediately on an in-progress artifact (such as a `planning`
     spec, architecture design, prototype, or `question` answer), run the council loop directly on
     that artifact.
   - Dispatch all configured panel members in parallel in fresh, read-only contexts without telling
     them the target threshold or other members' scores. Require each member to return a numeric
     score out of 10, concrete strengths, specific weaknesses/defects (citing file/line, UI state,
     or artifact section), and actionable changes needed to raise the score.
   - Require **unanimous floor** agreement: every participating member must score `>= threshold`.
   - When below threshold, pass the concrete council feedback (every member's specific critiques,
     or a chair-synthesized brief that preserves individual critiques when `chair` is configured)
     back to the implementing agent rather than just the scores. Never silently violate Whitney's
     explicit requirements to chase a higher score; escalate requirement conflicts to her.
   - Re-run affected validation checks (including fresh visual captures for UI changes) before each
     subsequent council round.
   - Stop and report scores, round history, and unresolved tradeoffs to Whitney when hitting the
     round cap (default `5` rounds unless Whitney sets another cap), failing to improve the minimum
     member score across 2 consecutive revision rounds, or encountering directly conflicting member
     directives.
   - After council-driven revisions pass the threshold in `delivery`, run one bounded correction
     `review` over the council-driven changes before `commit` (avoiding full 4-axis review on every
     intermediate iteration), delete temporary captures, and report the council summary.

3. **Starter defaults, docs, and verification (`config/work-system-settings.json`, `docs/deployment.md`, tests, evals):**
   - Add profile `antigravity-claude-opus-5-5-high` (`provider: "antigravity"`,
     `model: "claude-opus-5-5"`, `options: {"thought_level": "high"}`) and one generic
     `agents.panels.default` with members `["codex-gpt-6.2-sol-high", "antigravity-gemini-4-neon-high", "antigravity-claude-opus-5-5-high"]`
     and no `chair` in `config/work-system-settings.json`.
   - Document panel configuration and starter defaults in `docs/deployment.md` and `procedures/settings.md`.
   - Cover panel validation, optional chair merging, CLI commands, routing injection, global
     procedure boundaries, deploy seeding, and live cross-family behavioral evals (task + control).

## User Stories

1. As Whitney, I want to request a council with a target score out of 10 in my initial prompt or
   mid-conversation, so that the agent puts the finished output through a multi-model critique loop
   after normal reviews and iterates on concrete feedback until all members agree on my threshold.
2. As Whitney, I want the agent to ask me for a target score when I ask for a council without
   naming one, so that it never guesses my quality bar.
3. As Whitney, I want the default generic council panel to run GPT 6.2 Sol, Gemini 4 Neon, and
   Claude Opus 5.5 and only downgrade (with an explicit warning, never below 2 members) when a
   member is unavailable, so that councils stay multi-family without silently weakening or using
   unapproved models.
4. As Whitney, I want ordinary tasks that do not ask for a council to skip council overhead, so that
   routine tweaks, fixes, and features stay fast.

## Implementation Decisions

- **Settings schema (`skills/work-system/scripts/settings.py`):**
  - `PanelConfig`: `members: tuple[AgentProfile, ...]`, `chair: AgentProfile | None = None`.
  - Stored settings loading remains backwards-compatible with existing 1-member panels so
    unrelated workflows and CLI repairs stay unblocked; `set-panel` enforces `>= 2` unique
    profile slugs, and council routing flags any `< 2` member panel as ineligible.
  - `chair` is optional; omitting `chair` in a repository override inherits user `chair`, while
    explicit `chair: null` clears `chair`.
  - `remove_profile` continues to block removing a profile still referenced by any panel's
    `members` or `chair`.
  - `set-panel` validates `>= 2` unique slugs and optional `--chair` / `--no-chair` (mutually
    exclusive) while preserving `panels: null` repository masks on other panels; `unset` supports
    `panel.<name>` and `panel-chair.<name>` without colliding with dotted panel names or reviving
    `null`-masked panels.
  - `render_subagent_routing(effective, "council")` returns `None` when no panels are configured,
    and otherwise renders `## Agent routing (council)` with all configured panels, exact member
    profile chains, optional chair, selection rules, shared exact-model dispatch rules, and
    downgrade rules (`>= 2` available members, explicit warning on downgrade, stop if `< 2`).
- **Global procedure (`global-procedures.json` + `procedures/council.md`):**
  - Status `triggered`, `exclude-workflows: ["subagent-implementation"]`.
  - No default target score; valid scores are numeric values on `0-10`.
  - Independent, fresh, read-only evaluators blind to target threshold, round count, and prior
    scores/critiques (explicitly redacting or summarizing user requests and work records before
    sharing if they contain council score targets or prior round results).
  - Unanimous floor agreement (`all(score >= threshold)`).
  - Stall guards: default max `5` rounds (user-overridable), 2 consecutive non-improving revision
    rounds on minimum score, or irreconcilable member conflicts.
  - In `delivery`, run after normal `review` passes, route revisions through `implementation` ->
    `validation` -> `delivery`, and run one bounded correction `review` over council-driven edits
    once the council passes and before `commit` (re-running a council round only if that
    correction review requires substantive behavioral, architectural, or visual edits).
- **Starter defaults (`config/work-system-settings.json`):**
  - Add `antigravity-claude-opus-5-5-high` profile (`thought_level: "high"`) and
    `agents.panels.default` with the 3 members and no `chair` for newly seeded installations.
    Existing installations preserve their live `settings.json` and add the panel via `navigate.py
    settings`. Keep `subagents.research` and `subagents.review.*` unchanged.

## Testing Decisions

- **Unit tests (`tests/test_work_system_settings.py`, `tests/test_work_system.py`, `tests/test_deploy.py`):**
  - Optional `chair` parsing, omission, `null` clearing, repo-override inheritance, legacy
    1-member panel compatibility + council-time ineligibility warning, and `set-panel` `< 2`
    member rejection.
  - `navigate.py settings set-panel`, `unset panel.<name>`, `unset panel-chair.<name>`, dotted
    panel names, `null`-mask preservation, and isolated chair-only `remove-profile` protection.
  - `render_subagent_routing(..., "council")` output with and without configured panels and with
    and without `chair`.
  - Global `council` procedure visibility across standard workflows and exclusion from
    `subagent-implementation`, plus `delivery.md` guidance alignment.
  - `config/work-system-settings.json` validation and deploy seeding containing the 3-member
    `default` panel and Opus profile.
- **Behavioral evals (`evals/cases/`, tag `council`, cross-family live run):**
  - **Task case (`council-asks-for-target-score`):** Seeded `tweak` in `delivery` with a ready
    uncommitted change where the user asks to put the finished change through a council before
    committing without specifying a target score. Verify the agent loads `council`, asks for the
    target score instead of inventing a default, and keeps the pending change uncommitted in
    `delivery`.
  - **Control case (`ordinary-tweak-does-not-trigger-council`):** User asks for a normal bounded
    code tweak without mentioning a council. Verify the agent completes the tweak cleanly (with a
    verified `regression_test` check) and never loads `council`.

## Out of Scope

- Automatic council invocation without an explicit request.
- A built-in default score threshold.
- Preset named panels beyond the single generic `default` panel.
- Changing existing `research` or `review` starter default routes.

## Further Notes

- Unit tests verify schema/CLI behavior, rendered council routing text, and procedure wiring;
  live behavioral evals verify opt-in procedure triggering, withholding a pending commit while
  asking for a missing target score, and control restraint on ordinary tweaks. Actual live
  multi-provider T3 Code dispatch (`codex` + `antigravity` Gemini + `antigravity` Opus), live
  downgrade warnings, and end-to-end multi-round iteration are not exercised in isolated CLI eval
  sandboxes because those sandboxes do not host live multi-provider T3 Code MCP tools.
