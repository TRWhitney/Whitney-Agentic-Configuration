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
- Return missing, outdated, or inadequate checks to validation.
- Return incorrect, incomplete, or unsafe behavior to implementation.
- Return misunderstood requirements and unresolved decisions to the first state that can settle
  them.

Use the displayed route before correcting earlier work. Keep work that is still correct and
repeat checks or review affected by the correction.

## Commit and finish

Commit after documentation is up to date, both required review axes pass, and validation covers
the complete change. When I requested a council for this work, run the triggered `council`
procedure after normal review passes and before committing; if council revisions change code,
tests, or docs, run one bounded correction review over those changes before committing. Save
agreed documents and completion records as the work-record guidance requires. Stay in delivery
while a commit blocker remains.

Apply the commit procedure to the entire working tree, including my pre-existing changes and
unrelated completed work. Commit each completed result and check that the entire tree is clean
unless I explicitly told you to leave specific changes uncommitted. Changes outside your task
still need commits.

Complete every required delivery procedure before marking the work delivered. Use the
continuation route if agreed work remains. Complete the workflow only when all agreed work is
done and its work record is up to date.

## Continue

Continue when documentation is up to date, review has no blocking finding or unresolved
judgment, required commits exist, the commit procedure's final status check passes, validation
still covers the finished work, and no correction or decision needs an earlier state.
