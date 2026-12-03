# Documentation Procedure

Update repository documentation to match the completed work (or confirm none is needed).

## Decide the impact

Compare accepted intent and completed behavior with existing docs and any active work record.
Update docs when work changes what a developer, operator, or consumer must know: interfaces,
commands, configuration, workflows, domain terms, or reasons for agreed architecture decisions.

Never document temporary process, narrate the diff, restate code, or create a doc merely because
files changed. If completed behavior conflicts with an accepted spec, domain term, or
architecture decision, report the conflict instead of rewriting accepted docs to justify the
implementation.

## Update existing documentation

- Edit the document covering the subject; create the smallest new document only when needed
  information has no existing home.
- Keep each meaning in one place and link related records instead of copying content.
- Keep study findings to one report of at most 500 words plus a compact results table unless I
  explicitly request more, retaining comparisons, failures, limitations, decisions, and reusable
  checks without documenting raw captures or deletion inventories.
- Keep domain glossaries free of implementation detail, and preserve reasons for superseded
  architecture decisions.
- Update any active work record's ticket status, check results, progress, and next unblocked
  work, keeping it an index that links specs, decisions, research, and prototypes.
- Write for the document's audience; keep implementation details out of consumer-facing prose.

Verify changed links, names, commands, and examples against completed behavior without repeating
implementation validation.

## Preserve project operations and rules

Keep reusable setup and operating instructions current in existing developer or operating docs,
creating a new doc only when needed. Link them from the project record when one exists. Load
`project-operations` for detailed authoring guidance; keep executable helper changes in
implementation and extra verification runs in validation.

When work corrects a violation of an existing project rule or changes what enforces it, load
`rule-table` and update the affected entry.

## Result

State whether documentation needed updates, which docs and work records changed (or why existing
docs suffice), and any decision or behavior gap blocking an accurate update.
