# Retrospective procedure

Audit observed friction from recent work and prepare concrete, prioritized environment and
process hardening proposals. Keep discovery and proposal presentation strictly read-only.

## Audit observed evidence

Inspect concrete sources from the effort: recent git commits and diffs, work records, review or
validation failures, test and tooling configuration, operating scripts, and developer or agent
documentation.

Identify real friction backed by evidence:

- Repeated mistakes, regressions, or fix-after-fix commit cycles sharing a root cause.
- Slow, brittle, or blind feedback loops (missing checks, commands omitted from the standard
  suite, flaky setup, or undocumented prerequisites).
- Outdated operating commands, broken references, or unclear conventions that caused detours.
- Obsolete workarounds or prose reminders that existing linters, type checkers, or tests already
  enforce.

Do not invent generic advice unsupported by observed repository or session evidence.

## Rank hardening and pruning proposals

Order proposals using the recurrence-prevention hierarchy, preferring changes that eliminate or
automate checks over adding prose rules:

1. **Structural or tooling fix:** Remove the failure mode, derive duplicated definitions from one
   source, or automate repeated manual setup and checks.
2. **Types or boundary validation:** Reject invalid inputs or states where they enter the system.
3. **Automated check:** Add or extend a linter rule, unit/integration test, or behavioral eval in
   the project's normal suite.
4. **Concise documentation or instruction update:** Update existing operating docs, rule tables,
   or agent instructions only when the rule still depends on judgment and no practical check can
   enforce it.
5. **Prune obsolete or redundant rules:** Remove stale commands, retired workarounds, and prose
   reminders already enforced by automation so instructions stay lean instead of accreting rules.

## Respect boundaries before acting

- Do not edit repository files, run destructive cleanup, or create a committed `retro.md` file
  during discovery or answer.
- Flag any proposal that touches protected files (`AGENTS.md`, `.github`, `README`, `LICENSE`) as
  requiring explicit permission.
- Separate bounded hardening items (ready for `implementation` once approved) from substantial
  design changes (which belong in `novel-work.planning`).

## Result

Move to `answer` and present a concise, ranked list of proposals. For each proposal, state the
observed evidence (commits, files, or check results), the concrete change, target file(s),
tradeoff, and whether protected-file permission is needed. Ask which items, if any, I want to
apply:

- If I want the audit only or decline all proposals, finish through `answered` (`complete`).
- If I approve bounded hardening items, move to `implementation` and deliver them through normal
  validation, review, and commit.
- If an approved item requires architectural or product design, route to `novel-work.planning`.
