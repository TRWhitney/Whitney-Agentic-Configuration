# Reduce instruction verbosity and runtime context load

## Problem Statement

The repository's instructions in `config/global-agents.md`, `skills/unslop/`, and `skills/work-system/` total 23,260 words. Runtime context load is higher than file size alone suggests:

- A 4-state GitHub `tweak` emits 11,634 words from the navigator alone (5,583 words in `delivery`) because `navigate.py` reloads the full tracker record and `project-agreements.md` on every `move` and `substate` call.
- Conditional guidance (GUI visual verification, rule-table maintenance, multi-feature GitHub planning rules, and phase-specific interface design) loads on tasks where it does not apply.
- Core rules such as evidence retention, feature-ticket ownership, project agreements, and study report limits are restated in full across 4 to 16 files.
- Always-on files (`global-agents.md`, `unslop/SKILL.md`, `work-system/SKILL.md`) and high-traffic states and procedures repeat requirements across adjacent sentences and sections.

## Solution

Reduce both total words and per-workflow navigator output across `global-agents.md`, `unslop`, and `work-system` in four ordered stages while preserving all enforced behaviors and standards:

1. **Navigator loading and conditional isolation:** Emit full tracker record guidance and `project-agreements.md` only on workflow `start`, `resume` (including compaction hooks and named-location resume), and cross-workflow `move`. Emit compact record paths on same-workflow `move` and `substate` calls, and omit `project-agreements.md` body from `question.answer` and `subagent-handoff`. Split GitHub tracker record guidance between `tweak`/`fix` (`record.md`) and `novel-work` (`planning-record.md`). Extract GUI visual verification into a triggered `visual-verification` procedure in `validation`, extract rule-table maintenance into a `rule-table` format on `documentation` in `delivery`, and split `interface-design` by phase into `interface-design` (planning) and `interface-implementation` (implementation).
2. **Within-skill deduplication:** Establish one canonical home for evidence retention (`work-system/SKILL.md`), feature-ticket ownership and consolidation (`states/planning.md`), and shared limits, replacing full restatements in downstream files with concise phase-specific reminders. Shorten procedure cues in `novel-work.json`, `fix.json`, and `tweak.json`.
3. **Always-on guidance tightening:** Tighten `config/global-agents.md` (and fix `sufficent`/`insufficent`), `skills/unslop/SKILL.md`, and `skills/work-system/SKILL.md` without removing concrete rules, required examples, or edge-case constraints.
4. **Work-system prose tightening:** Tighten high-traffic `work-system` states, procedures, and provider files (including tightening `## PR title and description` inline in `github/delivery.md`) by removing cross-section restatements and filler while preserving every requirement and failure guard.

## User Stories

1. As a maintainer running agent sessions, I want workflows to inject only the guidance needed for the current state and task type, so agents spend less context on irrelevant or repeated instructions.
2. As a maintainer maintaining agent standards, I want behavioral evals and unit tests to verify that tightening and isolating guidance causes no regression in enforced behaviors.

## Implementation Decisions

- **Required procedures stay eagerly inlined:** `delivery` continues to inline its required procedures (`documentation`, `review`, `commit`, and `publish` on GitHub) on state entry.
- **PR description stays inline:** `## PR title and description` remains inline in `github/delivery.md` (tightened in prose) rather than becoming a separate optional format, so agents always see the 7-section contract before filing a PR.
- **Standalone Markdown files:** Provider formats (`local`/`github` `planning-artifacts.md`) and cross-skill procedures remain standalone Markdown files without new composition or sync tooling.
- **Static context emission rule in `navigate.py`:**
  - `start`, `resume` (saved or named-location, including compaction recovery), and cross-workflow `move` emit full `project-agreements.md` (except on `question.answer` and `subagent-handoff`) and the active provider's workflow record (when the provider applies).
  - Same-workflow `move` and `substate enter`/`leave` omit the full `project-agreements.md` and `record.md` bodies and include only the compact project record path, settings path (when applicable), and linked work-record pointer.
- **GitHub provider record split:** `github/provider.json` maps `tweak` and `fix` to `record.md` (repository target, model prefix, reading comments, PR discussion rules, single-issue status and continuation) and maps `novel-work` to `planning-record.md` (shared rules plus multi-feature issue ownership, consolidation, `## Finish planning`, and planning/implementation status).
- **Extracted conditional guidance:**
  - `visual-verification`: triggered procedure in `validation` for `novel-work`, `fix`, and `tweak`; cue triggers when the change affects a user interface or rendered visual output.
  - `rule-table`: format attached to `documentation` in `delivery` for `novel-work`, `fix`, and `tweak`; cue triggers when work corrected a violation of an existing project rule or changed what enforces one.
  - `interface-design` vs `interface-implementation`: `novel-work.planning` (and `wayfinding` related procedures) exposes triggered `interface-design` (visual direction, design plan, critique, related to `prototype`); `novel-work.implementation`, `fix.implementation`, and `tweak.implementation` expose triggered `interface-implementation` (applying agreed design, tokens/components, responsive and theme states, accessibility, consumer-facing UI text, build-time visual and structural inspection).
- **Load-bearing eval phrases:** Deduplication and prose tightening must preserve empirically proven triggers (for example, updating existing records and deleting finished captures before replying, treating supplied trial captures as raw outputs, preserving original source data, leaving another conversation's unfinished record uncommitted, and concrete examples in `unslop/SKILL.md`). If a targeted eval regresses after trimming a local reminder, restore the smallest phrase that recovers the passing behavior.

## Testing Decisions

- **Unit and contract tests:** Update and run `tests.test_work_system`, `tests.test_work_system_sessions`, `tests.test_work_system_compaction`, and `tests.test_project_context` (plus full `unittest` suite, lint, formatting, and strict typing) through `uv run --group dev`. Verify navigator state boundaries, deferred procedure/format loading, recovery guidance listing both GitHub records when applicable, and reduced rendered output on same-workflow moves.
- **Targeted behavioral evals per ticket:** Run the eval cases under `evals/cases/` covering the exact rules each ticket modifies (validated via `uv run --group eval python -m evals validate` and executed via `uv run --group eval python -m evals run`). Compare before/after results when any case fails or shows ambiguity.
- **Runtime and corpus measurement:** Record measured word counts before and after each ticket for affected files and rendered navigator states (local and GitHub trackers).

## Out of Scope

- Any edits to `skills/note-system/` (including `youtube.md`, `concept-integration.md`, `review.md`, and `note-system` `commit.md`).
- Session-tracked lazy loading for required `delivery` procedures.
- Splitting `## PR title and description` out of `github/delivery.md`.
- Build-time sync scripts or runtime composition for standalone Markdown references.
- Full-corpus (all 190 cases) eval sweeps beyond the targeted suites per ticket.

## Further Notes

Baseline measurements at `0626c5e`:

- In-scope files (`global-agents.md` + `unslop` + `work-system`): 23,260 words.
- Always-on baseline (`global-agents.md` + `unslop/SKILL.md` + `work-system/SKILL.md`): 2,431 words.
- `work-system` GitHub `tweak` (4 states total): 11,634 words (`delivery`: 5,583 words).
- `work-system` local `novel-work` (4 states total): 8,875 words (`delivery`: 3,666 words).

Target reductions across all four tickets: ~40 to 46% on always-on baseline, ~57 to 64% on 4-state GitHub `tweak`, ~44 to 53% on 4-state local `novel-work`, and ~33 to 42% on total in-scope corpus words.
