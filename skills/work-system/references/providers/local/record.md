# Local Work Store

Search `.work/` (including hidden files) before creating an effort, and reuse any existing
record for the same work.

Store each novel-work effort under `.work/<effort-slug>/`. During single-thread work, keep it
uncommitted while active and commit it with supporting docs during delivery. Before opening
separate worktree threads for an effort's tickets, commit and merge the accepted plan
(`status.md`, `spec.md`, `tickets/`) into the base branch (and push when new worktrees start
from `origin`) so every worktree sees the tickets:

```text
.work/<effort-slug>/
├── status.md
├── decisions/
├── spec.md
└── tickets/
```

Store decision tickets as `decisions/<NN>-<slug>.md` and create only needed files and
directories. Keep planning maps, research, and prototype notes in repository docs and link them
from the effort record, moving any existing copies out and updating links. Shared project
agreements and release plans live in repository docs outside `.work/` and are linked from effort
records and specs.

## Status

Use `status.md` as the compact continuation index, omitting empty optional sections:

```markdown
# <Effort name>

## Destination

## Current state

## Progress

## Frontier

## Blockers

## Accepted sources

## Verification

## Out of scope

## Continuation
```

Link the map, decisions, specification, tickets, research, and prototypes instead of copying
their detail. Use `status.md` for effort-level summary and `Continuation` during planning or
whole-effort wrap-up: record a portable pickup command
(`python3 <skill-directory>/scripts/navigate.py adopt novel-work <state> --record .work/<effort-slug>/status.md`,
adding `--substate <name>` when active, without hardcoding an agent home path or earlier
`--conversation` ID), next action, branch, commits, uncommitted paths, and redacted verification
results when needed.

Store per-ticket `Continuation` (pickup command targeting `tickets/<NN>-<slug>.md`, branch, PR
link when applicable, relevant prior commits, uncommitted paths, next action) and `Completion
evidence` on each ticket file. When delivering an assigned ticket on a ticket branch or
worktree, update only that ticket file and leave `status.md` unchanged so parallel branches do
not conflict on `status.md`; refresh `status.md` on the base branch when planning finishes,
after a ticket branch merges, or when closing the effort.

Replace superseded state, blockers, next actions, and verification summaries instead of
appending chronological narration. When a planning map exists, link it under `Frontier` rather
than copying its decision list, and keep the exact next action under `Continuation`.

## Retention

After delivery, keep the committed effort directory, planning maps, research reports, and
prototype notes as repository history, linking original findings rather than copying them. Keep
agreed domain terms and architecture decisions in their usual project docs, not duplicated under
`.work/`.

Keep agreed runnable prototypes isolated from production paths in normal Git history (or link
their existing location), marking rejected alternatives as rejected with conclusions in existing
notes. Follow the skill's evidence-retention rules: delete temporary builds, disposable data,
instrumentation, and raw captures before committing, never commit raw outputs or cleanup
inventories, and redact secrets from retained concise findings.
