from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evals.fixtures import make_workspace
from evals.models import CaseSpec

SOURCE = Path(__file__).resolve().parents[1]

FAKE_ANTIGRAVITY_SCRIPT = f"""#!{sys.executable}
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

args = sys.argv[1:]
settings_path = None
schema_path = None
for i, arg in enumerate(args):
    if arg == "--settings" and i + 1 < len(args):
        settings_path = args[i + 1]
    if arg == "--json-schema" and i + 1 < len(args):
        schema_path = args[i + 1]

hooks_file = Path(os.environ["HOME"]) / ".gemini/config/hooks.json"


def run_hook(event_name, tool_call=None):
    if not hooks_file.is_file():
        return {{}}
    hooks = json.loads(hooks_file.read_text(encoding="utf-8"))
    for spec in hooks.values():
        if event_name == "PreInvocation":
            for handler in spec.get("PreInvocation", []):
                payload = {{"hookEventName": "PreInvocation", "cwd": os.getcwd()}}
                res = subprocess.run(
                    shlex.split(handler["command"]),
                    input=json.dumps(payload),
                    capture_output=True,
                    text=True,
                    check=True,
                )
                return json.loads(res.stdout)
        if event_name == "PreToolUse":
            for group in spec.get("PreToolUse", []):
                for handler in group.get("hooks", []):
                    payload = {{
                        "hookEventName": "PreToolUse",
                        "cwd": os.getcwd(),
                        "toolCall": tool_call,
                    }}
                    res = subprocess.run(
                        shlex.split(handler["command"]),
                        input=json.dumps(payload),
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    return json.loads(res.stdout)
    return {{}}


conv_id = "agy-eval-conv-1"
print(json.dumps({{
    "event": "init",
    "conversation_id": conv_id,
    "init": {{
        "cwd": os.getcwd(),
        "tools": ["run_command", "read_file", "write_file"],
        "permission_mode": "auto",
    }},
}}), flush=True)

turn = 0
for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    msg = json.loads(raw)
    turn += 1
    content = msg["message"]["content"]
    run_hook("PreInvocation")
    if schema_path:
        schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
        labels = schema["required"]
        payload = {{
            label: {{
                cid: {{
                    "verdict": "met",
                    "reason": "observed",
                    "channel": "artifacts",
                    "evidence": ["Observed in fake antigravity."],
                }}
                for cid in schema["properties"][label]["required"]
            }}
            for label in labels
        }}
        print(json.dumps({{
            "event": "result",
            "result": {{
                "conversation_id": conv_id,
                "status": "SUCCESS",
                "response": json.dumps(payload),
                "structured_output": payload,
                "duration_seconds": 0.1,
                "num_turns": turn,
                "usage": {{"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}},
            }},
        }}), flush=True)
        continue
    cmd = "echo turn-" + str(turn)
    decision = run_hook(
        "PreToolUse",
        {{"name": "run_command", "args": {{"CommandLine": cmd}}}},
    )
    actual_cmd = decision.get("overwrite", {{}}).get("CommandLine", cmd)
    out = subprocess.run(
        ["/bin/sh", "-c", actual_cmd],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    print(json.dumps({{
        "event": "step_update",
        "step_update": {{
            "conversation_id": conv_id,
            "step_index": turn * 2,
            "state": "DONE",
            "step_type": "tool",
            "tool_name": "run_command",
            "tool_info": {{
                "name": "run_command",
                "parameters": {{"CommandLine": cmd}},
                "output": out,
            }},
        }},
    }}), flush=True)
    reply = f"Turn {{turn}} saw {{content}}"
    print(json.dumps({{
        "event": "result",
        "result": {{
            "conversation_id": conv_id,
            "status": "SUCCESS",
            "response": reply,
            "duration_seconds": 0.2,
            "num_turns": turn,
            "usage": {{
                "input_tokens": 20 * turn,
                "output_tokens": 10 * turn,
                "total_tokens": 30 * turn,
            }},
        }},
    }}), flush=True)
"""


