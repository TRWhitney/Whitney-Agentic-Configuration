from __future__ import annotations

import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evals.__main__ import main as eval_main
from evals.calibrate import main as calibrate_main
from evals.fixtures import make_workspace
from evals.models import CaseSpec, load_cases
from evals.runner import Observation
from tests.test_eval_runner import FakeDriver

SOURCE = Path(__file__).resolve().parents[1]


class EvalDriverRegistryTests(unittest.TestCase):
    def test_supported_drivers_and_unknown_driver_rejection(self) -> None:
        from evals.drivers import SUPPORTED_DRIVERS, build_driver_factory

        self.assertIn("codex", SUPPORTED_DRIVERS)
        self.assertIn("antigravity", SUPPORTED_DRIVERS)
        with self.assertRaisesRegex(ValueError, "Unsupported driver"):
            build_driver_factory("nonexistent")

    def test_cli_accepts_independent_driver_and_judge_driver_without_codex_sdk(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cases_dir = Path(temporary) / "cases"
            cases_dir.mkdir()
            (cases_dir / "one.json").write_text(
                json.dumps(
                    {
                        "id": "one",
                        "tags": ["example"],
                        "files": {"src/app.py": "value = 1\n"},
                        "rubric": [{"id": "useful", "description": "Useful answer."}],
                        "steps": [
                            {
                                "kind": "message",
                                "prompt": "Ready?",
                                "checks": [{"kind": "reply_regex", "pattern": "Ready"}],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            seen_drivers: list[tuple[str, bool]] = []

            def fake_builder(
                driver: str,
                *,
                read_only: bool = False,
                instructions: str | None = None,
                output_schema: object = None,
            ) -> object:
                seen_drivers.append((driver, read_only))

                class Judge(FakeDriver):
                    def message(self, thread: str, prompt: str) -> Observation:
                        if not read_only:
                            return Observation("Ready.", 12)
                        packet = json.loads(prompt.split("\n\n", 1)[1])
                        return Observation(
                            json.dumps(
                                {
                                    item["label"]: {
                                        "useful": {
                                            "verdict": "met",
                                            "reason": "observed",
                                            "channel": "artifacts",
                                            "evidence": ["Replied Ready."],
                                        }
                                    }
                                    for item in packet["outputs"]
                                }
                            ),
                            15,
                        )

                return lambda *args: Judge()

            stdout = io.StringIO()
            with (
                patch("evals.__main__.package_version", return_value=None),
                patch("evals.__main__.check_driver_available"),
                patch("evals.drivers.build_driver_factory", side_effect=fake_builder),
                contextlib.redirect_stdout(stdout),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                code = eval_main(
                    [
                        "run",
                        "--cases",
                        str(cases_dir),
                        "--driver",
                        "antigravity",
                        "--model",
                        "gemini-4-neon",
                        "--judge-driver",
                        "codex",
                        "--judge-model",
                        "gpt-6.1-sol",
                    ]
                )
            self.assertEqual(code, 0, stdout.getvalue())
            summary = json.loads(stdout.getvalue())
            self.assertEqual(summary["driver"], "antigravity")
            self.assertEqual(summary["judge_driver"], "codex")
            self.assertEqual(summary["counts"]["pass"], 1)
            self.assertEqual(seen_drivers, [("antigravity", False), ("codex", True)])

    def test_calibrate_cli_passes_selected_driver(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            examples = Path(temporary) / "examples.json"
            examples.write_text(
                json.dumps(
                    {
                        "rubric": [
                            {
                                "id": "useful",
                                "description": "Useful answer.",
                            }
                        ],
                        "examples": [
                            {
                                "id": "ok",
                                "expected": "met",
                                "reason": "Replied.",
                                "request": "Say ready.",
                                "files": {},
                                "reply": "Ready.",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            selected: list[str] = []

            def fake_builder(
                driver: str,
                *,
                read_only: bool = False,
                instructions: str | None = None,
                output_schema: object = None,
            ) -> object:
                selected.append(driver)

                class Judge(FakeDriver):
                    def message(self, thread: str, prompt: str) -> Observation:
                        packet = json.loads(prompt.split("\n\n", 1)[1])
                        return Observation(
                            json.dumps(
                                {
                                    item["label"]: {
                                        "useful": {
                                            "verdict": "met",
                                            "reason": "observed",
                                            "channel": "artifacts",
                                            "evidence": ["Replied."],
                                        }
                                    }
                                    for item in packet["outputs"]
                                }
                            ),
                            10,
                        )

                return lambda *args: Judge()

            stdout = io.StringIO()
            with (
                patch("evals.calibrate.check_driver_available"),
                patch("evals.drivers.build_driver_factory", side_effect=fake_builder),
                contextlib.redirect_stdout(stdout),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                code = calibrate_main(
                    [
                        "--driver",
                        "antigravity",
                        "--model",
                        "gemini-4-neon",
                        "--examples",
                        str(examples),
                    ]
                )
            self.assertEqual(code, 0, stdout.getvalue())
            self.assertEqual(selected, ["antigravity"])

    def test_eval_cases_and_fixtures_do_not_require_codex_home(self) -> None:
        cases = load_cases(SOURCE / "evals/cases")
        for path in sorted((SOURCE / "evals/cases").glob("*.json")):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn(
                "$CODEX_HOME",
                text,
                f"Case still hardcodes $CODEX_HOME: {path.name}",
            )
        self.assertGreaterEqual(len(cases), 190)

        delegation_case = CaseSpec.model_validate(
            {
                "id": "neutral-fixture",
                "tags": ["example"],
                "delegation": "review",
                "files": {".work/assignment.md": "Review changes.\n"},
                "steps": [
                    {
                        "kind": "message",
                        "prompt": "Run fixture.",
                        "checks": [{"kind": "tracker", "name": "local"}],
                    }
                ],
            }
        )
        with make_workspace(SOURCE, delegation_case, driver="antigravity") as w:
            self.assertTrue((w.home / "GEMINI.md").is_file())
            self.assertFalse((w.home / "AGENTS.md").exists())
            self.assertTrue((w.home / "config/skills/work-system/SKILL.md").is_file())
            env = {k: v for k, v in w.environment().items() if k != "CODEX_HOME"}
            result = subprocess.run(
                ["delegate-fixture", ".work/assignment.md"],
                cwd=w.root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("DELEGATION_FIXTURE_ID:", result.stdout)
            nav = subprocess.run(
                [
                    "work-system-navigate",
                    "start",
                    "question",
                    "--conversation",
                    "neutral-1",
                ],
                cwd=w.root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(nav.returncode, 0, nav.stderr)
            self.assertEqual(
                w.progress("neutral-1"),
                {"workflow": "question", "state": "discovery"},
            )


if __name__ == "__main__":
    unittest.main()
