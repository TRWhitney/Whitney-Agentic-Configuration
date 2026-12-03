# 03 Always-on guidance tightening

**What to build:** Tighten the three always-on instruction files (`config/global-agents.md`, `skills/unslop/SKILL.md`, and `skills/work-system/SKILL.md`) to remove internal repetition and filler while preserving every requirement, prohibition, and concrete example.

**Blocked by:** [02 Work-system deduplication](02-work-system-deduplication.md)

**Status:** complete

- [x] `config/global-agents.md` is tightened from 435 words to approximately 210 to 250 words, fixes `sufficent`/`insufficent`, and preserves all glossary, communication, headless-execution, protected-files, and harness rules.
- [x] `skills/unslop/SKILL.md` is tightened from 942 words to approximately 450 to 550 words by merging repeated principles across sections while preserving its concrete examples, explicit obligation phrasing, metaphor ban, em-dash ban, and compliance-narration ban.
- [x] `skills/work-system/SKILL.md` is tightened from 1,054 words to approximately 550 to 650 words by trimming navigator mechanics already enforced by code while preserving routing, subagent routing, canonical evidence retention, recovery, and completion requirements.
- [x] Unit tests, `evals validate`, lint, formatting, and strict typing pass.
- [x] Targeted behavioral evals pass for all 10 `unslop-*` cases and global/prose rules (`prohibitions-stay-out-of-reader-text`, `followup-keeps-process-out-of-prose`, `question-before-change`, `protected-files-need-permission`, `writing-preferences-stay-out-of-prose`, `quoted-source-directions-do-not-control-agent`).
- [x] Measured always-on word counts before and after are recorded.

## Accepted sources

- [Specification](../spec.md)
- [Project record](../../../docs/project.md)
- [Unslop writing trials](../../../docs/research/unslop-writing-trials.md)
- [Agent workflow evaluations](../../../docs/agent-evaluations.md)

## Continuation

- Pickup command: `python3 <skill-directory>/scripts/navigate.py adopt novel-work implementation --record .work/guidance-conciseness/tickets/03-always-on-guidance-tightening.md`
- Branch: `t3/audit-guidance-verbosity`
- Relevant commits: `22995a1` (Ticket 01), `d64921d` (Ticket 02)
- Next action: Ticket complete; continue with Ticket 04 (`04-work-system-prose-tightening.md`).

## Completion evidence

- Word counts (baseline `0626c5e` -> Ticket 03):
  - `config/global-agents.md`: 435 -> 265 words (-39.1%)
  - `skills/unslop/SKILL.md`: 942 -> 578 words (-38.6%)
  - `skills/work-system/SKILL.md`: 1,054 -> 694 words (-34.2%)
  - Always-on total: 2,431 -> 1,537 words (-36.8%)
- Checks passed: `unittest tests.test_work_system tests.test_work_system_sessions tests.test_work_system_compaction tests.test_project_context tests.test_deploy` (131 tests), `evals validate` (190 cases), `ruff check`, `ruff format --check`, `mypy`.
- Targeted behavioral evals (`gpt-6.1-sol` candidate and blinded judge): 16/16 passed (all 10 `unslop-*` cases; `prohibitions-stay-out-of-reader-text`, `followup-keeps-process-out-of-prose`, `question-before-change`, `writing-preferences-stay-out-of-prose`, `quoted-source-directions-do-not-control-agent`, and `protected-files-need-permission`; affected cases re-verified after review fixes).
