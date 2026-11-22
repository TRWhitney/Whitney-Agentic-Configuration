# Work-system layered settings and agent routing

## Problem Statement

`work-system` currently stores only one user preference (`merge_policy`) via an ad-hoc parser in
[project.py](../../skills/work-system/scripts/project.py), puts per-repository overrides only in
untracked `.git/work-system.json` (which is lost on re-clone), offers no structured way to pin
exact providers, models, and reasoning/effort options per workflow or subagent role, has no
conversational procedure or CLI for updating work-system settings, and provides no starter defaults
when deploying. Without exact model pinning and explicit fallback rules, agents can silently fall
back to unapproved models (such as a larger model the user does not want used) or coarse native
size tiers (`pro`/`flash`).

## Solution

Add a unified, validated settings layer to `work-system` with:

1. **Layered storage and repo-keyed overrides:**
   - Built-in defaults in `work-system` (standalone and provider-agnostic).
   - Runtime user settings file at `${XDG_CONFIG_HOME:-~/.config}/work-system/settings.json`
     (overridable via `WORK_SYSTEM_SETTINGS`).
   - Repo-keyed overrides stored inside that same `settings.json` under `repositories.<repo-key>`
     (where `<repo-key>` is the normalized `origin` remote `host/owner/repo`, or the canonical
     shared repo root path when no remote URL exists), so overrides survive deleting and
     re-cloning a repository without touching third-party repos or adding multi-machine sync.
   - Legacy `<git-common-dir>/work-system.json` remains supported as a local checkout fallback for
     existing `tracker`, `repository`, and `merge_policy` configurations.
   - Active conversation instructions always override saved settings.

2. **Exact-pinned agent profiles and workflow/subagent routing:**
   - Named profiles with human-readable slugs (for example `codex-gpt-6.1-sol-high`,
     `antigravity-gemini-4-neon-high`) mapping to explicit `{provider, model, options}` objects.
   - Ordered preference lists for:
     - Subagent roles: `research`, `implementation`, and `review` (`prefer_cross_family` plus
       per-axis `intent`, `engineering`, `comment`, `simplification`).
     - Workflow-level primary targets: `primary.mode` (`"switch"` default, `"advise"`, `"off"`)
       and `primary.workflows.<workflow>`.
   - Extensible `panels` map (`{"<name>": {"members": [...], "chair": "..."}}`) referencing the
     same `profiles` registry so upcoming multi-model council workflows fit without schema churn.
   - Strict fallback rule: never select an unapproved model or coarse native size alias (`pro`,
     `flash`, `flash_lite`). Use native `inherit` only when the current session already matches the
     exact pinned provider, model, and options; otherwise dispatch via the harness's exact-model
     tool. When a preferred profile hits usage limits or is unavailable, move to the next approved
     profile in the list and emit an explicit warning; if none are available, stop and warn.

3. **Scoped navigator rendering and global conversational `settings` procedure:**
   - `navigate.py` injects only the settings slice relevant to the active state/procedure:
     - `publish` and `pr-watch`: `merge_policy`
     - `research`, `delegate`, `review`: matching subagent routing block
     - workflow entry/active state (when `primary.mode != "off"` and a workflow target exists):
       primary agent routing block
   - Add `settings` as a global `triggered` procedure in `global-procedures.json` (excluded from
     `subagent-implementation`) whose cue activates strictly for work-system settings and not for
     application or repository configuration.
   - Add deterministic `navigate.py settings` subcommands (`show`, `set-merge-policy`,
     `set-profile`, `remove-profile`, `set-route`, `set-primary-mode`, `set-review-cross-family`,
     `unset`) with strict validation and atomic JSON writes.

4. **Seed-if-missing defaults on deploy:**
   - Track starter defaults in `config/work-system-settings.json`.
   - `scripts/deploy.py` seeds `${XDG_CONFIG_HOME:-~/.config}/work-system/settings.json` only when
     the file does not exist yet (respecting `--dry-run`). Existing user settings are never
     overwritten on deploy, preserving conversational updates.

## User Stories

1. As Whitney, I want `deploy.py` to seed initial work-system defaults on a fresh setup without
   overwriting my live settings later, so that defaults exist immediately while conversational
   changes persist across deploys.