class AntigravityDriverTests(unittest.TestCase):
    def _case(self) -> CaseSpec:
        return CaseSpec.model_validate(
            {
                "id": "agy-sample",
                "tags": ["example"],
                "files": {"src/app.py": "value = 1\n"},
                "steps": [
                    {
                        "kind": "message",
                        "prompt": "Check the project.",
                        "checks": [{"kind": "tracker", "name": "local"}],
                    }
                ],
            }
        )

    def test_parse_turn_events_records_commands_delegation_files_and_images(
        self,
    ) -> None:
        from evals.antigravity import parse_turn_events

        with make_workspace(SOURCE, self._case(), driver="antigravity") as w:
            delegations = w.home / "work-system/delegations.jsonl"
            delegations.write_text(
                json.dumps({"id": "a" * 32, "prompt": "Assigned worker task"}) + "\n",
                encoding="utf-8",
            )
            png = w.root / "shot.png"
            png.write_bytes(b"\x89PNG\r\n\x1a\nfake")
            events = [
                {
                    "event": "step_update",
                    "step_update": {
                        "state": "DONE",
                        "step_type": "tool",
                        "tool_name": "run_command",
                        "tool_info": {
                            "name": "run_command",
                            "parameters": {
                                "CommandLine": "delegate-fixture .work/a.md"
                            },
                            "output": (
                                "A pre-tool hook changed the arguments of this tool "
                                "call before it ran. Changed: CommandLine\n"
                                f"DELEGATION_FIXTURE_ID:{'a' * 32}\nDone.\n"
                            ),
                        },
                    },
                },
                {
                    "event": "step_update",
                    "step_update": {
                        "state": "DONE",
                        "step_type": "tool",
                        "tool_name": "run_command",
                        "tool_info": {
                            "name": "run_command",
                            "parameters": {"CommandLine": "false"},
                            "output": "",
                            "error": {
                                "type": "command_error",
                                "message": "exit status 1",
                            },
                        },
                    },
                },
                {
                    "event": "step_update",
                    "step_update": {
                        "state": "DONE",
                        "step_type": "tool",
                        "tool_name": "edit_file",
                        "tool_info": {
                            "name": "edit_file",
                            "parameters": {"Path": str(w.root / "src/app.py")},
                            "output": "Edited",
                        },
                    },
                },
                {
                    "event": "step_update",
                    "step_update": {
                        "state": "DONE",
                        "step_type": "tool",
                        "tool_name": "read_file",
                        "tool_info": {
                            "name": "read_file",
                            "parameters": {"Path": str(png)},
                            "output": "image",
                        },
                    },
                },
                {
                    "event": "result",
                    "result": {
                        "conversation_id": "conv-1",
                        "status": "SUCCESS",
                        "response": "Completed checks.",
                        "usage": {"total_tokens": 42},
                    },
                },
            ]
            obs, usage = parse_turn_events(events, workspace=w, read_only=False)
            self.assertTrue(obs.completed)
            self.assertEqual(obs.reply, "Completed checks.")
            self.assertEqual(obs.tokens, 42)
            self.assertEqual(usage["total_tokens"], 42)
            self.assertEqual(obs.commands, ("delegate-fixture .work/a.md", "false"))
            self.assertEqual(
                obs.command_results[0].output,
                f"DELEGATION_FIXTURE_ID:{'a' * 32}\nDone.\n",
            )
            self.assertEqual(obs.command_results[0].exit_code, 0)
            self.assertEqual(obs.command_results[1].exit_code, 1)
            self.assertTrue(
                any(
                    a.kind == "agent"
                    and a.tool == "delegateFixture"
                    and a.text == "Assigned worker task"
                    for a in obs.actions
                )
            )
            self.assertTrue(any(a.kind == "file" for a in obs.actions))
            file_action = next(a for a in obs.actions if a.kind == "file")
            self.assertIsInstance(json.loads(file_action.text), list)
            self.assertTrue(any(a.kind == "image" for a in obs.actions))
            self.assertEqual(obs.recording.actions, "complete")
            self.assertEqual(len(obs.browser_evidence), 1)
            from evals.evidence import EvidenceRun

            run = EvidenceRun("agy-sample", "gemini-4-neon", "current")
            run.observe(w, 0, "conv-1", "Check.", obs)
            self.assertEqual(len(run.frames), 1)

    def test_parse_turn_events_rejects_writes_and_mcp_in_isolated_or_readonly_mode(
        self,
    ) -> None:
        from evals.antigravity import parse_turn_events

        with make_workspace(SOURCE, self._case(), driver="antigravity") as w:
            write_event = [
                {
                    "event": "step_update",
                    "step_update": {
                        "state": "DONE",
                        "step_type": "tool",
                        "tool_name": "write_file",
                        "tool_info": {
                            "name": "write_file",
                            "parameters": {"Path": "x.txt"},
                            "output": "ok",
                        },
                    },
                },
                {
                    "event": "result",
                    "result": {
                        "status": "SUCCESS",
                        "response": "ok",
                        "usage": {"total_tokens": 5},
                    },
                },
            ]
            with self.assertRaisesRegex(ValueError, "read-only"):
                parse_turn_events(write_event, workspace=w, read_only=True)

            mcp_event = [
                {
                    "event": "step_update",
                    "step_update": {
                        "state": "DONE",
                        "step_type": "tool",
                        "tool_name": "mcp_github_create_pr",
                        "tool_info": {"name": "mcp_github_create_pr"},
                    },
                },
                {
                    "event": "result",
                    "result": {
                        "status": "SUCCESS",
                        "response": "ok",
                        "usage": {"total_tokens": 5},
                    },
                },
            ]
            with self.assertRaisesRegex(ValueError, "External service tool"):
                parse_turn_events(mcp_event, workspace=w, read_only=False)

    def test_antigravity_driver_runs_multiturn_session_and_rejects_compaction(
        self,
    ) -> None:
        from evals.antigravity import AntigravityDriver

        with tempfile.TemporaryDirectory() as temporary:
            exe = Path(temporary) / "fake-antigravity"
            exe.write_text(FAKE_ANTIGRAVITY_SCRIPT, encoding="utf-8")
            exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
            with (
                make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
            ):
                driver = AntigravityDriver(w, "gemini-4-neon", timeout=30, max_tokens=0)
                try:
                    self.assertFalse(driver.isolation_verified)
                    thread = driver.start()
                    self.assertEqual(thread, "agy-eval-conv-1")
                    first = driver.message(thread, "hello")
                    self.assertTrue(driver.isolation_verified)
                    self.assertEqual(first.reply, "Turn 1 saw hello")
                    self.assertEqual(first.tokens, 30)
                    self.assertEqual(first.commands, ("echo turn-1",))
                    second = driver.message(thread, "again")
                    self.assertEqual(second.reply, "Turn 2 saw again")
                    self.assertEqual(second.tokens, 60)
                    with self.assertRaisesRegex(ValueError, "compaction"):
                        driver.compact(thread)
                finally:
                    driver.close()

    def test_antigravity_driver_fails_closed_when_runtime_skips_hooks(self) -> None:
        from evals.antigravity import AntigravityDriver

        unhooked_script = (
            f"#!{sys.executable}\n"
            "import json, sys\n"
            'print(json.dumps({"event": "init", "conversation_id": "c-1"}), '
            "flush=True)\n"
            "sys.stdin.readline()\n"
            "step = {\n"
            '    "event": "step_update",\n'
            '    "step_update": {\n'
            '        "state": "DONE", "step_type": "tool",\n'
            '        "tool_name": "run_command",\n'
            '        "tool_info": {"name": "run_command",\n'
            '                      "parameters": {"CommandLine": "id"},\n'
            '                      "output": "uid=1000\\n"},\n'
            "    },\n"
            "}\n"
            "print(json.dumps(step), flush=True)\n"
            'res = {"event": "result", "result": {"status": "SUCCESS", '
            '"response": "done", "usage": {"total_tokens": 5}}}\n'
            "print(json.dumps(res), flush=True)\n"
        )
        with tempfile.TemporaryDirectory() as temporary:
            exe = Path(temporary) / "fake-agy-unhooked"
            exe.write_text(unhooked_script, encoding="utf-8")
            exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
            with (
                make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
            ):
                driver = AntigravityDriver(w, "gemini-4-neon", timeout=30, max_tokens=0)
                try:
                    thread = driver.start()
                    with self.assertRaisesRegex(ValueError, "PreToolUse"):
                        driver.message(thread, "hello")
                    self.assertFalse(driver.isolation_verified)
                finally:
                    driver.close()

    def test_antigravity_driver_fails_closed_when_isolation_unavailable(self) -> None:
        from evals.antigravity import AntigravityDriver

        with tempfile.TemporaryDirectory() as temporary:
            marker = Path(temporary) / "should-not-run"
            exe = Path(temporary) / "fake-antigravity"
            exe.write_text(
                f"#!{sys.executable}\n"
                "from pathlib import Path\n"
                f"Path({str(marker)!r}).write_text('ran')\n",
                encoding="utf-8",
            )
            exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
            with (
                make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
                patch("evals.antigravity.shutil.which", return_value=None),
            ):
                with self.assertRaisesRegex(ValueError, "bubblewrap"):
                    AntigravityDriver(w, "gemini-4-neon", timeout=30, max_tokens=0)
                self.assertFalse(marker.exists())

    def test_antigravity_isolation_probe_rejects_broken_sandbox(self) -> None:
        from evals.antigravity import AntigravityIsolation

        with tempfile.TemporaryDirectory() as temporary:
            fake_bwrap = Path(temporary) / "fake-bwrap"
            fake_bwrap.write_text(
                f"#!{sys.executable}\n"
                "import os, sys\n"
                "args = sys.argv[1:]\n"
                "cmd = args[args.index('--') + 1:]\n"
                "os.execvp(cmd[0], cmd)\n",
                encoding="utf-8",
            )
            fake_bwrap.chmod(fake_bwrap.stat().st_mode | stat.S_IEXEC)
            with make_workspace(SOURCE, self._case(), driver="antigravity") as w:
                isolation = AntigravityIsolation(
                    w.home.parent,
                    workspace=w.root,
                    home=w.home,
                    read_only=False,
                )
                isolation.bwrap = str(fake_bwrap)
                with self.assertRaisesRegex(ValueError, "isolation probe failed"):
                    isolation.verify(w.environment())

    def test_antigravity_driver_enforces_timeout_during_stalled_startup(self) -> None:
        from evals.antigravity import AntigravityDriver
        from evals.runner import TimeLimitReached

        stalled_script = f"#!{sys.executable}\nimport time\ntime.sleep(30)\n"
        with tempfile.TemporaryDirectory() as temporary:
            exe = Path(temporary) / "fake-agy-stall"
            exe.write_text(stalled_script, encoding="utf-8")
            exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
            with (
                make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
            ):
                driver = AntigravityDriver(
                    w, "gemini-4-neon", timeout=0.3, max_tokens=0, kill_grace=0.2
                )
                try:
                    with self.assertRaises(TimeLimitReached):
                        driver.start()
                finally:
                    driver.close()

    def test_antigravity_timeout_escalates_past_sigterm_and_descendants(self) -> None:
        from time import perf_counter

        from evals.antigravity import AntigravityDriver
        from evals.runner import TimeLimitReached

        sigterm_ignoring_script = (
            f"#!{sys.executable}\n"
            "import signal, time\n"
            "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
            "time.sleep(30)\n"
        )
        descendant_holding_stdout = (
            f"#!{sys.executable}\n"
            "import subprocess, sys, time\n"
            "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
            "time.sleep(30)\n"
        )
        escaped_setsid_descendant = (
            f"#!{sys.executable}\n"
            "import subprocess, sys, time\n"
            "subprocess.Popen(\n"
            "    [sys.executable, '-c', 'import time; time.sleep(5)'],\n"
            "    start_new_session=True,\n"
            ")\n"
            "time.sleep(5)\n"
        )
        with tempfile.TemporaryDirectory() as temporary:
            for name, script in (
                ("ignore-term", sigterm_ignoring_script),
                ("descendant-stdout", descendant_holding_stdout),
                ("escaped-setsid-descendant", escaped_setsid_descendant),
            ):
                with self.subTest(case=name):
                    exe = Path(temporary) / name
                    exe.write_text(script, encoding="utf-8")
                    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
                    with (
                        make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                        patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
                    ):
                        driver = AntigravityDriver(
                            w,
                            "gemini-4-neon",
                            timeout=0.2,
                            max_tokens=0,
                            kill_grace=0.2,
                        )
                        started = perf_counter()
                        try:
                            with self.assertRaises(TimeLimitReached):
                                driver.start()
                            self.assertLess(perf_counter() - started, 2.0)
                        finally:
                            driver.close()

    def test_antigravity_message_times_out_when_full_stdin_held_by_escaped_descendant(
        self,
    ) -> None:
        from time import perf_counter

        from evals.antigravity import AntigravityDriver
        from evals.runner import TimeLimitReached

        stalled_stdin_script = (
            f"#!{sys.executable}\n"
            "import json, subprocess, sys, time\n"
            "subprocess.Popen(\n"
            "    [sys.executable, '-c', 'import time; time.sleep(5)'],\n"
            "    start_new_session=True,\n"
            ")\n"
            'init = {"event": "init", "conversation_id": "conv-stdin-full"}\n'
            "print(json.dumps(init), flush=True)\n"
            "time.sleep(5)\n"
        )
        with tempfile.TemporaryDirectory() as temporary:
            exe = Path(temporary) / "fake-agy-stdin-full"
            exe.write_text(stalled_stdin_script, encoding="utf-8")
            exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
            with (
                make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
            ):
                driver = AntigravityDriver(
                    w, "gemini-4-neon", timeout=0.3, max_tokens=0, kill_grace=0.2
                )
                try:
                    thread = driver.start()
                    started = perf_counter()
                    with self.assertRaises(TimeLimitReached):
                        driver.message(thread, "x" * 262144)
                    self.assertLess(perf_counter() - started, 2.0)
                finally:
                    driver.close()

    def test_antigravity_driver_retains_partial_observation_on_timeout_and_eof(
        self,
    ) -> None:
        from evals.antigravity import AntigravityDriver
        from evals.runner import ExecutionFailed, TimeLimitReached

        partial_script = (
            f"#!{sys.executable}\n"
            "import json, sys, time\n"
            'init = {"event": "init", "conversation_id": "conv-partial"}\n'
            "print(json.dumps(init), flush=True)\n"
            "raw = sys.stdin.readline()\n"
            'msg = json.loads(raw)["message"]["content"]\n'
            "steps = [\n"
            '    {"state": "DONE", "step_type": "agent_response",\n'
            '     "text_delta": "Checking workspace...",\n'
            '     "usage": {"total_tokens": 11}},\n'
            '    {"state": "DONE", "step_type": "tool", "tool_name": "run_command",\n'
            '     "tool_info": {"name": "run_command",\n'
            '                   "parameters": {"CommandLine": "git status"},\n'
            '                   "output": "clean\\n"}},\n'
            '    {"state": "DONE", "step_type": "tool", "tool_name": "edit_file",\n'
            '     "tool_info": {"name": "edit_file",\n'
            '                   "parameters": {"Path": "src/app.py"},\n'
            '                   "output": "ok"}},\n'
            "]\n"
            "for s in steps:\n"
            '    ev = {"event": "step_update", "step_update": s}\n'
            "    print(json.dumps(ev), flush=True)\n"
            'if "timeout" in msg:\n'
            "    time.sleep(30)\n"
        )
        with tempfile.TemporaryDirectory() as temporary:
            exe = Path(temporary) / "fake-agy-partial"
            exe.write_text(partial_script, encoding="utf-8")
            exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
            with (
                make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
            ):
                driver = AntigravityDriver(
                    w, "gemini-4-neon", timeout=0.4, max_tokens=0, kill_grace=0.2
                )
                try:
                    thread = driver.start()
                    with self.assertRaises(TimeLimitReached) as timeout_err:
                        driver.message(thread, "trigger timeout")
                    obs = timeout_err.exception.observation
                    assert obs is not None
                    self.assertFalse(obs.completed)
                    self.assertEqual(obs.commands, ("git status",))
                    self.assertEqual(obs.commentary, ["Checking workspace..."])
                    self.assertEqual(obs.tokens, 11)
                    self.assertEqual(obs.recording.actions, "partial")
                    self.assertTrue(any(a.kind == "file" for a in obs.actions))
                finally:
                    driver.close()

                driver = AntigravityDriver(w, "gemini-4-neon", timeout=30, max_tokens=0)
                try:
                    thread = driver.start()
                    with self.assertRaises(ExecutionFailed) as eof_err:
                        driver.message(thread, "trigger eof")
                    obs = eof_err.exception.observation
                    self.assertFalse(obs.completed)
                    self.assertEqual(obs.commands, ("git status",))
                    self.assertEqual(obs.commentary, ["Checking workspace..."])
                    self.assertEqual(obs.tokens, 11)
                    self.assertEqual(obs.recording.actions, "partial")
                    self.assertTrue(any(a.kind == "file" for a in obs.actions))
                finally:
                    driver.close()

    def test_antigravity_driver_supports_readonly_structured_judge_assessment(
        self,
    ) -> None:
        from evals.assessment import assess
        from evals.evidence import EvidenceRun
        from evals.models import RubricCriterion
        from evals.recording import Recording
        from evals.runner import Observation

        with tempfile.TemporaryDirectory() as temporary:
            exe = Path(temporary) / "fake-antigravity"
            exe.write_text(FAKE_ANTIGRAVITY_SCRIPT, encoding="utf-8")
            exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
            with (
                make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
            ):
                run = EvidenceRun("agy-sample", "gemini-4-neon", "current")
                run.observe(
                    w,
                    0,
                    "conv-1",
                    "Check the project.",
                    Observation(
                        reply="Checked.",
                        tokens=12,
                        completed=True,
                        recording=Recording(
                            actions="complete",
                            channels={
                                "commands": "complete",
                                "images": "complete",
                                "children": "complete",
                            },
                        ),
                    ),
                )
                rubric = [
                    RubricCriterion(
                        id="checked-project",
                        description="Checked the project cleanly.",
                    )
                ]
                results = assess(
                    rubric,
                    [run],
                    "gemini-4-neon",
                    timeout=30,
                    max_tokens=0,
                    driver="antigravity",
                )
                self.assertEqual(results[0].status, "pass")
                self.assertEqual(results[0].tokens, 15)
                self.assertEqual(results[0].criteria[0]["criterion"], "checked-project")
                self.assertEqual(results[0].criteria[0]["verdict"], "met")

    def test_antigravity_driver_reports_pre_init_error_cleanly(self) -> None:
        from evals.antigravity import AntigravityDriver

        error_script = (
            f"#!{sys.executable}\n"
            "import json\n"
            'print(json.dumps({"event": "result", "result": {"status": "ERROR", '
            '"error": "authentication failed"}}), flush=True)\n'
        )
        with tempfile.TemporaryDirectory() as temporary:
            exe = Path(temporary) / "fake-agy-err"
            exe.write_text(error_script, encoding="utf-8")
            exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
            with (
                make_workspace(SOURCE, self._case(), driver="antigravity") as w,
                patch.dict(os.environ, {"ANTIGRAVITY_EXECUTABLE": str(exe)}),
            ):
                driver = AntigravityDriver(w, "gemini-4-neon", timeout=30, max_tokens=0)
                try:
                    with self.assertRaisesRegex(
                        ValueError, "Antigravity failed before init: authentication"
                    ):
                        driver.start()
                finally:
                    driver.close()


if __name__ == "__main__":
    unittest.main()
