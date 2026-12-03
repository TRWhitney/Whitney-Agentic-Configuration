# Planning State

Agree with me on a specification and ordered implementation tickets. Settle requirements, key
decisions, and work division without implementing production code.

## Define the goal

Read the request, relevant code and architecture, and agreed sources; inspect the current
implementation before planning changes.

Define the problem, affected users, expected behavior, constraints, failure and edge cases, and
exclusions. Apply project agreements and any relevant release plan; use project planning when
those agreements must be established or changed.

Keep one combined research-and-planning ticket per distinct feature, holding its questions,
requirements, architecture concerns, experiments, and agreed answers together (for example,
named text-style syntax, defaults, inheritance, and validation). A change of question, method,
evidence, agent, or context never justifies another planning ticket.

Agree on full requested work and acceptance checks, ordered by dependencies. Finish design for
all agreed work before implementation; remove agreed work only with my agreement, keep unanswered
decisions with affected work, and never call partial delivery complete. For open-ended inputs or
public composition and extension interfaces, state supported uses and caller responsibilities
when they affect acceptance.

Separate checkable facts, product or interaction choices needing my judgment, architecture and
data decisions, and reversible implementation details. Settle the first three so implementation
never guesses my intent. Use project conventions and delegated judgment for reversible details.
Record project-wide decisions in `docs/project.md`, release decisions in the release plan, and
feature decisions in the existing feature ticket; do not create approval tickets for incidental
details.

## Settle decisions

Resolve and record what accepted requirements already determine without asking approval. For
choices needing my judgment, recommend an answer with tradeoffs, ask only what needs my
decision, and update the plan as we decide. A draft does not replace discussion or agreement.
Use available planning procedures when their cues apply, and use experiments through those
procedures when trying something is needed to decide. Do not implement production code during
planning.

Record conclusions and reasons, not transcripts; link research, prototypes, decisions, and domain
docs instead of copying them. When a requirement or decision changes, update its shared source,
affected specs, tickets, dependencies, and acceptance checks before replying. Keep still-valid
work and evidence, and mark only work depending on an unresolved decision as blocked.

Before creating a ticket, check the current design record and tracker creation rules. Put
related refinements into the existing design. Before leaving planning, consolidate redundant
records by moving useful decisions and reasons into that design, updating links, and closing or
removing redundant records under tracker rules.

## Write the specification and tickets

Use the displayed planning format. Specify agreed behavior, supported uses, interfaces, data,
interactions, and testing decisions needed for implementation.

Write all implementation tickets before implementation starts, ordered by dependencies, covering
all agreed work without gaps or duplicates. Planning stays grouped by feature, while one
feature's implementation may span several tickets. Size each ticket to one fresh agent context
(never a ticket per question, file, or minor refinement). Each ticket must:

- deliver an independently observable and checkable result;
- state acceptance checks and link required sources;
- list only real dependencies and blockers;
- leave no product or architecture decision for implementation to invent.

Prefer vertical slices connecting all layers needed for a result over file- or component-based
splits. Avoid file-by-file instructions, speculative tasks, and code likely to go stale. Place a
new shared type, schema, or interface contract needed by multiple tickets in an early foundation
ticket, serialize tickets heavily modifying the same core area with `Blocked by`, and include a
portable `adopt` pickup command on every implementation ticket so any unblocked ticket can start
directly in its own thread or worktree.

## Continue

Move to implementation when the accepted design and tickets cover all agreed work, all required
product and architecture decisions are settled, and every ticket links its sources and real
dependencies. A dependency-free ticket never permits starting implementation early.

Otherwise stay in planning. If new findings overturn part of the plan, keep valid parts, update
affected documents and tickets, and reassess readiness.
