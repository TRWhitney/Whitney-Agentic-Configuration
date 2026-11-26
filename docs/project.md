# Whitney Agentic Configuration

This repository maintains Whitney's agent instructions, skills, and the tools used to install and
evaluate them. See the [deployment instructions](deployment.md), the
[evaluation guide](agent-evaluations.md), and the
[guide to writing agent evals](eval-authoring.md).

## Support commitments

- Configuration, deployment, skills, workflow navigation, and evaluation tools work across Codex,
  Claude Code, and Gemini (Gemini CLI and Antigravity) regardless of which agents a user has
  installed.
- Running or evaluating another agent must not require Codex to be installed or configured.
- Shared instructions and workflows stay tool-neutral where harnesses differ, using native
  harness tools (such as pull request tools or cross-model delegation) when available and CLI
  fallbacks otherwise.

## Work-system rules

| Rule | What prevents or detects a violation |
| --- | --- |
| A procedure can load only in a workflow state that authorizes it. | The [navigator rejects procedures absent from the state's resolved list](../skills/work-system/scripts/navigation.py#L249) (state manifest plus matching `global-procedures.json` entries). The [state boundary test](../tests/test_work_system.py#L960) and [global procedure test](../tests/test_work_system.py#L1095) check both available and rejected procedures. Run `uv run --group dev python -m unittest tests.test_work_system.NavigatorTests.test_procedure_command_enforces_the_active_state_boundary tests.test_work_system.NavigatorTests.test_code_investigation_is_selectively_loaded_as_global_procedure`. |
| Review-correction returns from `delivery` to `implementation` cannot loop indefinitely. | [navigate.py](../skills/work-system/scripts/navigate.py) tracks `delivery_returns` in [sessions.py](../skills/work-system/scripts/sessions.py), warns on the 2nd review return, guides `--reason mechanical-cleanup` toward commit without a pedantry warning, blocks the 3rd return without `--allow-review-return`, and resets the counter for new revision cycles via `--reason ticket-delivered`, `--reason council`, and `--reason pr-watch`. The [review-return tests](../tests/test_work_system_sessions.py) verify warnings, cleanup returns, blocks, overrides, and cycle resets. Run `uv run --group dev python -m unittest tests.test_work_system_sessions.WorkflowSessionTests.test_delivery_review_returns_warn_on_second_and_block_on_third tests.test_work_system_sessions.WorkflowSessionTests.test_delivery_mechanical_cleanup_avoids_pedantry_warning_and_keeps_block tests.test_work_system_sessions.WorkflowSessionTests.test_delivery_non_review_reasons_preserve_non_review_loops`. |
