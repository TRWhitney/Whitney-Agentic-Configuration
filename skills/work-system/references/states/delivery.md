# Delivery State

Finish documentation, independent review, and commits for the validated work. Return to earlier
states for changes to requirements, implementation, or validation.

## Gather the work

Include all code, tests, agreed documents or prototypes, and check results needed for this task.
Update documentation and any work record before review, including shared project or release
records affected by the change. Include these updates in the review. Do not use delivery edits
to hide defects, missing checks, or unresolved decisions.

## Handle failures

Review the complete work after its documents and records are up to date. Route problems by type:

- Keep documentation, review, commit grouping, and commit problems in delivery.
- Return missing, outdated, or inadequate checks to validation, including affected checks after
  updating the branch onto a newer base branch.
- Return incorrect, incomplete, or unsafe behavior to implementation.
- Return misunderstood requirements and unresolved decisions to the first state that can settle
  them.

Use the displayed route before correcting earlier work. Keep work that is still correct and
repeat checks affected by the correction. Keep normal review follow-up to bounded correction
reviews over the changes made to address admitted findings; if a correction review finds only
mechanical cleanup, move to `implementation` with `--reason mechanical-cleanup`, re-validate, and
commit without another review round. If a second return is needed, evaluate whether the reviews
are pushing pedantic changes before continuing. If a substantive blocker remains after a second
bounded correction review, stop and ask me or return to `planning` or `discovery` rather than
looping. The navigator tracks review returns from `delivery` to `implementation`: it prompts a
pedantry check on a second return, gives a strong warning to stop and ask on a third return, and
blocks a fourth return without my explicit authorization (`--allow-review-return`). Use
`--reason ticket-delivered` when moving to the next ticket in multi-ticket efforts,
`--reason council` for council revisions, and `--reason pr-watch` for PR feedback or CI fixes;
each resets the local review-return count for its new revision cycle.

## Commit and finish

Commit after documentation is up to date, required review passes, and validation covers the
complete change. When I requested a council for this work, run the triggered `council` procedure
after normal review passes and before committing; if council revisions change code, tests, or
docs, run one bounded correction review over those changes before committing. Save agreed
documents and update any existing work record when the active workflow has work-record guidance;
do not create a new work record for a workflow that does not use one. Do not commit while a
blocker remains; if bounded correction reviews still leave a substantive blocker, stop and ask me
rather than looping.

Apply the commit procedure to the entire working tree, including my pre-existing changes and
unrelated completed work. Commit each completed result and check that the entire tree is clean
unless I explicitly told you to leave specific changes uncommitted. Changes outside your task
still need commits.

Complete every required delivery procedure before marking the work delivered. In multi-ticket
efforts, use `ticket-delivered` when more tickets assigned to this thread remain,
`assigned-ticket-delivered` when this thread was assigned a single ticket (or bounded subset) that
is now delivered and its ticket record is up to date, and `effort-delivered` when all agreed work
in the effort is complete and its effort record is up to date.

## Continue

Continue when documentation is up to date, review has no blocking finding or unresolved
judgment, required commits exist, the commit procedure's final status check passes, validation
still covers the finished work, and no correction or decision needs an earlier state.
