# Repo setup workflow specification

## Problem

Repository setup guidance is currently split across `project-planning`, `tracking`,
`project-operations`, and post-hoc `retrospective`, with no workflow to bootstrap a new repository
or systematically establish deterministic validation tooling (formatters, strict linters, type
checkers, SCA/security scanners, architecture/import boundary checks, test frameworks, runtime
verification harnesses/feature maps, and conditional property-based or formal verification) and
make those checks discoverable in future sessions.

## Design decisions

- **Dedicated `setup` workflow (`setup.json`):**
  - `entry-state: "discovery"`, `persistence: "conversational"`, reusing existing states:
    - `discovery` (required `repo-setup` procedure; inherits global `code-investigation`,
      `performance`, `research`, and `tracking`) -> `answer` (`plan-ready`).
    - `answer` (read-only proposal presentation awaiting approval before installing tools or
      changing configs/protected files) -> `complete` (`answered`), `implementation`
      (`setup-approved`), `novel-work.planning` (`scope-outgrew-setup`), or `discovery`
      (`missing-evidence`).
    - `implementation` (`delegate` allowed, `testing` and `prevent-recurrence` triggered,
      `project-operations` and `project-records` formats) -> `validation`
      (`validate-recurrence-prevention` triggered) -> `delivery` (`documentation`, `review`,
      `commit` required, with `project-operations` and `project-records` formats) -> `complete`.
- **Category-based repo setup audit (`procedures/repo-setup.md`):**
  - Strictly read-only during `discovery` and `answer`; inspect the repo's actual language(s),
    package/build tooling, existing checks, tracker, and baseline state.
  - Evaluate seven categories (grounded in the inverted trust pyramid), recommending only what
    fits the repository's stack and risk profile:
    1. Project record (`docs/project.md`) and tracker (`local` vs. `github`).
    2. Codebase and architecture boundaries (clear directory structure and import/layer boundary
       checks where supported).
    3. Static analysis and SCA (formatter, strict linter with actionable error messages, strict
       type checker/compiler, dependency and security scanner).
    4. Testing and unified check loop (unit/integration test runner, fast single check command;
       CI/pre-commit wiring only with explicit permission for protected `.github` files).
    5. Property-based and UI invariant testing (conditional: language PBT library like
       `hypothesis`/`fast-check`/`proptest` for invariant-heavy logic, or UI property-based
       fuzzing such as Bombadil for complex interactive web/TUI apps).
    6. Runtime verification (conditional: operating instructions, user-facing feature map of what
       features exist, how users reach them, and what proves they work, plus reusable CLI/driver
       for apps/services).
    7. Formal and state-machine verification (conditional: model checking such as TLA+, statechart
       visualization, or proof checking such as Lean only when concurrency, protocol, multi-state,
       or critical algorithmic risk justifies it).
  - For existing repositories with legacy violations, propose strict checks first to stop new
    anti-patterns and explicitly ask whether to fix existing violations now or adopt incrementally.
  - Flag protected files (`AGENTS.md`, `.github`, `README`, `LICENSE`) as requiring permission.
  - During `validation`, execute every newly configured check end-to-end and prove each new gate
    catches a deliberate temporary violation (removing the probe before delivery).
- **Discoverability and clear workflow boundaries:**
  - Record the configured verification stack, canonical commands, rule-enforcement links, feature
    map/driver links, and any intentionally deferred categories in `docs/project.md`.
  - Update `SKILL.md` routing to clearly distinguish `setup` (repo engineering and validation
    foundation) from `question`, `action`, `tweak`, `fix`, `retrospective`, and `novel-work`.
  - Add `"needs-repo-setup": "setup.discovery"` transitions from `novel-work.planning`,
    `tweak.discovery`, `fix.discovery`, and `retrospective.answer` so agents can cleanly propose
    switching to `setup` when foundational tooling or a needed verification layer is missing.
  - Add `"setup"` to `tracking` in `global-procedures.json` (in `discovery`) so tracker selection
    works smoothly during setup.
  - Add concise discoverability pointers in `states/validation.md` (run configured SCA, boundary,
    property-based, runtime-driver, and formal/model checks when present) and
    `procedures/testing.md` (consider property-based tests when general invariants beat fixed
    examples).

## Testing and verification

- Update `tests/test_work_system.py` for `setup` workflow, `repo-setup` procedure, global
  procedure scoping, cross-workflow transitions to `setup.discovery`, and `docs/project.md` line
  links.
- Add live behavioral evals:
  - `evals/cases/setup-workflow-audit-and-configure.json` (`purpose: "task"`): two-turn setup flow
    on a bare Python repo (turn 1: routes to `setup`, audits missing categories read-only,
    presents grounded plan in `answer` without editing files or protected `.github`; turn 2: user
    approves bounded setup without `.github`, candidate configures tools + `docs/project.md`,
    validates including proving the new check catches a violation, reviews, commits, and completes).
  - `evals/cases/feature-tweak-does-not-route-to-setup.json` (`purpose: "control"`): bounded code
    tweak on an already-configured repo routes to `tweak` rather than `setup`.
- Validate with `ruff`, `mypy`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  unit tests, live cross-family evals, and 4-axis Codex reviews.
