# Multi-agent support across Codex, Claude, and Gemini

## Problem Statement

This configuration repository was developed and verified primarily with OpenAI Codex and GPT.
Running it under Gemini (through Antigravity in T3 Code) or on a machine without Codex exposes
four concrete problems:

1. Deployment writes both `~/.gemini/GEMINI.md` and `~/.gemini/AGENTS.md` in the shared Gemini
   home. Antigravity loads both files and injects global instructions twice on every turn.
2. `work-system`'s navigator checks only `CODEX_THREAD_ID` and `CLAUDE_CODE_SESSION_ID`, ignores
   `ANTIGRAVITY_CONVERSATION_ID` and `T3CODE_THREAD_ID`, writes state to `~/.codex/work-system/state/`
   for non-Claude agents, and prints damaged-state recovery guidance when a conversation ID is
   merely missing.
3. Shared instructions contain Codex-only wording (`request_user_input`, spawned-subagent routing
   restricted to system/developer instructions) and hardcode `gh` CLI calls even when a harness
   exposes native PR/issue tools.
4. The evaluation suite hardcodes `openai-codex`, `CodexDriver`, and `$CODEX_HOME`, blocking
   Gemini evaluation, cross-family judging, and future Claude evaluation.

## Solution

Make deployment, workflow state storage, shared instructions, review dispatch, GitHub tracking,
and the evaluation runner work across Codex, Claude Code, and Gemini/Antigravity regardless of
which subset of agents a user has installed.

## User Stories

1. As a user running Gemini in Antigravity (or Gemini CLI), I want global instructions loaded once
   and `work-system` conversation state detected and stored outside `~/.codex/`.
2. As a user with any subset of Codex, Claude Code, or Gemini installed, I want instructions,
   deployment, subagent routing, and evaluation commands to work without requiring Codex.
3. As a maintainer of agent instructions, I want to run evaluations and blinded judging across
   different model families (Codex and Antigravity, with an extensible driver interface for Claude).
4. As a user with multiple providers in T3 Code, I want independent review to support cross-model
   review when another provider is available while still working cleanly with a single agent.

## Implementation Decisions

### 1. Deployment deduplication and vendor-neutral validation (`scripts/deploy.py`)

- Official Antigravity documentation (`https://antigravity.google/docs/rules.md`) confirms that
  Antigravity loads `~/.gemini/GEMINI.md` as a standalone global rule file, and T3 Code symlinks
  `~/.gemini/GEMINI.md` into its Antigravity profile.
- Both `gemini` and `antigravity` targets use `GEMINI.md` as their shared global instruction file
  under `--gemini-home` (`~/.gemini`).
- Ownership of `~/.gemini/GEMINI.md` remains safe when deploying `gemini`, `antigravity`, or `all`:
  - Both targets track `instructions_hash` for `GEMINI.md` in their own state files so deploying
    either target alone or both together does not conflict.
  - When upgrading an existing `antigravity` deployment that previously managed `~/.gemini/AGENTS.md`
    (recorded via legacy `instructions_file` or prior state), `deploy.py` removes `~/.gemini/AGENTS.md`
    only if its bytes still match the recorded managed hash (or with `--force`). Locally edited or
    unowned `~/.gemini/AGENTS.md` files are preserved and reported rather than overwritten or deleted.
- `_validate_skill()` requires `SKILL.md` and matching frontmatter `name`. `agents/openai.yaml`
  remains supported and preserved in repository skills for Codex, but is not a hard blocker for
  skills that do not need Codex metadata.

### 2. Multi-agent conversation detection and state isolation (`skills/work-system/scripts/`)

#### Calling examples and responsibilities

```python
# Automatic conversation detection order (explicit --conversation always wins):
# 1. CODEX_THREAD_ID
# 2. CLAUDE_CODE_SESSION_ID
# 3. ANTIGRAVITY_CONVERSATION_ID
# 4. T3CODE_THREAD_ID
conversation = sessions.conversation_id(args.conversation)

# State directory selection:
# 1. WORK_SYSTEM_STATE_DIR (explicit override for tests or custom setups)
# 2. Active Codex session (CODEX_THREAD_ID or explicit CODEX_HOME without other active agent):
#    $CODEX_HOME/work-system/state or ~/.codex/work-system/state
# 3. Active Claude session (CLAUDE_CODE_SESSION_ID or explicit CLAUDE_CONFIG_DIR):
#    $CLAUDE_CONFIG_DIR/work-system/state or ~/.claude/work-system/state
# 4. Active Antigravity/Gemini session (ANTIGRAVITY_CONVERSATION_ID, ANTIGRAVITY_AGENT,
#    or explicit GEMINI_HOME):
#    $GEMINI_HOME/work-system/state or ~/.gemini/work-system/state
# 5. Inferred installation home when running from an installed skill copy
#    (<home>/skills/work-system or <home>/config/skills/work-system):
#    <home>/work-system/state
# 6. Generic fallback when none of the above apply:
#    $XDG_STATE_HOME/work-system/state or ~/.local/state/work-system/state
state_dir = sessions.location()
```

