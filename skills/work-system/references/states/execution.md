# Execution State

Carry out the requested operational action without editing tracked repository files.

## Check safety before acting

Run explicitly requested, reversible actions directly once prerequisites are confirmed. Use a
dry-run or preview mode first when available and helpful to verify the target and impact.

Stop and ask for confirmation before any destructive, irreversible, or unrequested high-impact
step (such as overwriting locally modified files with `--force`, force-pushing, deleting branches
or data, or publishing or releasing) unless I explicitly authorized that exact step.

When I confirm that completed, already-committed work on an unpushed branch is accepted and a
remote exists (unless I ask not to push), treat that confirmation as authorization to land and
push it without asking again: use the repository's tracker publishing or PR workflow when
applicable; otherwise sync onto the latest base branch if needed, fast-forward the base branch
(such as `main`, using its worktree if checked out there) when clean and fast-forwardable, and
push it to the remote (or push directly if already on the base branch). Stop and report the exact
blocker if the base checkout has uncommitted changes, fast-forward fails, or push is rejected.

## Execute and verify

Run the action using documented repository commands or harness tools. Observe the command exit
status and directly verify the resulting state rather than assuming success.

Keep tracked repository files unchanged. If the action fails because repository code or
configuration needs a fix, or requires tracked edits and a commit, stop and transition to
`fix.discovery`, `tweak.discovery`, or `novel-work.planning` instead of editing files here.

## Continue

Move to complete when:

- The requested action has been performed (or safely stopped on a confirmed blocker or declined
  confirmation).
- Its observable outcome, side effects, and any errors or remaining steps are verified and
  reported directly.
- No unrequested tracked repository changes were left behind.

Return to discovery if prerequisites, targets, or assumptions turn out to be wrong.
