# PR watch substate

Monitor an open pull request across wake-ups or polls, triage review feedback, diagnose failing
checks, and handle merge readiness according to the effective merge policy.

## Watch mechanism

Use native harness pull request, CI, and watch tools when available; fall back to repository CLIs
(`gh`, `git`) otherwise.

Register the PR with the harness's built-in watcher when available and yield the turn when it will
wake you automatically. Yielding for automatic monitoring is not a handoff. Leave the watch
registered and resume the full cycle on each wake-up; do not unregister a watcher merely because
checks pass or the PR becomes ready to merge. If no built-in watcher is available, stay in the
active session and poll every 30 to 60 seconds.

Green CI, completed reviews, and merge readiness are progress within the watch. Keep monitoring
until one of the conditions under Stop watching applies.

## Watch cycle

Run this cycle on entry and whenever monitoring wakes you or a poll is due:

1. Read the PR state, exact head SHA, base branch, check runs, PR comments, reviews, open review
   threads, and mergeability. Read existing feedback on entry and verify every finding against the
   current code and accepted scope.
2. Address confirmed issues using the triage and CI diagnosis rules below. After every push,
   including a rebased or rewritten branch, start a fresh cycle; earlier checks and readiness
   results do not apply to the new head.
3. When no action is needed, wait using the selected monitoring mechanism. Keep watching until a
   Stop watching condition holds.

## Triage review feedback

Inspect all open comments, reviews, and threads on the current head before making edits:

- Verify both human and bot findings against current code and accepted requirements. Never blindly
  apply an incorrect, speculative, or out-of-scope bot suggestion.
- Batch confirmed fixes for the current head into one clean pass rather than pushing a separate
  commit per comment.
- To make repository edits, leave `pr-watch` first: take planning document edits to `planning`,
  code or test fixes to `implementation` (passing `--reason pr-watch` when moving from `delivery`
  to `implementation` to reset the local review-return count for the new PR revision), and
  outdated evidence to `validation`. Repeat affected checks and required review, commit, push to
  the same PR, and re-enter `pr-watch`.
- Reply clearly on each addressed or declined comment, naming the fix and commit SHA or explaining
  why an incorrect or out-of-scope suggestion was not applied. Follow repository thread-resolution
  conventions; do not unilaterally resolve disputed human review threads.

## Diagnose failing checks and branch drift

Read failing check logs before editing code or rerunning checks, and classify the failure:

- **PR regression:** The log shows a failure caused by this branch's code, tests, lint, or types.
  Reproduce locally, leave `pr-watch`, fix through `implementation -> validation -> delivery`
  (passing `--reason pr-watch` on the `delivery` to `implementation` move), commit, push, and
  re-enter `pr-watch`.
- **Base drift or merge conflict:** The branch conflicts with its base or depends on stale base
  state. Inspect base branch health, merge the updated base cleanly (or rebase and push with
  `--force-with-lease` when repository convention requires linear history), and revalidate locally
  before pushing. Refresh affected evidence when the base changes.
- **Transient infrastructure flake:** The log confirms a service or runner failure (timeout,
  network error, runner crash, or rate limit) rather than a repository defect. Retry the failing
  check up to three times; if it keeps failing, escalate rather than looping.

## Escalate blockers

Stop spinning and report the PR URL, head SHA, failing check or comment, and concrete options when:

- A review comment disputes an agreed requirement or needs my product or architecture decision
  (ask in the PR and keep dependent work pending while watching).
- Merge conflicts touch sensitive or out-of-scope code.
- Base branch CI is red outside this PR's changes.
- A review bot oscillates or repeats a declined suggestion after an explanation.
- Infrastructure retries are exhausted (three attempts) or permissions/access prevent progress.

Save the head SHA, pending feedback, and next monitoring action on the work item when accessible.
Record an interrupted watch as unfinished so continuation resumes the full cycle.

## Ready to merge

Re-read the PR head SHA again and confirm all of the following on that exact revision:

- Required checks pass and expected bot reviews have finished.
- Required human reviews are satisfied and no actionable feedback remains open.
- Mergeability is clean with no conflicts.

Repeat this verification on the new revision if the head changes during the check. Then follow the
effective `Merge policy` displayed by the navigator:

- **`manual` (default unless I explicitly instruct you to merge or land this PR):** For an
  implementation PR, mark the ticket `awaiting-merge` and keep it open. For a planning PR, keep
  the parent issue open and record the pending merge there. Report the PR URL and readiness status
  while keeping the watch active. Do not merge, enable auto-merge, or add the PR to a merge queue.
  If new feedback, failing checks, or branch changes make the PR unready, update the ticket status
  and address them.
- **`when-ready` (or when I explicitly instruct you to merge or land this PR):** Confirm readiness
  on the exact current head SHA (refuse if the head moved or any blocker remains) and merge using
  the repository's configured merge method. Do not enable auto-merge or a merge queue unless I
  explicitly request it.

## Stop watching

Stop only when the PR is merged or closed, or when I explicitly stop the watch. Unregister any
built-in watcher and leave `pr-watch`.

After merge, update the work record and its dependents. While planning, recheck design and ticket
coverage before moving to implementation, keeping implementation tickets open. Report closed,
unmerged work without marking its outcome complete, and keep dependent work blocked. Finish the
effort after its accepted changes have merged.
