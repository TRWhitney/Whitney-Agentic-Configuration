# Repository setup procedure

Audit a repository's engineering and validation foundation and propose a grounded,
stack-appropriate setup plan before installing tools or modifying configuration. Keep discovery
and proposal presentation strictly read-only.

## Inspect the repository

Inspect the actual repository before recommending tools:

- Languages, runtimes, package managers, lockfiles, and build scripts.
- Existing configuration for formatters, linters, type checkers, SCA or security scanners, test
  runners, CI workflows, and pre-commit hooks.
- Existing `docs/project.md`, operating documentation, and `.git/work-system.json` tracker
  settings.
- Whether the repository is greenfield or already contains code that may fail newly enabled
  strict checks.

## Evaluate verification categories

Assess the repository across the inverted trust pyramid, favoring deterministic codebase and
static checks over prose rules. Recommend only tools that fit the repository's actual stack and
risk profile; note why heavy or conditional categories are skipped or deferred rather than
installing unused toolchains.

1. **Project record and tracker:** Ensure `docs/project.md` defines the project's purpose, support
   commitments, canonical check commands, and rule-enforcement links. Confirm whether the
   repository should use `local` or `github` tracking (load `tracking` when changing it).
2. **Codebase and architecture boundaries:** Check whether clear directory boundaries (separating
   distinct runtime layers, hot paths, or public APIs) and import/dependency boundary checks make
   wrong patterns impossible by default.
3. **Static analysis and SCA:** Evaluate formatting, strict linting (preferring rules with clear,
   actionable error messages that guide root-cause fixes over comment escape hatches), strict type
   checking or compiler checks, and SCA (dependency vulnerability and security scanning matched to
   the ecosystem, such as `pip-audit`, `npm audit`, `cargo-audit`, `osv-scanner`, or static
   security analyzers).
4. **Testing and unified check loop:** Ensure a unit/integration test runner and a single fast
   check command exist so every change can run the full static and test suite consistently. Propose
   CI or pre-commit hook wiring separately when protected files such as `.github/` are involved.
5. **Worktree and parallel execution readiness:** Check whether a fresh Git worktree bootstraps
   automatically (fast lockfile dependency install, handling of untracked local config such as
   `.env` files, and a worktree creation setup script where supported) and whether tests, dev
   servers, local databases, and temporary files use isolated or dynamic ports and paths so
   concurrent worktrees running checks do not collide.
6. **Property-based and UI invariant testing (conditional):** Propose a language property-based
   testing library (such as `hypothesis`, `fast-check`, or `proptest`) when the codebase has
   stateful logic, parsers, serializers, or general invariants. Propose UI property-based fuzzing
   (such as Bombadil) only for complex interactive web, desktop, or terminal UIs with async state
   or navigation races.
7. **Runtime verification (conditional):** For user-facing apps, services, or CLIs, propose
   operating instructions plus a **feature map** (what features exist, how users reach them, and
   what proves they work) and a reusable CLI or verification driver so agents can check real
   behavior directly.
8. **Formal and state-machine verification (conditional):** Consider state-machine model checking
   (such as TLA+), statechart visualization, or proof checking (such as Lean) only when
   concurrency, distributed protocols, complex state machines, or critical algorithmic invariants
   justify the overhead.

## Plan rollout and discoverability

- For existing repositories with legacy violations, prefer enabling strict checks to stop new
  anti-patterns first and ask whether to fix existing violations now or adopt strictness
  incrementally.
- Record all configured verification tools, canonical check commands, rule-enforcement links,
  feature maps or drivers, and any intentionally deferred categories in `docs/project.md` so
  future sessions discover and run them automatically.
- Flag any change touching protected files (`AGENTS.md`, `.github`, `README`, `LICENSE`) as
  requiring explicit permission before editing.
- Do not install packages, edit files, or write configuration during discovery or answer.

## Verify configured checks during validation

Once approved changes are implemented, run every configured check end-to-end in `validation`.
Prove each newly added static check, linter, type check, SCA rule, or boundary gate actually
catches a deliberate temporary violation, then remove the probe and re-verify a clean pass before
moving to `delivery`.

## Result

Move to `answer` and present a concise setup plan grouped by category: what already exists, what
is missing or recommended, exact tools and files to add or edit, baseline-cleanup tradeoffs, any
deferred conditional categories, and any protected files requiring permission. Ask which items I
want to apply:

- If I want the audit only or decline changes, finish through `answered` (`complete`).
- If I approve setup items, move to `implementation` and deliver them through validation, review,
  and commit.
- If the work requires substantial product or architecture design beyond repository setup, route
  to `novel-work.planning`.
