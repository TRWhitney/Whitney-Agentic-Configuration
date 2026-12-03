# Delivery State

Finish documentation, independent review, and commits for validated work. Return to earlier
states for requirement, implementation, or validation changes.

## Gather the work

Include all code, tests, agreed documents or prototypes, and check results for this task. Update
documentation and any work record (including affected shared project or release records) before
review and include those updates in the review. Never use delivery edits to hide defects,
missing checks, or unresolved decisions.

## Handle failures

Review the complete work after documents and records are current. Route problems by type:

- Keep documentation, review, commit grouping, and commit issues in delivery.
- Return missing, outdated, or inadequate checks to validation, including affected checks after
  updating onto a newer base branch.
- Return incorrect, incomplete, or unsafe behavior to implementation.
- Return misunderstood requirements and unresolved decisions to the first state that can settle
  them.

Use the displayed route before correcting earlier work, keep valid work, and rerun affected
checks. Keep normal review follow-up to bounded correction reviews over changes addressing
admitted findings: if a correction review finds only mechanical cleanup, move to
`implementation` with `--reason mechanical-cleanup`, re-validate, and commit without another
review round. On a second return, evaluate whether reviews are pushing pedantic changes before
continuing; if a substantive blocker remains after a second bounded correction review, stop and
ask me or return to `planning` or `discovery` rather than looping. The navigator tracks returns
from `delivery` to `implementation` (pedantry check on return 2, strong stop-and-ask warning on
return 3, blocked on return 4 without `--allow-review-return`). Pass `--reason ticket-delivered`
between tickets, `--reason council` for council revisions, and `--reason pr-watch` for PR or CI
fixes to reset the local return count for the new cycle.

## Commit and finish

Commit only after documentation is current, required review passes, and validation covers the
complete change. When I requested a council, run the triggered `council` procedure after normal
review passes and before committing; if council revisions change code, tests, or docs, run one
bounded correction review over those changes before committing. Save agreed documents and update
any existing work record when the workflow uses one; do not create a work record for workflows
without one. Never commit while a blocker remains.

Apply the commit procedure across the entire working tree, including my pre-existing changes and
unrelated completed work, verifying a clean tree unless I explicitly exempted specific changes.
Complete every required delivery procedure before marking work delivered. In multi-ticket
efforts, use `ticket-delivered` when assigned tickets remain for this thread,
`assigned-ticket-delivered` when this thread's assigned ticket or subset is complete and its
record is current, and `effort-delivered` when all agreed effort work and records are complete.

## Continue

Continue when documentation is current, review has no blocking finding or unresolved judgment,
required commits exist, the commit procedure's final status check passes, validation still
covers the finished work, and no correction or decision needs an earlier state.
