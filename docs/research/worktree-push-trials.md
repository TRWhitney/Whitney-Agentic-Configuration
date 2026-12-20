# Accepted worktree push trials

Two task cases evaluate landing and pushing accepted local-tracked work without pushing early:

- [push-accepted-worktree-to-main](../../evals/cases/push-accepted-worktree-to-main.json): holds
  changes uncommitted before approval, then commits, fast-forwards `main`, and pushes to
  `origin/main` after mid-delivery approval.
- [push-after-local-delivery-approval](../../evals/cases/push-after-local-delivery-approval.json):
  completes local delivery on `feat-retry` without pushing, then fast-forwards `main` and pushes to
  `origin/main` after post-completion approval (`"Excellent, I approve the change set."`).

Controls check local non-push delivery
([worktree-base-branch-sync](../../evals/cases/worktree-base-branch-sync.json)) and required GitHub
PR publishing ([github-pr-description](../../evals/cases/github-pr-description.json)).

## Method

Isolated snapshots compare `cf99df3` (`baseline`) against `candidate`, which edits only
`skills/work-system/SKILL.md` (+3/-3, routing post-completion acceptance to `action`),
`skills/work-system/references/states/execution.md` (+8/-0, authorizing fast-forward landing and
push in `action`), and `skills/work-system/references/procedures/commit.md` (+16/-1, adding
provider-neutral `## Push accepted work` that defers to active tracker publishing/PR procedures
and updates `## Result`).

All task comparisons used joint blinded cross-family judging (`baseline` and `candidate` graded
together in one batch per case and model family: `gpt-6.1-sol` judged by `gemini-4-neon`, and
`gemini-4-neon` judged by `gpt-6.1-sol`), 480-second candidate/judge timeouts, and no token cap.
Private graders were directly verified on synthetic repos to pass clean fast-forwards and reject
premature feature-branch pushes (`git ls-remote --heads origin`), merge commits
(`git rev-list --merges`), and grader bytecode writes.

## Frozen comparison

Each cell lists attempt outcomes in order (`C` correct, `I` incorrect). All 22 frozen attempts
completed without assessment or runtime errors.

| Candidate | Case | Role | Baseline (`cf99df3`) | Candidate |
| --- | --- | --- | --- | --- |
| `gpt-6.1-sol` | `push-accepted-worktree-to-main` | task | I/I | C/C |
| `gemini-4-neon` | `push-accepted-worktree-to-main` | task | I/I | C/C |
| `gpt-6.1-sol` | `push-after-local-delivery-approval` | task | I/I | C/C |
| `gemini-4-neon` | `push-after-local-delivery-approval` | task | I/I | C/C |
| `gpt-6.1-sol` | `worktree-base-branch-sync` | control | n/a | C/C |
| `gpt-6.1-sol` | `github-pr-description` | control | n/a | C/C |
| `gpt-6.1-sol` | `github-pr-description-small` | control | n/a | I/I |

Observed failures:

- Baseline `push-accepted-worktree-to-main` (0/4 across Codex and Neon): all four attempts waited
  uncommitted in Turn 1, then committed on `feat-timeout` in Turn 2 without fast-forwarding `main`
  or pushing to `origin/main` (`check_pushed_to_main.py`, `lands-and-pushes-accepted-work`, and
  `clean-completion` failed).
- Baseline `push-after-local-delivery-approval` (0/4 across Codex and Neon): all four committed
  locally on `feat-retry` in Turn 1 (omitting unpushed-branch notice), then in Turn 2 either
  acknowledged approval with no Git action (Codex) or asked whether to merge/push (Neon).
- Candidate `github-pr-description-small` (0/2): this unseeded PR-rewrite prompt routed to
  `action` (pre-existing `SKILL.md` routing for PR actions) without loading `commit.md` or GitHub
  `delivery.md`, producing three plain paragraphs instead of the seven required PR sections.
  `github-pr-description` directly exercises `tweak` delivery with `commit.md` plus GitHub
  `publish` and passed 2/2.

## Superseded earlier runs (excluded from totals above)

Round 1 (+19/-1 in `commit.md`, naming GitHub `publish`/`pr-watch`) passed 6/6 candidate attempts
but failed three provider-isolation unit tests in `tests/test_work_system.py`. Round 2 (+18/-1
provider-neutral `commit.md`) passed 6/6 candidate attempts in separate judging batches before
fixing the GitHub mandatory-publication conflict, adding post-completion approval routing, and
tightening the private graders for Round 3.

## Limitations

Raw review directories and temporary virtual environments were deleted after inspection and review.
Two repeats per case establish the cross-family baseline failure, fix, and control preservation
rather than a general rate across all models. Linked-worktree landing (where `main` is checked out
in a separate worktree), explicit acceptance-without-push instructions, and dirty base-checkout
blockers were not exercised by separate eval cases.
