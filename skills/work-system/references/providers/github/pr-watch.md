# PR watch substate

Monitor an open pull request across wake-ups or polls, triage review feedback, diagnose failing
checks, and handle merge readiness under the effective merge policy.

## Watch mechanism

Use native harness pull request, CI, and watch tools when available; fall back to repository
CLIs (`gh`, `git`) otherwise.

Register the PR with the harness's built-in watcher when available and yield the turn when it
will wake you automatically. Yielding for automatic monitoring is not a handoff. Leave the watch
registered and resume the full cycle on each wake-up; never unregister a watcher merely because
checks pass or the PR becomes ready to merge. Without a built-in watcher, stay in the active
session and poll every 30 to 60 seconds.

Green CI, completed reviews, and merge readiness are progress within the watch. Keep monitoring
until a condition under Stop watching applies.

## Watch cycle

Run on entry and on every wake-up or poll:

1. Read PR state, exact head SHA, base branch, check runs, PR comments, reviews, open review
   threads, and mergeability. Verify existing feedback on entry against current code and
   accepted scope.
2. Address confirmed issues using the triage and CI rules below. Start a fresh cycle after every
   push, rebase, or branch rewrite; earlier checks and readiness results do not apply to the new
   head.
3. When no action is needed, wait via the selected mechanism until a Stop watching condition
   holds.

## Triage review feedback

Inspect all open comments, reviews, and threads on the current head before editing:

- Verify human and bot findings against current code and accepted requirements; never blindly
  apply incorrect, speculative, or out-of-scope bot suggestions.
- Batch confirmed fixes for the current head into one clean pass rather than pushing one commit
  per comment.
- Leave `pr-watch` before making repository edits: take planning doc edits to `planning`, code
  or test fixes to `implementation` (passing `--reason pr-watch` from `delivery` to reset the
  local review-return count), and outdated evidence to `validation`. Repeat affected checks and
  required review, commit, push to the same PR, and re-enter `pr-watch`.
- Reply clearly on each addressed or declined comment with the fix and commit SHA or why a
  suggestion was not applied. Follow repository thread-resolution rules; never unilaterally
  resolve disputed human review threads.

## Diagnose failing checks and branch drift

Read failing check logs before editing code or rerunning checks:

- **PR regression:** Reproduce locally, leave `pr-watch`, fix via `implementation -> validation
  -> delivery` (passing `--reason pr-watch` from `delivery` to `implementation`), commit, push,
  and re-enter `pr-watch`.
- **Base drift or merge conflict:** Inspect base health, merge the updated base cleanly (or
  rebase and push with `--force-with-lease` when linear history is required), revalidate
  locally before pushing, and refresh affected evidence.
- **Transient infrastructure flake:** When logs confirm a service/runner failure (timeout,
  network error, runner crash, rate limit), retry up to three times, then escalate instead of
  looping.

## Escalate blockers

Stop spinning and report the PR URL, head SHA, failing check or comment, and concrete options
when:

- a review comment disputes an agreed requirement or needs my product or architecture decision
  (ask in the PR and keep dependent work pending while watching);
- merge conflicts touch sensitive or out-of-scope code;
- base branch CI is red outside this PR's changes;
- a review bot oscillates or repeats a declined suggestion after an explanation;
- infrastructure retries are exhausted (three attempts) or permissions/access block progress.

Save head SHA, pending feedback, and next monitoring action on the work item when accessible,
recording an interrupted watch as unfinished so continuation resumes the full cycle.

## Ready to merge

Re-read the PR head SHA and confirm on that exact revision: required checks pass, expected bot
reviews finished, required human reviews are satisfied with no open actionable feedback, and
mergeability is clean. Repeat if the head moves during this check. Then follow the displayed
`Merge policy`:

- **`manual` (default unless I explicitly instruct you to merge or land this PR):** Mark
  implementation tickets `awaiting-merge` and keep them open; for planning PRs, keep the parent
  issue open and record the pending merge. Report PR URL and readiness while keeping the watch
  active. Never merge, enable auto-merge, or add to a merge queue. If new feedback, failing
  checks, or branch changes make the PR unready, update ticket status and address them.
- **`when-ready` (or when I explicitly instruct you to merge or land this PR):** Confirm
  readiness on the exact current head SHA (refuse if the head moved or any blocker remains) and
  merge using the repository's configured merge method. Never enable auto-merge or a merge queue
  unless I explicitly request it.

## Stop watching

Stop only when the PR is merged or closed, or when I explicitly stop the watch, unregistering
any built-in watcher and leaving `pr-watch`.

After merge, update the work record and its dependents. When a planning PR merges, recheck
design and ticket coverage before moving to implementation, and keep implementation tickets
open. Report closed, unmerged work without marking its outcome complete, and keep work that
depends on an unmerged change blocked. Finish the effort after its accepted changes have merged.
