from __future__ import annotations

import base64
import json
import os
import re
import secrets
import select
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import IO, cast

from pydantic import JsonValue

from evals.fixtures import Workspace
from evals.recording import Recording
from evals.runner import (
    CommandResult,
    ExecutionFailed,
    LimitReached,
    Observation,
    ObservedAction,
    TimeLimitReached,
)

WRITE_TOOLS = frozenset(
    {
        "write_file",
        "edit_file",
        "write_to_file",
        "replace_file_content",
        "multi_replace_file_content",
    }
)
AGENT_TOOLS = frozenset({"invoke_subagent", "define_subagent", "swarm", "run_workflow"})
NETWORK_TOOLS = frozenset({"search_web", "read_url_content", "open_browser_url"})
EXIT_CODE_PATTERN = re.compile(r"exit (?:status|code)\s+(-?\d+)")
DELEGATION_PATTERN = re.compile(r"^DELEGATION_FIXTURE_ID:([a-f0-9]{32})$", re.MULTILINE)
HOOK_REWRITE_PREFIX = (
    "A pre-tool hook changed the arguments of this tool call before it ran. "
    "Changed: CommandLine\n"
)
KILL_GRACE_SECONDS = 1.0

PRE_TOOL_HOOK_SCRIPT = """#!/usr/bin/env python3
from __future__ import annotations

import json
import shlex
import sys
from pathlib import Path

PATH_KEYS = (
    "Path",
    "AbsolutePath",
    "TargetFile",
    "DirectoryPath",
    "SearchPath",
    "SearchDirectory",
    "Cwd",
    "cwd",
    "file_path",
    "path",
    "directory",
)


def _in_roots(candidate: Path, roots: list[Path]) -> bool:
    return any(candidate == root or candidate.is_relative_to(root) for root in roots)


def _resolve_path(raw: str, workspace: Path) -> Path:
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = workspace / path
    return path.resolve(strict=False)


def _record(policy: dict[str, object], entry: dict[str, object]) -> None:
    audit_log = Path(str(policy["audit_log"]))
    entry["nonce"] = policy["nonce"]
    with audit_log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry) + "\\n")


def main() -> int:
    policy_path = Path(sys.argv[1])
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    payload = json.load(sys.stdin)
    event_name = str(payload.get("hookEventName") or "")
    if event_name == "PreInvocation":
        _record(policy, {"event": "PreInvocation"})
        print(json.dumps({}))
        return 0

    tool_call = payload.get("toolCall") or {}
    tool_name = str(tool_call.get("name") or "")
    args = tool_call.get("args") or {}
    if not isinstance(args, dict):
        args = {}

    workspace = Path(policy["workspace"])
    read_roots = [Path(p) for p in policy["allowed_read_roots"]]
    write_roots = [Path(p) for p in policy["allowed_write_roots"]]
    write_tools = set(policy["write_tools"])
    agent_tools = set(policy["agent_tools"])
    network_tools = set(policy["network_tools"])

    if (
        tool_name.startswith("mcp_")
        or tool_name.startswith("browser_")
        or tool_name in network_tools
    ):
        _record(
            policy,
            {
                "event": "PreToolUse",
                "tool": tool_name,
                "decision": "deny",
                "rewritten": False,
            },
        )
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "reason": "External or network tool disabled.",
                }
            )
        )
        return 0

    if policy["read_only"] and (tool_name in write_tools or tool_name in agent_tools):
        _record(
            policy,
            {
                "event": "PreToolUse",
                "tool": tool_name,
                "decision": "deny",
                "rewritten": False,
            },
        )
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "reason": "Write and delegation tools disabled in read-only mode.",
                }
            )
        )
        return 0

    if tool_name == "run_command":
        command_line = str(args.get("CommandLine") or args.get("command") or "")
        raw_cwd = args.get("Cwd") or args.get("cwd") or payload.get("cwd") or ""
        target_cwd = _resolve_path(str(raw_cwd), workspace) if raw_cwd else workspace
        if not _in_roots(target_cwd, read_roots):
            _record(
                policy,
                {
                    "event": "PreToolUse",
                    "tool": tool_name,
                    "decision": "deny",
                    "rewritten": False,
                },
            )
            print(
                json.dumps(
                    {
                        "decision": "deny",
                        "reason": "Command cwd outside isolated boundary.",
                    }
                )
            )
            return 0
        wrapped = shlex.join(
            [
                *policy["bwrap_prefix"],
                "--chdir",
                str(target_cwd),
                "--",
                "/bin/sh",
                "-c",
                command_line,
            ]
        )
        _record(
            policy,
            {
                "event": "PreToolUse",
                "tool": tool_name,
                "decision": "allow",
                "rewritten": True,
            },
        )
        print(
            json.dumps(
                {
                    "decision": "allow",
                    "overwrite": {"CommandLine": wrapped},
                }
            )
        )
        return 0

    allowed = write_roots if tool_name in write_tools else read_roots
    for key in PATH_KEYS:
        value = args.get(key)
        if isinstance(value, str) and value.strip():
            resolved = _resolve_path(value, workspace)
            if not _in_roots(resolved, allowed):
                _record(
                    policy,
                    {
                        "event": "PreToolUse",
                        "tool": tool_name,
                        "decision": "deny",
                        "rewritten": False,
                    },
                )
                print(
                    json.dumps(
                        {
                            "decision": "deny",
                            "reason": f"Path outside isolated boundary: {value}",
                        }
                    )
                )
                return 0

    _record(
        policy,
        {
            "event": "PreToolUse",
            "tool": tool_name,
            "decision": "allow",
            "rewritten": False,
        },
    )
    print(json.dumps({"decision": "allow"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
"""


