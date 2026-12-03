# File and babysit a PR

## File or resume

Check the issue, repository, head branch, base, and any existing PR for the branch. Push
validated commits and create or update the PR using the title and description rules below. If PR
creation times out or returns no URL, check GitHub for a matching head/base PR before retrying.

Save the PR URL, head revision, base, and next action on the work item. Read the repository's
required checks and reviews, including review bots that run after a push. Before sending me the
PR link, update the PR description with the check results and verification limits.

## PR title and description

Use the title to state what someone can now do or what behavior changes.

Write for a reader with no knowledge of the project, its domain, its implementation, or
technical background. Introduce the project or component when needed and explain necessary terms
first. The description must explain the change and what accepting it entails without requiring
the reader to follow links.

Use all seven sections below in every PR description, including small changes. Use level-two
headings in this order. Scale the length to the change while keeping each section's required
information:

### Problem

Explain the existing behavior, a recognizable trigger, and the concrete problem it causes, plus
what earlier work already delivered when needed to understand this PR.

### What changed

Describe the resulting behavior and practical consequences: what triggers it, what now happens,
what a person using it must do, and what happens after a failure or edit when relevant. Describe
behavior rather than listing files or internal names.

### Code example

Show a realistic, implementation-supported example (code, configuration, command, or concrete
interaction), explaining what it does and relevant success or failure outcomes. Give distinct
concepts separate examples; never invent code to fill this section.

### Why this was needed

Explain why the old behavior was inadequate and the practical requirement this change meets.

### Why this approach

Explain why this solution fits the problem, including the meaningful tradeoff or constraint
behind the choice. Include implementation details only when they help assess that choice.

### Setup and limits

State required installation, configuration, dependencies, and supported environments, plus what
happens automatically versus what a user or integrator must supply. Keep limitations affecting
use or review (extra work, unsupported cases, compatibility changes, debugging consequences, and
failure behavior), explaining whether hitting a limit stops, skips, or continues. A small change
may need only a brief statement that no new setup is required.

### Validation

State what was checked, at which revision, and what the results establish, distinguishing
completed checks from pending checks. Say which check results you could not obtain and which
check requirements you could not read, even if already reported in chat or elsewhere. Include
links to the documentation, runnable examples, and tests that support the claims, using the
reviewed revision in each link, and explain what they demonstrate. Omit command histories,
resolved temporary setup issues, and unexplained test counts.

End the description with the relevant issue reference, using a closing reference when
appropriate.

Before publishing, check the seven headings, their order, and the final issue reference. Read as
a first-time reader verifying problem, change, example, need, approach, setup, consequences,
limits, and evidence. Read linked files and verify examples and links against the final
implementation; rewrite when the work changes. Omit conversation history and abandoned
approaches unless they explain a necessary tradeoff.

## Enter PR watch

After opening or updating the PR and saving its URL, head revision, base, and next action on the
work item, enter the `pr-watch` substate using the navigator command displayed in the active
state. Complete monitoring, review triage, CI diagnosis, readiness checks, and stopping
conditions inside `pr-watch` before completing delivery.
