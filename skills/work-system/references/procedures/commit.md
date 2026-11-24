# Commit Procedure

Commit completed work. Each commit should deliver one clear result.

## Decide what to commit

Include the entire repository working tree: my changes, pre-existing changes, and staged,
unstaged, or untracked files. Your task limits what you change, not which completed changes you
commit.

Leave another conversation's unfinished work record uncommitted. It is an exception to the
requirement for a clean working tree and does not block this conversation's delivery.

Run `git status --short --untracked-files=all` from the repository root before deciding that no
commit is needed. That is true only when the tree is clean or I explicitly exempted every
remaining change. If I told you to leave specific changes uncommitted, leave those changes and
commit the rest.

Do not commit a result when:

- I explicitly asked you to wait for confirmation before committing it.
- A design or behavior decision still needs my input.
- Required checks are unfinished, failed, or no longer cover the changed work.

Report the affected paths, exact blocker, and what must happen next. Keep delivery pending while
a blocker remains. You can still commit other completed, verified work unless I asked you to
pause committing. A change's age, author, or lack of relation to your task is not a blocker.

## Sync with the base branch

When delivering from a feature or worktree branch, fetch if a remote exists and check whether the
base branch (local or remote) gained commits after this branch diverged.

If the base branch moved ahead:

- **Unpushed branch:** Rebase onto the updated base branch.
- **Already pushed to an open pull request:** Merge the updated base branch into this branch rather
  than force-pushing, unless repository conventions require linear rebase-only history (in which
  case push with `--force-with-lease`).
- Resolve straightforward conflicts cleanly. Stop and escalate conflicts that touch sensitive or
  out-of-scope code.
- If updating the base changes code or test inputs during delivery, return to validation to rerun
  affected checks before committing or pushing; during planning, recheck affected planning
  documents, links, and any affected runnable prototype checks before committing or pushing.

## Group and inspect the changes

Inspect the full working tree, staged and unstaged diffs, recent commits, current branch, and
upstream before grouping commits.

Before every commit, check generated file counts and sizes, untracked and ignored files, and
staged additions. Use `git diff --cached --stat` and `git diff --cached --numstat`. Open large
and binary additions.

Delete task-generated agent session transcripts, per-run JSON, screenshots, logs, duplicate
snapshots, hash inventories, and evidence manifests unless I explicitly asked to keep them.
Keep concise findings. Commit source or data only if an agreed feature, tool, test, or prototype
needs it after this task. Reuse by other temporary work does not count. Do not commit temporary
code or data. Keep them until they are no longer needed, then delete them. Do not replace
deleted outputs with cleanup inventories or archives.

Keep unrelated file contents unchanged and commit completed work. Do not discard, overwrite,
stash, or newly ignore changes to make the tree appear clean. Ignoring temporary outputs or
promising later cleanup does not satisfy this check.

Group commits by result before staging:

1. Keep code, tests, migrations, and documentation together when they need each other to deliver
   one working result.
2. Split groups that each deliver a complete result on their own. Being part of one request,
   session, plan, or subsystem does not make them one result.
3. Draft a subject for each group. Split it again if the subject names only a broad area or
   leaves out another independently useful result.

After staging each group, read the staged diff. Unstage and regroup anything its subject does
not cover. Combine my changes with yours when they deliver the same result. Commit unrelated
completed results separately, including changes that predate this task.

## Fold corrections into an existing commit

Fold corrections or additions into their existing commit when all conditions hold:

- It has not been pushed, unless I explicitly ask you to rewrite history.
- It was made in this session.
- The changes correct or complete the original work, or materially improve and belong
  in the same logical unit of work.

Before creating a new commit, run `scripts/navigate.py commit list` and check these conditions.
Before updating work records or staging corrections, identify the commit being corrected.
Starting a workflow or compacting context does not start a new session.

Before amending without an explicit request to rewrite history, run `git fetch --all`
and `git branch -r --contains <commit>` with the target commit's hash. Any listed branch
means it was pushed. If the check fails, create a new commit.

## Record commits

After each successful commit, run `scripts/navigate.py commit add <commit>` with its full hash.
After amending or squashing, add `--replaces <old-commit>` for each recorded commit replaced
by the new commit. Use the full hashes from `scripts/navigate.py commit list`.

After removing commits or resetting, run `scripts/navigate.py commit remove <commit> ...`
with the full hashes of discarded commits recorded for this session.

## Check the final status

After the final commit and its hooks finish, run `git status --short --untracked-files=all` from
the repository root again. Its output must be empty unless I explicitly told you to leave
specific changes uncommitted. Check every remaining entry and commit other completed results as
needed. A diff limited to your task's files cannot replace this check.

If another entry remains, finish handling it or report its blocker and keep delivery pending.
Listing leftovers in a final response does not complete delivery. Leave existing ignored files
alone; check them separately for temporary outputs created by this task.

## Write the subject

Use `[Slug] Imperative outcome` and keep the entire subject under 50 characters.

| Slug | Use for |
| --- | --- |
| `[Feature]` | A significant new capability. |
| `[Fix]` | Correcting broken intended behavior. |
| `[Tweak]` | A minor behavior or repository improvement. |
| `[Refactor]` | Changing code structure without changing behavior. |
| `[Optimization]` | A performance improvement. |
| `[Documentation]` | Documentation work. Classify by the file's purpose, not its extension. |
| `[Design]` | Design work before implementing a feature. |
| `[Cleanup]` | Removing or tidying unused content. |
| `[Chore]` | Version bumps, scaffolding, and other non-development work. |

Start with an imperative verb after the slug. Name what becomes possible, corrected, prevented,
or different. A reader unfamiliar with the diff should understand the result.

If one subject cannot describe the result clearly within 50 characters, reconsider the grouping.
Do not hide multiple results behind an abstract subject.

## Credit agent contributions

Include a `Co-authored-by` trailer for agents that implemented the committed work:

- For OpenAI Codex, use `Co-authored-by: Codex <noreply@openai.com>`.
- For Claude, use its actual model name with `<noreply@anthropic.com>`.
- For other providers, use their verified attribution convention rather than inventing an email.

Keep existing human and agent trailers. Add each credit once, with one blank line between the
commit body and trailers. Keep the repository's configured author and committer identity.

## Result

Report each commit identifier and subject, the final status check, and whether you squashed
history. For uncommitted changes, cite my explicit exception or the blocker keeping delivery
pending. If no commit was needed, say the tree was already clean or only my explicit exceptions
remained. For a blocked commit, explain what must happen next.
