# File and babysit a PR

## File or resume

For planning or implementation delivery, check the issue, repository, head branch, and base.
Find the branch's existing PR. Push the validated commits and create or update the PR using the
title and description guidance below. If the request to create a PR times out or returns no PR
URL, check GitHub for a PR with the same head and base branches before retrying.

Save the PR URL, head revision, base, and next action on the work item. Read the repository's
required checks and reviews, including review bots that run after a push.
Before sending me the PR link, update the PR description with the check results and verification limits.

## PR title and description

Use the title to say what someone can now do or what behavior changes.

Write the description for someone who has no knowledge of the project, its domain, or its
implementation, and no technical background. Introduce the project or component when needed.
Explain necessary terms before relying on them. The description must explain the change and
what accepting it entails without requiring the reader to follow links.

Use all seven sections below in every PR description, including small changes. Use level-two
headings in this order. Scale the length to the change while keeping each section's required
information:

### Problem

Explain the existing behavior, a recognizable trigger, and the concrete problem it causes.
Say what earlier work already delivered when needed to understand this PR's changes.

### What changed

Describe the resulting behavior and practical consequences. Explain what triggers it, what now happens, what
someone using it must do, and what happens after a failure or edit when relevant. Describe
behavior rather than listing files or internal names.

### Code example

Show a realistic example supported by the implementation. Use code, configuration, a command,
or a concrete interaction as appropriate. Explain what it does and the relevant success or
failure outcomes. Give different concepts separate examples. Do not invent code to fill this
section.

### Why this was needed

Explain why the old behavior was inadequate and the practical requirement this change meets.

### Why this approach

Explain why this solution fits the problem, including the meaningful tradeoff or constraint
behind the choice. Include implementation details only when they help assess that choice.

### Setup and limits

State required installation, configuration, dependencies, and supported environments. Explain
what happens automatically and what a person using or integrating the change must supply.
Keep limitations that affect use or review, including extra work, unsupported cases,
compatibility changes, debugging consequences, and failure behavior. Explain what happens when
a limit is reached, including whether work stops, skips that part, or continues. A small change
may need only a brief statement that no new setup is required.

### Validation

State what was checked, at which revision, and what the results establish. Distinguish completed
checks from pending checks. Say which check results you could not obtain and which check requirements
you could not read, even if already reported in chat or elsewhere. Include links to the documentation, runnable
examples, and tests that support the claims, using the reviewed revision in each link. Explain
what they demonstrate. Do not dump command histories,
resolved temporary setup problems, or unexplained test counts.

End the description with the relevant issue reference, using a closing reference when appropriate.

Before publishing, check the seven headings, their order, and the final issue reference. Read
the description as someone encountering the project for the first time.
Check that it explains the problem, change, example, need, solution choice, setup, consequences,
limits, and evidence. Read the linked files and verify examples and links against the final
implementation. Rewrite the title, description, examples, and links when the work changes.
Omit conversation history and abandoned approaches unless they explain a necessary tradeoff.

## Enter PR watch

After opening or updating the PR and saving its URL, head revision, base, and next action on the
work item, enter the `pr-watch` substate with the navigator command displayed in the active state.
Complete monitoring, review triage, CI diagnosis, readiness checks, and stopping conditions inside
`pr-watch` before completing delivery.
