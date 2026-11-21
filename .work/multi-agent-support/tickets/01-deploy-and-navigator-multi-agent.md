# 01 Multi-agent deployment and navigator state

**What to build:** Deduplicate Gemini/Antigravity global instructions to `~/.gemini/GEMINI.md` in
`scripts/deploy.py` with safe cleanup of previously managed `~/.gemini/AGENTS.md`, allow skills
without `agents/openai.yaml`, detect Antigravity and T3 Code conversation IDs in `work-system`,
route workflow state to each agent's own directory (with a non-Codex fallback), and stop printing
damaged-state recovery guidance when a conversation ID is missing.

**Blocked by:** none

**Status:** complete

- [x] Deploying `gemini`, `antigravity`, or `all` writes only `~/.gemini/GEMINI.md` (not a
      duplicate `~/.gemini/AGENTS.md`) and both targets deploy cleanly in any order without
      ownership conflicts.
- [x] Upgrading an existing `antigravity` deployment that previously owned `~/.gemini/AGENTS.md`
      removes that file only if its hash matches the recorded managed hash (or with `--force`),
      leaving locally modified or unowned `~/.gemini/AGENTS.md` untouched.
- [x] `scripts/deploy.py` accepts skills without `agents/openai.yaml` while preserving existing
      metadata files.
- [x] `skills/work-system/scripts/sessions.py` detects `CODEX_THREAD_ID`,
      `CLAUDE_CODE_SESSION_ID`, `ANTIGRAVITY_CONVERSATION_ID`, and `T3CODE_THREAD_ID` in priority
      order, respects explicit `--conversation`, and stores state in the active agent's home
      (`WORK_SYSTEM_STATE_DIR`, Codex, Claude, Gemini/Antigravity, inferred skill home, or
      XDG state directory) without falling back to `~/.codex` for non-Codex users.
- [x] `navigate.py resume` without a conversation ID reports the missing ID without printing
      damaged-state recovery guidance, while genuine damaged state still returns tracker record
      guidance.
- [x] `compaction.py` clears inherited Antigravity/T3 conversation variables when recovering Codex
      or Claude sessions, and unit tests pass under both clean and Antigravity environments.

## Accepted sources

- [Specification](../spec.md#1-deployment-deduplication-and-vendor-neutral-validation-scriptsdeploypy)
- [Specification](../spec.md#2-multi-agent-conversation-detection-and-state-isolation-skillswork-systemscripts)
- [Project record](../../../docs/project.md)

## Completion evidence

- `tests.test_deploy`, `tests.test_work_system_sessions`, `tests.test_work_system_compaction`,
  and `tests.test_work_system` (131 tests) pass.
- `uv run python scripts/deploy.py --dry-run` confirms `antigravity` updates `~/.gemini/GEMINI.md`
  and removes obsolete managed `~/.gemini/AGENTS.md`.
