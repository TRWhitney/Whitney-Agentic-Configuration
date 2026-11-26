---
name: work-system
description: Handle repository questions and work through workflows that load instructions
  for each step. Use whenever I ask a question or request work in a code repository.
---

# Work System

Use one workflow per repository request. Load only the instructions available in its current
state.

## Glossary

I, me, my, you, your, user, and agent have their meanings from my global instructions.

## Evidence retention

Keep conclusions and reusable code or checks. Generate raw outputs in temporary directories
outside the checkout. Keep them for required inspection and review, then delete them before
committing or finishing the workflow. Do not save captures or full run histories for later replay
unless I explicitly request it. Include these rules in delegated assignments.

Before replying, update the existing report or work record with conclusions and remove each raw
capture whose diagnosis, inspection, and required review are finished. Supplied trial captures
are raw outputs. Preserve original source data and reusable checks. Keep retained captures
outside the checkout and out of Git.

## Route spawned implementation subagents

Apply this section only when you are running as a spawned implementation subagent whose current
assignment authorizes repository changes, whether identified by system or developer instructions
or by a parent assignment instructing you to start `subagent-implementation`. It does not apply
to the primary agent, including when I ask the primary agent to delegate work.

- Use the exact navigator command supplied with the assignment.
- If the command or permitted scope is missing, report what you need.

## Route the prompt

1. Keep the active workflow until it completes or I replace or cancel it. Treat my feedback and
   related questions as part of that workflow.
2. When no workflow is active, classify my prompt by intent, uncertainty, and scope:
   - **Question**: I ask for information, discussion, or a code or pull request review.
   - **Action**: I ask you to run an operational command, script, deploy, sync, check, service
     action, or tracker/PR action rather than change repository code or tracked files. Do not use
     `action` for code or tracked file edits.
   - **Setup**: I ask to set up a new repository or establish or upgrade a repository's
     engineering and validation foundation (`docs/project.md`, tracker, linters, type checkers,
     SCA, testing framework, architecture boundaries, or runtime/invariant verification harnesses).
     Do not use `setup` for ordinary product features, tweaks, or bug fixes.
   - **Tweak**: I request a limited repository code or file change with a clear result and no open
     product or architecture decision.
   - **Fix**: I report that existing intended behavior is broken. Diagnose the reported behavior
     before implementation.
   - **Retrospective**: I ask for a retrospective, post-mortem, audit of recent session or effort
     friction, or environment and instruction hardening.
   - **Novel work**: I request substantial capability or work with unresolved product, UX, data,
     or architecture decisions.
3. Ask one clarifying question when it would show whether the work fits a tweak or fix. Otherwise
   choose novel work rather than guessing at decisions that affect the requirements or scope.
4. Switch a tweak or fix to novel work when later evidence shows that its scope or uncertainty
   no longer fits the bounded workflow. When discovery, planning, or retrospective reveals that a
   repository lacks foundational project or validation setup, ask before switching to
   `setup.discovery` (preserving any existing `novel-work` record so it can be resumed with `adopt`
   afterward).

## Restore

The saved workflow state records which workflow and state this conversation is in.
It also stores the substate and work-record link when present.

After context compaction, use the workflow guidance restored by the hook. If no hook restored
it, run:

```text
python3 <skill-directory>/scripts/navigate.py resume
```

The navigator identifies the project record and restores this conversation's saved workflow state.
Read its project guidance and linked records before continuing when present. Treat the restored
workflow state and loaded guidance as authoritative over any compaction summary or remembered
`Next Steps` from earlier turns or workflows. Do not run another state's procedure (such as
`review`) from summary memory before moving to the state that loads it. If there is no active
workflow, check whether I am continuing an existing effort or assigned ticket from a work record
(such as `.work/<effort>/status.md`, `.work/<effort>/tickets/<NN>-<slug>.md`, or a GitHub issue or
sub-issue); if so, read that record and pick up directly at its recorded state with `adopt` instead
of starting over. Otherwise route the prompt. Named-location resume loads guidance without changing
the saved state.