- Single writer: `sessions.py` owns conversation-ID resolution and state-directory selection for
  `navigate.py` and `compaction.py`.
- `sessions.ConversationIdError` (subclass of `core.NavigationError`) distinguishes missing or
  invalid conversation IDs from damaged saved state. `navigate.py resume` attaches damaged-state
  `recovery_guidance(provider)` only when reading or validating saved state fails, never for
  `ConversationIdError`.
- Existing Codex and Claude compaction hooks in `compaction.py` continue to clear inherited
  conversation IDs (`CODEX_THREAD_ID`, `CLAUDE_CODE_SESSION_ID`, `ANTIGRAVITY_CONVERSATION_ID`,
  `T3CODE_THREAD_ID`) before invoking `navigate.py resume` for the target application.

### 3. Agent-agnostic instructions and project agreements

- `docs/project.md` records the agreed commitment: configuration, deployment, skills, workflow
  navigation, and evaluations work across Codex, Claude Code, and Gemini/Antigravity regardless of
  which agents a user has installed.
- `config/global-agents.md`: Replace `'request_user_input'` with harness-agnostic guidance
  ("Do not add a timeout when asking me for input.").
- `skills/work-system/SKILL.md`: Update `Route spawned implementation subagents` so it applies
  whenever the agent is a spawned implementation subagent authorized to edit repository files
  (whether identified by system/developer instructions or by a parent assignment instructing it to
  start `subagent-implementation`), while still excluding the primary agent when Whitney asks it
  to delegate work.
- `skills/work-system/references/procedures/commit.md`: Keep the verified-attribution rule intact.
  Do not invent a `Co-authored-by` email for Gemini or Antigravity because Google publishes no
  official noreply email convention for them.
- `skills/work-system/references/procedures/review.md`: Prefer a different provider/model family
  for independent review when another provider is available in the harness; otherwise use a
  fresh-context subagent of the current provider, and fall back to self-review (never claiming
  independence) when fresh contexts are unavailable.
- `skills/work-system/references/providers/github/record.md`: Use harness-provided issue and pull
  request tools when available, and `gh` CLI otherwise; generalize the model-prefix example to
  reflect multi-model use.
- `docs/deployment.md` and `skills/work-system/references/compaction-hooks.md`: Document the single
  `~/.gemini/GEMINI.md` deployment, automatic `ANTIGRAVITY_CONVERSATION_ID` detection, and
  per-agent state locations.

### 4. Provider-agnostic evaluation framework and Antigravity driver (`evals/`)

#### Calling examples and responsibilities

```python
# CLI usage:
# Existing Codex default continues working unchanged:
#   uv run --group eval python -m evals run --model gpt-6.1-sol --case <id>
# Antigravity candidate and/or cross-family judge:
#   uv run --group eval python -m evals run \
#     --driver antigravity --model gemini-4-neon \
#     --judge-driver codex --judge-model gpt-6.1-sol --case <id>
#   uv run --group eval python -m evals.calibrate \
#     --driver antigravity --model gemini-4-neon --examples evals/calibration/unslop-writing.json

# Driver registry contract (evals/drivers.py):
from evals.drivers import build_driver_factory, check_driver_available, driver_metadata

check_driver_available("antigravity")
factory = build_driver_factory("antigravity")
judge_factory = build_driver_factory(
    "antigravity",
    read_only=True,
    instructions=judge_instructions,
    output_schema=schema,
)
```

- `evals/drivers.py` owns driver lookup, availability validation, and report runtime metadata
  (`codex`, `antigravity`, extensible registry for future `claude`).
- `evals/__main__.py`, `evals/calibrate.py`, `evals/repair.py`, `evals/runner.py`, and
  `evals/assessment.py` resolve drivers through `evals/drivers.py` rather than importing
  `openai-codex` or `CodexDriver` unconditionally. Selecting `--driver antigravity` does not
  require `openai-codex` to be installed.
