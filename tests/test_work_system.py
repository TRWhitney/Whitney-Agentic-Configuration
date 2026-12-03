from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from typing import cast

import yaml

REPO_ROOT = Path(__file__).parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"
WORK_SYSTEM_ROOT = SKILLS_ROOT / "work-system"
REFERENCES_ROOT = WORK_SYSTEM_ROOT / "references"
WORKFLOWS_ROOT = REFERENCES_ROOT / "workflows"
STATES_ROOT = REFERENCES_ROOT / "states"
PROCEDURES_ROOT = REFERENCES_ROOT / "procedures"
FORMATS_ROOT = REFERENCES_ROOT / "formats"
PROVIDERS_ROOT = REFERENCES_ROOT / "providers"
NAVIGATOR_PATH = WORK_SYSTEM_ROOT / "scripts" / "navigate.py"
FRONTMATTER_PATTERN = re.compile(r"\A---\n(?P<yaml>.*?)\n---\n", re.DOTALL)
MARKDOWN_LINK_PATTERN = re.compile(r"\[[^]]*]\(([^)]+)\)")

EXPECTED_STATES = {
    "answer",
    "delivery",
    "discovery",
    "execution",
    "implementation",
    "planning",
    "subagent-handoff",
    "subagent-implementation",
    "validation",
}
EXPECTED_PROCEDURES = {
    "code-investigation",
    "commit",
    "council",
    "tracking",
    "delegate",
    "diagnose",
    "domain-modeling",
    "documentation",
    "interface-design",
    "interface-implementation",
    "prototype",
    "project-planning",
    "performance",
    "repo-setup",
    "research",
    "retrospective",
    "review",
    "settings",
    "subagent-testing",
    "testing",
    "visual-verification",
}
EXPECTED_FORMATS = {
    "domain-modeling",
    "planning-artifacts",
    "project-operations",
    "project-records",
    "rule-table",
    "wayfinding",
}
EXPECTED_WORKFLOWS = {
    "action",
    "fix",
    "novel-work",
    "question",
    "retrospective",
    "setup",
    "subagent-implementation",
    "tweak",
}
WORKFLOW_MANIFESTS = {
    name: WORKFLOWS_ROOT / f"{name}.json" for name in EXPECTED_WORKFLOWS
}


def load_yaml_mapping(path: Path) -> dict[str, object]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise AssertionError(f"{path} must contain a YAML mapping")
    return cast(dict[str, object], loaded)


def load_workflows() -> dict[str, dict[str, object]]:
    return {
        workflow_name: cast(
            dict[str, object], json.loads(path.read_text(encoding="utf-8"))
        )
        for workflow_name, path in WORKFLOW_MANIFESTS.items()
    }


def load_global_procedures() -> dict[str, dict[str, object]]:
    raw = json.loads(
        (REFERENCES_ROOT / "global-procedures.json").read_text(encoding="utf-8")
    )
    return cast(dict[str, dict[str, object]], raw)


def global_procedure_matches(
    entry: dict[str, object], workflow_name: str, state_name: str
) -> bool:
    workflows = cast(list[str] | None, entry.get("workflows"))
    exclude_workflows = cast(list[str] | None, entry.get("exclude-workflows"))
    states = cast(list[str] | None, entry.get("states"))
    exclude_states = cast(list[str] | None, entry.get("exclude-states"))
    if workflows is not None and workflow_name not in workflows:
        return False
    if exclude_workflows is not None and workflow_name in exclude_workflows:
        return False
    if states is not None and state_name not in states:
        return False
    return not (exclude_states is not None and state_name in exclude_states)


def resolved_procedures_for(
    workflows: dict[str, dict[str, object]],
    workflow_name: str,
    state_name: str,
) -> dict[str, dict[str, object]]:
    states = cast(dict[str, object], workflows[workflow_name]["states"])
    state = cast(dict[str, object], states[state_name])
    resolved = dict(cast(dict[str, dict[str, object]], state["procedures"]))
    for name, entry in load_global_procedures().items():
        if global_procedure_matches(entry, workflow_name, state_name):
            resolved[name] = entry
    return resolved