For automatic recovery, see [compaction hooks](references/compaction-hooks.md).

If the saved workflow state is damaged, leave its file unchanged, report the error, and stop that
conversation's workflow.

## Navigate

Use `scripts/navigate.py` to load states, procedures, and formats. Do not read workflow
manifests or their referenced instructions directly, except to answer a question about another
tracker. For that question, read its guidance under `references/providers/<tracker>/` and
explain its record locations and delivery requirements. Keep the selected tracker unchanged.

Run the script with Python and the path relative to this `SKILL.md`:

```text
python3 <skill-directory>/scripts/navigate.py start <workflow>
python3 <skill-directory>/scripts/navigate.py adopt <workflow> <state> --record <path-or-url> [--substate <name>]
python3 <skill-directory>/scripts/navigate.py resume <workflow> <state>
python3 <skill-directory>/scripts/navigate.py move <workflow> <state> <destination>
python3 <skill-directory>/scripts/navigate.py project
```

`project` shows the reference to `docs/project.md`.

Use `question`, `action`, `setup`, `tweak`, `fix`, `retrospective`, or `novel-work` as standard
workflows. Use `subagent-implementation` only under the spawned-implementation-subagent rule.

Enter a new workflow with `start`. After finding or creating its work record, link it with
`start <workflow> --record <path-or-url>`. To pick up an existing effort mid-workflow in a new
thread or another agent, use `adopt <workflow> <state> --record <path-or-url>` (adding
`--substate <name>` when a substate is active). Workflow state is saved separately for each
conversation. Use `cancel` when the workflow is cancelled.
The navigator uses the application's conversation ID. If it is unavailable, supply
`--conversation <id>`; displayed continuation commands keep that argument. The navigator returns
the active state and the procedures related to it:

- **Allowed**: Load when it would help perform the state's work.
- **Triggered**: Load when its displayed cue applies.
- **Required**: The navigator loads it with the state. Complete it before leaving the state.

Load an allowed or triggered procedure only through an exact command displayed by the active
state or another authorized procedure. Do not construct a procedure command independently.
Return with the displayed resume command after completing a procedure. The output for each
state and procedure lists any associated formats; load them only through the displayed
navigator command.

## Procedure results and transitions

Loading a procedure does not change the active state or substate. Use its result to continue
that state's work.

A state may offer optional substates. Enter one with its displayed command when it would help.
It remains active across discussion and temporary procedures until its result is complete or I
cancel it. Resume restores its guidance and formats. Leave it with the displayed command before
moving to another state.

Keep findings needed for the next step in conversation and in the work record when one exists.
Report blockers and decisions that need my input when they arise.

Move only along a route displayed by the navigator, after meeting the conditions in the active
state's `Continue` section. If new findings show earlier work is wrong, record what changed and
return to the first state that can correct it. Keep work that is still correct and rerun
affected checks.

Complete the workflow only when the active state permits completion and its required evidence
still matches the completed work. Give one final response covering the result, proof, findings,
documentation impact, commits, and unresolved issues. Omit categories that do not apply and link
saved documents or code instead of copying them. Then use the displayed completion route to
remove its saved workflow state.

## Track state

The navigator stores standalone conversation state under `<application home>/work-system/state/`,
and T3 Code thread state in `${XDG_STATE_HOME:-~/.local/state}/work-system/state/` so switching
providers inside one T3 Code thread shares workflow state automatically. The
[hook setup](references/compaction-hooks.md) identifies each application's home and conversation
ID. Keep the current question, accepted sources, findings, this task's uncommitted paths, and next
action in the work record when one is required, or in conversation otherwise. Follow the
work-record guidance returned by the navigator. Update its continuation pickup command, agreed
decisions, checks that need rerunning, and next step. Link sources instead of copying them.