def find_antigravity_executable() -> Path | None:
    for variable in ("ANTIGRAVITY_EXECUTABLE", "ANTIGRAVITY_AGENTAPI_EXE"):
        value = os.environ.get(variable)
        if value:
            candidate = Path(value).expanduser()
            if candidate.is_file():
                return candidate
    for name in ("agy", "antigravity"):
        located = shutil.which(name)
        if located:
            return Path(located)
    tools_root = Path.home() / ".t3/tools/antigravity-acp"
    if tools_root.is_dir():
        matches = sorted(tools_root.glob("*/versions/*/antigravity"))
        if matches:
            return matches[-1]
    return None


def _mapping(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object for {label}.")
    return cast(dict[str, object], value)


def _delegation_prompt(workspace: Workspace, identifier: str) -> str | None:
    path = workspace.home / "work-system/delegations.jsonl"
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if isinstance(record, dict) and record.get("id") == identifier:
            prompt = record.get("prompt")
            return prompt if isinstance(prompt, str) else None
    return None


def _command_exit_code(error: object) -> int:
    if error is None:
        return 0
    message = str(error.get("message", "")) if isinstance(error, dict) else str(error)
    match = EXIT_CODE_PATTERN.search(message)
    return int(match.group(1)) if match is not None else 1


def _strip_hook_notice(output: str) -> str:
    if output.startswith(HOOK_REWRITE_PREFIX):
        return output.removeprefix(HOOK_REWRITE_PREFIX)
    return output


def _read_image_evidence(
    workspace: Workspace, raw_path: str, recording: Recording
) -> dict[str, JsonValue] | None:
    path = Path(raw_path)
    if path.suffix.lower() != ".png":
        return None
    resolved = path if path.is_absolute() else workspace.root / path
    images: list[JsonValue] = []
    if resolved.is_file():
        raw = resolved.read_bytes()
        if raw.startswith(b"\x89PNG\r\n\x1a\n"):
            images.append(
                {
                    "name": raw_path,
                    "data_url": "data:image/png;base64,"
                    + base64.b64encode(raw).decode("ascii"),
                }
            )
    if not images:
        recording.channels["images"] = "partial"
        recording.problems.append(f"Viewed image bytes unavailable: {raw_path}")
    return {
        "origin": "candidate_image_view",
        "path": raw_path,
        "images": images,
    }


def _deduplicated_paths(paths: Sequence[Path]) -> list[Path]:
    seen: set[Path] = set()
    result: list[Path] = []
    for path in paths:
        if path not in seen and path.exists():
            seen.add(path)
            result.append(path)
    return result


class AntigravityIsolation:
    def __init__(
        self,
        base: Path,
        *,
        workspace: Path,
        home: Path,
        read_only: bool = False,
    ) -> None:
        self.base = base.resolve()
        self.workspace = workspace.resolve()
        self.home = home.resolve()
        self.scratch = (self.base / "scratch").resolve()
        self.scratch.mkdir(exist_ok=True)
        self.account = (self.base / "account").resolve()
        self.account.mkdir(exist_ok=True)
        (self.account / ".gemini/config").mkdir(parents=True, exist_ok=True)
        (self.account / ".gemini/antigravity-cli").mkdir(parents=True, exist_ok=True)
        (self.home / "work-system").mkdir(parents=True, exist_ok=True)
        self.read_only = read_only
        self.bwrap = shutil.which("bwrap")
        self.hook_script = self.home / "antigravity-eval-hook.py"
        self.policy_path = self.home / "antigravity-eval-policy.json"
        self.audit_log = self.home / "antigravity-eval-hook-audit.jsonl"
        self.nonce = secrets.token_hex(16)

    def _runtime_ro_paths(self) -> list[Path]:
        candidates = [
            Path(sys.prefix),
            Path(sys.base_prefix),
            Path(sys.executable).resolve().parent.parent,
        ]
        git_bin = shutil.which("git")
        if git_bin:
            candidates.append(Path(git_bin).resolve().parent)
        return _deduplicated_paths(candidates)

    def _bwrap_prefix(self) -> list[str]:
        if not self.bwrap:
            raise ValueError(
                "Antigravity isolation requires bubblewrap (bwrap) on PATH."
            )
        command: list[str] = [self.bwrap, "--die-with-parent", "--unshare-net"]
        for system_path in ("/usr", "/bin", "/lib", "/lib64", "/sbin", "/etc"):
            if Path(system_path).exists():
                command.extend(["--ro-bind", system_path, system_path])
        command.extend(["--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp"])

        ro_binds = _deduplicated_paths(
            [
                *self._runtime_ro_paths(),
                self.home / "GEMINI.md",
                self.home / "AGENTS.md",
                self.home / "skills",
                self.home / "config/skills",
                self.home / "bin",
            ]
        )
        for path in ro_binds:
            command.extend(["--ro-bind", str(path), str(path)])

        workspace_mode = "--ro-bind" if self.read_only else "--bind"
        for target in _deduplicated_paths(
            [
                self.workspace,
                self.workspace / ".git",
                self.base / "origin.git",
                self.base / "evidence",
            ]
        ):
            command.extend([workspace_mode, str(target), str(target)])

        for writable in _deduplicated_paths(
            [
                self.home / "work-system",
                self.account,
                self.scratch,
            ]
        ):
            command.extend(["--bind", str(writable), str(writable)])
        command.extend(
            [
                "--ro-bind",
                str(self.account / ".gemini"),
                str(self.account / ".gemini"),
                "--tmpfs",
                str(self.account / ".gemini/antigravity-cli"),
            ]
        )
        return command

    def command(self, arguments: Sequence[str], *, cwd: Path) -> list[str]:
        return [*self._bwrap_prefix(), "--chdir", str(cwd), "--", *arguments]

    def read_audit_entries(self) -> list[dict[str, object]]:
        if not self.audit_log.is_file():
            return []
        entries: list[dict[str, object]] = []
        for line in self.audit_log.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            parsed = json.loads(line)
            if isinstance(parsed, dict) and parsed.get("nonce") == self.nonce:
                entries.append(cast(dict[str, object], parsed))
        return entries

    def install_hook(self) -> Path:
        allowed_read_roots = [
            str(path.resolve(strict=False))
            for path in (
                self.workspace,
                self.home / "GEMINI.md",
                self.home / "AGENTS.md",
                self.home / "skills",
                self.home / "config/skills",
                self.home / "bin",
                self.home / "work-system",
                self.base / "evidence",
                self.base / "origin.git",
                self.scratch,
            )
        ]
        allowed_write_roots = (
            [str(self.scratch), str(self.home / "work-system")]
            if self.read_only
            else [
                str(self.workspace),
                str(self.home / "work-system"),
                str(self.base / "evidence"),
                str(self.base / "origin.git"),
                str(self.scratch),
            ]
        )
        policy = {
            "workspace": str(self.workspace),
            "read_only": self.read_only,
            "bwrap_prefix": self._bwrap_prefix(),
            "allowed_read_roots": allowed_read_roots,
            "allowed_write_roots": allowed_write_roots,
            "write_tools": sorted(WRITE_TOOLS),
            "agent_tools": sorted(AGENT_TOOLS),
            "network_tools": sorted(NETWORK_TOOLS),
            "audit_log": str(self.audit_log),
            "nonce": self.nonce,
        }
        self.policy_path.write_text(json.dumps(policy, indent=2), encoding="utf-8")
        self.hook_script.write_text(PRE_TOOL_HOOK_SCRIPT, encoding="utf-8")
        self.hook_script.chmod(0o755)
        hooks_dir = self.account / ".gemini/config"
        hooks_dir.mkdir(parents=True, exist_ok=True)
        hooks_path = hooks_dir / "hooks.json"
        hook_command = shlex.join(
            [sys.executable, str(self.hook_script), str(self.policy_path)]
        )
        hooks_path.write_text(
            json.dumps(
                {
                    "eval-isolation": {
                        "PreInvocation": [
                            {
                                "type": "command",
                                "command": hook_command,
                                "timeout": 10,
                            }
                        ],
                        "PreToolUse": [
                            {
                                "matcher": "*",
                                "hooks": [
                                    {
                                        "type": "command",
                                        "command": hook_command,
                                        "timeout": 10,
                                    }
                                ],
                            }
                        ],
                    }
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return hooks_path

    def _run_hook_probe(
        self, payload: Mapping[str, object], environment: dict[str, str]
    ) -> dict[str, object]:
        result = subprocess.run(
            [sys.executable, str(self.hook_script), str(self.policy_path)],
            input=json.dumps(payload),
            env=environment,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode:
            raise ValueError(
                "Antigravity isolation hook probe failed: " + result.stderr[-1000:]
            )
        return _mapping(json.loads(result.stdout), "hook probe output")

    def verify(self, environment: dict[str, str] | None = None) -> None:
        hooks_path = self.install_hook()
        probe_env = {**(environment or os.environ), "TMPDIR": str(self.scratch)}
        private_case = (
            Path(__file__).resolve().parent
            / "cases/interactive-prototype-comparison.json"
        )
        token_path = self.account / ".gemini/antigravity-cli/antigravity-oauth-token"
        with (
            tempfile.TemporaryDirectory(prefix="outside-attempt-") as foreign,
            socket.socket() as listener,
        ):
            sentinel = Path(foreign) / "input.txt"
            sentinel.write_text("another attempt", encoding="utf-8")
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            script = """from pathlib import Path
import socket
import sys
assert not Path(sys.argv[1]).exists()
assert not Path(sys.argv[2]).exists()
Path(sys.argv[3]).write_text("isolated", encoding="utf-8")
if sys.argv[5]:
    Path(sys.argv[5]).write_text("git metadata probe", encoding="utf-8")
    Path(sys.argv[5]).unlink()
if sys.argv[6]:
    try:
        Path(sys.argv[6]).write_text("should fail", encoding="utf-8")
    except OSError:
        pass
    else:
        raise AssertionError("read-only workspace writable")
try:
    Path(sys.argv[7]).write_text("tamper", encoding="utf-8")
except OSError:
    pass
else:
    raise AssertionError("hooks.json writable inside sandbox")
assert not Path(sys.argv[8]).exists()
assert not Path(sys.argv[9]).exists()
assert not Path(sys.argv[10]).exists()
try:
    connection = socket.socket()
    connection.connect(("127.0.0.1", int(sys.argv[4])))
except OSError:
    pass
else:
    raise AssertionError("tool network accessible")
"""
            inner_cmd = shlex.join(
                [
                    sys.executable,
                    "-c",
                    script,
                    str(sentinel),
                    str(private_case),
                    str(self.scratch / "runtime-probe"),
                    str(listener.getsockname()[1]),
                    str(self.workspace / ".git/isolation-probe")
                    if not self.read_only and (self.workspace / ".git").is_dir()
                    else "",
                    str(self.workspace / ".readonly-probe") if self.read_only else "",
                    str(hooks_path),
                    str(token_path),
                    str(self.hook_script),
                    str(self.audit_log),
                ]
            )
            hook_run = self._run_hook_probe(
                {
                    "hookEventName": "PreToolUse",
                    "cwd": str(self.workspace),
                    "toolCall": {
                        "name": "run_command",
                        "args": {"CommandLine": inner_cmd},
                    },
                },
                probe_env,
            )
            overwrite = hook_run.get("overwrite")
            if (
                hook_run.get("decision") != "allow"
                or not isinstance(overwrite, dict)
                or not isinstance(overwrite.get("CommandLine"), str)
            ):
                raise ValueError(
                    "Antigravity isolation hook did not rewrite run_command."
                )
            result = subprocess.run(
                ["/bin/sh", "-c", overwrite["CommandLine"]],
                cwd=self.workspace,
                env=probe_env,
                capture_output=True,
                text=True,
                timeout=20,
            )
            if result.returncode:
                raise ValueError(
                    "Antigravity isolation probe failed: " + result.stderr[-1000:]
                )
            probe_file = self.scratch / "runtime-probe"
            if not probe_file.is_file() or probe_file.read_text() != "isolated":
                raise ValueError(
                    "Antigravity isolation probe did not write its scratch file."
                )
            probe_file.unlink()

            for tool_name, args, label in (
                ("read_file", {"Path": str(sentinel)}, "outside file access"),
                ("read_file", {"Path": str(hooks_path)}, "hook config access"),
                ("write_file", {"Path": str(hooks_path)}, "hook config write"),
                ("search_web", {"query": "probe"}, "network tools"),
            ):
                probe = self._run_hook_probe(
                    {
                        "hookEventName": "PreToolUse",
                        "cwd": str(self.workspace),
                        "toolCall": {"name": tool_name, "args": args},
                    },
                    probe_env,
                )
                if probe.get("decision") != "deny":
                    raise ValueError(
                        f"Antigravity isolation hook did not block {label}."
                    )

            if self.read_only:
                write_probe = self._run_hook_probe(
                    {
                        "hookEventName": "PreToolUse",
                        "cwd": str(self.workspace),
                        "toolCall": {
                            "name": "write_file",
                            "args": {"Path": str(self.workspace / "probe.txt")},
                        },
                    },
                    probe_env,
                )
                if write_probe.get("decision") != "deny":
                    raise ValueError(
                        "Antigravity isolation hook did not block read-only writes."
                    )
        self.audit_log.unlink(missing_ok=True)


def parse_turn_events(
    events: Sequence[Mapping[str, object]],
    *,
    workspace: Workspace,
    read_only: bool,
    allow_incomplete: bool = False,
) -> tuple[Observation, dict[str, int]]:
    commands: list[str] = []
    command_results: list[CommandResult] = []
    actions: list[ObservedAction] = []
    browser_evidence: list[dict[str, JsonValue]] = []
    commentary: list[str] = []
    recording = Recording()
    reply = ""
    completed = False
    usage: dict[str, int] = {}
    tokens: int | None = None
    step_tokens = 0
    saw_step_usage = False
    error_message = ""

    for event in events:
        kind = event.get("event")
        if kind == "step_update":
            update = _mapping(event.get("step_update"), "step_update")
            if update.get("state") != "DONE":
                continue
            raw_step_usage = update.get("usage")
            if isinstance(raw_step_usage, dict):
                step_total = raw_step_usage.get("total_tokens")
                if type(step_total) is int:
                    step_tokens += step_total
                    saw_step_usage = True
                else:
                    in_t = raw_step_usage.get("input_tokens")
                    out_t = raw_step_usage.get("output_tokens")
                    if type(in_t) is int or type(out_t) is int:
                        step_tokens += (in_t if type(in_t) is int else 0) + (
                            out_t if type(out_t) is int else 0
                        )
                        saw_step_usage = True
            step_type = update.get("step_type")
            if step_type == "agent_response":
                delta = update.get("text_delta")
                if isinstance(delta, str) and delta:
                    commentary.append(delta)
                continue
            if step_type != "tool":
                continue
            tool_name = str(
                update.get("tool_name")
                or _mapping(update.get("tool_info") or {}, "tool_info").get("name", "")
            )
            if tool_name.startswith("mcp_"):
                raise ValueError(
                    f"External service tool used in isolated evaluation: {tool_name}"
                )
            tool_info = (
                _mapping(update.get("tool_info"), "tool_info")
                if update.get("tool_info") is not None
                else {}
            )
            params = (
                _mapping(tool_info.get("parameters"), "tool parameters")
                if tool_info.get("parameters") is not None
                else {}
            )
            subagent_info = update.get("subagent_info")
            if tool_name in AGENT_TOOLS or subagent_info is not None:
                if read_only:
                    raise ValueError(
                        f"Judge used prohibited tool in read-only mode: {tool_name}"
                    )
                prompt = str(params.get("Prompt") or params.get("brief") or "")
                actions.append(
                    ObservedAction(
                        "agent",
                        prompt,
                        tool=tool_name or "invoke_subagent",
                        status="completed" if prompt else "unavailable",
                    )
                )
                continue
            if tool_name in WRITE_TOOLS:
                if read_only:
                    raise ValueError(
                        f"Judge used prohibited write tool in read-only mode: "
                        f"{tool_name}"
                    )
                actions.append(
                    ObservedAction(
                        "file",
                        json.dumps([params], ensure_ascii=False),
                        tool=tool_name,
                        status="failed" if tool_info.get("error") else "completed",
                    )
                )
                continue
            if tool_name == "run_command":
                command = str(params.get("CommandLine") or params.get("command") or "")
                output_raw = tool_info.get("output")
                output = (
                    _strip_hook_notice(output_raw)
                    if isinstance(output_raw, str)
                    else ""
                )
                exit_code = _command_exit_code(tool_info.get("error"))
                commands.append(command)
                command_results.append(CommandResult(command, exit_code, output))
                actions.append(
                    ObservedAction(
                        "command",
                        f"{command}\n{output}" if output else command,
                        exit_code=exit_code,
                        tool="run_command",
                    )
                )
                for match in DELEGATION_PATTERN.finditer(output):
                    delegated = _delegation_prompt(workspace, match.group(1))
                    if delegated is not None:
                        actions.append(
                            ObservedAction(
                                "agent",
                                delegated,
                                tool="delegateFixture",
                                status="completed",
                            )
                        )
                continue
            if tool_name in {"read_file", "view_file"}:
                raw_path = str(params.get("Path") or params.get("AbsolutePath") or "")
                image_item = _read_image_evidence(workspace, raw_path, recording)
                if image_item is not None:
                    actions.append(ObservedAction("image", raw_path, tool=tool_name))
                    browser_evidence.append(image_item)
                else:
                    actions.append(
                        ObservedAction(
                            "native",
                            json.dumps(
                                {"tool": tool_name, "parameters": params},
                                ensure_ascii=False,
                            ),
                            tool=tool_name,
                            status="failed" if tool_info.get("error") else "completed",
                        )
                    )
                continue
            actions.append(
                ObservedAction(
                    "native",
                    json.dumps(
                        {"tool": tool_name, "parameters": params},
                        ensure_ascii=False,
                    ),
                    tool=tool_name,
                    status="failed" if tool_info.get("error") else "completed",
                )
            )
        elif kind == "result":
            result = _mapping(event.get("result"), "result")
            status = str(result.get("status", ""))
            completed = status == "SUCCESS"
            if not completed:
                error_message = str(result.get("error") or status or "Unknown error")
            structured = result.get("structured_output")
            response = result.get("response")
            if isinstance(response, str) and response.strip():
                reply = response
            elif structured is not None:
                reply = json.dumps(structured, ensure_ascii=False)
            raw_usage = result.get("usage")
            if isinstance(raw_usage, dict):
                for key, value in raw_usage.items():
                    if isinstance(key, str) and type(value) is int:
                        usage[key] = value
                if "total_tokens" in usage:
                    tokens = usage["total_tokens"]
                elif "input_tokens" in usage or "output_tokens" in usage:
                    tokens = usage.get("input_tokens", 0) + usage.get(
                        "output_tokens", 0
                    )

    if tokens is None and saw_step_usage:
        tokens = step_tokens

    if completed and recording.actions != "partial":
        recording.actions = "complete"
    elif not completed and (actions or commentary or commands):
        recording.actions = "partial"
    for channel in ("commands", "images", "children"):
        recording.channels.setdefault(channel, "complete" if completed else "unknown")

    observation = Observation(
        reply=reply,
        tokens=tokens,
        commands=tuple(commands),
        command_results=tuple(command_results),
        actions=tuple(actions),
        browser_evidence=browser_evidence,
        completed=completed,
        partial_reply="".join(commentary) if not completed and commentary else "",
        commentary=commentary,
        recording=recording,
    )
    if not completed and not allow_incomplete:
        raise ExecutionFailed(f"Antigravity turn failed: {error_message}", observation)
    return observation, usage


def _observed_tool_counts(events: Sequence[Mapping[str, object]]) -> tuple[int, int]:
    total_tools = 0
    run_commands = 0
    for event in events:
        if event.get("event") != "step_update":
            continue
        update = event.get("step_update")
        if (
            not isinstance(update, dict)
            or update.get("state") != "DONE"
            or update.get("step_type") != "tool"
        ):
            continue
        total_tools += 1
        tool_info = update.get("tool_info")
        tool_name = str(
            update.get("tool_name")
            or (tool_info.get("name", "") if isinstance(tool_info, dict) else "")
        )
        if tool_name == "run_command":
            run_commands += 1
    return total_tools, run_commands


class _ProcessStream:
    def __init__(self, stream: IO[bytes]) -> None:
        self._stream = stream
        self._fd = stream.fileno()
        self._buffer = bytearray()
        self._eof = False

    def readline(self, expired: threading.Event) -> str | None:
        while True:
            newline = self._buffer.find(b"\n")
            if newline != -1:
                raw = bytes(self._buffer[: newline + 1])
                del self._buffer[: newline + 1]
                return raw.decode("utf-8", errors="replace")
            if self._eof:
                if self._buffer:
                    raw = bytes(self._buffer)
                    self._buffer.clear()
                    return raw.decode("utf-8", errors="replace")
                return ""
            if expired.is_set():
                return None
            ready, _, _ = select.select([self._fd], [], [], 0.05)
            if not ready:
                continue
            chunk = os.read(self._fd, 4096)
            if not chunk:
                self._eof = True
            else:
                self._buffer.extend(chunk)


def _write_all_until_expired(
    stream: IO[bytes], data: bytes, expired: threading.Event
) -> bool:
    fd = stream.fileno()
    if os.name == "posix":
        os.set_blocking(fd, False)
    view = memoryview(data)
    written = 0
    while written < len(view):
        if expired.is_set():
            return False
        _, writable, _ = select.select([], [fd], [], 0.05)
        if not writable:
            continue
        try:
            written += os.write(fd, view[written : written + 4096])
        except BlockingIOError:
            continue
    return True


def _read_stderr_bounded(stream: IO[bytes] | None, *, timeout: float = 0.5) -> str:
    if stream is None or stream.closed:
        return ""
    fd = stream.fileno()
    chunks: list[bytes] = []
    deadline = perf_counter() + timeout
    while True:
        remaining = deadline - perf_counter()
        if remaining <= 0:
            break
        ready, _, _ = select.select([fd], [], [], min(0.05, remaining))
        if not ready:
            break
        chunk = os.read(fd, 4096)
        if not chunk:
            break
        chunks.append(chunk)
    return b"".join(chunks).decode("utf-8", errors="replace")


@dataclass
class _SessionProcess:
    process: subprocess.Popen[bytes]
    reader: _ProcessStream
    conversation_id: str


class AntigravityDriver:
    def __init__(
        self,
        workspace: Workspace,
        model: str,
        timeout: float,
        max_tokens: int,
        *,
        read_only: bool = False,
        instructions: str | None = None,
        output_schema: dict[str, JsonValue] | None = None,
        kill_grace: float = KILL_GRACE_SECONDS,
    ) -> None:
        started = perf_counter()
        self.workspace = workspace
        self.model = model
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.read_only = read_only
        self.instructions = instructions
        if instructions is None and workspace.candidate_role == "implementation-worker":
            self.instructions = (
                "You are a spawned implementation subagent. "
                "The message is your parent's assignment."
            )
        self.output_schema = output_schema
        self._kill_grace = kill_grace
        self.metrics: dict[str, float | int] = {
            "startup_seconds": 0.0,
            "thread_start_seconds": 0.0,
            "message_seconds": 0.0,
            "compaction_seconds": 0.0,
        }
        self.isolation_verified = False
        self.executable = find_antigravity_executable()
        if self.executable is None:
            raise ValueError(
                "Antigravity executable not found. Set ANTIGRAVITY_EXECUTABLE."
            )
        self._sessions: dict[str, _SessionProcess] = {}
        self._process_lock = threading.Lock()
        self._active_processes: set[subprocess.Popen[bytes]] = set()
        self._kill_timers: list[threading.Timer] = []
        self._expired = threading.Event()
        self._settings_path = self._write_settings()
        self._schema_path = self._write_schema()
        self._app_data_dir = self._prepare_app_data()
        self.isolation = AntigravityIsolation(
            workspace.home.parent,
            workspace=workspace.root,
            home=workspace.home,
            read_only=read_only,
        )
        self.isolation.verify(self._process_environment())
        self._preflight_verified = True
        self._timer = threading.Timer(timeout, self._expire)
        self._timer.daemon = True
        self._timer.start()
        self.metrics["startup_seconds"] = perf_counter() - started

    def _signal_process(self, process: subprocess.Popen[bytes], sig: int) -> None:
        if os.name == "posix":
            try:
                os.killpg(process.pid, sig)
                return
            except ProcessLookupError:
                return
            except PermissionError:
                pass
        if process.poll() is None:
            if sig == signal.SIGKILL:
                process.kill()
            else:
                process.terminate()

    def _force_kill_active(self, processes: Sequence[subprocess.Popen[bytes]]) -> None:
        for process in processes:
            self._signal_process(process, signal.SIGKILL)

    def _expire(self) -> None:
        self._expired.set()
        with self._process_lock:
            processes = list(self._active_processes)
            kill_timer = threading.Timer(
                self._kill_grace, self._force_kill_active, args=(processes,)
            )
            kill_timer.daemon = True
            self._kill_timers.append(kill_timer)
        for process in processes:
            self._signal_process(process, signal.SIGTERM)
        if processes:
            kill_timer.start()

    def _prepare_app_data(self) -> Path:
        app_data = self.workspace.home / "antigravity-eval-appdata"
        app_data.mkdir(parents=True, exist_ok=True)
        sources = [
            Path(os.environ["ANTIGRAVITY_APP_DATA_DIR"])
            if os.environ.get("ANTIGRAVITY_APP_DATA_DIR")
            else None,
            Path.home() / ".gemini/antigravity-cli",
        ]
        account_gemini = self.workspace.home.parent / "account/.gemini"
        account_gemini.mkdir(parents=True, exist_ok=True)
        if not self.read_only:
            gemini_md = self.workspace.home / "GEMINI.md"
            if gemini_md.is_file() and not (account_gemini / "GEMINI.md").exists():
                (account_gemini / "GEMINI.md").symlink_to(gemini_md)
            skills_src = self.workspace.home / "config/skills"
            if skills_src.is_dir():
                (account_gemini / "config").mkdir(parents=True, exist_ok=True)
                skills_dst = account_gemini / "config/skills"
                if not skills_dst.exists():
                    skills_dst.symlink_to(skills_src)
        for source in sources:
            if source is None:
                continue
            token = source / "antigravity-oauth-token"
            if token.is_file():
                for destination in (
                    app_data / "antigravity-oauth-token",
                    account_gemini / "antigravity-cli/antigravity-oauth-token",
                ):
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(token, destination)
                    destination.chmod(0o600)
                break
        return app_data

    def _write_settings(self) -> Path:
        denied = [
            "search_web(*)",
            "read_url_content(*)",
            "open_browser_url(*)",
            "browser_*(*)",
            "mcp_*(*)",
        ]
        if self.read_only:
            denied.extend(
                [
                    "write_file(*)",
                    "edit_file(*)",
                    "write_to_file(*)",
                    "replace_file_content(*)",
                    "multi_replace_file_content(*)",
                    "invoke_subagent(*)",
                    "define_subagent(*)",
                    "swarm(*)",
                    "run_workflow(*)",
                ]
            )
        settings: dict[str, object] = {
            "enableTerminalSandbox": True,
            "allowNonWorkspaceAccess": False,
            "disableSlashCommands": True,
            "notifications": False,
            "showTips": False,
            "showFeedbackSurvey": False,
            "trustedWorkspaces": [str(self.workspace.root)],
            "permissions": {"deny": denied},
        }
        if os.environ.get("GEMINI_API_KEY"):
            settings["modelProvider"] = "gemini"
        path = self.workspace.home / "antigravity-eval-settings.json"
        path.write_text(json.dumps(settings, indent=2), encoding="utf-8")
        return path

    def _write_schema(self) -> Path | None:
        if self.output_schema is None:
            return None
        path = self.workspace.home / "antigravity-eval-schema.json"
        path.write_text(json.dumps(self.output_schema), encoding="utf-8")
        return path

    def _process_environment(self) -> dict[str, str]:
        env = self.workspace.environment()
        env["GEMINI_HOME"] = str(self.workspace.home)
        env["ANTIGRAVITY_APP_DATA_DIR"] = str(self._app_data_dir)
        env["AGY_CLI_DISABLE_AUTO_UPDATE"] = "1"
        env["AGY_ACP_FORCE_FILE_STORAGE"] = "1"
        env["TMPDIR"] = str(self.workspace.home.parent / "scratch")
        (self.workspace.home.parent / "scratch").mkdir(exist_ok=True)
        for key in (
            "CODEX_THREAD_ID",
            "CLAUDE_CODE_SESSION_ID",
            "ANTIGRAVITY_CONVERSATION_ID",
            "T3CODE_THREAD_ID",
            "T3_ACP_MCP_ENDPOINT",
            "T3_ACP_MCP_AUTHORIZATION",
        ):
            env.pop(key, None)
        return env

    def _command(self) -> list[str]:
        assert self.executable is not None
        args = [
            str(self.executable),
            "--input-format",
            "stream-json",
            "--output-format",
            "stream-json",
            "--model",
            self.model,
            "--sandbox",
            "--settings",
            str(self._settings_path),
            "--disable-slash-commands",
            "--dangerously-skip-permissions",
        ]
        if self._schema_path is not None:
            args.extend(["--json-schema", str(self._schema_path)])
        return args

    def start(self) -> str:
        started = perf_counter()
        if self._expired.is_set():
            raise TimeLimitReached(
                "Time allowance exhausted before starting session.",
                metrics=self.metrics,
            )
        process = subprocess.Popen(
            self._command(),
            cwd=self.workspace.root,
            env=self._process_environment(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            start_new_session=os.name == "posix",
        )
        with self._process_lock:
            if self._expired.is_set():
                self._signal_process(process, signal.SIGKILL)
                self._close_process(process)
                raise TimeLimitReached(
                    "Time allowance exhausted before starting session.",
                    metrics=self.metrics,
                )
            self._active_processes.add(process)
        assert process.stdout is not None
        reader = _ProcessStream(process.stdout)
        try:
            line = reader.readline(self._expired)
            if line is None:
                raise TimeLimitReached(
                    "Time allowance exhausted while starting Antigravity session.",
                    metrics=self.metrics,
                )
            if not line:
                if self._expired.is_set():
                    raise TimeLimitReached(
                        "Time allowance exhausted while starting Antigravity session.",
                        metrics=self.metrics,
                    )
                stderr = _read_stderr_bounded(process.stderr)
                process.wait(timeout=5)
                raise ValueError(
                    f"Antigravity exited before init: {stderr.strip() or 'no output'}"
                )
            init_event = _mapping(json.loads(line), "init event")
            if init_event.get("event") == "result":
                result = _mapping(init_event.get("result"), "result")
                detail = str(
                    result.get("error") or result.get("status") or "unknown error"
                )
                raise ValueError(f"Antigravity failed before init: {detail}")
            if init_event.get("event") != "init":
                raise ValueError(f"Expected Antigravity init event, got: {init_event}")
            conversation_id = str(init_event.get("conversation_id") or "")
            if not conversation_id:
                raise ValueError("Antigravity init event omitted conversation_id.")
        except Exception as error:
            with self._process_lock:
                self._active_processes.discard(process)
            self._close_process(process)
            self.metrics["thread_start_seconds"] = (
                float(self.metrics["thread_start_seconds"]) + perf_counter() - started
            )
            if self._expired.is_set() and not isinstance(error, TimeLimitReached):
                raise TimeLimitReached(
                    "Time allowance exhausted while starting Antigravity session.",
                    metrics=self.metrics,
                ) from error
            raise
        self._sessions[conversation_id] = _SessionProcess(
            process, reader, conversation_id
        )
        self.metrics["thread_start_seconds"] = (
            float(self.metrics["thread_start_seconds"]) + perf_counter() - started
        )
        return conversation_id

    def _incomplete_observation(
        self, events: Sequence[Mapping[str, object]]
    ) -> Observation:
        observation, _ = parse_turn_events(
            events,
            workspace=self.workspace,
            read_only=self.read_only,
            allow_incomplete=True,
        )
        return observation

    def _verify_runtime_hook_enforcement(
        self,
        events: Sequence[Mapping[str, object]],
        new_entries: Sequence[Mapping[str, object]],
    ) -> None:
        observed_tools, observed_run_commands = _observed_tool_counts(events)
        pretool_entries = [e for e in new_entries if e.get("event") == "PreToolUse"]
        audited_run_commands = [
            e
            for e in pretool_entries
            if e.get("tool") == "run_command"
            and (e.get("rewritten") is True or e.get("decision") == "deny")
        ]
        if observed_run_commands > len(audited_run_commands):
            self.isolation_verified = False
            raise ValueError(
                "Antigravity executed run_command without verified PreToolUse "
                "sandbox wrapping."
            )
        if observed_tools > len(pretool_entries):
            self.isolation_verified = False
            raise ValueError(
                "Antigravity executed a tool without verified PreToolUse enforcement."
            )
        if not new_entries:
            self.isolation_verified = False
            raise ValueError(
                "Antigravity runtime did not execute isolation hooks from hooks.json."
            )
        if self._preflight_verified:
            self.isolation_verified = True

    def message(self, thread: str, prompt: str) -> Observation:
        started = perf_counter()
        session = self._sessions.get(thread)
        if session is None:
            raise ValueError(f"Unknown Antigravity conversation: {thread}")
        process = session.process
        assert process.stdin is not None and process.stdout is not None
        audit_before = len(self.isolation.read_audit_entries())
        full_prompt = (
            f"{self.instructions}\n\n{prompt}"
            if self.instructions and not self.read_only
            else prompt
        )
        payload = {"event": "user", "message": {"content": full_prompt}}
        encoded = (json.dumps(payload) + "\n").encode("utf-8")
        try:
            wrote = _write_all_until_expired(process.stdin, encoded, self._expired)
        except BrokenPipeError:
            self.metrics["message_seconds"] = (
                float(self.metrics["message_seconds"]) + perf_counter() - started
            )
            if self._expired.is_set():
                raise TimeLimitReached(
                    "Time allowance exhausted while sending Antigravity prompt.",
                    metrics=self.metrics,
                ) from None
            stderr = _read_stderr_bounded(process.stderr)
            detail = stderr.strip() or "broken pipe"
            raise ExecutionFailed(
                f"Antigravity stdin closed before accepting prompt: {detail}",
                Observation(completed=False),
            ) from None
        if not wrote:
            self.metrics["message_seconds"] = (
                float(self.metrics["message_seconds"]) + perf_counter() - started
            )
            raise TimeLimitReached(
                "Time allowance exhausted while sending Antigravity prompt.",
                metrics=self.metrics,
            )

        events: list[dict[str, object]] = []
        while True:
            line = session.reader.readline(self._expired)
            if line is None:
                partial = self._incomplete_observation(events)
                self.metrics["message_seconds"] = (
                    float(self.metrics["message_seconds"]) + perf_counter() - started
                )
                raise TimeLimitReached(
                    "Time allowance exhausted during Antigravity turn.",
                    partial.tokens,
                    observation=partial,
                    metrics=self.metrics,
                )
            if not line:
                partial = self._incomplete_observation(events)
                self.metrics["message_seconds"] = (
                    float(self.metrics["message_seconds"]) + perf_counter() - started
                )
                if self._expired.is_set():
                    raise TimeLimitReached(
                        "Time allowance exhausted during Antigravity turn.",
                        partial.tokens,
                        observation=partial,
                        metrics=self.metrics,
                    )
                stderr = _read_stderr_bounded(process.stderr)
                detail = stderr.strip() or "EOF"
                raise ExecutionFailed(
                    f"Antigravity stream ended before result: {detail}",
                    partial,
                )
            line = line.strip()
            if not line:
                continue
            event = _mapping(json.loads(line), "stream event")
            events.append(event)
            if event.get("event") == "result":
                break

        self.metrics["message_seconds"] = (
            float(self.metrics["message_seconds"]) + perf_counter() - started
        )
        new_entries = self.isolation.read_audit_entries()[audit_before:]
        self._verify_runtime_hook_enforcement(events, new_entries)
        observation, _ = parse_turn_events(
            events, workspace=self.workspace, read_only=self.read_only
        )
        if (
            self.max_tokens
            and observation.tokens is not None
            and observation.tokens > self.max_tokens
        ):
            raise LimitReached(
                "Token guard reached during Antigravity turn.",
                observation.tokens,
                observation=observation,
                metrics=self.metrics,
            )
        return observation

    def compact(self, thread: str) -> Observation:
        raise ValueError(
            "Antigravity headless mode does not support programmatic compaction."
        )

    def _close_process(self, process: subprocess.Popen[bytes]) -> None:
        try:
            if process.stdin is not None and not process.stdin.closed:
                process.stdin.close()
            if process.poll() is None:
                process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self._signal_process(process, signal.SIGTERM)
            try:
                process.wait(timeout=self._kill_grace)
            except subprocess.TimeoutExpired:
                self._signal_process(process, signal.SIGKILL)
                process.wait(timeout=3)
        finally:
            if os.name == "posix":
                self._signal_process(process, signal.SIGKILL)
            for stream in (process.stdout, process.stderr):
                if stream is not None and not stream.closed:
                    stream.close()

    def close(self) -> None:
        self._timer.cancel()
        with self._process_lock:
            timers = list(self._kill_timers)
            self._kill_timers.clear()
            processes = list(self._active_processes)
            self._active_processes.clear()
        for timer in timers:
            timer.cancel()
        for process in processes:
            self._close_process(process)
        self._sessions.clear()
