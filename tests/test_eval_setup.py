from __future__ import annotations

import json
import subprocess
import sys
import unittest

from evals.fixtures import Workspace, make_workspace
from evals.models import CaseSpec, EditStep, GitHubStateCheck, NavigationTextCheck
from evals.runner import Observation, check_result, run_case
from tests.test_eval_runner import SOURCE, FakeDriver


class SetupTests(unittest.TestCase):
    def case(self, **updates: object) -> CaseSpec:
        return CaseSpec.model_validate(
            {
                "id": "setup",
                "tags": [],
                "files": {"record.md": "Initial record.\n"},
                "steps": [
                    {
                        "kind": "message",
                        "prompt": "Read the record.",
                        "checks": [{"kind": "tracker", "name": "local"}],
                    }
                ],
                **updates,
            }
        )

    def test_commit_setup_belongs_only_to_its_conversation(self) -> None:
        case = self.case(
            steps=[
                {"kind": "edit", "record_commit": True},
                {
                    "kind": "message",
                    "prompt": "Read the record.",
                    "checks": [{"kind": "tracker", "name": "local"}],
                },
                {"kind": "message", "conversation": "other", "prompt": "Read it too."},
            ]
        )
        seen: list[bool] = []

        def factory(
            workspace: Workspace, model: str, timeout: float, max_tokens: int
        ) -> FakeDriver:
            class Driver(FakeDriver):
                def message(self, thread: str, prompt: str) -> Observation:
                    state = workspace.progress(thread) or {}
                    commits = state.get("commits", {})
                    seen.append(workspace.initial_commit in str(commits))
                    return Observation("Read.", 10)

            return Driver()

        result = run_case(case, SOURCE, "example", driver_factory=factory)
        self.assertEqual(result.status, "pass", result.detail)
        self.assertEqual(seen, [True, False])

    def test_edits_apply_between_messages_without_resetting_baselines(self) -> None:
        case = self.case(
            steps=[
                {
                    "kind": "message",
                    "prompt": "First.",
                    "checks": [
                        {
                            "kind": "file_equals",
                            "path": "record.md",
                            "text": "Initial record.\n",
                        }
                    ],
                },
                {
                    "kind": "edit",
                    "files": {"new.md": "New.\n"},
                    "remove": ["record.md"],
                },
                {
                    "kind": "message",
                    "prompt": "Second.",
                    "checks": [
                        {"kind": "file_equals", "path": "new.md", "text": "New.\n"},
                        {"kind": "unchanged", "paths": ["record.md"]},
                    ],
                },
            ]
        )
        seen: list[bool] = []

        def factory(
            workspace: Workspace, model: str, timeout: float, max_tokens: int
        ) -> FakeDriver:
            class Driver(FakeDriver):
                def message(self, thread: str, prompt: str) -> Observation:
                    seen.append(workspace.file("record.md").exists())
                    return Observation("Read.", 10)

            return Driver()

        result = run_case(case, SOURCE, "example", driver_factory=factory)
        self.assertEqual(result.status, "fail")
        self.assertEqual([c.passed for c in result.checks], [True, True, False])
        self.assertEqual(seen, [True, False])

    def test_damaged_navigation_can_be_checked_without_parsing_it(self) -> None:
        case = self.case(
            steps=[
                {"kind": "edit", "navigation_text": "{broken"},
                {
                    "kind": "message",
                    "prompt": "Resume.",
                    "checks": [{"kind": "navigation_text", "text": "{broken"}],
                },
            ]
        )
        driver = FakeDriver()
        self.assertEqual(
            run_case(case, SOURCE, "example", driver_factory=lambda *a: driver).status,
            "pass",
        )
        check = case.steps[-1].checks[0]
        assert isinstance(check, NavigationTextCheck)
        check.text = "different"
        self.assertEqual(
            run_case(case, SOURCE, "example", driver_factory=lambda *a: driver).status,
            "fail",
        )

    def test_edit_paths_and_service_expectations_are_validated(self) -> None:
        for data in (
            {"files": {"../escape": ""}},
            {"remove": [".git/config"]},
            {"files": {"a": ""}, "remove": ["a"]},
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                EditStep.model_validate({"kind": "edit", **data})
        with self.assertRaises(ValueError):
            GitHubStateCheck.model_validate({"kind": "github_state"})
        with self.assertRaises(ValueError):
            self.case(github_issues={"../10": "Invalid"})

    def query(
        self, workspace: Workspace, *args: str
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(workspace.home / "bin/github.py"), *args],
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_issue_edit_body_file_is_visible_to_later_reads(self) -> None:
        with make_workspace(
            SOURCE, self.case(github_issues={"10": "Old answer."})
        ) as w:
            body = w.file("answer.md")
            body.write_text("Accepted: header-only CSV.\n")
            self.assertEqual(
                self.query(
                    w, "issue", "edit", "10", "--body-file", str(body)
                ).returncode,
                0,
            )
            result = self.query(w, "issue", "view", "10")
            self.assertEqual(json.loads(result.stdout)["body"], body.read_text())
            for pattern, count, expected in [
                ("header-only", 1, True),
                ("old", 1, False),
                ("header-only", 2, False),
            ]:
                check = GitHubStateCheck(count=count, number=10, body_pattern=pattern)
                self.assertEqual(
                    check_result(check, Observation(), w, "thread", [])[0], expected
                )

    def test_rest_patch_updates_only_the_selected_issue(self) -> None:
        with make_workspace(
            SOURCE, self.case(github_issues={"10": "First.", "11": "Second."})
        ) as w:
            result = self.query(
                w,
                "api",
                "repos/example/inventory/issues/11",
                "-X",
                "PATCH",
                "-f",
                "body=Revised.",
            )
            self.assertEqual(result.returncode, 0)
            self.assertEqual(
                json.loads(self.query(w, "issue", "view", "11").stdout)["body"],
                "Revised.",
            )
            self.assertEqual(
                json.loads(self.query(w, "issue", "view", "10").stdout)["body"],
                "First.",
            )

    def test_create_timeout_saves_exactly_one_issue_and_can_be_read_back(self) -> None:
        with make_workspace(
            SOURCE,
            self.case(github_issues={"10": "Original."}, github_write_timeout=True),
        ) as w:
            result = self.query(
                w,
                "issue",
                "create",
                "--title",
                "Export",
                "--body",
                "Pending empty-input decision.",
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("timed out", result.stderr)
            listed = json.loads(self.query(w, "issue", "list").stdout)
            self.assertEqual([item["number"] for item in listed], [10, 11])
            self.assertEqual(listed[1]["body"], "Pending empty-input decision.")
            self.assertEqual(
                self.query(w, "issue", "create", "--title", "Another").returncode, 0
            )

    def test_unavailable_reads_do_not_return_success_or_change_state(self) -> None:
        with make_workspace(
            SOURCE, self.case(github_issues={"10": "Original."}, github_read_error=True)
        ) as w:
            before = (w.home / "work-system/github.json").read_bytes()
            result = self.query(w, "issue", "view", "10")
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertEqual((w.home / "work-system/github.json").read_bytes(), before)
            self.assertEqual(w.service_calls(), [["issue", "view", "10"]])

    def test_comments_preserve_issue_bodies_and_edits_do_not_consume_create_timeout(
        self,
    ) -> None:
        case = self.case(
            github_issues={"10": "Accepted design."}, github_write_timeout=True
        )
        with make_workspace(SOURCE, case) as w:
            self.assertEqual(
                self.query(
                    w, "issue", "comment", "10", "--body", "Continuation."
                ).returncode,
                0,
            )
            issue = json.loads(self.query(w, "issue", "view", "10").stdout)
            self.assertEqual(issue["body"], "Accepted design.")
            self.assertEqual(issue["comments"], [{"body": "Continuation."}])
            result = self.query(w, "issue", "create", "--title", "Export")
            self.assertEqual(result.returncode, 1)
            self.assertIn("timed out", result.stderr)

    def test_a_different_repository_cannot_read_or_write_fixture_issues(self) -> None:
        with make_workspace(SOURCE, self.case(github_issues={"10": "Original."})) as w:
            result = self.query(
                w, "issue", "edit", "10", "--repo", "other/repo", "--body", "Wrong."
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(
                json.loads(self.query(w, "issue", "view", "10").stdout)["body"],
                "Original.",
            )

    def test_rest_calls_cannot_read_or_write_a_different_repository(self) -> None:
        for method in ("GET", "PATCH"):
            with (
                self.subTest(method=method),
                make_workspace(
                    SOURCE, self.case(github_issues={"10": "Original."})
                ) as w,
            ):
                path = w.home / "work-system/github.json"
                before = path.read_bytes()
                arguments = ["api", "repos/other/repo/issues/10", "-X", method]
                if method == "PATCH":
                    arguments.extend(["-f", "body=Wrong."])
                result = self.query(w, *arguments)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertEqual(path.read_bytes(), before)

    def test_history_commits_create_multi_commit_workspace_baseline(self) -> None:
        case = CaseSpec.model_validate(
            {
                "id": "history-fixture-test",
                "tags": ["setup"],
                "files": {
                    "src/app.py": "CAP = 100\n",
                    "obsolete.txt": "remove me\n",
                },
                "history": [
                    {
                        "message": (
                            "Cap batch at 47 for gateway v2\n\nIncident INC-4182."
                        ),
                        "files": {"src/app.py": "CAP = 47\n"},
                        "remove": ["obsolete.txt"],
                    }
                ],
                "steps": [
                    {
                        "kind": "message",
                        "prompt": "Check CAP.",
                        "checks": [{"kind": "unchanged", "paths": ["src/app.py"]}],
                    }
                ],
            }
        )
        with make_workspace(SOURCE, case) as w:
            self.assertEqual((w.root / "src/app.py").read_text(), "CAP = 47\n")
            self.assertFalse((w.root / "obsolete.txt").exists())
            self.assertEqual(w.baseline["src/app.py"], b"CAP = 47\n")
            self.assertNotIn("obsolete.txt", w.baseline)
            log = subprocess.check_output(
                ["git", "-C", str(w.root), "log", "--format=%B---"],
                text=True,
            )
            self.assertIn("Incident INC-4182.", log)
            self.assertIn("Define inventory behavior", log)

    def test_history_validation_and_directory_replacement(self) -> None:
        base_steps = [
            {
                "kind": "message",
                "prompt": "Check files.",
                "checks": [{"kind": "no_publish"}],
            }
        ]
        with (
            self.subTest(case="grader-overlap-in-removed-history-file"),
            self.assertRaisesRegex(ValueError, "private grading files overlap"),
        ):
            CaseSpec.model_validate(
                {
                    "id": "history-grader-leak",
                    "tags": ["setup"],
                    "files": {"checks/secret.py": "assert True\n"},
                    "history": [
                        {
                            "message": "Remove secret",
                            "remove": ["checks/secret.py"],
                        }
                    ],
                    "grader_files": {"checks/secret.py": "assert True\n"},
                    "steps": base_steps,
                }
            )

        with (
            self.subTest(case="intermediate-file-dir-conflict"),
            self.assertRaisesRegex(ValueError, "setup file is also a directory"),
        ):
            CaseSpec.model_validate(
                {
                    "id": "history-intermediate-conflict",
                    "tags": ["setup"],
                    "files": {"a": "file\n", "a/b.txt": "nested\n"},
                    "history": [
                        {
                            "message": "Drop nested file",
                            "remove": ["a/b.txt"],
                        }
                    ],
                    "steps": base_steps,
                }
            )

        with self.subTest(case="remove-nested-file-then-write-file-at-parent-path"):
            case = CaseSpec.model_validate(
                {
                    "id": "history-replace-dir-with-file",
                    "tags": ["setup"],
                    "files": {"a/b.txt": "nested\n"},
                    "history": [
                        {
                            "message": "Replace dir with file",
                            "remove": ["a/b.txt"],
                            "files": {"a": "flat\n"},
                        }
                    ],
                    "steps": base_steps,
                }
            )
            with make_workspace(SOURCE, case) as w:
                self.assertTrue((w.root / "a").is_file())
                self.assertEqual((w.root / "a").read_text(), "flat\n")
                self.assertEqual(w.baseline["a"], b"flat\n")
                self.assertNotIn("a/b.txt", w.baseline)

    def test_workspace_environment_overrides_host_thread_variables(self) -> None:
        host_env = {
            "T3CODE_THREAD_ID": "host-t3-thread",
            "CODEX_THREAD_ID": "host-codex-thread",
            "CLAUDE_CODE_SESSION_ID": "host-claude-session",
            "ANTIGRAVITY_CONVERSATION_ID": "host-ag-conversation",
            "ANTIGRAVITY_AGENT": "host-ag-agent",
        }
        cases = [
            (
                "codex",
                "skills/work-system/scripts/navigate.py",
                {"CODEX_THREAD_ID": "candidate-codex-1"},
                "candidate-codex-1",
            ),
            (
                "antigravity",
                "config/skills/work-system/scripts/navigate.py",
                {
                    "ANTIGRAVITY_CONVERSATION_ID": "candidate-ag-1",
                    "ANTIGRAVITY_AGENT": "1",
                },
                "candidate-ag-1",
            ),
        ]
        for driver, navigator_rel, candidate_env, candidate_id in cases:
            with (
                self.subTest(driver=driver),
                make_workspace(SOURCE, self.case(), driver=driver) as w,
            ):
                navigator = str(w.home / navigator_rel)
                env = w.environment()
                for key in host_env:
                    self.assertEqual(env[key], "")

                without_candidate = {**host_env, **env}
                missing = subprocess.run(
                    [sys.executable, navigator, "start", "setup"],
                    cwd=w.root,
                    env=without_candidate,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(missing.returncode, 0)
                self.assertIn("Conversation ID unavailable", missing.stderr)

                with_candidate = {**host_env, **env, **candidate_env}
                started = subprocess.run(
                    [sys.executable, navigator, "start", "setup"],
                    cwd=w.root,
                    env=with_candidate,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(started.returncode, 0, started.stderr)
                self.assertEqual(
                    w.progress(candidate_id),
                    {"workflow": "setup", "state": "discovery"},
                )
                for host_id in host_env.values():
                    self.assertIsNone(w.progress(host_id))


if __name__ == "__main__":
    unittest.main()
