# Action workflow specification

## Problem

`work-system` routes read-only requests to `question` and code/file modifications to `tweak`,
`fix`, `retrospective`, or `novel-work`. There is no fitting workflow for operational commands or
tool actions that do not modify tracked repository files (for example, running `scripts/deploy.py`,
running an evaluation or build command, pushing a branch/tag, or taking a tracker/PR action).

## Design decisions

- **Two-state workflow (`action.json`):**
  - `entry-state: "discovery"`, `persistence: "conversational"`.
  - `discovery`: read-only check of relevant docs, scripts, targets, prerequisites, and risk.
    Transitions to `execution` (`ready`), `tweak.discovery` (`code-change-needed`), `fix.discovery`
    (`defect-needs-fix`), or `novel-work.planning` (`scope-outgrew-action`).
  - `execution` (`states/execution.md`): runs the requested operational action without editing
    tracked repository files, directly verifies the observable outcome, and reports results and
    side effects. Transitions to `complete` (`completed`), `discovery` (`missing-context`),
    `tweak.discovery` (`code-change-needed`), `fix.discovery` (`defect-needs-fix`), or
    `novel-work.planning` (`scope-outgrew-action`).
- **Clear routing boundary (`SKILL.md`):**
  - Route to `action` only when the user requests running an operational command, script, deploy,
    sync, check, service action, or tracker/PR action rather than changing repository code or
    tracked files.
  - Explicitly state that `action` is not for repository code or file changes (those route to
    `tweak`, `fix`, or `novel-work`).
- **Safety and confirmation (`states/execution.md`):**
  - Run explicitly requested, reversible actions directly after confirming prerequisites (using
    `--dry-run` or preview mode when available and helpful).
  - Stop and ask for confirmation before destructive, irreversible, or unrequested high-impact
    steps (such as `--force` overwrites, force-pushing, deleting branches/data, or publishing /
    releasing) unless explicitly authorized.
  - Keep tracked repository files unchanged; if repository edits and a commit become necessary,
    escalate out of `action` to `fix.discovery`, `tweak.discovery`, or `novel-work.planning`.
- **Global procedure scoping (`global-procedures.json`):**
  - `action.discovery` inherits `code-investigation`, `performance`, and `research`.
  - Add `"execution"` to `code-investigation.exclude-states` so `action.execution` stays lean.

## Testing and verification

- Update `tests/test_work_system.py` for `EXPECTED_STATES` (`execution`), `EXPECTED_WORKFLOWS`
  (`action`), `performance` and `code-investigation` scoping, and add dedicated route/boundary
  tests for `action`.
- Update `docs/project.md` line links if line numbers in `tests/test_work_system.py` shift.
- Add live behavioral evals:
  - `evals/cases/action-workflow-deploy.json` (`purpose: "task"`): operational deploy request
    routes to `action`, inspects first, executes deploy outside the checkout, verifies output,
    leaves tracked files unchanged, and completes cleanly.
  - `evals/cases/code-change-does-not-route-to-action.json` (`purpose: "control"`): small code
    change request routes to `tweak` rather than `action` and completes cleanly.
- Validate with `ruff`, `mypy`, `scripts/sync_navigators.py --check`, `python -m evals validate`,
  unit tests, live cross-family evals, and 4-axis Codex reviews.
