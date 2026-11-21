# 05 Cross-model review and harness-aware GitHub tracking

**What to build:** Update `skills/work-system/references/procedures/review.md` to prefer
cross-model independent review when another provider is available while preserving single-agent
behavior, and update `skills/work-system/references/providers/github/record.md` to use
harness-provided PR/issue tools when available and `gh` CLI otherwise.

**Blocked by:** [02 Agent-agnostic instructions and project docs](02-agent-agnostic-instructions.md)

**Status:** complete

- [x] `skills/work-system/references/procedures/review.md` instructs agents to prefer another
      provider/model family for independent review when available in the harness, use a
      fresh-context subagent of the current provider otherwise, and fall back to self-review
      without claiming independence when fresh contexts are unavailable.
- [x] `skills/work-system/references/providers/github/record.md` uses harness-provided PR/issue
      tools when available and falls back to `gh` CLI otherwise, without breaking existing GitHub
      eval cases or `gh` CLI guidance.
- [x] `docs/agent-evaluations.md` documents the new `--driver` and `--judge-driver` options.
- [x] Full repository test suite, lint, type check, and eval validation pass.

## Accepted sources

- [Specification](../spec.md#3-agent-agnostic-instructions-and-project-agreements)
- [Project record](../../../docs/project.md)

## Completion evidence

- Updated `review.md`, `providers/github/record.md`, and `docs/agent-evaluations.md`. Full
  lint, format, mypy (101 files), eval validation (190 cases), and unit tests pass.
