# Deployment

Run the deployment script from the repository root:

```bash
uv run python scripts/deploy.py
```

The default command deploys the guidance in `config/global-agents.md`, the skills under
`skills/`, and skills declared in `config/external-skills.json` to all supported locations:

| Target | Global instructions | Skills |
| --- | --- | --- |
| Codex | `~/.codex/AGENTS.md` | `~/.codex/skills/` |
| Claude Code | `~/.claude/CLAUDE.md` | `~/.claude/skills/` |
| Gemini CLI | `~/.gemini/GEMINI.md` | `~/.gemini/skills/` |
| Antigravity in T3 Code | `~/.gemini/GEMINI.md` | `~/.gemini/config/skills/` |

These are personal configuration locations, shared across projects. Deployment prepares files
for Claude and Gemini even when their executables are not installed. It does not install or
sign in to an agent. The guidance and skills have the same content in each destination.
Python bytecode caches are excluded from copies and ownership hashes.

Deploy one target with `--application codex`, `--application claude`, `--application gemini`, or
`--application antigravity`. `--application all` is the default. `--codex-home`, `--claude-home`,
and `--gemini-home` override the destination directories. Codex also respects `CODEX_HOME`;
Claude respects `CLAUDE_CONFIG_DIR`. Gemini CLI and Antigravity share `--gemini-home`.

Deployment checks all selected destinations for conflicts before copying files. It records
content hashes so later runs update or remove only managed content. Each home uses
`.whitney-workflow-deployment.json`; Gemini CLI uses `.whitney-workflow-deployment-gemini.json`
to keep its ownership separate from Antigravity in their shared home. Locally edited or unowned
files require `--force` before replacement. `--dry-run` previews changes without writing them.

Unslop is maintained in `skills/unslop/`. Deployment replaces the previously managed external
copy with this version. Its upstream attribution and license notice are in
`skills/unslop/attribution.txt`.

