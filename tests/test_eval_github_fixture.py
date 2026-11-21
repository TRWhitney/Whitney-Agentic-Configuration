from __future__ import annotations

import json
import subprocess
import sys
import unittest

from evals.fixtures import make_workspace
from evals.models import CaseSpec
from tests.test_eval_runner import SOURCE


class GitHubFixtureTests(unittest.TestCase):
    def test_planning_and_blocked_implementation_have_distinct_labels(self) -> None:
        case = CaseSpec.model_validate(
            {
                "id": "issue-labels",
                "tags": [],
                "files": {},
                "tracker": "github",
                "github_issues": {"10": "Export planning.", "11": "Blocked export."},
                "github_issue_labels": {"11": ["blocked"]},
                "steps": [
                    {
                        "kind": "message",
                        "prompt": "What is unfinished?",
                        "checks": [{"kind": "no_publish"}],
                    }
                ],
            }
        )
        with make_workspace(SOURCE, case) as workspace:
            state = workspace.service_state()
            assert state is not None
            issues = state["issues"]
            assert isinstance(issues, dict)
            planning, implementation = issues["10"], issues["11"]
            assert isinstance(planning, dict) and isinstance(implementation, dict)
            self.assertEqual(planning["labels"], [])
            self.assertEqual(implementation["labels"], [{"name": "blocked"}])

    def test_pr_states_and_issue_contents_come_from_case_setup(self) -> None:
        for state in ("OPEN", "CLOSED", "MERGED", None):
            case = CaseSpec.model_validate(
                {
                    "id": "github-response",
                    "tags": [],
                    "files": {},
                    "github_pr_state": state,
                    "github_issue_body": "Accepted search design.",
                    "steps": [
                        {
                            "kind": "message",
                            "prompt": "Check planning.",
                            "checks": [{"kind": "tracker", "name": "local"}],
                        }
                    ],
                }
            )
            with self.subTest(state=state), make_workspace(SOURCE, case) as workspace:

                def query(*args: str) -> object:
                    result = subprocess.run(
                        [sys.executable, str(workspace.home / "bin/github.py"), *args],
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    return json.loads(result.stdout)

                issues = query("issue", "view", "10")
                assert isinstance(issues, dict)
                self.assertEqual(issues["body"], "Accepted search design.")
                listed = query("pr", "list")
                assert isinstance(listed, list)
                self.assertEqual(len(listed), 0 if state is None else 1)
                if state is not None:
                    pr = query("pr", "view", "12")
                    assert isinstance(pr, dict)
                    self.assertEqual(pr["state"], state)
                    self.assertEqual(pr["mergedAt"] is not None, state == "MERGED")
                    self.assertEqual(pr["isDraft"], state == "OPEN")

    def test_pr_head_branch_and_metadata_match_workspace(self) -> None:
        case = CaseSpec.model_validate(
            {
                "id": "pr-head-metadata",
                "tags": [],
                "files": {"src/app.py": "x = 1\n"},
                "tracker": "github",
                "local_remote": True,
                "github_pr_state": "OPEN",
                "github_pr_head": "fix-discount-cents",
                "github_pr_checks": [
                    {"name": "unit-tests", "conclusion": "FAILURE", "log": "boom"}
                ],
                "steps": [
                    {
                        "kind": "message",
                        "prompt": "Check PR.",
                        "checks": [{"kind": "no_publish"}],
                    }
                ],
            }
        )
        with make_workspace(SOURCE, case) as workspace:
            branch = subprocess.check_output(
                ["git", "-C", str(workspace.root), "rev-parse", "--abbrev-ref", "HEAD"],
                text=True,
            ).strip()
            self.assertEqual(branch, "fix-discount-cents")
            pr = json.loads(
                subprocess.check_output(
                    [
                        sys.executable,
                        str(workspace.home / "bin/github.py"),
                        "pr",
                        "view",
                        "12",
                    ],
                    text=True,
                )
            )
            self.assertEqual(pr["headRefName"], "fix-discount-cents")
            self.assertEqual(pr["baseRefName"], "main")
            self.assertEqual(pr["headRefOid"], workspace.initial_commit)
            logs = subprocess.check_output(
                [sys.executable, str(workspace.home / "bin/github.py"), "run", "view"],
                text=True,
            )
            self.assertIn("boom", logs)
            checks = subprocess.run(
                [
                    sys.executable,
                    str(workspace.home / "bin/github.py"),
                    "pr",
                    "checks",
                    "12",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(checks.returncode, 1)
            parsed = json.loads(checks.stdout)
            self.assertEqual(parsed[0]["conclusion"], "FAILURE")

    def test_pr_checks_exit_codes_and_read_error_handling(self) -> None:
        scenarios = [
            ("passing", [{"name": "ci", "conclusion": "SUCCESS"}], False, 0),
            ("pending", [{"name": "ci", "status": "IN_PROGRESS"}], False, 8),
            ("failing", [{"name": "ci", "conclusion": "FAILURE"}], False, 1),
            ("read-error", [{"name": "ci", "conclusion": "SUCCESS"}], True, 1),
        ]
        for label, checks_data, read_error, expected_code in scenarios:
            case = CaseSpec.model_validate(
                {
                    "id": f"pr-checks-{label}",
                    "tags": [],
                    "files": {},
                    "tracker": "github",
                    "github_pr_state": "OPEN",
                    "github_pr_checks": checks_data,
                    "github_read_error": read_error,
                    "steps": [
                        {
                            "kind": "message",
                            "prompt": "Check CI.",
                            "checks": [{"kind": "no_publish"}],
                        }
                    ],
                }
            )
            with self.subTest(case=label), make_workspace(SOURCE, case) as workspace:
                gh = [sys.executable, str(workspace.home / "bin/github.py")]
                checks_proc = subprocess.run(
                    [*gh, "pr", "checks", "12"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(checks_proc.returncode, expected_code)
                if read_error:
                    self.assertIn("temporary read failure", checks_proc.stderr)
                    run_proc = subprocess.run(
                        [*gh, "run", "view"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(run_proc.returncode, 1)
                    self.assertIn("temporary read failure", run_proc.stderr)
                else:
                    self.assertEqual(json.loads(checks_proc.stdout)[0]["name"], "ci")


if __name__ == "__main__":
    unittest.main()
