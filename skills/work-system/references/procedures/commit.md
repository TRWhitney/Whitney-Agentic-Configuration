# Commit Procedure

Commit completed work so each commit delivers one clear result.

## Decide what to commit

Cover the entire repository working tree: my changes, pre-existing changes, and staged,
unstaged, or untracked files. Your task limits what you edit, not which completed changes you
commit.

Leave another conversation's unfinished work record uncommitted; it is an exception to the clean
working tree requirement and does not block this conversation's delivery.

Run `git status --short --untracked-files=all` from the repository root before deciding no
commit is needed. That holds only when the tree is clean or I explicitly exempted every
remaining change. Leave explicitly exempted changes uncommitted and commit the rest.

Do not commit a result when:

- I explicitly asked you to wait for confirmation before committing it;
- a design or behavior decision still needs my input;
- required checks are unfinished, failed, or no longer cover the changed work.

Report affected paths, exact blocker, and required next step, keeping delivery pending while a
blocker remains. You may still commit other completed, verified work unless I paused committing.
A change's age, author, or lack of relation to your task is never a blocker.

## Sync with the base branch

When delivering from a feature or worktree branch, fetch if a remote exists and check whether
the base branch (local or remote) gained commits after this branch diverged. If it moved ahead:

- **Unpushed branch:** Rebase onto the updated base branch.
- **Already pushed to an open PR:** Merge the updated base branch rather than force-pushing,
  unless repository conventions require linear rebase-only history (then push with
  `--force-with-lease`).
- Resolve straightforward conflicts cleanly; stop and escalate conflicts touching sensitive or
  out-of-scope code.
- If updating the base changes code or test inputs during delivery, return to validation to
  rerun affected checks before committing or pushing; during planning, recheck affected planning
  docs, links, and runnable prototype checks before committing or pushing.

## Group and inspect the changes

Inspect the full working tree, staged and unstaged diffs, recent commits, current branch, and
upstream before grouping.

Before every commit, check generated file counts and sizes, untracked and ignored files, and
staged additions with `git diff --cached --stat` and `git diff --cached --numstat`, opening
large or binary additions. Follow the skill's evidence-retention rules: delete temporary code,
data, and raw captures before committing unless I explicitly asked to keep them, commit source
or data only when an agreed feature, tool, test, or prototype needs it afterward, and never
replace deleted outputs with cleanup inventories or archives.

Keep unrelated file contents unchanged and commit completed work. Never discard, overwrite,
stash, or newly ignore changes to make the tree look clean; ignoring temporary outputs or
promising later cleanup does not satisfy this check.

Group commits by result before staging:

1. Keep code, tests, migrations, and docs together when they jointly deliver one working result.
2. Split groups that each deliver a complete result on their own; sharing a request, session,
   plan, or subsystem does not make them one result.
3. Draft a subject per group; split again if the subject names only a broad area or omits
   another independently useful result.

Read each group's staged diff, unstaging and regrouping anything its subject does not cover.
Combine my changes with yours when they deliver the same result; commit unrelated or
pre-existing completed results separately.

## Fold corrections into an existing commit

Fold corrections or additions into their existing commit when all conditions hold:

- It has not been pushed, unless I explicitly ask you to rewrite history.
- It was made in this session.
- The changes correct or complete the original work, or materially improve and belong in the
  same logical unit of work.

Before creating a new commit, run `scripts/navigate.py commit list` and check these conditions.
Before updating work records or staging corrections, identify the commit being corrected.
Starting a workflow or compacting context does not start a new session.

Before amending without an explicit request to rewrite history, run `git fetch --all` and
`git branch -r --contains <commit>` with the target commit's hash. Any listed branch means it
was pushed. If the check fails, create a new commit.

## Record commits

After each commit, run `scripts/navigate.py commit add <commit>` with its full hash. After
amending or squashing, pass `--replaces <old-commit>` for each replaced recorded commit (using
full hashes from `scripts/navigate.py commit list`). After removing commits or resetting, run
`scripts/navigate.py commit remove <commit> ...` with the discarded full hashes.

## Check the final status

Run `git commit` normally so installed hooks execute; never bypass hooks or substitute manual
hook runs. After the final commit and its hooks finish, run
`git status --short --untracked-files=all` from the repository root again. Its output must be
empty unless I explicitly exempted remaining changes. Handle any remaining entry or report its
blocker and keep delivery pending; a task-scoped diff cannot replace this check, and listing
leftovers in a reply does not complete delivery. Leave existing ignored files alone, checking
them separately for temporary outputs created by this task.

## Push accepted work

- **When this state includes a tracker publishing or PR procedure:** Follow that workflow rather
  than pushing directly to the base branch; keep commits local only when I explicitly ask not to
  push or publish yet.
- **Otherwise (no tracker publishing or PR procedure):** Keep commits local on the branch until
  I confirm completed work is accepted, and note the unpushed branch in the final reply. Once I
  confirm completed work is accepted (for example approving the changes or telling you to finish
  or land them) and a remote exists, unless I ask not to push, sync onto the latest base branch
  if needed, fast-forward the base branch (such as `main`, using its worktree if checked out
  there) when clean and fast-forwardable, and push it to the remote (or push directly if already
  on the base branch). Stop and report the exact blocker if the base checkout has uncommitted
  changes, fast-forward fails, or push is rejected.

## Write the subject

Use `[Slug] Imperative outcome`, keeping the full subject under 50 characters:

| Slug | Use for |
| --- | --- |
| `[Feature]` | A significant new capability. |
| `[Fix]` | Correcting broken intended behavior. |
| `[Tweak]` | A minor behavior or repository improvement. |
| `[Refactor]` | Changing code structure without changing behavior. |
| `[Optimization]` | A performance improvement. |
| `[Documentation]` | Documentation work. Classify by file purpose, not extension. |
| `[Design]` | Design work before implementing a feature. |
| `[Cleanup]` | Removing or tidying unused content. |
| `[Chore]` | Version bumps, scaffolding, and other non-development work. |

Start with an imperative verb naming what becomes possible, corrected, prevented, or different
so a reader unfamiliar with the diff understands the result. If one subject cannot state the
result clearly within 50 characters, reconsider the grouping rather than hiding multiple results
behind an abstract subject.

## Credit agent contributions

Add a `Co-authored-by` trailer for agents that implemented the committed work:

- OpenAI Codex: `Co-authored-by: Codex <noreply@openai.com>`
- Claude: actual model name with `<noreply@anthropic.com>`
- Other providers: their verified attribution convention (never invent an email)

Preserve existing human and agent trailers, add each credit once with one blank line between
the commit body and the trailer block, and keep the repository's configured author and
committer identity.

## Result

Report each commit hash and subject, the final status check, whether history was squashed, and
whether commits were pushed or remain local on a branch.
For uncommitted changes, cite my explicit exception or the blocker keeping delivery pending and
what must happen next. If no commit was needed, state the tree was clean or only exempted
changes remained.