class WorkSystemStructureTests(unittest.TestCase):
    def test_work_system_metadata_is_minimal_and_implicit(self) -> None:
        skill_path = WORK_SYSTEM_ROOT / "SKILL.md"
        text = skill_path.read_text(encoding="utf-8")
        match = FRONTMATTER_PATTERN.match(text)
        self.assertIsNotNone(match)
        metadata = yaml.safe_load(cast(re.Match[str], match).group("yaml"))

        self.assertEqual(set(metadata), {"name", "description"})
        self.assertEqual(metadata["name"], "work-system")
        self.assertIsInstance(metadata["description"], str)
        self.assertTrue(cast(str, metadata["description"]).strip())

        openai_metadata = load_yaml_mapping(WORK_SYSTEM_ROOT / "agents" / "openai.yaml")
        interface = cast(dict[str, object], openai_metadata["interface"])
        self.assertEqual(
            set(interface), {"display_name", "short_description", "default_prompt"}
        )
        for value in interface.values():
            self.assertIsInstance(value, str)
            self.assertTrue(cast(str, value).strip())
        policy = openai_metadata["policy"]
        self.assertIsInstance(policy, dict)
        self.assertIs(
            cast(dict[str, object], policy)["allow_implicit_invocation"], True
        )

    def test_root_delegates_navigation_without_exposing_manifests(self) -> None:
        self.assertEqual(
            {path.name for path in REFERENCES_ROOT.iterdir() if path.is_dir()},
            {
                "formats",
                "procedures",
                "providers",
                "reviewers",
                "states",
                "substates",
                "workflows",
            },
        )
        self.assertEqual(
            {path.name for path in WORKFLOWS_ROOT.iterdir()},
            {f"{name}.json" for name in EXPECTED_WORKFLOWS},
        )
        self.assertEqual(
            {path.name for path in STATES_ROOT.iterdir()},
            {f"{name}.md" for name in EXPECTED_STATES},
        )
        self.assertLessEqual(
            {f"{name}.md" for name in EXPECTED_PROCEDURES},
            {path.name for path in PROCEDURES_ROOT.iterdir()},
        )
        self.assertEqual(
            {path.name for path in FORMATS_ROOT.iterdir()},
            {
                "domain-modeling.md",
                "planning-artifacts.md",
                "project-operations.md",
                "project-records.md",
                "rule-table.md",
                "wayfinding.md",
            },
        )
        self.assertEqual(
            {path.name for path in PROVIDERS_ROOT.iterdir()},
            {"local", "github"},
        )
        self.assertEqual(
            {path.name for path in (REFERENCES_ROOT / "reviewers").iterdir()},
            {"comment-reviewer.md", "simplification-reviewer.md"},
        )
        self.assertEqual(
            {path.name for path in REFERENCES_ROOT.iterdir() if path.is_file()},
            {"compaction-hooks.md", "global-procedures.json", "project-agreements.md"},
        )
        self.assertTrue(NAVIGATOR_PATH.is_file())

    def test_navigator_uses_only_standard_library_manifest_loading(self) -> None:
        imports = {
            alias.name
            for name in ("project.py", "settings.py")
            for node in ast.walk(
                ast.parse((WORK_SYSTEM_ROOT / "scripts" / name).read_text("utf-8"))
            )
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        self.assertIn("json", imports)
        self.assertNotIn("yaml", imports)

    def test_local_markdown_links_resolve(self) -> None:
        paths = [WORK_SYSTEM_ROOT / "SKILL.md", *REFERENCES_ROOT.rglob("*.md")]
        for path in paths:
            for target in MARKDOWN_LINK_PATTERN.findall(
                path.read_text(encoding="utf-8")
            ):
                if target.startswith(("http://", "https://", "#")):
                    continue
                relative_target = target.split("#", maxsplit=1)[0]
                if "<" in relative_target:
                    continue
                self.assertTrue(
                    (path.parent / relative_target).exists(),
                    f"Broken link in {path}: {target}",
                )


class WorkflowManifestTests(unittest.TestCase):
    def test_each_manifest_contains_one_workflow(self) -> None:
        workflows = load_workflows()

        for workflow_name, workflow in workflows.items():
            with self.subTest(workflow=workflow_name):
                expected_keys = {"name", "entry-state", "persistence", "states"}
                self.assertEqual(set(workflow), expected_keys)
                self.assertEqual(workflow["name"], workflow_name)
                self.assertNotIn("workflows", workflow)

    def test_manifests_reference_the_expected_internal_modules(self) -> None:
        workflows = load_workflows()
        referenced_states: set[str] = set()
        referenced_procedures: set[str] = set()
        referenced_formats: set[str] = set()

        for workflow in workflows.values():
            states = cast(dict[str, object], workflow["states"])
            referenced_states.update(states)
            for state_value in states.values():
                state = cast(dict[str, object], state_value)
                procedures = cast(dict[str, object], state["procedures"])
                referenced_procedures.update(procedures)
                referenced_formats.update(
                    cast(dict[str, object], state.get("formats", {}))
                )
                for raw_access in procedures.values():
                    access = cast(dict[str, object], raw_access)
                    referenced_formats.update(
                        cast(dict[str, object], access.get("formats", {}))
                    )
                for raw_access in cast(
                    dict[str, object], state.get("substates", {})
                ).values():
                    access = cast(dict[str, object], raw_access)
                    referenced_formats.update(
                        cast(dict[str, object], access.get("formats", {}))
                    )

        for procedure_name, raw_access in load_global_procedures().items():
            referenced_procedures.add(procedure_name)
            referenced_formats.update(
                cast(dict[str, object], raw_access.get("formats", {}))
            )

        self.assertEqual(referenced_states, EXPECTED_STATES)
        self.assertGreaterEqual(referenced_procedures, EXPECTED_PROCEDURES)
        self.assertEqual(referenced_formats, EXPECTED_FORMATS)
        for state_name in referenced_states:
            self.assertTrue((STATES_ROOT / f"{state_name}.md").is_file())
        for procedure_name in referenced_procedures:
            self.assertTrue((PROCEDURES_ROOT / f"{procedure_name}.md").is_file())
        for format_name in referenced_formats:
            self.assertTrue((FORMATS_ROOT / f"{format_name}.md").is_file())

    def test_every_workflow_state_has_an_explicit_procedure_allowlist(self) -> None:
        for workflow_name, workflow in load_workflows().items():
            states = cast(dict[str, object], workflow["states"])
            for state_name, state_value in states.items():
                with self.subTest(workflow=workflow_name, state=state_name):
                    state = cast(dict[str, object], state_value)
                    self.assertIn("procedures", state)
                    authorized = cast(dict[str, object], state["procedures"])
                    for procedure_name, raw_access in authorized.items():
                        self.assertTrue(
                            (PROCEDURES_ROOT / f"{procedure_name}.md").is_file()
                        )
                        access = cast(dict[str, object], raw_access)
                        self.assertLessEqual(
                            set(access),
                            {
                                "status",
                                "cue",
                                "formats",
                                "related-procedures",
                                "tracker",
                            },
                        )
                        self.assertGreaterEqual(set(access), {"status", "cue"})
                        self.assertIn(
                            access["status"], {"allowed", "triggered", "required"}
                        )
                        self.assertIsInstance(access["cue"], str, procedure_name)
                        related = cast(
                            list[object], access.get("related-procedures", [])
                        )
                        self.assertEqual(len(related), len(set(related)))
                        for related_name in related:
                            self.assertIsInstance(related_name, str)
                            self.assertIn(related_name, authorized)
                            self.assertNotEqual(related_name, procedure_name)
                        formats = cast(dict[str, object], access.get("formats", {}))
                        for format_name, raw_format in formats.items():
                            format_access = cast(dict[str, object], raw_format)
                            self.assertEqual(set(format_access), {"cue"}, format_name)

                    formats = cast(dict[str, object], state.get("formats", {}))
                    for format_name, raw_format in formats.items():
                        format_access = cast(dict[str, object], raw_format)
                        self.assertEqual(set(format_access), {"cue"}, format_name)

    def test_providers_own_records_and_workflows_remain_shared(self) -> None:
        for workflow in load_workflows().values():
            self.assertNotIn("work-record", workflow)
        for name in ("local", "github"):
            provider = json.loads((PROVIDERS_ROOT / name / "provider.json").read_text())
            records = provider["records"]
            self.assertEqual(
                set(records),
                {"novel-work"} if name == "local" else {"novel-work", "tweak", "fix"},
            )
            for path in records.values():
                self.assertTrue((PROVIDERS_ROOT / name / path).is_file())

    def test_entries_and_transitions_resolve(self) -> None:
        workflows = load_workflows()

        for workflow_name, workflow in workflows.items():
            states = cast(dict[str, object], workflow["states"])
            self.assertIn(workflow["entry-state"], states)
            self.assertLessEqual(set(states), EXPECTED_STATES)

            for state_name, state_value in states.items():
                transitions = cast(
                    dict[str, str], cast(dict[str, object], state_value)["transitions"]
                )
                for outcome, destination in transitions.items():
                    with self.subTest(
                        workflow=workflow_name,
                        state=state_name,
                        outcome=outcome,
                    ):
                        if destination == "complete":
                            continue
                        if "." not in destination:
                            self.assertIn(destination, states)
                            continue
                        target_workflow, target_state = destination.split(
                            ".", maxsplit=1
                        )
                        self.assertIn(target_workflow, workflows)
                        target_states = cast(
                            dict[str, object], workflows[target_workflow]["states"]
                        )
                        self.assertIn(target_state, target_states)

    def test_prototype_and_testing_are_isolated(self) -> None:
        workflows = load_workflows()
        self.assertEqual(
            set(resolved_procedures_for(workflows, "question", "discovery")),
            {"code-investigation", "council", "research", "performance", "settings"},
        )
        self.assertEqual(
            set(resolved_procedures_for(workflows, "tweak", "discovery")),
            {
                "code-investigation",
                "council",
                "research",
                "settings",
                "tracking",
                "performance",
                "investigate-recurrence",
            },
        )
        self.assertEqual(
            set(resolved_procedures_for(workflows, "fix", "discovery")),
            {
                "code-investigation",
                "council",
                "diagnose",
                "research",
                "settings",
                "tracking",
                "performance",
                "investigate-recurrence",
            },
        )

        novel = workflows["novel-work"]
        self.assertEqual(novel["entry-state"], "planning")
        novel_states = cast(dict[str, object], novel["states"])
        self.assertNotIn("discovery", novel_states)
        self.assertNotIn("wayfinding", novel_states)
        planning_procedures = resolved_procedures_for(
            workflows, "novel-work", "planning"
        )
        self.assertEqual(
            set(planning_procedures),
            {
                "code-investigation",
                "council",
                "architecture",
                "settings",
                "tracking",
                "domain-modeling",
                "interface-design",
                "prototype",
                "research",
                "project-planning",
            },
        )
        self.assertNotIn("testing", planning_procedures)

        for workflow in workflows.values():
            states = cast(dict[str, object], workflow["states"])
            for state_name, state_value in states.items():
                procedures = cast(
                    dict[str, object],
                    cast(dict[str, object], state_value)["procedures"],
                )
                if "testing" in procedures:
                    self.assertEqual(state_name, "implementation")

    def test_interface_design_is_triggered_only_for_design_work(self) -> None:
        workflows = load_workflows()
        expected_design_locations = {("novel-work", "planning")}
        expected_impl_locations = {
            ("fix", "implementation"),
            ("novel-work", "implementation"),
            ("tweak", "implementation"),
        }
        actual_design: set[tuple[str, str]] = set()
        actual_impl: set[tuple[str, str]] = set()

        for workflow_name, workflow in workflows.items():
            states = cast(dict[str, object], workflow["states"])
            for state_name, state_value in states.items():
                procedures = cast(
                    dict[str, object],
                    cast(dict[str, object], state_value)["procedures"],
                )
                if "interface-design" in procedures:
                    actual_design.add((workflow_name, state_name))
                    access = cast(dict[str, object], procedures["interface-design"])
                    self.assertEqual(access["status"], "triggered")
                if "interface-implementation" in procedures:
                    actual_impl.add((workflow_name, state_name))
                    access = cast(
                        dict[str, object], procedures["interface-implementation"]
                    )
                    self.assertEqual(access["status"], "triggered")

        self.assertEqual(actual_design, expected_design_locations)
        self.assertEqual(actual_impl, expected_impl_locations)

        novel_states = cast(dict[str, object], workflows["novel-work"]["states"])
        planning = cast(dict[str, object], novel_states["planning"])
        planning_procedures = cast(dict[str, object], planning["procedures"])
        interface_design = cast(
            dict[str, object], planning_procedures["interface-design"]
        )
        prototype = cast(dict[str, object], planning_procedures["prototype"])
        wayfinding = cast(
            dict[str, object],
            cast(dict[str, object], planning["substates"])["wayfinding"],
        )
        self.assertEqual(interface_design["related-procedures"], ["prototype"])
        self.assertEqual(prototype.get("related-procedures", []), [])
        self.assertIn(
            "interface-design",
            cast(list[object], wayfinding["related-procedures"]),
        )

    def test_development_delegation_is_implementation_only(self) -> None:
        for workflow_name, workflow in load_workflows().items():
            states = cast(dict[str, object], workflow["states"])
            for state_name, state_value in states.items():
                procedures = cast(
                    dict[str, object],
                    cast(dict[str, object], state_value)["procedures"],
                )
                if (
                    workflow_name
                    in {"fix", "tweak", "novel-work", "retrospective", "setup"}
                    and state_name == "implementation"
                ):
                    self.assertIn("delegate", procedures)
                else:
                    self.assertNotIn("delegate", procedures)

    def test_subagent_implementation_is_isolated(self) -> None:
        workflow = load_workflows()["subagent-implementation"]
        states = cast(dict[str, object], workflow["states"])

        self.assertEqual(workflow["entry-state"], "subagent-implementation")
        self.assertEqual(set(states), {"subagent-implementation", "subagent-handoff"})

        implementation = cast(dict[str, object], states["subagent-implementation"])
        procedures = cast(dict[str, object], implementation["procedures"])
        self.assertEqual(set(procedures), {"subagent-testing"})
        self.assertEqual(
            set(
                resolved_procedures_for(
                    load_workflows(),
                    "subagent-implementation",
                    "subagent-implementation",
                )
            ),
            {"subagent-testing", "performance", "code-investigation"},
        )
        self.assertEqual(
            cast(dict[str, object], procedures["subagent-testing"])["status"],
            "required",
        )
        self.assertEqual(
            cast(dict[str, str], implementation["transitions"]),
            {
                "implemented": "subagent-handoff",
                "assignment-blocked": "subagent-handoff",
            },
        )

        handoff = cast(dict[str, object], states["subagent-handoff"])
        self.assertEqual(cast(dict[str, object], handoff["procedures"]), {})
        self.assertEqual(
            cast(dict[str, str], handoff["transitions"]),
            {"reported": "complete"},
        )

    def test_research_is_reusable_but_explicitly_allowlisted(self) -> None:
        workflows = load_workflows()
        authorizing_states: set[str] = set()

        for workflow_name, workflow in workflows.items():
            states = cast(dict[str, object], workflow["states"])
            for state_name in states:
                procedures = resolved_procedures_for(
                    workflows, workflow_name, state_name
                )
                if "research" in procedures:
                    authorizing_states.add(state_name)

        self.assertEqual(
            authorizing_states, {"discovery", "planning", "implementation"}
        )

    def test_fix_is_a_first_class_workflow_with_required_diagnosis(self) -> None:
        fix = load_workflows()["fix"]
        self.assertEqual(fix["entry-state"], "discovery")
        self.assertNotIn("variants", fix)
        states = cast(dict[str, object], fix["states"])
        discovery = cast(dict[str, object], states["discovery"])
        diagnosis = cast(dict[str, object], discovery["procedures"])["diagnose"]
        diagnosis = cast(dict[str, object], diagnosis)
        self.assertEqual(diagnosis["status"], "required")

    def test_validation_and_delivery_can_return_to_owning_states(self) -> None:
        workflows = load_workflows()
        for workflow_name in {"fix", "tweak"}:
            states = cast(dict[str, object], workflows[workflow_name]["states"])
            validation = cast(dict[str, object], states["validation"])
            delivery = cast(dict[str, object], states["delivery"])
            with self.subTest(workflow=workflow_name):
                self.assertGreaterEqual(
                    set(cast(dict[str, str], validation["transitions"]).values()),
                    {"delivery", "implementation", "discovery", "validation"},
                )
                self.assertGreaterEqual(
                    set(cast(dict[str, str], delivery["transitions"]).values()),
                    {
                        "complete",
                        "implementation",
                        "validation",
                        "discovery",
                        "delivery",
                    },
                )

        novel_states = cast(dict[str, object], workflows["novel-work"]["states"])
        novel_validation = cast(dict[str, object], novel_states["validation"])
        novel_delivery = cast(dict[str, object], novel_states["delivery"])
        expected_returns = {"planning", "implementation"}
        self.assertLessEqual(
            expected_returns,
            set(cast(dict[str, str], novel_validation["transitions"]).values()),
        )
        self.assertLessEqual(
            expected_returns | {"validation"},
            set(cast(dict[str, str], novel_delivery["transitions"]).values()),
        )
        self.assertNotIn(
            "discovery",
            set(cast(dict[str, str], novel_validation["transitions"]).values()),
        )
        self.assertNotIn(
            "wayfinding",
            set(cast(dict[str, str], novel_delivery["transitions"]).values()),
        )
        self.assertEqual(
            cast(dict[str, str], novel_delivery["transitions"])["ticket-delivered"],
            "implementation",
        )
        self.assertEqual(
            cast(dict[str, str], novel_delivery["transitions"])[
                "assigned-ticket-delivered"
            ],
            "complete",
        )
        self.assertEqual(
            cast(dict[str, str], novel_delivery["transitions"])["effort-delivered"],
            "complete",
        )


class NavigatorTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.inspection_root = Path(temporary.name)

    def _isolated_env(self, **extra: str) -> dict[str, str]:
        return {
            **{
                k: v
                for k, v in os.environ.items()
                if k
                not in {
                    "T3CODE_THREAD_ID",
                    "CODEX_THREAD_ID",
                    "CLAUDE_CODE_SESSION_ID",
                    "ANTIGRAVITY_CONVERSATION_ID",
                    "ANTIGRAVITY_AGENT",
                    "WORK_SYSTEM_STATE_DIR",
                    "XDG_STATE_HOME",
                }
            },
            **extra,
        }

    def run_navigator(
        self, *arguments: str, expected_returncode: int = 0, cwd: Path | None = None
    ) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            [sys.executable, str(NAVIGATOR_PATH), *arguments],
            cwd=cwd or self.inspection_root,
            env=self._isolated_env(
                CODEX_HOME=str(self.inspection_root / "codex-home"),
                CODEX_THREAD_ID=str(uuid.uuid4()),
            ),
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, expected_returncode, result.stderr)
        return result

    def test_performance_is_selectively_loaded_in_working_states(self) -> None:
        expected = {
            (name, state)
            for name in ("fix", "tweak", "novel-work", "retrospective", "setup")
            for state in ("discovery", "implementation", "validation")
            if name != "novel-work" or state != "discovery"
        } | {
            ("action", "discovery"),
            ("question", "discovery"),
            ("subagent-implementation", "subagent-implementation"),
        }
        for name, workflow in load_workflows().items():
            states = cast(dict[str, object], workflow["states"])
            for state_name in states:
                with self.subTest(workflow=name, state=state_name):
                    output = self.run_navigator("resume", name, state_name).stdout
                    if (name, state_name) in expected:
                        self.assertIn(
                            f"procedure {name} {state_name} performance", output
                        )
                        body = (PROCEDURES_ROOT / "performance.md").read_text().strip()
                        self.assertNotIn(body, output)
                        loaded = self.run_navigator(
                            "procedure", name, state_name, "performance"
                        ).stdout
                        self.assertIn(body, loaded)
                    else:
                        self.assertNotIn("`performance`", output)
                        self.run_navigator(
                            "procedure",
                            name,
                            state_name,
                            "performance",
                            expected_returncode=2,
                        )

    def test_recurrence_procedures_load_only_for_their_states(self) -> None:
        procedures = {
            "discovery": "investigate-recurrence",
            "implementation": "prevent-recurrence",
            "validation": "validate-recurrence-prevention",
        }
        bodies = {
            name: (PROCEDURES_ROOT / f"{name}.md").read_text().strip()
            for name in procedures.values()
        }
        for workflow, manifest in load_workflows().items():
            for state in cast(dict[str, object], manifest["states"]):
                with self.subTest(workflow=workflow, state=state):
                    expected = (
                        procedures.get(state)
                        if workflow in {"fix", "tweak", "novel-work"}
                        or (
                            workflow in {"retrospective", "setup"}
                            and state in {"implementation", "validation"}
                        )
                        else None
                    )
                    output = self.run_navigator("resume", workflow, state).stdout
                    for name, body in bodies.items():
                        self.assertNotIn(body, output)
                        available = name == expected
                        if available:
                            self.assertIn(f"`{name}` (triggered):", output)
                        else:
                            self.assertNotIn(f"`{name}`", output)
                        loaded = self.run_navigator(
                            "procedure",
                            workflow,
                            state,
                            name,
                            expected_returncode=0 if available else 2,
                        ).stdout
                        if available:
                            self.assertIn(body, loaded)
                            for other, other_body in bodies.items():
                                if other != name:
                                    self.assertNotIn(other_body, loaded)

    def test_default_local_and_saved_github_select_the_store(self) -> None:
        local = (PROVIDERS_ROOT / "local" / "record.md").read_text().strip()
        github = (PROVIDERS_ROOT / "github" / "record.md").read_text().strip()
        babysit = (PROVIDERS_ROOT / "github" / "delivery.md").read_text().strip()
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            output = self.run_navigator("start", "novel-work", cwd=cwd).stdout
            self.assertIn(local, output)
            self.assertNotIn(github, output)
            output = self.run_navigator(
                "resume", "novel-work", "delivery", cwd=cwd
            ).stdout
            self.assertNotIn(babysit, output)
            self.assertNotIn("`publish`", output)
            self.run_navigator(
                "procedure",
                "novel-work",
                "delivery",
                "publish",
                cwd=cwd,
                expected_returncode=2,
            )
            (cwd / ".work").mkdir(exist_ok=True)
            settings = cwd / ".work" / "project.json"
            settings.write_text('{"tracker": "github", "repository": "owner/repo"}')
            github_planning = (
                (PROVIDERS_ROOT / "github" / "planning-record.md").read_text().strip()
            )
            for name in ("novel-work", "tweak", "fix"):
                expected_record = github_planning if name == "novel-work" else github
                output = self.run_navigator("start", name, cwd=cwd).stdout
                self.assertIn(expected_record, output)
                self.assertNotIn(local, output)
                output = self.run_navigator("resume", name, "delivery", cwd=cwd).stdout
                self.assertIn(babysit, output)
                self.run_navigator("procedure", name, "delivery", "publish", cwd=cwd)
                self.run_navigator(
                    "procedure",
                    name,
                    "implementation",
                    "publish",
                    cwd=cwd,
                    expected_returncode=2,
                )
            settings.write_text('{"tracker": "local"}')
            output = self.run_navigator("start", "novel-work", cwd=cwd).stdout
            self.assertIn(local, output)
            self.assertNotIn(github_planning, output)
            self.assertNotIn(github, output)
            for name in ("tweak", "fix"):
                output = self.run_navigator("start", name, cwd=cwd).stdout
                self.assertNotIn(local, output)
                self.assertNotIn(github, output)
                self.assertNotIn(github_planning, output)

    def test_bad_settings_do_not_silently_select_local(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            (cwd / ".work").mkdir(exist_ok=True)
            for body in ("{", "[]", '{"tracker": "unknown"}', '{"tracker": "github"}'):
                (cwd / ".work" / "project.json").write_text(body)
                self.run_navigator(
                    "start", "novel-work", cwd=cwd, expected_returncode=2
                )

    def test_subdirectory_and_worktree_use_one_project_setting(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            primary = root / "primary"
            primary.mkdir()

            def git(*args: str) -> None:
                subprocess.run(
                    ["git", *args],
                    cwd=primary,
                    check=True,
                    capture_output=True,
                    text=True,
                )

            git("init", "-q")
            git(
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "core.hooksPath=/dev/null",
                "commit",
                "--allow-empty",
                "-qm",
                "initial",
            )
            git("worktree", "add", "-qb", "parallel", str(root / "parallel"))
            (primary / ".git" / "work-system.json").write_text(
                '{"tracker": "github", "repository": "owner/repo"}'
            )
            (primary / "nested").mkdir()
            github = (
                (PROVIDERS_ROOT / "github" / "planning-record.md").read_text().strip()
            )
            for cwd in (primary, primary / "nested", root / "parallel"):
                output = self.run_navigator("start", "novel-work", cwd=cwd).stdout
                self.assertIn(github, output)
                self.assertIn(str(primary / ".git" / "work-system.json"), output)

    def test_tracking_procedures_respect_state_boundaries(self) -> None:
        for name in ("novel-work", "tweak", "fix", "setup"):
            entry = "planning" if name == "novel-work" else "discovery"
            self.run_navigator("procedure", name, entry, "tracking")
            setup = self.run_navigator("provider", name, entry, "github").stdout
            self.assertIn("GitHub", setup)
            self.run_navigator(
                "provider", name, "validation", "github", expected_returncode=2
            )
        for procedure in ("tracking", "publish"):
            self.run_navigator(
                "procedure", "question", "discovery", procedure, expected_returncode=2
            )

    def test_unselected_provider_is_not_read_or_advertised(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            skill = cwd / "skill"
            shutil.copytree(WORK_SYSTEM_ROOT, skill)
            (
                skill / "references" / "providers" / "github" / "provider.json"
            ).write_text("invalid")
            for args in (
                ("start", "novel-work"),
                ("resume", "novel-work", "delivery"),
                ("format", "novel-work", "planning", "planning-artifacts"),
                ("procedure", "novel-work", "planning", "tracking"),
            ):
                result = subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        str(skill / "scripts" / "navigate.py"),
                        *args,
                    ],
                    cwd=cwd,
                    env=self._isolated_env(
                        CODEX_HOME=str(cwd / "codex-home"),
                        CODEX_THREAD_ID=str(uuid.uuid4()),
                    ),
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("github", result.stdout.lower())
                self.assertNotIn("gitlab", result.stdout.lower())
                self.assertNotIn("scripts/navigation.py", result.stdout)

    def test_start_returns_only_the_entry_state_context(self) -> None:
        output = self.run_navigator("start", "question").stdout

        self.assertIn("procedure question discovery research", output)
        self.assertIn("move question discovery answer", output)
        self.assertIn("navigate.py resume`", output)
        self.assertNotIn("resume question answer", output)
        self.assertNotIn("procedure question discovery testing", output)

    def test_triggered_procedure_commands_are_discoverable(self) -> None:
        output = self.run_navigator("start", "novel-work").stdout

        for procedure_name in {
            "architecture",
            "domain-modeling",
            "interface-design",
            "prototype",
        }:
            self.assertIn(f"procedure novel-work planning {procedure_name}", output)
        self.assertIn("format novel-work planning planning-artifacts", output)

    def test_fix_workflow_navigation_does_not_use_variants(self) -> None:
        output = self.run_navigator("start", "fix").stdout

        self.assertIn("navigate.py resume`", output)
        self.assertNotIn("--variant", output)

    def test_tweak_testing_loads_on_demand_while_fix_and_novel_require_it(self) -> None:
        guidance = (PROCEDURES_ROOT / "testing.md").read_text(encoding="utf-8").strip()
        tweak = self.run_navigator("resume", "tweak", "implementation").stdout

        self.assertIn("`testing` (triggered):", tweak)
        self.assertIn("procedure tweak implementation testing", tweak)
        self.assertNotIn(guidance, tweak)
        loaded = self.run_navigator(
            "procedure", "tweak", "implementation", "testing"
        ).stdout
        self.assertIn(guidance, loaded)

        for workflow_name in ("fix", "novel-work"):
            with self.subTest(workflow=workflow_name):
                output = self.run_navigator(
                    "resume", workflow_name, "implementation"
                ).stdout
                self.assertIn(guidance, output)

    def test_every_active_state_exposes_an_exact_resume_command(self) -> None:
        for workflow_name, workflow in load_workflows().items():
            states = cast(dict[str, object], workflow["states"])
            for state_name in states:
                with self.subTest(workflow=workflow_name, state=state_name):
                    output = self.run_navigator(
                        "resume", workflow_name, state_name
                    ).stdout
                    self.assertIn(f"resume {workflow_name} {state_name}", output)

    def test_procedure_command_enforces_the_active_state_boundary(self) -> None:
        available = self.run_navigator(
            "procedure", "novel-work", "planning", "prototype"
        )
        unavailable = self.run_navigator(
            "procedure",
            "question",
            "discovery",
            "prototype",
            expected_returncode=2,
        )

        self.assertTrue(available.stdout.strip())
        self.assertEqual(unavailable.stdout, "")
        self.assertTrue(unavailable.stderr.strip())

    def test_procedure_exposes_only_its_associated_formats(self) -> None:
        output = self.run_navigator(
            "procedure", "novel-work", "planning", "domain-modeling"
        ).stdout

        self.assertIn(
            "format novel-work planning domain-modeling --procedure domain-modeling",
            output,
        )
        self.assertNotIn("format novel-work planning wayfinding", output)

    def test_procedure_exposes_only_declared_related_procedure_cues(self) -> None:
        self.run_navigator("start", "novel-work", "--conversation", "feature-planning")
        output = self.run_navigator(
            "substate", "enter", "wayfinding", "--conversation", "feature-planning"
        ).stdout

        for procedure_name in {
            "architecture",
            "research",
            "prototype",
            "domain-modeling",
            "interface-design",
        }:
            self.assertIn(f"procedure novel-work planning {procedure_name}", output)
        self.assertNotIn("procedure novel-work planning testing", output)

    def test_interface_design_navigation_respects_state_boundaries(self) -> None:
        planning = self.run_navigator(
            "procedure", "novel-work", "planning", "interface-design"
        ).stdout
        prototype = self.run_navigator(
            "procedure", "novel-work", "planning", "prototype"
        ).stdout
        implementation = self.run_navigator(
            "procedure", "tweak", "implementation", "interface-implementation"
        ).stdout
        unavailable = self.run_navigator(
            "procedure",
            "tweak",
            "validation",
            "interface-implementation",
            expected_returncode=2,
        )

        self.assertIn("procedure novel-work planning prototype", planning)
        self.assertNotIn("procedure novel-work planning interface-design", prototype)
        self.assertNotIn("procedure tweak implementation prototype", implementation)
        self.assertTrue(implementation.strip())
        self.assertTrue(unavailable.stderr.strip())

    def test_format_command_enforces_its_state_and_procedure_source(self) -> None:
        state_format = self.run_navigator(
            "format", "novel-work", "planning", "planning-artifacts"
        ).stdout
        procedure_format = self.run_navigator(
            "format",
            "novel-work",
            "planning",
            "wayfinding",
            "--substate",
            "wayfinding",
        ).stdout
        unavailable = self.run_navigator(
            "format",
            "question",
            "discovery",
            "planning-artifacts",
            expected_returncode=2,
        )

        self.assertTrue(state_format.strip())
        self.assertTrue(procedure_format.strip())
        self.assertTrue(unavailable.stderr.strip())

    def test_move_requires_an_available_destination(self) -> None:
        valid = self.run_navigator("move", "tweak", "validation", "delivery").stdout
        invalid = self.run_navigator(
            "move",
            "tweak",
            "discovery",
            "delivery",
            expected_returncode=2,
        )

        self.assertIn("navigate.py resume`", valid)
        self.assertTrue(invalid.stderr.strip())

    def test_subagent_implementation_rejects_primary_destinations(self) -> None:
        for destination in {
            "discovery",
            "implementation",
            "planning",
            "validation",
            "delivery",
        }:
            with self.subTest(destination=destination):
                self.run_navigator(
                    "move",
                    "subagent-implementation",
                    "subagent-implementation",
                    destination,
                    expected_returncode=2,
                )

    def test_cross_workflow_move_loads_the_new_workflow_context(self) -> None:
        output = self.run_navigator(
            "move", "fix", "discovery", "novel-work.planning"
        ).stdout

        self.assertIn("procedure novel-work planning prototype", output)
        self.assertIn("navigate.py resume`", output)

    def test_complete_move_returns_to_the_null_state(self) -> None:
        output = self.run_navigator("move", "question", "answer", "complete").stdout

        self.assertTrue(output.strip())
        self.assertNotIn("resume question", output)

    def test_code_investigation_is_selectively_loaded_as_global_procedure(self) -> None:
        excluded_states = {
            "answer",
            "execution",
            "validation",
            "delivery",
            "subagent-handoff",
        }
        body = (PROCEDURES_ROOT / "code-investigation.md").read_text().strip()
        for name, workflow in load_workflows().items():
            states = cast(dict[str, object], workflow["states"])
            for state_name in states:
                with self.subTest(workflow=name, state=state_name):
                    output = self.run_navigator("resume", name, state_name).stdout
                    if state_name not in excluded_states:
                        self.assertIn(
                            f"procedure {name} {state_name} code-investigation",
                            output,
                        )
                        self.assertNotIn(body, output)
                        loaded = self.run_navigator(
                            "procedure", name, state_name, "code-investigation"
                        ).stdout
                        self.assertIn("Procedure status: triggered", loaded)
                        self.assertIn(body, loaded)
                    else:
                        self.assertNotIn("`code-investigation`", output)
                        self.run_navigator(
                            "procedure",
                            name,
                            state_name,
                            "code-investigation",
                            expected_returncode=2,
                        )

    def test_global_procedures_validation_and_scoping(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            skill_copy = Path(temporary) / "work-system"
            shutil.copytree(WORK_SYSTEM_ROOT, skill_copy)
            navigator = skill_copy / "scripts" / "navigate.py"
            global_path = skill_copy / "references" / "global-procedures.json"

            def run_copy(
                *args: str, expected_returncode: int = 0
            ) -> subprocess.CompletedProcess[str]:
                result = subprocess.run(
                    [sys.executable, str(navigator), *args],
                    cwd=self.inspection_root,
                    env=self._isolated_env(
                        CODEX_HOME=str(self.inspection_root / "codex-home"),
                        CODEX_THREAD_ID=str(uuid.uuid4()),
                    ),
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, expected_returncode, result.stderr)
                return result

            with self.subTest(case="absent-global-file"):
                global_path.unlink()
                res = run_copy("resume", "question", "discovery")
                self.assertNotIn("`code-investigation`", res.stdout)

            with self.subTest(case="include-filters"):
                global_path.write_text(
                    json.dumps(
                        {
                            "code-investigation": {
                                "status": "allowed",
                                "cue": "Investigate code.",
                                "workflows": ["novel-work"],
                                "states": ["planning"],
                            }
                        }
                    ),
                    encoding="utf-8",
                )
                self.assertIn(
                    "procedure novel-work planning code-investigation",
                    run_copy("resume", "novel-work", "planning").stdout,
                )
                self.assertNotIn(
                    "`code-investigation`",
                    run_copy("resume", "question", "discovery").stdout,
                )
                run_copy(
                    "procedure",
                    "question",
                    "discovery",
                    "code-investigation",
                    expected_returncode=2,
                )

            with self.subTest(case="reject-required-status"):
                global_path.write_text(
                    json.dumps(
                        {
                            "code-investigation": {
                                "status": "required",
                                "cue": "Invalid required global.",
                            }
                        }
                    ),
                    encoding="utf-8",
                )
                err = run_copy("resume", "question", "discovery", expected_returncode=2)
                self.assertIn("allowed", err.stderr)

            with self.subTest(case="reject-conflicting-scope"):
                global_path.write_text(
                    json.dumps(
                        {
                            "code-investigation": {
                                "status": "triggered",
                                "cue": "Conflicting scope.",
                                "workflows": ["question"],
                                "exclude-workflows": ["fix"],
                            }
                        }
                    ),
                    encoding="utf-8",
                )
                err = run_copy("resume", "question", "discovery", expected_returncode=2)
                self.assertIn("both workflows and exclude-workflows", err.stderr)

            with self.subTest(case="reject-conflicting-state-scope"):
                global_path.write_text(
                    json.dumps(
                        {
                            "code-investigation": {
                                "status": "triggered",
                                "cue": "Conflicting state scope.",
                                "states": ["discovery"],
                                "exclude-states": ["answer"],
                            }
                        }
                    ),
                    encoding="utf-8",
                )
                err = run_copy("resume", "question", "discovery", expected_returncode=2)
                self.assertIn("both states and exclude-states", err.stderr)

            with self.subTest(case="exclude-workflows-and-formats"):
                global_path.write_text(
                    json.dumps(
                        {
                            "code-investigation": {
                                "status": "triggered",
                                "cue": "Investigate code.",
                                "exclude-workflows": ["question"],
                                "formats": {
                                    "planning-artifacts": {
                                        "cue": "Format notes.",
                                    }
                                },
                            }
                        }
                    ),
                    encoding="utf-8",
                )
                self.assertNotIn(
                    "`code-investigation`",
                    run_copy("resume", "question", "discovery").stdout,
                )
                loaded_format = run_copy(
                    "format",
                    "tweak",
                    "discovery",
                    "planning-artifacts",
                    "--procedure",
                    "code-investigation",
                ).stdout
                self.assertTrue(loaded_format.strip())

            with self.subTest(case="reject-duplicate-declaration"):
                global_path.write_text(
                    json.dumps(
                        {
                            "diagnose": {
                                "status": "allowed",
                                "cue": "Duplicate diagnose.",
                            }
                        }
                    ),
                    encoding="utf-8",
                )
                err = run_copy("resume", "fix", "discovery", expected_returncode=2)
                self.assertIn("declared both globally", err.stderr)

    def test_research_is_selectively_loaded_as_global_procedure(self) -> None:
        expected_states = {"discovery", "planning", "implementation"}
        body = (PROCEDURES_ROOT / "research.md").read_text().strip()
        for name, workflow in load_workflows().items():
            states = cast(dict[str, object], workflow["states"])
            for state_name in states:
                with self.subTest(workflow=name, state=state_name):
                    output = self.run_navigator("resume", name, state_name).stdout
                    if state_name in expected_states:
                        self.assertIn(f"procedure {name} {state_name} research", output)
                        self.assertNotIn(body, output)
                        loaded = self.run_navigator(
                            "procedure", name, state_name, "research"
                        ).stdout
                        self.assertIn("Procedure status: allowed", loaded)
                        self.assertIn(body, loaded)
                    else:
                        self.assertNotIn("`research`", output)
                        self.run_navigator(
                            "procedure",
                            name,
                            state_name,
                            "research",
                            expected_returncode=2,
                        )

    def test_retrospective_workflow_routes_from_required_audit_to_answer_or_work(
        self,
    ) -> None:
        started = self.run_navigator("start", "retrospective").stdout
        retro_body = (PROCEDURES_ROOT / "retrospective.md").read_text().strip()
        self.assertIn(retro_body, started)
        self.assertIn("procedure retrospective discovery code-investigation", started)
        self.assertIn("procedure retrospective discovery research", started)
        self.assertNotIn("`tracking`", started)
        self.assertIn("move retrospective discovery answer", started)
        self.assertNotIn("move retrospective discovery complete", started)

        answer = self.run_navigator(
            "move", "retrospective", "discovery", "answer"
        ).stdout
        self.assertIn("move retrospective answer complete", answer)
        self.assertIn("move retrospective answer implementation", answer)
        self.assertIn("move retrospective answer novel-work.planning", answer)
        self.assertIn("move retrospective answer discovery", answer)

        impl = self.run_navigator(
            "move", "retrospective", "answer", "implementation"
        ).stdout
        self.assertIn("procedure retrospective implementation prevent-recurrence", impl)
        self.assertIn("procedure retrospective implementation testing", impl)
        self.run_navigator(
            "procedure",
            "retrospective",
            "discovery",
            "tracking",
            expected_returncode=2,
        )

    def test_pr_watch_substate_is_github_only_and_persists_across_resume(self) -> None:
        pr_watch_body = (PROVIDERS_ROOT / "github" / "pr-watch.md").read_text().strip()
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            conv = str(uuid.uuid4())
            env = self._isolated_env(
                CODEX_HOME=str(self.inspection_root / "codex-home"),
                WORK_SYSTEM_SETTINGS=str(cwd / "user-settings.json"),
            )

            def run_in(
                *args: str, expected_returncode: int = 0
            ) -> subprocess.CompletedProcess[str]:
                result = subprocess.run(
                    [
                        sys.executable,
                        str(NAVIGATOR_PATH),
                        *args,
                        "--conversation",
                        conv,
                    ],
                    cwd=cwd,
                    env=env,
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, expected_returncode, result.stderr)
                return result

            run_in("start", "tweak")
            run_in("move", "tweak", "discovery", "implementation")
            run_in("move", "tweak", "implementation", "validation")
            local_delivery = run_in("move", "tweak", "validation", "delivery").stdout
            self.assertNotIn("`pr-watch`", local_delivery)
            run_in("substate", "enter", "pr-watch", expected_returncode=2)
            run_in("cancel")

            (cwd / ".work").mkdir(exist_ok=True)
            (cwd / ".work" / "project.json").write_text(
                json.dumps({"tracker": "github", "repository": "owner/repo"}),
                encoding="utf-8",
            )
            run_in("start", "tweak")
            run_in("move", "tweak", "discovery", "implementation")
            run_in("move", "tweak", "implementation", "validation")
            gh_delivery = run_in("move", "tweak", "validation", "delivery").stdout
            self.assertIn("`pr-watch`", gh_delivery)
            self.assertIn("Merge policy: `manual` (default;", gh_delivery)

            entered = run_in("substate", "enter", "pr-watch").stdout
            self.assertIn(pr_watch_body, entered)
            self.assertIn("Merge policy: `manual` (default;", entered)

            resumed = run_in("resume").stdout
            self.assertIn(pr_watch_body, resumed)
            run_in("move", "tweak", "delivery", "implementation", expected_returncode=2)

            left = run_in("substate", "leave").stdout
            self.assertNotIn(pr_watch_body, left)
            run_in("move", "tweak", "delivery", "implementation")

    def test_merge_policy_resolution_precedence_and_validation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            user_settings = cwd / "user-settings.json"
            (cwd / ".work").mkdir(exist_ok=True)
            repo_settings = cwd / ".work" / "project.json"
            repo_settings.write_text(
                json.dumps({"tracker": "github", "repository": "owner/repo"}),
                encoding="utf-8",
            )
            env = self._isolated_env(
                CODEX_HOME=str(self.inspection_root / "codex-home"),
                CODEX_THREAD_ID=str(uuid.uuid4()),
                WORK_SYSTEM_SETTINGS=str(user_settings),
            )

            def resume_delivery(
                expected_returncode: int = 0,
                custom_env: dict[str, str] | None = None,
            ) -> subprocess.CompletedProcess[str]:
                result = subprocess.run(
                    [
                        sys.executable,
                        str(NAVIGATOR_PATH),
                        "resume",
                        "tweak",
                        "delivery",
                    ],
                    cwd=cwd,
                    env=custom_env if custom_env is not None else env,
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, expected_returncode, result.stderr)
                return result

            with self.subTest(case="built-in-default-manual"):
                self.assertIn(
                    "Merge policy: `manual` (default;", resume_delivery().stdout
                )

            with self.subTest(case="xdg-fallback-when-ready"):
                xdg_home = cwd / "xdg-config"
                xdg_file = xdg_home / "work-system" / "settings.json"
                xdg_file.parent.mkdir(parents=True, exist_ok=True)
                xdg_file.write_text(
                    json.dumps({"merge_policy": "when-ready"}), encoding="utf-8"
                )
                xdg_env = {k: v for k, v in env.items() if k != "WORK_SYSTEM_SETTINGS"}
                xdg_env["XDG_CONFIG_HOME"] = str(xdg_home)
                out = resume_delivery(custom_env=xdg_env).stdout
                self.assertIn(
                    f"Merge policy: `when-ready` (user settings: {xdg_file}", out
                )

            with self.subTest(case="user-default-when-ready"):
                user_settings.write_text(
                    json.dumps({"merge_policy": "when-ready"}), encoding="utf-8"
                )
                out = resume_delivery().stdout
                self.assertIn("Merge policy: `when-ready` (user settings:", out)

            with self.subTest(case="corrupt-user-json-rejected"):
                user_settings.write_text("{not valid json", encoding="utf-8")
                err = resume_delivery(expected_returncode=2)
                self.assertIn("Cannot read", err.stderr)

            with self.subTest(case="non-object-user-json-rejected"):
                user_settings.write_text("[]", encoding="utf-8")
                err = resume_delivery(expected_returncode=2)
                self.assertIn(f"Invalid {user_settings}", err.stderr)

            user_settings.write_text(
                json.dumps({"merge_policy": "when-ready"}), encoding="utf-8"
            )

            with self.subTest(case="repo-override-manual"):
                repo_settings.write_text(
                    json.dumps(
                        {
                            "tracker": "github",
                            "repository": "owner/repo",
                            "merge_policy": "manual",
                        }
                    ),
                    encoding="utf-8",
                )
                out = resume_delivery().stdout
                self.assertIn("Merge policy: `manual` (project settings:", out)

            with self.subTest(case="invalid-merge-policy-rejected"):
                repo_settings.write_text(
                    json.dumps(
                        {
                            "tracker": "github",
                            "repository": "owner/repo",
                            "merge_policy": "yolo",
                        }
                    ),
                    encoding="utf-8",
                )
                err = resume_delivery(expected_returncode=2)
                self.assertIn("Invalid merge_policy", err.stderr)

            with self.subTest(case="non-string-merge-policy-rejected"):
                repo_settings.write_text(
                    json.dumps(
                        {
                            "tracker": "github",
                            "repository": "owner/repo",
                            "merge_policy": 123,
                        }
                    ),
                    encoding="utf-8",
                )
                err = resume_delivery(expected_returncode=2)
                self.assertIn("Invalid merge_policy", err.stderr)

    def test_action_workflow_routes_from_discovery_to_execution_and_escalations(
        self,
    ) -> None:
        started = self.run_navigator("start", "action").stdout
        self.assertIn("procedure action discovery code-investigation", started)
        self.assertIn("procedure action discovery performance", started)
        self.assertIn("procedure action discovery research", started)
        self.assertIn("move action discovery execution", started)
        self.assertIn("move action discovery tweak.discovery", started)
        self.assertIn("move action discovery fix.discovery", started)
        self.assertIn("move action discovery novel-work.planning", started)
        self.assertNotIn("move action discovery complete", started)
        self.run_navigator(
            "procedure", "action", "discovery", "tracking", expected_returncode=2
        )

        execution = self.run_navigator(
            "move", "action", "discovery", "execution"
        ).stdout
        execution_body = (STATES_ROOT / "execution.md").read_text().strip()
        self.assertIn(execution_body, execution)
        self.assertIn("move action execution complete", execution)
        self.assertIn("move action execution discovery", execution)
        self.assertIn("move action execution tweak.discovery", execution)
        self.assertIn("move action execution fix.discovery", execution)
        self.assertIn("move action execution novel-work.planning", execution)
        for proc in (
            "code-investigation",
            "performance",
            "research",
            "commit",
            "review",
        ):
            self.run_navigator(
                "procedure", "action", "execution", proc, expected_returncode=2
            )

        completed = self.run_navigator("move", "action", "execution", "complete").stdout
        self.assertIn("Workflow complete: action", completed)

    def test_setup_workflow_routes_and_cross_workflow_entries(self) -> None:
        started = self.run_navigator("start", "setup").stdout
        setup_body = (PROCEDURES_ROOT / "repo-setup.md").read_text().strip()
        self.assertIn(setup_body, started)
        self.assertIn("procedure setup discovery code-investigation", started)
        self.assertIn("procedure setup discovery tracking", started)
        self.assertIn("procedure setup discovery research", started)
        self.assertIn("move setup discovery answer", started)
        self.assertNotIn("move setup discovery implementation", started)

        answer = self.run_navigator("move", "setup", "discovery", "answer").stdout
        self.assertIn("move setup answer complete", answer)
        self.assertIn("move setup answer implementation", answer)
        self.assertIn("move setup answer novel-work.planning", answer)
        self.assertIn("move setup answer discovery", answer)

        impl = self.run_navigator("move", "setup", "answer", "implementation").stdout
        self.assertIn("procedure setup implementation tracking", impl)
        self.assertIn("procedure setup implementation testing", impl)
        self.assertIn("procedure setup implementation prevent-recurrence", impl)
        self.assertIn("format setup implementation project-records", impl)
        self.assertIn("format setup implementation project-operations", impl)

        for workflow, state in (
            ("novel-work", "planning"),
            ("tweak", "discovery"),
            ("fix", "discovery"),
            ("retrospective", "answer"),
        ):
            with self.subTest(source=f"{workflow}.{state}"):
                out = self.run_navigator("resume", workflow, state).stdout
                self.assertIn(f"move {workflow} {state} setup.discovery", out)

    def test_parallel_worktree_guidance_is_scoped_and_tracker_neutral(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)

            planning_fmt = self.run_navigator(
                "format", "novel-work", "planning", "planning-artifacts", cwd=cwd
            ).stdout
            self.assertIn("## Continuation", planning_fmt)
            self.assertIn(
                "adopt novel-work implementation --record "
                ".work/<effort-slug>/tickets/<NN>-<slug>.md",
                planning_fmt,
            )

            delivery = self.run_navigator(
                "resume", "novel-work", "delivery", cwd=cwd
            ).stdout
            self.assertIn("assigned-ticket-delivered", delivery)
            self.assertIn("## Sync with the base branch", delivery)
            self.assertIn("--force-with-lease", delivery)

            setup = self.run_navigator("start", "setup", cwd=cwd).stdout
            self.assertIn("Worktree and parallel execution readiness", setup)

            for workflow, state in (
                ("question", "discovery"),
                ("action", "discovery"),
                ("tweak", "discovery"),
                ("tweak", "implementation"),
                ("novel-work", "implementation"),
            ):
                with self.subTest(non_delivery=(workflow, state)):
                    out = self.run_navigator("resume", workflow, state, cwd=cwd).stdout
                    self.assertNotIn("## Sync with the base branch", out)
                    self.assertNotIn("assigned-ticket-delivered", out)
                    self.assertNotIn("Worktree and parallel execution readiness", out)

            (cwd / ".work").mkdir(exist_ok=True)
            (cwd / ".work" / "project.json").write_text(
                json.dumps({"tracker": "github", "repository": "owner/repo"}),
                encoding="utf-8",
            )
            gh_fmt = self.run_navigator(
                "format", "novel-work", "planning", "planning-artifacts", cwd=cwd
            ).stdout
            self.assertIn("## Continuation", gh_fmt)
            self.assertIn(
                "adopt novel-work implementation --record <ticket-issue-url>", gh_fmt
            )
            gh_tweak = self.run_navigator("start", "tweak", cwd=cwd).stdout
            single_issue_section = gh_tweak.split(
                "## Status and continuation", maxsplit=1
            )[1]
            for field in (
                "branch",
                "PR link",
                "relevant prior commits",
                "uncommitted paths",
                "verification results needed to continue",
            ):
                self.assertIn(field, single_issue_section)

    def test_visual_verification_is_triggered_in_validation(self) -> None:
        body = (PROCEDURES_ROOT / "visual-verification.md").read_text().strip()
        for workflow_name, workflow in load_workflows().items():
            for state_name in cast(dict[str, object], workflow["states"]):
                with self.subTest(workflow=workflow_name, state=state_name):
                    expected = state_name == "validation"
                    output = self.run_navigator(
                        "resume", workflow_name, state_name
                    ).stdout
                    self.assertNotIn(body, output)
                    if expected:
                        self.assertIn("`visual-verification` (triggered):", output)
                        loaded = self.run_navigator(
                            "procedure",
                            workflow_name,
                            state_name,
                            "visual-verification",
                        ).stdout
                        self.assertIn(body, loaded)
                    else:
                        self.assertNotIn("`visual-verification`", output)
                        self.run_navigator(
                            "procedure",
                            workflow_name,
                            state_name,
                            "visual-verification",
                            expected_returncode=2,
                        )

    def test_rule_table_format_is_attached_to_delivery_documentation(self) -> None:
        body = (FORMATS_ROOT / "rule-table.md").read_text().strip()
        for workflow_name in ("fix", "tweak", "novel-work", "setup", "retrospective"):
            with self.subTest(workflow=workflow_name):
                delivery = self.run_navigator(
                    "resume", workflow_name, "delivery"
                ).stdout
                self.assertIn(
                    f"format {workflow_name} delivery rule-table "
                    "--procedure documentation",
                    delivery,
                )
                self.assertNotIn(body, delivery)
                loaded = self.run_navigator(
                    "format",
                    workflow_name,
                    "delivery",
                    "rule-table",
                    "--procedure",
                    "documentation",
                ).stdout
                self.assertEqual(loaded.strip(), body)
        self.run_navigator(
            "format",
            "novel-work",
            "implementation",
            "rule-table",
            expected_returncode=2,
        )

    def test_static_context_is_omitted_on_same_workflow_moves_and_reporting_states(
        self,
    ) -> None:
        agreements = (REFERENCES_ROOT / "project-agreements.md").read_text().strip()
        local_record = (PROVIDERS_ROOT / "local" / "record.md").read_text().strip()
        conversation = "static-context-check"

        started = self.run_navigator(
            "start", "novel-work", "--conversation", conversation
        ).stdout
        self.assertIn(agreements, started)
        self.assertIn(local_record, started)

        entered = self.run_navigator(
            "substate", "enter", "wayfinding", "--conversation", conversation
        ).stdout
        self.assertNotIn(agreements, entered)
        self.assertNotIn(local_record, entered)
        self.assertIn("Project record", entered)
        self.assertIn("Project settings:", entered)
        self.assertNotIn("## Project settings", entered)
        self.assertNotIn("## Workflow record", entered)

        left = self.run_navigator(
            "substate", "leave", "--conversation", conversation
        ).stdout
        self.assertNotIn(agreements, left)
        self.assertNotIn(local_record, left)
        self.assertIn("Project settings:", left)
        self.assertNotIn("## Project settings", left)

        moved = self.run_navigator(
            "move",
            "novel-work",
            "planning",
            "implementation",
            "--conversation",
            conversation,
        ).stdout
        self.assertNotIn(agreements, moved)
        self.assertNotIn(local_record, moved)
        self.assertIn("Project record", moved)
        self.assertIn("Project settings:", moved)
        self.assertNotIn("## Project settings", moved)
        self.assertNotIn("## Workflow record", moved)

        resumed = self.run_navigator("resume", "--conversation", conversation).stdout
        self.assertIn(agreements, resumed)
        self.assertIn(local_record, resumed)
        self.assertIn("## Project settings", resumed)
        self.assertIn("## Workflow record", resumed)

        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            record = cwd / ".work/demo/status.md"
            record.parent.mkdir(parents=True)
            record.write_text("# Demo\n", encoding="utf-8")
            adopted = self.run_navigator(
                "adopt",
                "novel-work",
                "implementation",
                "--record",
                str(record),
                "--conversation",
                "adopt-context-check",
                cwd=cwd,
            ).stdout
            self.assertIn(agreements, adopted)
            self.assertIn(local_record, adopted)
            self.assertIn("## Project settings", adopted)
            self.assertIn("## Workflow record", adopted)

            adopted_answer = self.run_navigator(
                "adopt",
                "question",
                "answer",
                "--conversation",
                "adopt-answer-check",
                cwd=cwd,
            ).stdout
            self.assertNotIn(agreements, adopted_answer)

        cross_conversation = "cross-workflow-check"
        self.run_navigator("start", "fix", "--conversation", cross_conversation)
        crossed = self.run_navigator(
            "move",
            "fix",
            "discovery",
            "novel-work.planning",
            "--conversation",
            cross_conversation,
        ).stdout
        self.assertIn(agreements, crossed)
        self.assertIn(local_record, crossed)

        answer = self.run_navigator("resume", "question", "answer").stdout
        handoff = self.run_navigator(
            "resume", "subagent-implementation", "subagent-handoff"
        ).stdout
        setup_answer = self.run_navigator("resume", "setup", "answer").stdout
        retro_answer = self.run_navigator("resume", "retrospective", "answer").stdout
        self.assertNotIn(agreements, answer)
        self.assertNotIn(agreements, handoff)
        self.assertIn(agreements, setup_answer)
        self.assertIn(agreements, retro_answer)

    def test_validation_does_not_cue_premature_review_or_before_delivery_ambiguity(
        self,
    ) -> None:
        before_delivery = re.compile(r"\bbefore\s+delivery\b", re.IGNORECASE)
        for path in [WORK_SYSTEM_ROOT / "SKILL.md", *REFERENCES_ROOT.rglob("*.md")]:
            with self.subTest(path=path.relative_to(WORK_SYSTEM_ROOT)):
                self.assertIsNone(
                    before_delivery.search(path.read_text(encoding="utf-8")),
                    f"Ambiguous 'before delivery' wording in {path}; use 'before "
                    "committing' or 'before completing delivery' so it cannot be "
                    "confused with entering the delivery state.",
                )

        workflows_with_validation = [
            name
            for name, workflow in load_workflows().items()
            if "validation" in cast(dict[str, object], workflow["states"])
        ]
        self.assertTrue(workflows_with_validation)
        for workflow_name in workflows_with_validation:
            with self.subTest(workflow=workflow_name):
                self.run_navigator(
                    "procedure",
                    workflow_name,
                    "validation",
                    "review",
                    expected_returncode=2,
                )
                rendered = self.run_navigator(
                    "resume", workflow_name, "validation"
                ).stdout
                normalized = " ".join(rendered.lower().split())
                self.assertNotIn("give reviewers", normalized)
                self.assertIsNone(before_delivery.search(rendered))
                self.assertRegex(
                    normalized,
                    r"do not (?:dispatch|launch|run|start) .*review.*validation",
                )

    def test_review_restricts_initial_combining_to_shared_intent_and_engineering(
        self,
    ) -> None:
        rendered = self.run_navigator("resume", "novel-work", "delivery").stdout
        normalized = " ".join(rendered.lower().split())
        self.assertNotIn("may cover both for", normalized)
        self.assertRegex(
            normalized,
            r"intent and engineering axes.*do not have distinct pinned routes",
        )
        self.assertRegex(
            normalized,
            r"(?:never|do not) combine.*comment.*simplification"
            r".*with each other or with any other axis",
        )


if __name__ == "__main__":
    unittest.main()
