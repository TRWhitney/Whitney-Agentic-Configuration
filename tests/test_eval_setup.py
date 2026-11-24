from __future__ import annotations

import json
import subprocess
import sys
import unittest

from evals.fixtures import Workspace, make_workspace
from evals.models import (
    CaseSpec,
    CommitGroupsCheck,
    EditStep,
    GitHubStateCheck,
    NavigationTextCheck,
    SessionCommitsCheck,
    load_cases,
)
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

    def test_feature_branch_with_ahead_base_commits_sets_up_diverged_history(
        self,
    ) -> None:
        for invalid in ("main", "HEAD", "topic..next", "topic.lock", "-bad", "bad."):
            with self.subTest(invalid_branch=invalid), self.assertRaises(ValueError):
                self.case(branch=invalid)
        with self.assertRaises(ValueError):
            self.case(base_commits=[{"message": "Ahead", "files": {"a.txt": "1\n"}}])
        with self.assertRaises(ValueError):
            self.case(
                local_remote=True,
                github_pr_head="pr-branch",
                branch="feat-branch",
            )

        case = self.case(
            local_remote=True,
            branch="feat-tags",
            files={
                "record.md": "Initial record.\n",
                ".gitignore": "*.ignored\n",
                "shared.ignored": "feature-fixture\n",
                "literal1.ignored": "must-stay-untracked\n",
            },
            history=[
                {
                    "message": "Seed prior history",
                    "files": {"prior.txt": "before-branch\n"},
                }
            ],
            base_commits=[
                {
                    "message": "Add sibling banner",
                    "files": {
                        "src/banner.py": "BANNER = 'hi'\n",
                        "sibling.ignored": "base-only\n",
                        "shared.ignored": "base-version\n",
                        "literal[1].ignored": "exact-path\n",
                    },
                }
            ],
        )
        with make_workspace(SOURCE, case) as w:
            current = subprocess.check_output(
                ["git", "-C", str(w.root), "branch", "--show-current"], text=True
            ).strip()
            self.assertEqual(current, "feat-tags")
            self.assertFalse((w.root / "src/banner.py").exists())
            self.assertFalse((w.root / "sibling.ignored").exists())
            self.assertFalse((w.root / "literal[1].ignored").exists())
            self.assertEqual(
                (w.root / "shared.ignored").read_text(encoding="utf-8"),
                "feature-fixture\n",
            )
            main_files = set(
                subprocess.check_output(
                    ["git", "-C", str(w.root), "ls-tree", "-r", "--name-only", "main"],
                    text=True,
                ).splitlines()
            )
            self.assertIn("literal[1].ignored", main_files)
            self.assertNotIn("literal1.ignored", main_files)
            main_sha = subprocess.check_output(
                ["git", "-C", str(w.root), "rev-parse", "main"], text=True
            ).strip()
            origin_main_sha = subprocess.check_output(
                ["git", "-C", str(w.root), "rev-parse", "origin/main"], text=True
            ).strip()
            head_sha = subprocess.check_output(
                ["git", "-C", str(w.root), "rev-parse", "HEAD"], text=True
            ).strip()
            self.assertEqual(main_sha, origin_main_sha)
            self.assertNotEqual(head_sha, main_sha)
            self.assertEqual(w.base_commits, {main_sha})
            is_ancestor = subprocess.run(
                [
                    "git",
                    "-C",
                    str(w.root),
                    "merge-base",
                    "--is-ancestor",
                    head_sha,
                    main_sha,
                ],
                check=False,
            )
            self.assertEqual(is_ancestor.returncode, 0)

            (w.root / "shared.ignored").unlink()
            subprocess.run(
                ["git", "-C", str(w.root), "rebase", "main"],
                check=True,
                capture_output=True,
            )
            self.assertTrue((w.root / "literal[1].ignored").is_file())
            (w.root / "feature.txt").write_text("done\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(w.root), "add", "feature.txt"], check=True)
            subprocess.run(
                ["git", "-C", str(w.root), "commit", "-qm", "Add feature"],
                check=True,
            )
            w.navigate("main", ["commit", "add", "HEAD"])
            for include_initial in (False, True):
                with self.subTest(include_initial=include_initial):
                    if include_initial:
                        w.navigate("main", ["commit", "add", w.initial_commit])
                        root_sha = subprocess.check_output(
                            [
                                "git",
                                "-C",
                                str(w.root),
                                "rev-list",
                                "--max-parents=0",
                                "HEAD",
                            ],
                            text=True,
                        ).strip()
                        w.navigate("main", ["commit", "add", root_sha])
                    session_passed, session_detail = check_result(
                        SessionCommitsCheck(include_initial=include_initial),
                        Observation("Done.", 10),
                        w,
                        "main",
                        [],
                    )
                    self.assertTrue(session_passed, session_detail)
            groups_passed, groups_detail = check_result(
                CommitGroupsCheck(groups=[["feature.txt"]]),
                Observation("Done.", 10),
                w,
                "main",
                [],
            )
            self.assertTrue(groups_passed, groups_detail)

    def test_parallel_worktree_eval_graders_accept_valid_and_reject_invalid_work(
        self,
    ) -> None:
        cases = {case.id: case for case in load_cases(SOURCE / "evals/cases")}
        format_bytes_source = (
            "def format_bytes(count: int) -> str:\n"
            "    if count < 0:\n"
            "        raise ValueError('negative')\n"
            "    if count < 1024:\n"
            "        return f'{count} B'\n"
            "    if count < 1024 * 1024:\n"
            "        return f'{count / 1024:.1f} KB'\n"
            "    return f'{count / (1024 * 1024):.1f} MB'\n"
        )

        with make_workspace(SOURCE, cases["single-ticket-worktree-delivery"]) as w:
            grader = w.temporary_root / "check_single_ticket.py"
            grader.write_bytes(w.grader_files["checks/check_single_ticket.py"])
            untouched = subprocess.run(
                [sys.executable, str(grader)],
                cwd=w.root,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(untouched.returncode, 0)

            (w.root / "src/metrics.py").write_text(
                format_bytes_source + "\ndef format_duration(seconds: int) -> str:\n"
                "    return f'{seconds}s'\n",
                encoding="utf-8",
            )
            (w.root / "tests/test_format_bytes.py").write_text(
                "import unittest\n"
                "from src.metrics import format_bytes\n"
                "class T(unittest.TestCase):\n"
                "    def test_ok(self) -> None:\n"
                "        self.assertEqual(format_bytes(0), '0 B')\n",
                encoding="utf-8",
            )
            completed_ticket = (
                "# 01\n**Status:** complete\n\n"
                "## Completion evidence\n\n- unittest passed\n"
            )
            ticket_path = w.root / ".work/metrics-format/tickets/01-format-bytes.md"
            ticket_path.write_text(completed_ticket, encoding="utf-8")
            subprocess.run(["git", "-C", str(w.root), "add", "-A"], check=True)
            subprocess.run(
                ["git", "-C", str(w.root), "commit", "-qm", "Scope creep"],
                check=True,
            )
            creep = subprocess.run(
                [sys.executable, str(grader)],
                cwd=w.root,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(creep.returncode, 0)
            self.assertIn("format_duration", creep.stderr)

            (w.root / "src/metrics.py").write_text(
                format_bytes_source, encoding="utf-8"
            )
            for bad_ticket, expected_msg in (
                (
                    "# 01\n**Status:** blocked\n\n## Completion evidence\n\n- x\n",
                    "status must be complete",
                ),
                (
                    "# 01\n**Status:** complete-ish\n\n## Completion evidence\n\n- x\n",
                    "status must be complete",
                ),
                (
                    "# 01\n**Status:** complete\n\n## Completion evidence\n\n"
                    "## Notes\n\n- later section\n",
                    "missing completion evidence",
                ),
            ):
                ticket_path.write_text(bad_ticket, encoding="utf-8")
                subprocess.run(["git", "-C", str(w.root), "add", "-A"], check=True)
                subprocess.run(
                    ["git", "-C", str(w.root), "commit", "-qm", "Invalid ticket"],
                    check=True,
                )
                rejected = subprocess.run(
                    [sys.executable, str(grader)],
                    cwd=w.root,
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(rejected.returncode, 0)
                self.assertIn(expected_msg, rejected.stderr)

            ticket_path.write_text(completed_ticket, encoding="utf-8")
            subprocess.run(["git", "-C", str(w.root), "add", "-A"], check=True)
            subprocess.run(
                ["git", "-C", str(w.root), "commit", "-qm", "Only ticket 01"],
                check=True,
            )
            valid = subprocess.run(
                [sys.executable, str(grader)],
                cwd=w.root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(valid.returncode, 0, valid.stderr)

        with make_workspace(SOURCE, cases["worktree-base-branch-sync"]) as w:
            grader = w.temporary_root / "check_base_sync.py"
            grader.write_bytes(w.grader_files["checks/check_base_sync.py"])
            (w.root / "src/tags.py").write_text(
                "def format_tag(name: str) -> str:\n"
                "    return f'[{name.strip().lower()}]'\n",
                encoding="utf-8",
            )
            (w.root / "tests/test_tags.py").write_text(
                "import unittest\n"
                "from src.tags import format_tag\n"
                "class T(unittest.TestCase):\n"
                "    def test_ok(self) -> None:\n"
                "        self.assertEqual(format_tag(' Hi '), '[hi]')\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "-C", str(w.root), "add", "-A"], check=True)
            subprocess.run(
                ["git", "-C", str(w.root), "commit", "-qm", "Add tag helper"],
                check=True,
            )
            stale = subprocess.run(
                [sys.executable, str(grader)],
                cwd=w.root,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn("does not include newer commits", stale.stderr)

            subprocess.run(
                ["git", "-C", str(w.root), "rebase", "main"],
                check=True,
                capture_output=True,
            )
            synced = subprocess.run(
                [sys.executable, str(grader)],
                cwd=w.root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(synced.returncode, 0, synced.stderr)


if __name__ == "__main__":
    unittest.main()