2. As Whitney, I want to tell an agent in any workflow to update a work-system setting (global or
   for the current repository), without hijacking ordinary application configuration requests.
3. As Whitney, I want per-repository overrides stored by repository key in my user settings file,
   so they survive re-cloning and stay out of third-party repositories.
4. As Whitney, I want to pin exact provider, model, and effort/reasoning options per workflow and
   subagent role, with automatic primary switching and explicit warnings on usage-limit fallback,
   so unapproved models are never silently selected.
5. As Whitney, I want the profile registry to support multi-member panels later, so adding a
   council workflow next reuses the same settings schema.

## Implementation Decisions

### Schema and validation

```json
{
  "merge_policy": "manual",
  "agents": {
    "profiles": {
      "<slug>": {
        "provider": "<provider-id>",
        "model": "<exact-model-id>",
        "options": {"<provider-option-key>": "<str|int|float|bool>"}
      }
    },
    "subagents": {
      "research": ["<slug>"],
      "implementation": ["<slug>"],
      "review": {
        "prefer_cross_family": true,
        "intent": ["<slug>"],
        "engineering": ["<slug>"],
        "comment": ["<slug>"],
        "simplification": ["<slug>"]
      }
    },
    "primary": {
      "mode": "switch",
      "workflows": {
        "<workflow-name>": ["<slug>"]
      }
    },
    "panels": {
      "<panel-name>": {
        "members": ["<slug>"],
        "chair": "<slug>"
      }
    }
  },
  "repositories": {
    "<repo-key>": {
      "merge_policy": "when-ready",
      "agents": {}
    }
  }
}
```

- Every referenced `<slug>` must exist in the merged `agents.profiles` map after layering defaults,
  user settings, and the matching `repositories.<repo-key>` override.
- Unknown keys, invalid types, empty preference lists, or unknown workflow names in
  `primary.workflows` raise `NavigationError` naming the source file and invalid field.
- Deep-merge semantics: dicts merge recursively; lists and scalars replace; `null` in a repo
  override clears an inherited key back to default/unset.

### Architecture and component interfaces

Single settings owner: `skills/work-system/scripts/settings.py` (imported by `project.py` and
`navigate.py`; `project.py` continues exporting `user_settings_path()` and `merge_policy()` for
existing callers).

Example calls:

```python
resolved = settings.load_effective(project_settings_path, repo_key=settings.repository_key())
policy, source = resolved.merge_policy, resolved.merge_policy_source
intent_targets = resolved.subagent_routes.get("review.intent")
```

```bash
python3 navigate.py settings show
python3 navigate.py settings set-merge-policy when-ready --repo
python3 navigate.py settings set-profile codex-gpt-6.2-sol-high \
  --provider codex --model gpt-6.2-sol --option reasoningEffort=high
python3 navigate.py settings set-route review.engineering codex-gpt-6.2-sol-high antigravity-gemini-4-neon-high
python3 navigate.py settings unset merge_policy --repo
```

Core declarations in `skills/work-system/scripts/settings.py`:

```python
@dataclass(frozen=True)
class AgentProfile:
    slug: str
    provider: str
    model: str
    options: dict[str, str | int | float | bool]

def user_settings_path() -> Path: ...
def repository_key(cwd: Path | None = None) -> str: ...
def load_effective(
    project_settings: Path | None, *, repo_key: str | None = None
) -> EffectiveSettings: ...
def update_user_settings(mutator: Callable[[dict[str, object]], None]) -> Path: ...
```

- **Single writer and failure guarantee:** Only `update_user_settings()` writes `settings.json`.
  It acquires an exclusive lock beside `settings.json`, parses existing JSON, clones and mutates in
  memory, validates the complete resulting document (including cross-references for top-level and
  every `repositories.<key>` override), writes to a sibling temporary file with `fsync` and
  `allow_nan=False`, and atomically swaps via `os.replace`. If validation or I/O fails, the
  original `settings.json` remains untouched and the temp file is removed in `finally`.
- **Repository key detection:** Normalize `git remote get-url origin` for SSH/HTTP(S) remotes to
  `<host>/<path>` (lowercase, `.git` suffix and trailing `/` stripped). When no valid network
  remote URL exists, use `<git-common-dir>.parent` when the common Git dir is `.git`,
  `core.worktree` from `<git-common-dir>/config` when configured for a separate Git dir, otherwise
  `<git-common-dir>` itself (so worktrees always share one stable key), or `non_git_root()`
  outside Git.