- `evals/fixtures.py`:
  - `Workspace.environment()` sets `WORK_SYSTEM_EVAL_HOME` and `WORK_SYSTEM_STATE_DIR` alongside
    `CODEX_HOME` and `GEMINI_HOME` so any driver's isolated runtime reads the disposable home and
    never touches the user's real config directories.
  - `Workspace.install_subject()` installs `AGENTS.md`, `GEMINI.md` (only for single-file
    non-Antigravity layouts when needed, or `GEMINI.md` + `config/skills/` for Antigravity
    without duplicate `AGENTS.md` + `GEMINI.md` injection), and exposes `delegate-fixture` and
    `work-system-navigate` wrappers on `$PATH` inside `home/bin/`.
  - `Workspace.navigate()` sets `WORK_SYSTEM_STATE_DIR` and passes `--conversation <thread>` so
    seeding and commit checks work identically across drivers.
- Decouple the 6 cases referencing `$CODEX_HOME` (`delegate-explicit-file-and-git-permissions.json`,
  `gui-state-selection.json`, `initial-review-without-priming.json`,
  `parent-red-before-delegation.json`, `worker-completes-valid-assignment.json`,
  `worker-invalid-supplied-test.json`) by using `delegate-fixture` on `PATH`, `work-system-navigate`
  (or `$WORK_SYSTEM_EVAL_HOME/skills/work-system/scripts/navigate.py`), and `WORK_SYSTEM_EVAL_HOME`
  (with `CODEX_HOME` fallback) in private grader checks.
- `evals/antigravity.py` implements `AntigravityDriver` conforming to `evals.runner.Driver`:
  - Locates the `antigravity` executable via `ANTIGRAVITY_EXECUTABLE` / `ANTIGRAVITY_AGENTAPI_EXE`
    / `PATH` (or T3 Code's installed tool path) and isolates its `GEMINI_HOME` and app-data
    directory inside the disposable workspace (copying only the OAuth token if present, never
    mutating live user data).
  - Runs headless turns using `antigravity --print --output-format stream-json --model <model>`
    (with `--conversation` for multi-turn continuity, `--sandbox` and read-only settings for
    isolation, `--json-schema` for structured judge outputs, and `bwrap` network/filesystem
    isolation probe when available).
  - Parses streamed JSON events into `Observation` (reply text, token usage, shell commands,
    exit codes, file edits, subagent calls, and recording coverage).
  - Raises an explicit `ValueError` on `compact()` when the runtime exposes no programmatic
    compaction command so compaction integration tests never falsely pass.

## Testing Decisions

- Add focused red-green unit tests in:
  - `tests/test_deploy.py` (single `~/.gemini/GEMINI.md` for both `gemini` and `antigravity`,
    safe migration/cleanup of previously managed `~/.gemini/AGENTS.md`, preserving unowned/edited
    `AGENTS.md`, optional `agents/openai.yaml`).
  - `tests/test_work_system_sessions.py` and `tests/test_work_system_compaction.py`
    (`ANTIGRAVITY_CONVERSATION_ID`, `T3CODE_THREAD_ID`, per-agent state homes, generic fallback
    without Codex, clean error without damaged-state text for missing conversation ID, isolation
    from inherited Antigravity env vars).
  - `tests/test_eval_drivers.py` and `tests/test_eval_antigravity.py` (driver registry, CLI
    `--driver` and `--judge-driver` selection without `openai-codex`, Antigravity event parsing,
    multi-turn conversation reuse, structured schema handling, isolation failure reporting, and
    decoupled fixture checks).
- Run `uv run --group dev python -m unittest discover -s tests`, `uv run --group dev ruff check`,
  `uv run --group dev mypy`, and `uv run --group eval python -m evals validate`.
- Run live cross-family calibration and a small baseline slice of cases with Gemini Neon if
  isolated Antigravity auth works on this machine; otherwise document the exact auth or runtime
  limit in `docs/research/multi-agent-eval-baseline.md`.

## Out of Scope

- Rewriting `work-system` or `unslop` prose to trim GPT-tuned wording before empirical Gemini
  baseline data exists.
- Implementing a live-verified Claude Code eval driver (the driver registry will accommodate it,
  but Claude Code is not installed on this machine).
- Automatic Antigravity compaction hooks until T3 Code's global `hooks.json` linking and
  Antigravity compaction events are supported and verified.
