# Deployment

Run the deployment script from the repository root:

```bash
uv run python scripts/deploy.py
```

The script copies `config/global-agents.md`, the skills under `skills/`, and the
skills declared in `config/external-skills.json` into the Codex home. It records
content hashes in `.whitney-workflow-deployment.json` so later runs can update or
remove only content managed by this repository.

Unslop is maintained in `skills/unslop/`. Deployment replaces the previously managed external
copy with this version. Its upstream attribution and license notice are in
`skills/unslop/attribution.txt`.

## Gemini in T3 Code

The installed T3 Code build `0.1.12-nightly.20261120.5009` supports Gemini through its
Antigravity provider. Deploy the same guidance and skills with:

```bash
uv run python scripts/deploy.py --application antigravity
```

This copies global instructions to `~/.gemini/AGENTS.md` and skills to
`~/.gemini/config/skills/`. The installed T3 Code links these into its private Antigravity
profile. `--gemini-home PATH` selects a different destination for testing; T3 Code itself reads
from the real `~/.gemini` directory. `--dry-run`, `--force`, and `--purge-skills` use the same
ownership protections as Codex deployment. The default deployment still targets Codex.

In T3 Code Settings, add or enable Antigravity, install it if prompted, and sign in with your
Google account or select Gemini API key authentication. Select a Gemini model for the thread.
Provider installation and authentication are separate from deploying this repository's files.

Work-system supports manual workflow recovery in Antigravity. If the navigator cannot detect a
conversation ID, use `--conversation <id>` with a unique, stable ID for the thread, as described
in its skill instructions. Subsequent commands preserve that argument. Automatic compaction
hook setup currently targets Codex and Claude Code only.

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

Deployment configures the Codex compaction hook automatically, including when work-system is
already current. `--dry-run` previews hook setup without writing configuration. Existing hooks
and settings are preserved. Review and trust the hook through Codex's `/hooks` interface;
deployment does not bypass trust.

For Claude Code, run the setup command after installing work-system:

```sh
python3 ~/.codex/skills/work-system/scripts/compaction.py configure --application claude
```

The script can run from another installed work-system directory. It registers that copy's
recovery command; keep the directory in place. The existing deployment command installs Codex
skills. Hook setup does not install skills or entry instructions in Claude Code.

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
`--dry-run` to inspect an update without changing the submodule or Codex home.

The deployment script will not overwrite an unowned or locally modified skill.
Use `--force` when intentionally replacing one, including the first deployment
of a skill that was previously installed by hand.

Remove every repository-managed skill while retaining the deployed global
instructions with:

```bash
uv run python scripts/deploy.py --purge-skills
```
