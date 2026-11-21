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
| A procedure can load only in a workflow state that declares it. | The [navigator rejects procedures absent from the state's list](../skills/work-system/scripts/navigation.py#L132). The [state boundary test](../tests/test_work_system.py#L862) checks both an available procedure and a rejected one. Run `uv run --group dev python -m unittest tests.test_work_system.NavigatorTests.test_procedure_command_enforces_the_active_state_boundary`. |
