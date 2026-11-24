# Parallel worktree workflow support

## Problem Statement

When multiple agent threads work in parallel on the same repository using separate Git worktrees,
`work-system` creates five points of friction:

1. Multi-ticket `novel-work` delivery only transitions back to `implementation` (`ticket-delivered`)
   or completes the entire effort (`effort-delivered`). A thread assigned a single ticket has no
   valid way to finish when sibling tickets are still running in other threads.
2. Both trackers route per-ticket progress into a single shared record (`status.md` in local
   `.work/` tracking, or the parent issue in GitHub tracking), and local tracking keeps `.work/`
   uncommitted while active. New worktrees cannot see uncommitted local plans, parallel local
   branches conflict on `status.md`, and parallel GitHub threads overwrite each other's
   `Continuation` block on the parent issue.
3. `novel-work` planning decomposes work into tickets with `Blocked by` dependencies, but does not
   guide planners to isolate shared contracts early, serialize heavy overlapping edits to the same
   area, or provide a portable pickup command on each ticket.
4. Delivery and commit guidance do not check whether the base branch (local or remote) gained newer
   commits after the working branch diverged, so branches can finish without integrating sibling
   merges or re-running affected validation checks.
5. The `setup` workflow's repository audit does not check whether a repository is ready for fresh
   worktrees and concurrent test or server runs (bootstrap scripts, isolated ports, separate temp
   directories or local databases).

## Solution

Update `work-system` across workflows, providers, planning, delivery, and repo setup so parallel
worktree threads work cleanly for both `local` and `github` trackers without bloating unrelated
workflows or states:

1. **Scope-driven single-ticket completion (`novel-work`):** Add an `assigned-ticket-delivered` ->
   `complete` route on `novel-work.delivery` alongside `ticket-delivered` -> `implementation` and
   `effort-delivered` -> `complete`. The active thread's assigned scope decides the exit: stop with
   `assigned-ticket-delivered` when assigned a single ticket (or specific subset that is now done),
   loop with `ticket-delivered` when assigned remaining tickets in the effort, and use
   `effort-delivered` when the whole effort is complete.
2. **Per-ticket records vs. shared effort summary (`local` and `github`):**
   - Keep effort-level goals, links, overall ticket index, whole-feature blockers, and planning or
     wrap-up continuation on `status.md` (local) or the parent issue (GitHub). Preserve single-issue
     tweak and fix continuation details (branch, PR link, relevant prior commits, uncommitted paths,
     and verification results) on the GitHub issue.
   - Keep per-ticket `Continuation` (portable `adopt` command, branch, PR link when applicable,
     relevant prior commits, uncommitted paths, next action) and `Completion evidence` on each
     ticket file (`tickets/<NN>-<slug>.md`) or GitHub implementation sub-issue. Do not edit
     `status.md` on a ticket branch while tickets run in parallel; refresh `status.md` on the base
     branch when planning finishes, after a ticket branch merges, or when closing the effort.
   - For `local` tracking, keep `.work/<effort-slug>/` uncommitted only during single-thread work;
     before opening separate worktree threads for its tickets, commit and merge the accepted plan
     into the base branch (and push when new worktrees start from `origin`).
   - Update `SKILL.md` restore guidance so adopting a specific ticket file or sub-issue is
     explicitly recognized alongside effort records.
3. **Default parallel-safe planning (`planning.md` and `planning-artifacts.md`):**
   - Place shared types, schemas, or interfaces into an early foundation ticket when downstream
     tickets depend on them.
   - Serialize tickets that heavily modify the same core area using `Blocked by` rather than
     leaving them unblocked together.
   - Include a portable `adopt` pickup command on every implementation ticket so any unblocked
     ticket can start directly in its own fresh thread or worktree.
4. **Base-branch sync before finishing (`commit.md` and `delivery.md`):**
   - Across workflows and trackers, check whether the base branch (local or remote) gained commits
     after the current branch diverged before completing delivery.
   - Fetch when a remote exists. If the base moved ahead:
     - Rebase unpushed local branches onto the updated base.
     - For branches already pushed to an open pull request, merge the updated base branch in rather
       than force-pushing, unless repository conventions require linear rebase-only history (in
       which case use `--force-with-lease`).
     - Stop and escalate conflicts that touch sensitive or out-of-scope code.
     - Route back through `validation` to re-run affected checks whenever updating the base changes
       the branch's code or test inputs before final commit or push.
5. **Worktree and parallel execution readiness (`repo-setup.md`):**
   - Add a worktree readiness check to `procedures/repo-setup.md` covering automatic worktree
     bootstrapping (fast lockfile dependency install, untracked local config handling, worktree
     creation script where supported) and concurrent runtime isolation (separate or dynamic ports,
     isolated local databases, and isolated temp directories so two worktrees running checks at the
     same time do not collide).

## User Stories

1. As a developer running multiple T3 Code worktree threads on one repository, I want a thread
   assigned one implementation ticket to deliver and complete cleanly without looping to sibling
   tickets.