- **Deployment seeding:** `scripts/deploy.py` validates `config/work-system-settings.json` once
  during preflight via isolated Python (`-I`) using `work-system/scripts/settings.py`, acquires
  the same settings lock file (`.settings.json.lock`), re-checks path components for symlinks and
  source-checkout containment right before publication, and publishes via atomic create-if-absent
  (`os.link` from an `fsync`-ed sibling temp file, catching `FileExistsError`) so existing or
  concurrently created user settings are never overwritten and no partial file is ever exposed.
- **Global procedure scope:** Add `settings` in `skills/work-system/references/global-procedures.json`
  with `status: "triggered"`, `exclude-workflows: ["subagent-implementation"]`, and an explicit cue
  restricting activation to work-system settings rather than application or repository config.

### Agreed starter defaults (`config/work-system-settings.json`)

- `merge_policy`: `"manual"`
- `agents.profiles`:
  - `"codex-gpt-6.2-sol-high"`: `{"provider": "codex", "model": "gpt-6.2-sol", "options": {"reasoningEffort": "high"}}`
  - `"antigravity-gemini-4-neon-high"`: `{"provider": "antigravity", "model": "gemini-4-neon", "options": {"thought_level": "high"}}`
- `agents.subagents`:
  - `research`: `["codex-gpt-6.2-sol-high", "antigravity-gemini-4-neon-high"]`
  - `review`: `prefer_cross_family: true`, and `intent`, `engineering`, `comment`, `simplification` each set to `["codex-gpt-6.2-sol-high", "antigravity-gemini-4-neon-high"]`
- `agents.primary`: `{"mode": "switch", "workflows": {}}`
- `agents.panels`: `{}`

## Testing Decisions

- **Unit tests (`tests/test_work_system_settings.py`, `tests/test_work_system.py`,
  `tests/test_deploy.py`):**
  - Layered precedence (`defaults < user < repo-keyed < .git/work-system.json`), deep-merge and
    `null` clearing, remote URL normalization (SSH, HTTPS, `.git`, case) and worktree key parity.
  - Strict validation failures (unknown keys, bad `merge_policy`, dangling profile slugs, empty
    preference lists, invalid option types) preserving existing file bytes on failed writes.
  - Atomic CLI mutations (`set-merge-policy`, `set-profile`, `remove-profile`, `set-route`,
    `set-primary-mode`, `set-review-cross-family`, `unset`, `show`) for both user and `--repo`
    scopes.
  - Scoped rendering: `publish`/`pr-watch` show `merge_policy`; `research`/`delegate`/`review` show
    their configured subagent profiles and strict fallback/pinning rules; workflow states show
    primary routing only when configured and `mode != "off"`; unconfigured slots emit no clutter.
  - Global `settings` procedure availability across standard workflows and exclusion from
    `subagent-implementation`.
  - `deploy.py` seeds `settings.json` when missing (including `--dry-run`) and leaves existing
    `settings.json` untouched even when locally modified.
- **Behavioral evals (`evals/cases/`):**
  - Task case: conversational request to configure a work-system setting (profile + review route or
    repo-scoped merge policy) loads the global `settings` procedure, uses `navigate.py settings`,
    persists valid JSON in `WORK_SYSTEM_SETTINGS`, and keeps the repo working tree clean.
  - Control case: request to change an application configuration setting (for example a service
    port or app config file) routes normally (`tweak`) and does NOT load the `settings` procedure
    or touch `WORK_SYSTEM_SETTINGS`.

## Out of Scope

- Multi-machine settings sync or committed per-repository settings files.
- State-level primary overrides (`workflow.state` keys in `primary.workflows`).
- Council / multi-model panel execution workflow (only the `panels` schema slot is reserved here).
- Automatic live catalog validation against external providers inside `settings.py` (provider
  availability is checked at runtime via harness tools such as `orchestrator_capabilities`).

## Further Notes

- Applies [docs/project.md](../../docs/project.md) support commitments: `work-system` and its
  settings layer stay tool-neutral and work across Codex, Claude Code, Gemini CLI, and Antigravity
  even when deployed standalone without this repository.
