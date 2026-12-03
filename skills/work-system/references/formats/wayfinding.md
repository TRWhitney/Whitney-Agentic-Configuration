# Wayfinding formats

## Decision map

Store the map in the repository's planning documentation. Follow its existing layout, or use
`docs/planning/<effort-slug>/map.md`. Link decisions to the combined research-and-planning
ticket for their feature. Link project-wide decisions to the project document and release
decisions to their release plan. Several decisions may link to sections of the same record:

```markdown
# <Effort name>

## Destination

## Notes

## Decisions so far

- [<Decision subject>](<owning-record-location>): <one-line conclusion>

## Not yet specified

## Out of scope
```

The map is an index. Link the next unblocked decisions from the map; keep questions and accepted
answers in their owning record. Multiple map entries may link to sections of the same design
issue. Keep an area under `Not yet specified` until a question can be stated precisely and its
effect on the agreed scope is known. Move work under `Out of scope` only by agreement.

## Feature research-and-planning ticket

Follow planning's one-ticket-per-feature ownership rule and the provider's rules to find or
create the feature's combined research-and-planning ticket. Keep its questions, requirements,
architecture concerns, research findings, and accepted answers together. For individual sections
within it, include only the fields needed to understand unresolved work and accepted answers:

```markdown
# <NN> <Feature title>

**Status:** open | claimed | resolved | out-of-scope
**Blocked by:** <decision links or none>
**Type:** research | prototype | discussion | task

## Questions

## Accepted answers

## Evidence
```

Use `Type` for how the next unresolved part will be settled (updating it when the method
changes):

- `discussion` requires my judgment;
- `research` requires factual investigation;
- `prototype` requires trying runnable alternatives;
- `task` requires a prerequisite action that answers the decision without implementing the
  destination.

Keep `Accepted answers` concise as agreed requirements, reasons, and consequences (updating in
place rather than keeping a transcript), and link supporting research, accepted prototypes, and
domain or architecture records from `Evidence`.

Work next on unanswered, unblocked questions blocking the agreed scope. Claim the feature ticket
before working it, mark it resolved only when its blocking questions are settled, follow the
provider's closure rules, and add only a linked conclusion to the map. Refer to decisions by
linked title in prose (numbers are for ordering and dependency identity). Consolidate
invalidated records under planning's consolidation rules and reassess unanswered decisions and
unspecified topics.
