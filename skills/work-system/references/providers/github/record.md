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

A tweak or fix uses one GitHub issue for its work, reusing an existing open or related issue
when available. Before creating an issue, check existing records and discussions for this work
so you do not duplicate an existing ticket. Do not create `.work/` or repository copies of
tracking records.

Read issue bodies, comments, dependencies, and linked PRs before updating work. Link accepted
documentation and executable sources at published revisions when available. Use system temporary
files for command input and remove them after use.

When using `gh`, use `--body-file` for multiline writes. Save returned URLs and check created
records. After an uncertain response, look for the record before retrying creation.

## Status and continuation

Use `ready-for-agent`, `active`, `blocked`, or `awaiting-merge` labels on open issues (reusing
equivalent repository labels). Omit Status from issue bodies; project fields follow the labels.
Close the issue as completed after its PR merges and its acceptance checks are met. Before
cancelling or superseding work, update dependent work and blockers.

Update the issue's `Continuation` section with the workflow, state, optional substate, portable
pickup command (`python3 <skill-directory>/scripts/navigate.py adopt <workflow> <state> --record <issue-url>`,
adding `--substate <name>` when active, without hardcoding an agent home path or an earlier
thread's `--conversation` ID), branch, PR link, relevant prior commits, uncommitted paths, next
action, accepted sources, and verification results needed to continue. Replace stale details
rather than appending a running log; do not create a separate status issue.
