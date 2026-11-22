# Configure work-system settings

Use this procedure only when I explicitly ask to inspect or change **work-system settings**
(such as PR merge policy, agent/model profiles, workflow primary routing, or subagent routing).
Do not load or apply it for application, library, CI, or repository configuration.

## Inspect before changing

Run the displayed `settings show` command to see the user settings file path, detected repository
key, current resolved settings, and provenance.

When adding or changing an agent profile and the harness exposes live capabilities (for example
`orchestrator_capabilities`), inspect them first so `provider`, `model`, and `options` match exact
supported identifiers rather than guessed names or coarse size tiers.

## Choose scope

- **Global user default (omit `--repo`):** applies across repositories in
  `${XDG_CONFIG_HOME:-~/.config}/work-system/settings.json` (or `WORK_SYSTEM_SETTINGS`).
- **Repository override (`--repo`):** stores an override under `repositories.<detected-repo-key>`
  in the user settings file without modifying the repository checkout or dirtying Git status.
  Pass `--repo-key <key>` only when targeting a different repository explicitly.

## Update via navigator CLI

Use the `navigate.py settings` subcommands rather than hand-editing raw JSON so schema validation,
profile cross-references, and atomic writes protect the file:

- `settings show`
- `settings set-merge-policy <manual|when-ready> [--repo]`
- `settings set-profile <slug> --provider <provider> --model <model> [--option key=value ...] [--repo]`
- `settings remove-profile <slug> [--repo]`
- `settings set-route <slot> <slug> [<slug> ...] [--repo]`
  (`slot`: `research`, `implementation`, `review.intent`, `review.engineering`, `review.comment`,
  `review.simplification`, or `primary.<workflow>`)
- `settings set-primary-mode <switch|advise|off> [--repo]`
- `settings set-review-cross-family <true|false> [--repo]`
- `settings set-panel <name> <slug1> <slug2> [<slug> ...] [--chair <slug> | --no-chair] [--repo]`
- `settings unset <key> [--repo]`
  (`key`: `merge_policy`, `primary.mode`, `review.prefer_cross_family`, `research`,
  `implementation`, `review.<axis>`, `primary.<workflow>`, `profile.<slug>`, `panel.<name>`,
  `panel-chair.<name>`, or `repo`)

## Result

Confirm the updated setting, scope (global or repository key), and resulting effective value, then
return to the active workflow state. Do not commit user settings into the repository.