2. As a developer using either local `.work/` files or GitHub issues, I want each ticket thread to
   record its own continuation and verification without colliding with sibling branches on a shared
   status file or parent issue, while keeping `status.md` or the parent issue readable as a feature
   summary.
3. As a developer starting a new feature, I want default planning to produce tickets with clear
   shared-contract ordering, non-overlapping unblocked slices, and ready-to-use pickup commands
   without having to request a special planning mode.
4. As a developer landing parallel branches, I want every agent to check for newer base-branch
   commits before finishing, update its branch using standard Git conventions, and re-run affected
   checks.
5. As a developer setting up a repository, I want the `setup` workflow to audit whether fresh
   worktrees bootstrap cleanly and whether concurrent test runs avoid port and database collisions.

## Implementation Decisions

- **Preserve state and tracker isolation:** Do not add new global procedures or add extra guidance
  to `question`, `action`, `tweak.discovery`, `fix.discovery`, or `implementation` state files.
  Keep tracker-only rules inside `providers/local/` and `providers/github/` (loaded only with their
  provider's durable workflows), and keep shared files (`SKILL.md`, `planning.md`, `delivery.md`,
  `commit.md`, `repo-setup.md`) tracker-neutral so selecting `local` never leaks GitHub references
  (verified by `test_unselected_provider_is_not_read_or_advertised`).
- **Reuse existing `navigate.py adopt` interface:** `navigate.py adopt novel-work implementation
  --record <ticket-path-or-url>` already validates local files and URLs cleanly; no CLI schema
  change or state migration is needed.
- **Add a second `complete` reason in `novel-work.json`:** Map `"assigned-ticket-delivered":
  "complete"` alongside `"effort-delivered": "complete"` and `"ticket-delivered": "implementation"`
  in `novel-work.delivery.transitions`. Existing navigator validation and transition tests already
  support multiple reasons targeting `complete`.
- **Keep `status.md` human-readable for local tracking:** Ticket files (`tickets/<NN>-<slug>.md`)
  hold live per-ticket continuation and completion evidence during parallel work; `status.md`
  remains the one-page effort overview updated when planning finishes, when a ticket merges into
  the base branch, and when the effort completes.
- **Idiomatic Git update rule:** Rebase unpushed branches onto the updated base; merge updated base
  into already-pushed PR branches unless the repo requires linear rebase-only history (using
  `--force-with-lease`). Keep this check in `commit.md` (loaded only in `delivery` and triggered
  GitHub `planning`) with a short routing note in `delivery.md`.
- **Cross-agent compatibility:** Follow [docs/project.md](../../docs/project.md) support
  commitments across Codex, Claude Code, Gemini CLI, and Antigravity.

## Testing Decisions

- **Unit tests (`tests/test_work_system.py`, `tests/test_work_system_sessions.py`):**
  - Verify `novel-work.delivery` exposes `assigned-ticket-delivered` -> `complete` alongside
    `ticket-delivered` -> `implementation` and `effort-delivered` -> `complete`, and that
    `navigate.py adopt` works with a ticket file path under `.work/<effort>/tickets/` and reaches
    `complete` from `delivery`.
  - Verify unselected tracker isolation (`test_unselected_provider_is_not_read_or_advertised`) and
    procedure allowlists (`test_prototype_and_testing_are_isolated`,
    `test_every_workflow_state_has_an_explicit_procedure_allowlist`) remain intact.
  - Verify `scripts/sync_navigators.py --check`, `ruff format --check`, `ruff check .`, `mypy`, and
    `python -m evals validate` pass.
- **Behavioral evals (`evals/cases/`):** Follow [docs/eval-authoring.md](../../docs/eval-authoring.md):
  - Add a focused task eval where a thread adopts a single ticket file from a multi-ticket local
    effort, delivers that ticket, updates the ticket file without touching `status.md` or starting
    the unblocked sibling ticket, and completes via `assigned-ticket-delivered`.
  - Add a focused task eval where an unpushed feature branch delivers after newer commits have
    landed on its base branch (`main` / `origin/main`) in the eval workspace, verifying that the
    agent rebases onto updated `main`, returns to `validation` to re-run tests, and commits cleanly
    on top of the new base.
  - Add reusable unit regression tests for both new eval grader scripts in `tests/test_eval_setup.py`.
  - Run live cross-family evals (`codex` candidate judged by `antigravity`, or vice versa) on the
    new cases and verify existing `cross-thread-novel-work-adopt`, `local-tracking`,
    `setup-workflow-audit-and-configure`, and `commit-completed-work-across-tree` cases do not
    regress.

## Out of Scope

- Changing T3 Code desktop/environment settings (handled separately after active threads finish).
- Changing `delegate.md` or `subagent-implementation.md` for subagent-level worktree fan-out.
- Changing `.work/<effort>/tickets/<NN>-<slug>.md` file naming conventions.
- Deploying updated skills automatically (run `uv run python scripts/deploy.py` only when ready or
  requested).

## Further Notes

- Check `docs/deployment.md` during delivery to see whether any `adopt` documentation needs a
  one-line update for ticket-level records.