The native personal locations are documented in
[Claude Code memory](https://code.claude.com/docs/en/memory),
[Claude Code skills](https://code.claude.com/docs/en/skills),
[Gemini CLI context](https://geminicli.com/docs/cli/gemini-md/), and
[Gemini CLI skills](https://geminicli.com/docs/cli/skills/).

## Gemini in T3 Code

The installed T3 Code build `0.1.12-nightly.20261120.5009` supports Gemini through its
Antigravity provider. T3 Code links `~/.gemini/GEMINI.md` and `~/.gemini/config/skills/` into
its private profile. Because Antigravity reads both `GEMINI.md` and `AGENTS.md`, Gemini CLI and
Antigravity share `~/.gemini/GEMINI.md` so global rules are loaded once. Upgrading from an older
Antigravity deployment removes a previously managed `~/.gemini/AGENTS.md` while leaving locally
edited or unowned copies untouched. T3 Code reads the real `~/.gemini` directory, so a
`--gemini-home` override is useful for isolated deployment checks rather than changing where
T3 Code looks.

In T3 Code Settings, add or enable Antigravity, install it if prompted, and sign in with your
Google account or select Gemini API key authentication. Select a Gemini model for the thread.
Provider installation and authentication are separate from deploying this repository's files.

Inside T3 Code, work-system prioritizes `T3CODE_THREAD_ID` and stores thread state in
`$XDG_STATE_HOME/work-system/state/` (default `~/.local/state/work-system/state/`) so switching
providers within the same T3 Code thread shares workflow state automatically. Outside T3 Code,
Antigravity uses `ANTIGRAVITY_CONVERSATION_ID` under `$GEMINI_HOME/work-system/state/` (or
`~/.gemini/work-system/state/` when `GEMINI_HOME` is unset). If a runtime provides no conversation
ID, pass `--conversation <id>` with a unique, stable ID for the thread; subsequent commands
preserve that argument. To pick up an existing effort or individual ticket in a new thread or
another agent, run `navigate.py adopt <workflow> <state> --record <path-or-url>`. Automatic
compaction hook setup currently targets Codex and Claude Code only.

## Work-system settings

Runtime work-system preferences (such as `merge_policy`, named agent/model profiles, workflow
primary routing, subagent routing, council panels, and repo-keyed overrides) live outside this
repository at `${XDG_CONFIG_HOME:-~/.config}/work-system/settings.json` (overridable with
`WORK_SYSTEM_SETTINGS`).

When `config/work-system-settings.json` is present, `scripts/deploy.py` validates it and seeds the
destination file only if it does not exist yet (honoring `WORK_SYSTEM_SETTINGS` and
`XDG_CONFIG_HOME`). Research and all four review roles list GPT-6.3 Astra first and Gemini 4
Neon second, both at high effort. Reviews prefer a different model family from the primary
agent, so an OpenAI primary gets Neon when available.

The default council includes Astra, Neon, and Claude Opus 5.5 with no chair. Later deployments
preserve live settings. To set up the council on an older installation, check
`navigate.py settings show` and use the profile names already configured there. If the Neon
profile exists but Astra or Opus is missing, run the relevant profile command before setting
the panel.

```sh
navigate.py settings set-profile codex-gpt-6.3-astra-high --provider codex --model gpt-6.3-astra --option reasoningEffort=high
navigate.py settings set-profile antigravity-claude-opus-5-5-high --provider antigravity --model claude-opus-5-5 --option thought_level=high
navigate.py settings set-panel default codex-gpt-6.3-astra-high antigravity-gemini-4-neon-high antigravity-claude-opus-5-5-high
```

Inspect or update settings at runtime with `navigate.py settings show` and its `set-*`/`unset`
subcommands (including `set-panel`, `unset panel.<name>`, and `unset panel-chair.<name>`; add
`--repo` to store a repo-keyed override inside `settings.json` without modifying the repository
checkout).

## Repository project records

Work-system uses `docs/project.md` for shared project agreements. To inspect the reference,
run from that repository:

```sh
python3 ~/.codex/skills/work-system/scripts/navigate.py project
```

The command identifies the document without creating files or changing tracker settings.
Link existing detailed documentation from `docs/project.md`.

Workflow start, resume and compaction recovery identify the project document alongside the
effort record. Project planning appears among the planning state's procedures. Release plans
are optional; link a relevant plan from the effort's accepted sources when one exists. Missing
project or release records do not by themselves prevent otherwise specified routine work.

## Compaction recovery

Deployment configures compaction recovery hooks for both Codex and Claude Code, including
when their skills are already current. `--dry-run` previews hook setup without writing
configuration. Existing hooks and settings are preserved. Review and trust the Codex hook
through its `/hooks` interface; deployment does not bypass trust.

To configure a hook separately after installation:

```sh
python3 ~/.claude/skills/work-system/scripts/compaction.py configure --application claude
```

The script registers that installed copy's recovery command; keep the directory in place.

Setup preserves other hooks and settings. Add `--dry-run` to inspect the proposed configuration,
or `--config-home PATH` to select another application home. Codex writes `hooks.json` under
`CODEX_HOME`, normally `~/.codex`. Claude writes `settings.json` under `CLAUDE_CONFIG_DIR`, normally
`~/.claude`. Review and trust the Codex hook through `/hooks`; setup does not bypass trust.

The hook reloads the active workflow after compaction and points to its existing work record.
It preserves no transcript copy. Keep decisions and next work current in that record. Manual
`navigate.py resume` remains available when hooks are disabled or unavailable.

[Native trials and limits](research/compaction-recovery-trials.md).

## YouTube setup

Configure YouTube acquisition from a host terminal with:

```bash
python3 scripts/configure_youtube.py
```

The script checks existing `yt-dlp`, `ffmpeg`, and `ffprobe` installations, browser-cookie
configuration, supported Deno/Node runtimes, and EJS solver availability. It offers detected
browser profiles and runtime paths when a selection is missing. Each configuration change shows
its destination and proposed options, then asks for confirmation. Declining leaves that setting
unchanged. Missing tool installations remain reported prerequisites.

An installed Obsidian Flatpak is checked automatically. Proposed remedies cover host-config
forwarding, read-only access to the selected cookie source, and PATH entries for existing tools.
Restart Obsidian after accepting a Flatpak permission or environment change. Use `--native-only`
to check just the host, or `--flatpak-app <app-id>` to select another Flatpak target.

Run a read-only check, optionally testing a particular video's access and format extraction:

```bash
python3 scripts/configure_youtube.py --check
python3 scripts/configure_youtube.py --check --url "VIDEO_URL"
```

Checks return status 1 for unresolved setup or access problems. A URL check downloads no media
and retains no metadata. Without a URL, a successful result confirms configuration and command
availability; browser-session validity and YouTube access remain untested. `--browser` and
`--runtime` can propose explicit yt-dlp specifications during interactive setup.
Configuration aliases and stdin-fed options require manual setup.

## External skills

Each external skill declaration names a Git submodule and the skill directory
inside it. A normal deployment initializes missing submodules at their committed
revisions. It does not follow upstream branches, which keeps deployments pinned
to the revisions recorded by this repository.

Update the external submodules and deploy their new skill versions with:

```bash
uv run python scripts/deploy.py --update-external-skills
```

This leaves each updated submodule revision as a repository change. Review and
commit that change to make the update reproducible in other clones. Add
`--dry-run` to inspect an update without changing the submodule or deployment destinations.

The deployment script will not overwrite an unowned or locally modified skill.
Use `--force` when intentionally replacing one, including the first deployment
of a skill that was previously installed by hand.

Remove every repository-managed skill while retaining the deployed global
instructions with:

```bash
uv run python scripts/deploy.py --purge-skills
```
