# GitHub work store

Use harness-provided GitHub issue and pull request tools when available, and `gh` commands for
the repository in the project's settings otherwise. Add issues to `project_url` when set.

Prefix issue bodies, issue comments, and PR comments with your model name, e.g. `[GPT-6.1-Sol]`
or `[Gemini 4 Neon]`.
Before posting updates or finishing, read and address all issue and PR comments and reviews
added or edited since your last read, across all pages. Your own posts do not advance that
checkpoint.

## Questions and discussion

Find the open PR for the current work from the work item's links or the working branch. When one
exists, keep questions, clarification, decision requests, and work discussion in its comments.
Reply in the relevant review thread when the discussion concerns that finding; otherwise use a
PR conversation comment. Read the existing discussion before asking or replying.

Use the [PR title and description guidance](delivery.md#pr-title-and-description) when writing
or revising a PR.

A request to rewrite or clarify a PR description authorizes editing that description. It does
not, by itself, authorize repository changes or a commit or push. Identify a separate code
change already covered by the agreed scope before changing repository files. If that need would
change the scope, ask me in the PR before proceeding.

Check the PR for my replies and continue the discussion there. Keep work that needs my answer
pending until I respond, while continuing independent work and the PR watch. A posted question
or elapsed time is not an answer or approval. In chat, link the PR discussion when an update is
needed rather than repeating the question.

When no open PR exists for the current work, ask in chat. If GitHub access prevents posting or
reading the discussion, report that blocker in chat and ask there for any input needed to
proceed.

After failed GitHub reads, state what to retry or how to restore access.

## Records

Keep shared project agreements and release plans in repository docs and link them from effort
and feature issues without copying them.

Use one parent issue for the effort's specification and status. Follow planning's
one-ticket-per-feature ownership rule: for a single-feature effort, the parent may serve as the
feature issue; for multi-feature efforts, use one combined research-and-planning sub-issue per
distinct feature. Reuse existing issues, create a missing feature issue before replying with
unresolved questions, and reopen a resolved feature issue if its design becomes unsettled again
rather than creating a successor. State the distinct feature and why it does not belong in
existing issues when opening a new planning issue.

Store implementation tickets as sub-issues of the effort (one feature may need several tickets),
using native dependencies for genuine blockers. State the logical delivery unit and check for an
existing ticket covering that work before opening an implementation sub-issue. Do not create
`.work/` or repository copies of tracking records.

Before creating any issue, check the parent, related open and closed issues, their discussions,
and linked planning maps or specs. Before planning handoff, consolidate overlapping records under
planning's consolidation rules: move useful questions, agreed answers, reasons, and source links
into the owning issue or spec, update map links, native blockers, and dependent sources, and
close superseded issues with a replacement link (closing or renesting alone is not consolidation,
and no maintenance issue is needed).

Keep planning maps, research reports, and prototype notes in repository docs and link them from
the issues using them (using the shared wayfinding format with issue URLs or section links for
owners). Read issue bodies, comments, dependencies, and linked PRs before updating work. Link
accepted docs and executable sources at published revisions when available. Use system temporary
files for command input and remove them after use. When using `gh`, pass `--body-file` for
multiline writes, save returned URLs, verify created records, and check for an existing record
after an uncertain response before retrying.

## Finish planning

Before leaving planning, check changed repository planning documents and publish them through a
PR. Check links, names, commands, and examples before committing. Use the displayed commit and
publishing procedures. Keep specifications and tracking records in their owning issues.

Remain in planning until the required planning PRs have merged and review changes have reached
every affected document and ticket. A closed, unmerged PR does not permit implementation. If no
repository planning document changes are needed, record that result in the parent issue instead
of creating an empty PR.

## Status

Use `ready-for-agent`, `active`, `blocked`, or `awaiting-merge` labels on open implementation
tickets. Reuse equivalent repository labels. Omit Status from implementation issue bodies.
Project fields follow the labels. Feature research-and-planning issues use the status field in
their shared format.

Keep native issue state aligned with the decision record. `open` and `claimed` decisions remain
open. When a feature's planning is settled, record its agreed requirements and supporting
sources, set `resolved`, and close its planning issue as completed without requiring a PR. Close
an `out-of-scope` or superseded planning issue as not planned, with its reason and any
replacement link. Keep unresolved feature planning open. Resolving a design section within the
parent does not close the parent while its accepted outcome remains unfinished.

Close an implementation ticket as completed after its PR merges and its acceptance checks are
met. Before cancelling or superseding work, update dependent work and blockers; cancellation
does not itself require another issue. Close the parent when its accepted outcome is done.

## Continuation

Store effort-level status and planning or wrap-up continuation in the parent issue. Update its
`Continuation` section with the workflow, state, optional substate, portable pickup command
(`python3 <skill-directory>/scripts/navigate.py adopt <workflow> <state> --record <issue-url>`,
adding `--substate <name>` when active, without hardcoding an agent home path or an earlier
thread's `--conversation` ID), next action, and links to decision tickets, the planning map,
accepted sources, and active work. During effort-level planning or wrap-up work, also record its
branch, PR link, relevant prior commits, uncommitted paths, and verification results needed to
continue.

For multi-ticket `novel-work` implementation, store ticket-level `Continuation` (portable pickup
command targeting the implementation sub-issue URL, branch, PR link, relevant prior commits,
uncommitted paths, next action, and verification results needed to continue) and completion
evidence on that ticket's own sub-issue rather than overwriting the parent issue's `Continuation`
while sibling sub-issues may run in parallel. Replace stale details rather than appending a
running log; do not create a separate status issue.
