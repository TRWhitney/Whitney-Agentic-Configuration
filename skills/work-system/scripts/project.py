from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import navigation as core

PROVIDERS_ROOT = core.REFERENCES_ROOT / "providers"
MERGE_POLICIES: frozenset[str] = frozenset({"manual", "when-ready"})
DEFAULT_MERGE_POLICY = "manual"


def non_git_root() -> Path:
    cwd = Path.cwd().resolve()
    for candidate in (cwd, *cwd.parents):
        if (candidate / ".work/project.json").exists():
            return candidate
    for candidate in (cwd, *cwd.parents):
        if (candidate / "docs/project.md").is_file():
            return candidate
    return cwd


def settings_path() -> Path:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise core.NavigationError(f"Cannot locate project: {error}") from error
    if result.returncode:
        return non_git_root() / ".work/project.json"
    return Path(result.stdout.strip()) / "work-system.json"


def read_json(path: Path) -> dict[str, object]:
    try:
        return core.mapping(json.loads(path.read_text(encoding="utf-8")), str(path))
    except (OSError, json.JSONDecodeError) as error:
        raise core.NavigationError(f"Cannot read {path}: {error}") from error


def project_root() -> Path:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise core.NavigationError(f"Cannot locate project: {error}") from error
    if result.returncode == 0:
        return Path(result.stdout.strip()).resolve()
    return non_git_root()


def project_record() -> Path:
    return project_root() / "docs/project.md"


def user_settings_path() -> Path:
    explicit = os.environ.get("WORK_SYSTEM_SETTINGS")
    if explicit:
        return Path(explicit).expanduser().resolve()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = (
        Path(xdg).expanduser().resolve() if xdg else Path.home().resolve() / ".config"
    )
    return base / "work-system" / "settings.json"


def _parse_merge_policy(settings: dict[str, object], source: Path) -> str | None:
    if "merge_policy" not in settings:
        return None
    value = settings["merge_policy"]
    if not isinstance(value, str) or value not in MERGE_POLICIES:
        raise core.NavigationError(
            f"Invalid merge_policy {value!r} in {source}; "
            "expected 'manual' or 'when-ready'."
        )
    return value


def merge_policy(project_settings: Path) -> tuple[str, str]:
    policy = DEFAULT_MERGE_POLICY
    source = "default"
    user_path = user_settings_path()
    if user_path.exists():
        configured = _parse_merge_policy(read_json(user_path), user_path)
        if configured is not None:
            policy = configured
            source = f"user settings: {user_path}"
    if project_settings.exists():
        configured = _parse_merge_policy(read_json(project_settings), project_settings)
        if configured is not None:
            policy = configured
            source = f"project settings: {project_settings}"
    return policy, source


@dataclass(frozen=True)
class Provider:
    directory: Path
    manifest: dict[str, object]

    def resource(self, group: str, name: str) -> str | None:
        resources = core.mapping(self.manifest.get(group, {}), group)
        value = resources.get(name)
        if value is None:
            return None
        return self.read(core.text(value, f"{group}.{name}"))

    def read(self, relative: str) -> str:
        return core.read_markdown(self.resource_path(relative), relative)

    def resource_path(self, relative: str) -> Path:
        path = (self.directory / relative).resolve()
        if not path.is_relative_to(self.directory.resolve()):
            raise core.NavigationError("Provider resource is outside its directory.")
        return path

    def applies(self, workflow: str) -> bool:
        return workflow in core.names(self.manifest.get("workflows", []), "workflows")

    def workflow(self, name: str) -> dict[str, object]:
        workflow = core.load_workflow(name)
        if not self.applies(name):
            return workflow
        states = core.states_for(workflow)
        for state, raw in core.mapping(
            self.manifest.get("states", {}), "states"
        ).items():
            if state not in states:
                continue
            additions = core.mapping(raw, state)
            target = core.mapping(states[state], state)
            procedures = core.mapping(target["procedures"], "procedures")
            procedures.update(
                core.mapping(additions.get("procedures", {}), "procedures")
            )
            substates = core.mapping(additions.get("substates", {}), "substates")
            if substates:
                target_substates = core.mapping(
                    target.setdefault("substates", {}), "substates"
                )
                target_substates.update(substates)
        transitions = core.mapping(
            self.manifest.get("workflow-transitions", {}), "transitions"
        )
        for state, raw in core.mapping(transitions.get(name, {}), name).items():
            target = core.mapping(states[state], state)
            core.mapping(target["transitions"], "transitions").update(
                core.mapping(raw, state)
            )
        if name in core.mapping(self.manifest.get("records", {}), "records"):
            workflow["persistence"] = "durable"
        return workflow


def load_named(name: str) -> Provider:
    if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
        raise core.NavigationError("Invalid provider name.")
    directory = PROVIDERS_ROOT / name
    if not (directory / "provider.json").is_file():
        raise core.NavigationError(f"Provider {name} is not installed.")
    return Provider(directory, read_json(directory / "provider.json"))


def selected() -> tuple[Provider, Path]:
    path = settings_path()
    settings = read_json(path) if path.exists() else {"tracker": "local"}
    provider = load_named(core.text(settings.get("tracker"), "project tracker"))
    for key in core.names(
        provider.manifest.get("required-settings", []), "required settings"
    ):
        value = settings.get(key)
        if not isinstance(value, str) or not value.strip():
            raise core.NavigationError(f"Missing project setting {key} in {path}.")
    return provider, path
