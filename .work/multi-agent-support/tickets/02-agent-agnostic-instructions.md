# 02 Agent-agnostic instructions and project docs

**What to build:** Remove Codex-only assumptions from `config/global-agents.md` and
`skills/work-system/SKILL.md`, record the multi-agent support commitment in `docs/project.md`, and
update `docs/deployment.md` and `skills/work-system/references/compaction-hooks.md` to match the
new deployment and navigator behavior.

**Blocked by:** [01 Multi-agent deployment and navigator state](01-deploy-and-navigator-multi-agent.md)

**Status:** complete

- [x] `config/global-agents.md` replaces the Codex-specific `'request_user_input'` tool name with
      tool-neutral wording.
- [x] `skills/work-system/SKILL.md` allows spawned implementation subagents to enter
      `subagent-implementation` whether their role comes from system/developer instructions or
      from a parent assignment instructing them to start `subagent-implementation`, while keeping
      the primary agent excluded.
- [x] `docs/project.md` records the agreed multi-agent support commitment across Codex, Claude
      Code, and Gemini/Antigravity regardless of which agents a user has installed.
- [x] `docs/deployment.md` and `skills/work-system/references/compaction-hooks.md` accurately
      describe single `~/.gemini/GEMINI.md` deployment, automatic `ANTIGRAVITY_CONVERSATION_ID`
      detection, and per-agent workflow state directories.
- [x] `skills/work-system/references/procedures/commit.md` retains its verified-attribution rule
      without inventing an unverified email for Gemini.

## Accepted sources

- [Specification](../spec.md#3-agent-agnostic-instructions-and-project-agreements)
- [Project record](../../../docs/project.md)

## Completion evidence

- Updated `config/global-agents.md`, `skills/work-system/SKILL.md`, `docs/project.md`,
  `docs/deployment.md`, and `skills/work-system/references/compaction-hooks.md`; verified with
  `tests.test_work_system` and live Gemini 4 Neon worker run (`worker-completes-valid-assignment`).
