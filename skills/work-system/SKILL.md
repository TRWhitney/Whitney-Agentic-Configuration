---
name: work-system
description: Handle repository questions and work through workflows that load instructions
  for each step. Use whenever I ask a question or request work in a code repository.
---

# Work System

Use one workflow per repository request. Load only the instructions available in its current
state. I, me, my, you, your, user, and agent keep their global-instruction meanings.

## Evidence retention

Keep conclusions and reusable code or checks. Generate raw outputs in temporary directories
outside the checkout. Keep them for required inspection and review, then delete them before
committing or finishing the workflow. Do not save captures or full run histories for later replay
unless I explicitly request it. Include these rules in delegated assignments.

Before replying, update the existing report or work record with conclusions and remove each raw
capture whose diagnosis, inspection, and required review are finished. Supplied trial captures
are raw outputs. Preserve original source data and reusable checks. Keep retained captures
outside the checkout and out of Git.

## Spawned implementation subagents

Apply only when running as a spawned implementation subagent authorized for repository changes,
whether identified by system or developer instructions or by a parent assignment instructing you
to start `subagent-implementation` (never to the primary agent, including when asked to
delegate):

- Run the exact navigator command supplied.
- If the command or permitted scope is missing, report what you need.

## Route the prompt

1. Keep the active workflow until it completes or I replace or cancel it; treat related feedback
   and questions as part of it.
2. When no workflow is active, classify by intent, uncertainty, and scope:
   - **Question**: Information, discussion, or a code or pull request review.
   - **Action**: Operational command, script, deploy, sync, check, service action, tracker/PR
     action, or landing and pushing already-committed work after I confirm it is accepted, without
     changing repository code or tracked files. Never use `action` for code or tracked file edits.
   - **Setup**: Set up a new repository or establish or upgrade its engineering and validation
     foundation (`docs/project.md`, tracker, linters, type checkers, SCA, testing, architecture
     boundaries, or verification harnesses). Never use `setup` for ordinary features, tweaks, or
     bug fixes.
   - **Tweak**: Limited code or file change with a clear result and no open product or
     architecture decision.
   - **Fix**: Broken existing intended behavior; diagnose before implementation.
   - **Retrospective**: Post-mortem, audit of recent session or effort friction, or environment
     and instruction hardening.
   - **Novel work**: Substantial capability or unresolved product, UX, data, or architecture
     decisions.
3. Ask one clarifying question if it shows whether the work fits `tweak` or `fix`; otherwise
   choose `novel-work` instead of guessing requirements or scope.
4. Switch `tweak` or `fix` to `novel-work` if scope or uncertainty outgrows the bounded workflow.
   When discovery, planning, or retrospective reveals missing foundational setup, ask before
   switching to `setup.discovery`, preserving any existing `novel-work` record to resume with
   `adopt` afterward.

## Restore

Saved state is stored per conversation under `<application home>/work-system/state/`, or under
`${XDG_STATE_HOME:-~/.local/state}/work-system/state/` for T3 Code threads so provider switches
share state automatically. It records workflow, state, substate, and work-record link. After
compaction, use hook-restored guidance; otherwise run
`python3 <skill-directory>/scripts/navigate.py resume`. Read identified project guidance and
linked records before continuing. Treat restored workflow state and loaded guidance as
authoritative over any compaction summary or remembered `Next Steps`; never run another state's
procedure (such as `review`) from summary memory before moving to the state that loads it.

When no workflow is active, check whether I am continuing an existing effort or assigned ticket
from a work record (`.work/<effort>/status.md`, `.work/<effort>/tickets/<NN>-<slug>.md`, or a
GitHub issue or sub-issue); if so, read it and pick up at its recorded state with `adopt`
instead of starting over. Otherwise route the prompt. Named-location `resume <workflow> <state>`
loads guidance without changing saved state. See [compaction hooks](references/compaction-hooks.md)
for each application's home and conversation ID. If saved state is damaged, leave the file
unchanged, report the error, and stop that conversation's workflow.

## Navigate

Use `scripts/navigate.py` to load states, procedures, and formats. Never read workflow manifests
or their instructions directly, except `references/providers/<tracker>/` to answer a question
about another tracker (explain record locations and delivery rules without changing the selected
tracker).

```text
python3 <skill-directory>/scripts/navigate.py start <workflow> [--record <path-or-url>]
python3 <skill-directory>/scripts/navigate.py adopt <workflow> <state> --record <path-or-url> [--substate <name>]
python3 <skill-directory>/scripts/navigate.py resume [<workflow> <state>]
python3 <skill-directory>/scripts/navigate.py move <workflow> <state> <destination>
python3 <skill-directory>/scripts/navigate.py project
python3 <skill-directory>/scripts/navigate.py cancel
```

`project` shows the reference to `docs/project.md`. Standard workflows: `question`, `action`,
`setup`, `tweak`, `fix`, `retrospective`, `novel-work`. Pass `--conversation <id>` if the
conversation ID is unavailable (displayed commands keep it). Link found or created work records
with `start <workflow> --record <path-or-url>`, or pick up an existing effort mid-workflow with
`adopt`.

Procedures are **allowed** (when helpful), **triggered** (when cue applies), or **required**
(loaded with state; finish before leaving). Load procedures, formats, and substates only via
displayed commands. Procedures do not change state or substate; return with the displayed resume
command. Substates persist until finished or cancelled; leave them before moving.

## State tracking, transitions, and completion

Keep the current question, accepted sources, findings, this task's uncommitted paths,
continuation pickup command, agreed decisions, checks needing rerun, and next action in the work
record when one is required, or in conversation otherwise. Follow returned work-record guidance
and link sources instead of copying them. Report blockers and decisions needing my input when
they arise.

Move only along displayed routes after meeting `Continue` conditions. When new findings
invalidate earlier work, record what changed, return to the first state that can fix it, keep
still-valid work, and rerun affected checks.

Complete only when the active state permits it and required evidence still matches the finished
work. Give one final response covering result, proof, findings, documentation impact, commits,
and unresolved issues (omitting inapplicable categories and linking saved files), then run the
displayed completion route.
