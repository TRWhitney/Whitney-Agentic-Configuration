from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import navigation as core
import settings as user_settings

PROVIDERS_ROOT = core.REFERENCES_ROOT / "providers"
MERGE_POLICIES: frozenset[str] = user_settings.MERGE_POLICIES
DEFAULT_MERGE_POLICY = user_settings.DEFAULT_MERGE_POLICY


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
    return user_settings.user_settings_path()


def merge_policy(project_settings: Path) -> tuple[str, str]:
    effective = user_settings.load_effective(project_settings)
    return effective.merge_policy, effective.merge_policy_source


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
    return Provider(
        directory, user_settings.read_json_object(directory / "provider.json")
    )


def selected() -> tuple[Provider, Path, dict[str, object]]:
    path = settings_path()
    settings_map: dict[str, object] = (
        user_settings.read_json_object(path) if path.exists() else {"tracker": "local"}
    )
    provider = load_named(core.text(settings_map.get("tracker"), "project tracker"))
    for key in core.names(
        provider.manifest.get("required-settings", []), "required settings"
    ):
        value = settings_map.get(key)
        if not isinstance(value, str) or not value.strip():
            raise core.NavigationError(f"Missing project setting {key} in {path}.")
    return provider, path, settings_map
