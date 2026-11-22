from __future__ import annotations

import copy
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from typing import cast
from urllib.parse import urlparse

import navigation as core

OptionValue = str | int | float | bool

MERGE_POLICIES: frozenset[str] = frozenset({"manual", "when-ready"})
DEFAULT_MERGE_POLICY = "manual"
PRIMARY_MODES: frozenset[str] = frozenset({"switch", "advise", "off"})
DEFAULT_PRIMARY_MODE = "switch"
REVIEW_AXES: tuple[str, ...] = ("intent", "engineering", "comment", "simplification")
SUBAGENT_SLOTS: tuple[str, ...] = (
    "research",
    "implementation",
    *(f"review.{axis}" for axis in REVIEW_AXES),
)
COARSE_MODEL_ALIASES: frozenset[str] = frozenset(
    {"inherit", "pro", "flash", "flash_lite", "flash-lite"}
)

TOP_LEVEL_KEYS: frozenset[str] = frozenset({"merge_policy", "agents", "repositories"})
REPO_OVERRIDE_KEYS: frozenset[str] = frozenset({"merge_policy", "agents"})
AGENTS_KEYS: frozenset[str] = frozenset({"profiles", "subagents", "primary", "panels"})
PROFILE_KEYS: frozenset[str] = frozenset({"provider", "model", "options"})
SUBAGENTS_KEYS: frozenset[str] = frozenset({"research", "implementation", "review"})
REVIEW_KEYS: frozenset[str] = frozenset({"prefer_cross_family", *REVIEW_AXES})
PRIMARY_KEYS: frozenset[str] = frozenset({"mode", "workflows"})
PANEL_KEYS: frozenset[str] = frozenset({"members", "chair"})

SLUG_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
SCP_REMOTE_PATTERN = re.compile(r"^(?:[^@\s/:]+@)?([A-Za-z0-9.-]+):(.+)$")


@dataclass(frozen=True)
class AgentProfile:
    slug: str
    provider: str
    model: str
    options: dict[str, OptionValue]


@dataclass(frozen=True)
class PanelConfig:
    members: tuple[AgentProfile, ...]
    chair: AgentProfile | None = None


@dataclass(frozen=True)
class EffectiveSettings:
    user_path: Path
    repo_key: str
    merge_policy: str
    merge_policy_source: str
    profiles: dict[str, AgentProfile]
    profile_sources: dict[str, str]
    subagent_routes: dict[str, tuple[AgentProfile, ...]]
    subagent_sources: dict[str, str]
    review_prefer_cross_family: bool
    review_prefer_cross_family_source: str
    primary_mode: str
    primary_mode_source: str
    primary_workflows: dict[str, tuple[AgentProfile, ...]]
    primary_workflow_sources: dict[str, str]
    panels: dict[str, PanelConfig]
    panel_sources: dict[str, str]


def standard_workflows() -> frozenset[str]:
    return frozenset(
        path.stem
        for path in core.WORKFLOWS_ROOT.glob("*.json")
        if path.is_file() and path.stem != "subagent-implementation"
    )


def user_settings_path() -> Path:
    explicit = os.environ.get("WORK_SYSTEM_SETTINGS")
    if explicit:
        return Path(explicit).expanduser().resolve()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = (
        Path(xdg).expanduser().resolve() if xdg else Path.home().resolve() / ".config"
    )
    return base / "work-system" / "settings.json"


def normalize_remote_url(url: str) -> str | None:
    stripped = url.strip()
    if not stripped:
        return None
    if "://" in stripped:
        try:
            parsed = urlparse(stripped)
        except ValueError:
            return None
        if parsed.scheme.casefold() not in {"http", "https", "ssh", "git"}:
            return None
        host = (parsed.hostname or "").casefold()
        path = parsed.path.strip("/")
    else:
        match = SCP_REMOTE_PATTERN.fullmatch(stripped)
        if match is None:
            return None
        host = match.group(1).casefold()
        path = match.group(2).strip("/")
    if not host or not path:
        return None
    if path.casefold().endswith(".git"):
        path = path[:-4]
    path = path.strip("/").casefold()
    if not path:
        return None
    return f"{host}/{path}"


def _non_git_root(cwd: Path) -> Path:
    resolved = cwd.resolve()
    for candidate in (resolved, *resolved.parents):
        if (candidate / ".work/project.json").exists():
            return candidate
    for candidate in (resolved, *resolved.parents):
        if (candidate / "docs/project.md").is_file():
            return candidate
    return resolved


def _run_git(cwd: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def repository_key(cwd: Path | None = None) -> str:
    working_dir = (cwd or Path.cwd()).resolve()
    remote = _run_git(working_dir, "remote", "get-url", "origin")
    if remote:
        normalized = normalize_remote_url(remote)
        if normalized is not None:
            return normalized
    common = _run_git(
        working_dir, "rev-parse", "--path-format=absolute", "--git-common-dir"
    )
    if common:
        common_dir = Path(common).resolve()
        if common_dir.name == ".git":
            return common_dir.parent.resolve().as_posix()
        configured_worktree = _run_git(
            working_dir,
            "config",
            "--file",
            str(common_dir / "config"),
            "--get",
            "core.worktree",
        )
        if configured_worktree:
            wt_path = Path(configured_worktree)
            if not wt_path.is_absolute():
                wt_path = common_dir / wt_path
            return wt_path.resolve().as_posix()
        return common_dir.as_posix()
    return _non_git_root(working_dir).as_posix()


def read_json_object(path: Path) -> dict[str, object]:
    try:
        raw: object = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise core.NavigationError(f"Cannot read {path}: {error}") from error
    return core.mapping(raw, str(path))


def _require_mapping(value: object, label: str, source: str) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(k, str) for k in value):
        raise core.NavigationError(f"Invalid {label} in {source}: expected object.")
    return cast(dict[str, object], value)


def _check_keys(
    mapping: dict[str, object],
    allowed: frozenset[str],
    label: str,
    source: str,
) -> None:
    unknown = set(mapping) - allowed
    if unknown:
        names = ", ".join(sorted(unknown))
        raise core.NavigationError(f"Unknown keys in {label} ({source}): {names}")


def _validate_slug(slug: object, label: str, source: str) -> str:
    if not isinstance(slug, str) or SLUG_PATTERN.fullmatch(slug) is None:
        raise core.NavigationError(
            f"Invalid profile slug {slug!r} in {label} ({source})."
        )
    return slug


def _validate_slug_list(
    value: object, label: str, source: str, *, allow_null: bool
) -> list[str] | None:
    if value is None:
        if allow_null:
            return None
        raise core.NavigationError(f"Invalid {label} in {source}: cannot be null.")
    if not isinstance(value, list) or not value:
        raise core.NavigationError(
            f"Invalid {label} in {source}: expected non-empty list of profile slugs."
        )
    slugs = [_validate_slug(item, label, source) for item in value]
    if len(slugs) != len(set(slugs)):
        raise core.NavigationError(f"Duplicate profile slug in {label} ({source}).")
    return slugs


def _validate_merge_policy(value: object, source: str) -> str:
    if not isinstance(value, str) or value not in MERGE_POLICIES:
        raise core.NavigationError(
            f"Invalid merge_policy {value!r} in {source}; "
            "expected 'manual' or 'when-ready'."
        )
    return value


def _validate_option_value(
    opt_key: str, opt_val: object, slug: str, source: str, *, allow_null: bool
) -> OptionValue | None:
    if not opt_key.strip():
        raise core.NavigationError(
            f"Invalid option key in profile {slug!r} ({source})."
        )
    if opt_val is None:
        if allow_null:
            return None
        raise core.NavigationError(
            f"Invalid option {opt_key!r} for profile {slug!r} in {source}: "
            "cannot be null."
        )
    if isinstance(opt_val, (bool, str, int)):
        return opt_val
    if isinstance(opt_val, float):
        if not math.isfinite(opt_val):
            raise core.NavigationError(
                f"Invalid option {opt_key!r} for profile {slug!r} in {source}: "
                "expected finite number."
            )
        return opt_val
    raise core.NavigationError(
        f"Invalid option {opt_key!r} for profile {slug!r} in {source}: "
        "expected string, finite number, or boolean."
    )


def _merge_profile_entry(
    slug: str,
    raw_value: object,
    source: str,
    *,
    allow_null: bool,
    existing: dict[str, object] | None,
) -> dict[str, object] | None:
    _validate_slug(slug, "agents.profiles", source)
    if raw_value is None:
        if allow_null:
            return None
        raise core.NavigationError(
            f"Invalid profile {slug!r} in {source}: cannot be null."
        )
    entry = _require_mapping(raw_value, f"agents.profiles.{slug}", source)
    _check_keys(entry, PROFILE_KEYS, f"agents.profiles.{slug}", source)
    merged: dict[str, object] = (
        copy.deepcopy(existing) if existing is not None else {"options": {}}
    )
    if "provider" in entry:
        provider = entry["provider"]
        if provider is None:
            if not allow_null:
                raise core.NavigationError(
                    f"Invalid provider for profile {slug!r} in {source}."
                )
            merged.pop("provider", None)
        elif not isinstance(provider, str) or not provider.strip():
            raise core.NavigationError(
                f"Invalid provider for profile {slug!r} in {source}."
            )
        else:
            merged["provider"] = provider.strip()
    if "model" in entry:
        model = entry["model"]
        if model is None:
            if not allow_null:
                raise core.NavigationError(
                    f"Invalid model for profile {slug!r} in {source}."
                )
            merged.pop("model", None)
        elif not isinstance(model, str) or not model.strip():
            raise core.NavigationError(
                f"Invalid model for profile {slug!r} in {source}."
            )
        else:
            cleaned = model.strip()
            if cleaned.casefold() in COARSE_MODEL_ALIASES:
                raise core.NavigationError(
                    f"Invalid model {cleaned!r} for profile {slug!r} in {source}: "
                    "coarse size aliases cannot be pinned as exact models."
                )
            merged["model"] = cleaned
    if "options" in entry:
        raw_options = entry["options"]
        if raw_options is None:
            if not allow_null:
                raise core.NavigationError(
                    f"Invalid agents.profiles.{slug}.options in {source}: "
                    "cannot be null."
                )
            merged["options"] = {}
        else:
            options_map = _require_mapping(
                raw_options, f"agents.profiles.{slug}.options", source
            )
            current_options = cast(
                dict[str, OptionValue], merged.setdefault("options", {})
            )
            for opt_key, opt_val in options_map.items():
                parsed = _validate_option_value(
                    opt_key, opt_val, slug, source, allow_null=allow_null
                )
                if parsed is None:
                    current_options.pop(opt_key, None)
                else:
                    current_options[opt_key] = parsed
    return merged


def _merge_panel_entry(
    panel_name: str,
    raw_value: object,
    source: str,
    *,
    allow_null: bool,
    existing: dict[str, object] | None,
) -> dict[str, object] | None:
    _validate_slug(panel_name, "agents.panels", source)
    if raw_value is None:
        if allow_null:
            return None
        raise core.NavigationError(
            f"Invalid panel {panel_name!r} in {source}: cannot be null."
        )
    entry = _require_mapping(raw_value, f"agents.panels.{panel_name}", source)
    _check_keys(entry, PANEL_KEYS, f"agents.panels.{panel_name}", source)
    merged: dict[str, object] = copy.deepcopy(existing) if existing is not None else {}
    if "members" in entry:
        members = _validate_slug_list(
            entry["members"],
            f"agents.panels.{panel_name}.members",
            source,
            allow_null=allow_null,
        )
        if members is None:
            merged.pop("members", None)
        else:
            merged["members"] = members
    if "chair" in entry:
        chair = entry["chair"]
        if chair is None:
            merged.pop("chair", None)
        else:
            merged["chair"] = _validate_slug(
                chair, f"agents.panels.{panel_name}.chair", source
            )
    return merged


def _apply_layer(
    layer: dict[str, object],
    source: str,
    *,
    allow_null: bool,
    allowed_keys: frozenset[str],
    state: dict[str, object],
    sources: dict[str, str],
) -> None:
    _check_keys(layer, allowed_keys, "work-system settings", source)
    if "merge_policy" in layer:
        raw_policy = layer["merge_policy"]
        if raw_policy is None and allow_null:
            state["merge_policy"] = DEFAULT_MERGE_POLICY
            sources["merge_policy"] = "default"
        else:
            state["merge_policy"] = _validate_merge_policy(raw_policy, source)
            sources["merge_policy"] = source

    if "agents" not in layer:
        return
    raw_agents = layer["agents"]
    raw_profiles_state = cast(dict[str, dict[str, object]], state["raw_profiles"])
    profile_sources = cast(dict[str, str], state["profile_sources"])
    subagent_slugs = cast(dict[str, list[str]], state["subagent_slugs"])
    subagent_sources = cast(dict[str, str], state["subagent_sources"])
    primary_slugs = cast(dict[str, list[str]], state["primary_slugs"])
    primary_sources = cast(dict[str, str], state["primary_sources"])
    raw_panels_state = cast(dict[str, dict[str, object]], state["raw_panels"])
    panel_sources = cast(dict[str, str], state["panel_sources"])

    if raw_agents is None:
        if not allow_null:
            raise core.NavigationError(f"Invalid agents in {source}: cannot be null.")
        raw_profiles_state.clear()
        profile_sources.clear()
        subagent_slugs.clear()
        subagent_sources.clear()
        primary_slugs.clear()
        primary_sources.clear()
        raw_panels_state.clear()
        panel_sources.clear()
        state["review_prefer_cross_family"] = True
        sources["review_prefer_cross_family"] = "default"
        state["primary_mode"] = DEFAULT_PRIMARY_MODE
        sources["primary_mode"] = "default"
        return

    agents = _require_mapping(raw_agents, "agents", source)
    _check_keys(agents, AGENTS_KEYS, "agents", source)

    if "profiles" in agents:
        raw_profiles = agents["profiles"]
        if raw_profiles is None:
            if not allow_null:
                raise core.NavigationError(
                    f"Invalid agents.profiles in {source}: cannot be null."
                )
            raw_profiles_state.clear()
            profile_sources.clear()
        else:
            profiles_map = _require_mapping(raw_profiles, "agents.profiles", source)
            for slug, profile_value in profiles_map.items():
                merged_profile = _merge_profile_entry(
                    slug,
                    profile_value,
                    source,
                    allow_null=allow_null,
                    existing=raw_profiles_state.get(slug),
                )
                if merged_profile is None:
                    raw_profiles_state.pop(slug, None)
                    profile_sources.pop(slug, None)
                else:
                    raw_profiles_state[slug] = merged_profile
                    profile_sources[slug] = source

    if "subagents" in agents:
        raw_subagents = agents["subagents"]
        if raw_subagents is None:
            if not allow_null:
                raise core.NavigationError(
                    f"Invalid agents.subagents in {source}: cannot be null."
                )
            subagent_slugs.clear()
            subagent_sources.clear()
            state["review_prefer_cross_family"] = True
            sources["review_prefer_cross_family"] = "default"
        else:
            subagents = _require_mapping(raw_subagents, "agents.subagents", source)
            _check_keys(subagents, SUBAGENTS_KEYS, "agents.subagents", source)
            for slot in ("research", "implementation"):
                if slot in subagents:
                    slugs = _validate_slug_list(
                        subagents[slot],
                        f"agents.subagents.{slot}",
                        source,
                        allow_null=allow_null,
                    )
                    if slugs is None:
                        subagent_slugs.pop(slot, None)
                        subagent_sources.pop(slot, None)
                    else:
                        subagent_slugs[slot] = slugs
                        subagent_sources[slot] = source
            if "review" in subagents:
                raw_review = subagents["review"]
                if raw_review is None:
                    if not allow_null:
                        raise core.NavigationError(
                            f"Invalid agents.subagents.review in {source}: "
                            "cannot be null."
                        )
                    for axis in REVIEW_AXES:
                        subagent_slugs.pop(f"review.{axis}", None)
                        subagent_sources.pop(f"review.{axis}", None)
                    state["review_prefer_cross_family"] = True
                    sources["review_prefer_cross_family"] = "default"
                else:
                    review = _require_mapping(
                        raw_review, "agents.subagents.review", source
                    )
                    _check_keys(review, REVIEW_KEYS, "agents.subagents.review", source)
                    if "prefer_cross_family" in review:
                        pref = review["prefer_cross_family"]
                        if pref is None:
                            if not allow_null:
                                raise core.NavigationError(
                                    "Invalid agents.subagents.review."
                                    f"prefer_cross_family in {source}."
                                )
                            state["review_prefer_cross_family"] = True
                            sources["review_prefer_cross_family"] = "default"
                        elif not isinstance(pref, bool):
                            raise core.NavigationError(
                                "Invalid agents.subagents.review."
                                f"prefer_cross_family in {source}: expected boolean."
                            )
                        else:
                            state["review_prefer_cross_family"] = pref
                            sources["review_prefer_cross_family"] = source
                    for axis in REVIEW_AXES:
                        if axis in review:
                            slugs = _validate_slug_list(
                                review[axis],
                                f"agents.subagents.review.{axis}",
                                source,
                                allow_null=allow_null,
                            )
                            key = f"review.{axis}"
                            if slugs is None:
                                subagent_slugs.pop(key, None)
                                subagent_sources.pop(key, None)
                            else:
                                subagent_slugs[key] = slugs
                                subagent_sources[key] = source

    if "primary" in agents:
        raw_primary = agents["primary"]
        if raw_primary is None:
            if not allow_null:
                raise core.NavigationError(
                    f"Invalid agents.primary in {source}: cannot be null."
                )
            primary_slugs.clear()
            primary_sources.clear()
            state["primary_mode"] = DEFAULT_PRIMARY_MODE
            sources["primary_mode"] = "default"
        else:
            primary = _require_mapping(raw_primary, "agents.primary", source)
            _check_keys(primary, PRIMARY_KEYS, "agents.primary", source)
            if "mode" in primary:
                mode = primary["mode"]
                if mode is None:
                    if not allow_null:
                        raise core.NavigationError(
                            f"Invalid agents.primary.mode in {source}: "
                            "expected 'switch', 'advise', or 'off'."
                        )
                    state["primary_mode"] = DEFAULT_PRIMARY_MODE
                    sources["primary_mode"] = "default"
                elif not isinstance(mode, str) or mode not in PRIMARY_MODES:
                    raise core.NavigationError(
                        f"Invalid agents.primary.mode {mode!r} in {source}; "
                        "expected 'switch', 'advise', or 'off'."
                    )
                else:
                    state["primary_mode"] = mode
                    sources["primary_mode"] = source
            if "workflows" in primary:
                raw_workflows = primary["workflows"]
                if raw_workflows is None:
                    if not allow_null:
                        raise core.NavigationError(
                            f"Invalid agents.primary.workflows in {source}: "
                            "cannot be null."
                        )
                    primary_slugs.clear()
                    primary_sources.clear()
                else:
                    wf_map = _require_mapping(
                        raw_workflows, "agents.primary.workflows", source
                    )
                    allowed_workflows = standard_workflows()
                    for wf_name, wf_value in wf_map.items():
                        if wf_name not in allowed_workflows:
                            raise core.NavigationError(
                                f"Unknown workflow {wf_name!r} in "
                                f"agents.primary.workflows ({source})."
                            )
                        slugs = _validate_slug_list(
                            wf_value,
                            f"agents.primary.workflows.{wf_name}",
                            source,
                            allow_null=allow_null,
                        )
                        if slugs is None:
                            primary_slugs.pop(wf_name, None)
                            primary_sources.pop(wf_name, None)
                        else:
                            primary_slugs[wf_name] = slugs
                            primary_sources[wf_name] = source

    if "panels" in agents:
        raw_panels = agents["panels"]
        if raw_panels is None:
            if not allow_null:
                raise core.NavigationError(
                    f"Invalid agents.panels in {source}: cannot be null."
                )
            raw_panels_state.clear()
            panel_sources.clear()
        else:
            panels_map = _require_mapping(raw_panels, "agents.panels", source)
            for panel_name, panel_val in panels_map.items():
                merged_panel = _merge_panel_entry(
                    panel_name,
                    panel_val,
                    source,
                    allow_null=allow_null,
                    existing=raw_panels_state.get(panel_name),
                )
                if merged_panel is None:
                    raw_panels_state.pop(panel_name, None)
                    panel_sources.pop(panel_name, None)
                else:
                    raw_panels_state[panel_name] = merged_panel
                    panel_sources[panel_name] = source


def _finalize_state(
    state: dict[str, object],
    sources: dict[str, str],
    *,
    user_path: Path,
    repo_key: str,
) -> EffectiveSettings:
    raw_profiles = cast(dict[str, dict[str, object]], state["raw_profiles"])
    profile_sources = cast(dict[str, str], state["profile_sources"])
    profiles: dict[str, AgentProfile] = {}
    for slug, entry in raw_profiles.items():
        source = profile_sources[slug]
        provider = entry.get("provider")
        model = entry.get("model")
        if not isinstance(provider, str) or not provider:
            raise core.NavigationError(
                f"Invalid provider for profile {slug!r} in {source}."
            )
        if not isinstance(model, str) or not model:
            raise core.NavigationError(
                f"Invalid model for profile {slug!r} in {source}."
            )
        options = dict(cast(dict[str, OptionValue], entry.get("options", {})))
        profiles[slug] = AgentProfile(
            slug=slug, provider=provider, model=model, options=options
        )

    def lookup(slug: str, slot_label: str, slot_source: str) -> AgentProfile:
        profile = profiles.get(slug)
        if profile is None:
            raise core.NavigationError(
                f"Unknown profile {slug!r} referenced by {slot_label} ({slot_source})."
            )
        return profile

    subagent_slugs = cast(dict[str, list[str]], state["subagent_slugs"])
    subagent_sources = cast(dict[str, str], state["subagent_sources"])
    subagent_routes = {
        slot: tuple(
            lookup(slug, f"agents.subagents.{slot}", subagent_sources[slot])
            for slug in slugs
        )
        for slot, slugs in subagent_slugs.items()
    }

    primary_slugs = cast(dict[str, list[str]], state["primary_slugs"])
    primary_sources = cast(dict[str, str], state["primary_sources"])
    primary_workflows = {
        wf: tuple(
            lookup(slug, f"agents.primary.workflows.{wf}", primary_sources[wf])
            for slug in slugs
        )
        for wf, slugs in primary_slugs.items()
    }

    raw_panels = cast(dict[str, dict[str, object]], state["raw_panels"])
    panel_sources = cast(dict[str, str], state["panel_sources"])
    panels: dict[str, PanelConfig] = {}
    for name, panel_entry in raw_panels.items():
        source = panel_sources[name]
        members = panel_entry.get("members")
        if members is None:
            raise core.NavigationError(
                f"Invalid agents.panels.{name}.members in {source}: "
                "expected non-empty list of profile slugs."
            )
        chair = cast(str | None, panel_entry.get("chair"))
        panels[name] = PanelConfig(
            members=tuple(
                lookup(slug, f"agents.panels.{name}.members", source)
                for slug in cast(list[str], members)
            ),
            chair=(
                lookup(chair, f"agents.panels.{name}.chair", source)
                if chair is not None
                else None
            ),
        )

    return EffectiveSettings(
        user_path=user_path,
        repo_key=repo_key,
        merge_policy=cast(str, state["merge_policy"]),
        merge_policy_source=sources["merge_policy"],
        profiles=profiles,
        profile_sources=dict(profile_sources),
        subagent_routes=subagent_routes,
        subagent_sources=dict(subagent_sources),
        review_prefer_cross_family=cast(bool, state["review_prefer_cross_family"]),
        review_prefer_cross_family_source=sources["review_prefer_cross_family"],
        primary_mode=cast(str, state["primary_mode"]),
        primary_mode_source=sources["primary_mode"],
        primary_workflows=primary_workflows,
        primary_workflow_sources=dict(primary_sources),
        panels=panels,
        panel_sources=dict(panel_sources),
    )


def _initial_state() -> tuple[dict[str, object], dict[str, str]]:
    state: dict[str, object] = {
        "merge_policy": DEFAULT_MERGE_POLICY,
        "raw_profiles": {},
        "profile_sources": {},
        "subagent_slugs": {},
        "subagent_sources": {},
        "review_prefer_cross_family": True,
        "primary_mode": DEFAULT_PRIMARY_MODE,
        "primary_slugs": {},
        "primary_sources": {},
        "raw_panels": {},
        "panel_sources": {},
    }
    sources: dict[str, str] = {
        "merge_policy": "default",
        "review_prefer_cross_family": "default",
        "primary_mode": "default",
    }
    return state, sources


def _resolve_user_document(
    raw: dict[str, object],
    user_path: Path,
    *,
    active_repo_key: str = "",
) -> EffectiveSettings:
    source = f"user settings: {user_path}"
    base_state, base_sources = _initial_state()
    _apply_layer(
        raw,
        source,
        allow_null=False,
        allowed_keys=TOP_LEVEL_KEYS,
        state=base_state,
        sources=base_sources,
    )
    selected = _finalize_state(
        base_state, base_sources, user_path=user_path, repo_key=active_repo_key
    )

    if "repositories" in raw:
        repos = _require_mapping(raw["repositories"], "repositories", str(user_path))
        for key, override in repos.items():
            if not key.strip():
                raise core.NavigationError(
                    f"Repository override key cannot be blank in {user_path}."
                )
            override_map = _require_mapping(
                override, f"repositories.{key}", str(user_path)
            )
            repo_state = copy.deepcopy(base_state)
            repo_sources = dict(base_sources)
            _apply_layer(
                override_map,
                f"repo override ({key}): {user_path}",
                allow_null=True,
                allowed_keys=REPO_OVERRIDE_KEYS,
                state=repo_state,
                sources=repo_sources,
            )
            repo_effective = _finalize_state(
                repo_state, repo_sources, user_path=user_path, repo_key=key
            )
            if active_repo_key and key == active_repo_key:
                selected = repo_effective
    return selected


def validate_user_document(raw: dict[str, object], source: str) -> None:
    _resolve_user_document(raw, Path(source) if source else Path())


def load_effective(
    project_settings: Path | None,
    *,
    project_data: dict[str, object] | None = None,
    repo_key: str | None = None,
) -> EffectiveSettings:
    user_path = user_settings_path()
    active_repo_key = repo_key if repo_key is not None else repository_key()
    if user_path.exists():
        user_raw = read_json_object(user_path)
        effective = _resolve_user_document(
            user_raw, user_path, active_repo_key=active_repo_key
        )
    else:
        state, sources = _initial_state()
        effective = _finalize_state(
            state, sources, user_path=user_path, repo_key=active_repo_key
        )

    if project_settings is not None:
        raw_project = (
            project_data
            if project_data is not None
            else (
                read_json_object(project_settings)
                if project_settings.exists()
                else None
            )
        )
        if raw_project is not None and "merge_policy" in raw_project:
            policy = _validate_merge_policy(
                raw_project["merge_policy"],
                f"project settings: {project_settings}",
            )
            effective = replace(
                effective,
                merge_policy=policy,
                merge_policy_source=f"project settings: {project_settings}",
            )

    return effective


def _prune_empty(value: dict[str, object]) -> None:
    for key in list(value):
        child = value[key]
        if isinstance(child, dict):
            child_map = cast(dict[str, object], child)
            _prune_empty(child_map)
            if not child_map:
                value.pop(key)


@contextmanager
def _locked_settings_file(path: Path) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.parent / f".{path.name}.lock"
    with lock_path.open("a+b") as lock:
        if sys.platform == "win32":
            import msvcrt

            if lock.tell() == 0:
                lock.write(b"\0")
                lock.flush()
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if sys.platform == "win32":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock, fcntl.LOCK_UN)


def update_user_settings(
    mutator: Callable[[dict[str, object]], None],
) -> Path:
    path = user_settings_path()
    with _locked_settings_file(path):
        current = read_json_object(path) if path.exists() else {}
        if path.exists():
            validate_user_document(current, str(path))
        updated = copy.deepcopy(current)
        mutator(updated)
        _prune_empty(updated)
        validate_user_document(updated, str(path))
        temporary: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                suffix=".tmp",
                delete=False,
            ) as output:
                temporary = output.name
                json.dump(updated, output, indent=2, sort_keys=True, allow_nan=False)
                output.write("\n")
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, path)
        finally:
            if temporary and Path(temporary).exists():
                Path(temporary).unlink()
    return path


def parse_option_assignment(raw: str) -> tuple[str, OptionValue]:
    if "=" not in raw:
        raise core.NavigationError(f"Invalid option {raw!r}; expected KEY=VALUE.")
    key, value_text = raw.split("=", 1)
    key = key.strip()
    if not key:
        raise core.NavigationError(f"Invalid option {raw!r}; key cannot be blank.")
    lowered = value_text.casefold()
    if lowered == "true":
        return key, True
    if lowered == "false":
        return key, False
    try:
        parsed: object = json.loads(value_text)
    except json.JSONDecodeError:
        return key, value_text
    if isinstance(parsed, bool):
        return key, parsed
    if isinstance(parsed, int):
        return key, parsed
    if isinstance(parsed, float):
        if not math.isfinite(parsed):
            raise core.NavigationError(
                f"Invalid option value for {key!r}: expected finite number."
            )
        return key, parsed
    if isinstance(parsed, str):
        return key, parsed
    raise core.NavigationError(
        f"Invalid option value for {key!r}: expected string, finite number, or boolean."
    )


def _target_scope(
    data: dict[str, object], *, repo: bool, repo_key: str
) -> dict[str, object]:
    if not repo:
        return data
    repos = data.setdefault("repositories", {})
    if not isinstance(repos, dict):
        raise core.NavigationError("Invalid repositories section in settings.")
    repos_map = cast(dict[str, object], repos)
    entry = repos_map.setdefault(repo_key, {})
    if not isinstance(entry, dict):
        raise core.NavigationError(f"Invalid repository override {repo_key!r}.")
    return cast(dict[str, object], entry)


def _ensure_dict(parent: dict[str, object], key: str) -> dict[str, object]:
    existing = parent.get(key)
    if existing is None:
        created: dict[str, object] = {}
        parent[key] = created
        return created
    if not isinstance(existing, dict):
        raise core.NavigationError(f"Expected object at {key!r}.")
    return cast(dict[str, object], existing)


def set_merge_policy(policy: str, *, repo: bool, repo_key: str) -> Path:
    def mutate(data: dict[str, object]) -> None:
        scope = _target_scope(data, repo=repo, repo_key=repo_key)
        scope["merge_policy"] = policy

    return update_user_settings(mutate)


def set_profile(
    slug: str,
    *,
    provider: str,
    model: str,
    options: dict[str, OptionValue],
    repo: bool,
    repo_key: str,
) -> Path:
    entry: dict[str, object] = {"provider": provider, "model": model}
    if options:
        entry["options"] = dict(options)

    def mutate(data: dict[str, object]) -> None:
        scope = _target_scope(data, repo=repo, repo_key=repo_key)
        agents = _ensure_dict(scope, "agents")
        profiles = _ensure_dict(agents, "profiles")
        profiles[slug] = entry

    return update_user_settings(mutate)


def remove_profile(slug: str, *, repo: bool, repo_key: str) -> Path:
    def mutate(data: dict[str, object]) -> None:
        if repo:
            scope = _target_scope(data, repo=True, repo_key=repo_key)
            agents = _ensure_dict(scope, "agents")
            profiles = _ensure_dict(agents, "profiles")
            profiles[slug] = None
            return
        raw_agents = data.get("agents")
        if not isinstance(raw_agents, dict):
            raise core.NavigationError(f"Profile {slug!r} is not defined.")
        raw_profiles = raw_agents.get("profiles")
        if not isinstance(raw_profiles, dict) or slug not in raw_profiles:
            raise core.NavigationError(f"Profile {slug!r} is not defined.")
        raw_profiles.pop(slug)

    return update_user_settings(mutate)


def set_route(slot: str, slugs: list[str], *, repo: bool, repo_key: str) -> Path:
    def mutate(data: dict[str, object]) -> None:
        scope = _target_scope(data, repo=repo, repo_key=repo_key)
        agents = _ensure_dict(scope, "agents")
        if slot in {"research", "implementation"}:
            subagents = _ensure_dict(agents, "subagents")
            subagents[slot] = list(slugs)
        elif slot.startswith("review.") and slot.split(".", 1)[1] in REVIEW_AXES:
            axis = slot.split(".", 1)[1]
            subagents = _ensure_dict(agents, "subagents")
            review = _ensure_dict(subagents, "review")
            review[axis] = list(slugs)
        elif slot.startswith("primary."):
            workflow = slot.split(".", 1)[1]
            primary = _ensure_dict(agents, "primary")
            workflows = _ensure_dict(primary, "workflows")
            workflows[workflow] = list(slugs)
        else:
            raise core.NavigationError(
                f"Unknown routing slot {slot!r}. Expected research, implementation, "
                "review.<axis>, or primary.<workflow>."
            )

    return update_user_settings(mutate)


def set_primary_mode(mode: str, *, repo: bool, repo_key: str) -> Path:
    def mutate(data: dict[str, object]) -> None:
        scope = _target_scope(data, repo=repo, repo_key=repo_key)
        agents = _ensure_dict(scope, "agents")
        primary = _ensure_dict(agents, "primary")
        primary["mode"] = mode

    return update_user_settings(mutate)


def set_review_cross_family(enabled: bool, *, repo: bool, repo_key: str) -> Path:
    def mutate(data: dict[str, object]) -> None:
        scope = _target_scope(data, repo=repo, repo_key=repo_key)
        agents = _ensure_dict(scope, "agents")
        subagents = _ensure_dict(agents, "subagents")
        review = _ensure_dict(subagents, "review")
        review["prefer_cross_family"] = enabled

    return update_user_settings(mutate)


def set_panel(
    name: str,
    members: list[str],
    *,
    chair: str | None = None,
    clear_chair: bool = False,
    repo: bool,
    repo_key: str,
) -> Path:
    if len(members) < 2:
        raise core.NavigationError(
            f"Invalid panel {name!r}: expected at least 2 unique profile slugs."
        )

    def mutate(data: dict[str, object]) -> None:
        scope = _target_scope(data, repo=repo, repo_key=repo_key)
        if repo and "agents" in scope and scope["agents"] is None:
            raise core.NavigationError(
                f"Agents are disabled (null) in repository override {repo_key!r}; "
                "clear that mask before setting a repository panel."
            )
        agents = _ensure_dict(scope, "agents")
        if repo and "panels" in agents and agents["panels"] is None:
            raise core.NavigationError(
                f"Panels are disabled (null) in repository override {repo_key!r}; "
                "clear that mask before setting a repository panel."
            )
        panels = _ensure_dict(agents, "panels")
        entry = _ensure_dict(panels, name)
        entry["members"] = members
        if chair is not None:
            entry["chair"] = chair
        elif clear_chair:
            if repo:
                entry["chair"] = None
            else:
                entry.pop("chair", None)

    return update_user_settings(mutate)


def unset_setting(key: str, *, repo: bool, repo_key: str) -> Path:
    def mutate(data: dict[str, object]) -> None:
        if key == "repo":
            if not repo:
                raise core.NavigationError("Use --repo when unsetting 'repo'.")
            repos = data.get("repositories")
            if isinstance(repos, dict):
                repos.pop(repo_key, None)
            return

        if key.startswith(("panel.", "panel-chair.")):
            prefix, panel_name = key.split(".", 1)
            _validate_slug(panel_name, "panel", "CLI argument")
            if repo:
                scope = _target_scope(data, repo=True, repo_key=repo_key)
                if "agents" in scope and scope["agents"] is None:
                    if prefix == "panel-chair":
                        raise core.NavigationError(
                            f"Agents are unset in repository override {repo_key!r}."
                        )
                    return
                agents = _ensure_dict(scope, "agents")
                if prefix == "panel-chair":
                    if "panels" in agents and agents["panels"] is None:
                        raise core.NavigationError(
                            f"Panels are unset in repository override {repo_key!r}."
                        )
                    panels = _ensure_dict(agents, "panels")
                    if panel_name in panels and panels[panel_name] is None:
                        raise core.NavigationError(
                            f"Panel {panel_name!r} is unset in repository override "
                            f"{repo_key!r}."
                        )
                    _ensure_dict(panels, panel_name)["chair"] = None
                else:
                    if "panels" in agents and agents["panels"] is None:
                        return
                    _ensure_dict(agents, "panels")[panel_name] = None
                return
            agents_obj = data.get("agents")
            panels_obj = (
                agents_obj.get("panels") if isinstance(agents_obj, dict) else None
            )
            if isinstance(panels_obj, dict):
                if prefix == "panel-chair":
                    panel_obj = panels_obj.get(panel_name)
                    if isinstance(panel_obj, dict):
                        panel_obj.pop("chair", None)
                else:
                    panels_obj.pop(panel_name, None)
            return

        if repo:
            scope = _target_scope(data, repo=True, repo_key=repo_key)
            if key == "merge_policy":
                scope["merge_policy"] = None
                return
            agents = _ensure_dict(scope, "agents")
            if key == "primary.mode":
                _ensure_dict(agents, "primary")["mode"] = None
                return
            if key == "review.prefer_cross_family":
                _ensure_dict(_ensure_dict(agents, "subagents"), "review")[
                    "prefer_cross_family"
                ] = None
                return
            if key in {"research", "implementation"}:
                _ensure_dict(agents, "subagents")[key] = None
                return
            if key.startswith("review.") and key.split(".", 1)[1] in REVIEW_AXES:
                axis = key.split(".", 1)[1]
                _ensure_dict(_ensure_dict(agents, "subagents"), "review")[axis] = None
                return
            if key.startswith("primary."):
                wf = key.split(".", 1)[1]
                _ensure_dict(_ensure_dict(agents, "primary"), "workflows")[wf] = None
                return
            if key.startswith("profile."):
                slug = key.split(".", 1)[1]
                _ensure_dict(agents, "profiles")[slug] = None
                return
            raise core.NavigationError(f"Unknown setting key: {key}")

        if key == "merge_policy":
            data.pop("merge_policy", None)
            return
        agents_obj = data.get("agents")
        if not isinstance(agents_obj, dict):
            return
        agents_map = cast(dict[str, object], agents_obj)
        if key == "primary.mode":
            primary = agents_map.get("primary")
            if isinstance(primary, dict):
                primary.pop("mode", None)
            return
        if key == "review.prefer_cross_family":
            subagents = agents_map.get("subagents")
            if isinstance(subagents, dict):
                review = subagents.get("review")
                if isinstance(review, dict):
                    review.pop("prefer_cross_family", None)
            return
        if key in {"research", "implementation"}:
            subagents = agents_map.get("subagents")
            if isinstance(subagents, dict):
                subagents.pop(key, None)
            return
        if key.startswith("review.") and key.split(".", 1)[1] in REVIEW_AXES:
            axis = key.split(".", 1)[1]
            subagents = agents_map.get("subagents")
            if isinstance(subagents, dict):
                review = subagents.get("review")
                if isinstance(review, dict):
                    review.pop(axis, None)
            return
        if key.startswith("primary."):
            wf = key.split(".", 1)[1]
            if wf not in standard_workflows():
                raise core.NavigationError(f"Unknown workflow: {wf}")
            primary = agents_map.get("primary")
            if isinstance(primary, dict):
                workflows = primary.get("workflows")
                if isinstance(workflows, dict):
                    workflows.pop(wf, None)
            return
        if key.startswith("profile."):
            slug = key.split(".", 1)[1]
            _validate_slug(slug, "profile", "CLI argument")
            profiles = agents_map.get("profiles")
            if isinstance(profiles, dict):
                profiles.pop(slug, None)
            return
        raise core.NavigationError(f"Unknown setting key: {key}")

    return update_user_settings(mutate)


def _format_profile(profile: AgentProfile) -> str:
    options = (
        f", options={json.dumps(profile.options, sort_keys=True)}"
        if profile.options
        else ""
    )
    return (
        f"`{profile.slug}` (provider=`{profile.provider}`, "
        f"model=`{profile.model}`{options})"
    )


def _format_profile_chain(profiles: tuple[AgentProfile, ...]) -> str:
    return " -> ".join(_format_profile(profile) for profile in profiles)


def render_merge_policy(effective: EffectiveSettings) -> str:
    if effective.merge_policy == "when-ready":
        detail = (
            "merge once readiness holds on the exact current head SHA; "
            "explicit instructions in this conversation still override."
        )
    else:
        detail = (
            "leave merging to me unless I explicitly instruct you to merge this PR."
        )
    return (
        f"Merge policy: `{effective.merge_policy}` "
        f"({effective.merge_policy_source}; {detail})"
    )


def render_primary_routing(
    effective: EffectiveSettings, workflow_name: str
) -> str | None:
    if effective.primary_mode == "off":
        return None
    targets = effective.primary_workflows.get(workflow_name)
    if not targets:
        return None
    source = effective.primary_workflow_sources[workflow_name]
    mode_note = (
        "Switch this thread automatically when a thread configuration tool "
        "(such as `t3_thread_configure`) is available and the current "
        "provider/model/options differ; otherwise note the mismatch."
        if effective.primary_mode == "switch"
        else "Advise me if the current provider/model/options differ and "
        "offer to switch rather than switching automatically."
    )
    chain = _format_profile_chain(targets)
    return "\n".join(
        (
            "## Primary agent routing",
            f"- Workflow `{workflow_name}` ({source}): {chain}",
            f"- Mode: `{effective.primary_mode}` "
            f"({effective.primary_mode_source}). {mode_note}",
            "- Fallback policy: use only the listed approved profiles in order. "
            "If a preferred profile is unavailable or hits usage limits, use the "
            "next listed profile and warn me explicitly (naming the skipped "
            "profile, reason, and active fallback). If none are available, stop "
            "and warn me instead of selecting an unapproved model.",
        )
    )


_EXACT_MODEL_DISPATCH_NOTE = (
    "never substitute an unapproved model or a coarse native size tier "
    "(`pro`, `flash`, `flash_lite`) for a pinned profile. Use native `inherit` "
    "only when the active thread already matches the exact pinned provider, "
    "model, and options; otherwise dispatch through an exact-model tool "
    "(such as `delegate_task`) after checking capabilities."
)


def render_subagent_routing(
    effective: EffectiveSettings, procedure_name: str
) -> str | None:
    lines: list[str] = []
    has_pinned_routes = True
    if procedure_name == "research":
        targets = effective.subagent_routes.get("research")
        if not targets:
            return None
        source = effective.subagent_sources["research"]
        lines.append(f"- `research` ({source}): {_format_profile_chain(targets)}")
    elif procedure_name == "delegate":
        targets = effective.subagent_routes.get("implementation")
        if not targets:
            return None
        source = effective.subagent_sources["implementation"]
        lines.append(f"- `implementation` ({source}): {_format_profile_chain(targets)}")
    elif procedure_name == "review":
        configured_axes = [
            axis
            for axis in REVIEW_AXES
            if f"review.{axis}" in effective.subagent_routes
        ]
        explicit_cross_family = effective.review_prefer_cross_family_source != "default"
        if not configured_axes and not explicit_cross_family:
            return None
        has_pinned_routes = bool(configured_axes)
        if has_pinned_routes:
            pref_text = (
                "for pinned axes, prefer the first available profile from a "
                "different model family than the primary agent (falling back to "
                "another listed approved profile only if no cross-family profile "
                "is available); for unpinned axes, prefer another model family "
                "or provider when available, otherwise use a fresh-context "
                "subagent of the current provider."
                if effective.review_prefer_cross_family
                else "do not require a different model family; for pinned axes "
                "select in list order, and for unpinned axes use fresh-context "
                "subagents on the active provider."
            )
        else:
            pref_text = (
                "prefer another model family or provider for independent review "
                "when available; otherwise use a fresh-context subagent of the "
                "current provider."
                if effective.review_prefer_cross_family
                else "do not require a different model family; use fresh-context "
                "subagents on the active provider."
            )
        pref_flag = str(effective.review_prefer_cross_family).lower()
        lines.append(
            f"- `prefer_cross_family`: `{pref_flag}` "
            f"({effective.review_prefer_cross_family_source}); {pref_text}"
        )
        for axis in configured_axes:
            key = f"review.{axis}"
            lines.append(
                f"- `{axis}` ({effective.subagent_sources[key]}): "
                f"{_format_profile_chain(effective.subagent_routes[key])}"
            )
    elif procedure_name == "council":
        if not effective.panels:
            return None
        ordered_names = sorted(
            effective.panels, key=lambda item: (item != "default", item)
        )
        for panel_name in ordered_names:
            panel = effective.panels[panel_name]
            members_text = ", ".join(_format_profile(m) for m in panel.members)
            chair_text = (
                f"; chair: {_format_profile(panel.chair)}"
                if panel.chair is not None
                else ""
            )
            ineligible = (
                " [ineligible: fewer than 2 configured members; update with "
                "`settings set-panel` or stop]"
                if len(panel.members) < 2
                else ""
            )
            lines.append(
                f"- `{panel_name}` ({effective.panel_sources[panel_name]}): "
                f"members: {members_text}{chair_text}{ineligible}"
            )
        return "\n".join(
            (
                "## Agent routing (council)",
                *lines,
                "- Selection policy: use the panel I named (stop and ask me if "
                "that name is not configured); otherwise use `default` if "
                "configured, or the sole configured panel when only one exists "
                "(ask me if multiple panels exist without `default`).",
                f"- Exact-model dispatch: {_EXACT_MODEL_DISPATCH_NOTE}",
                "- Downgrade policy: dispatch all configured members of the selected "
                "panel in parallel. Downgrade only if a configured member cannot run "
                "due to usage limits or unavailability, and warn me explicitly "
                "(naming the skipped profile, reason, and active reduced panel). "
                "Require at least 2 available approved members; if fewer than 2 can "
                "run, stop and warn me instead of running a single-model council.",
            )
        )
    else:
        return None

    output_lines = [f"## Agent routing ({procedure_name})", *lines]
    if has_pinned_routes:
        output_lines.extend(
            (
                f"- Exact-model dispatch (for pinned routes above): "
                f"{_EXACT_MODEL_DISPATCH_NOTE}",
                "- Fallback policy (for pinned routes above): if a preferred profile "
                "cannot run due to usage limits or unavailability, use the next "
                "listed approved profile and warn me explicitly (naming the skipped "
                "profile, reason, and active fallback). If no listed profile is "
                "available, stop and warn me.",
            )
        )
    return "\n".join(output_lines)


def render_settings_summary(effective: EffectiveSettings) -> str:
    pref_flag = str(effective.review_prefer_cross_family).lower()
    lines = [
        "# Work-system settings",
        f"- User settings file: `{effective.user_path}`"
        + ("" if effective.user_path.exists() else " (not created yet)"),
        f"- Detected repository key: `{effective.repo_key}`",
        f"- Merge policy: `{effective.merge_policy}` ({effective.merge_policy_source})",
        f"- Primary mode: `{effective.primary_mode}` ({effective.primary_mode_source})",
        f"- Review prefer cross-family: `{pref_flag}` "
        f"({effective.review_prefer_cross_family_source})",
    ]
    if effective.profiles:
        lines.append("## Profiles")
        for slug in sorted(effective.profiles):
            formatted = _format_profile(effective.profiles[slug])
            lines.append(f"- {formatted} ({effective.profile_sources[slug]})")
    else:
        lines.append("## Profiles\n- None configured.")

    if effective.subagent_routes:
        lines.append("## Subagent routes")
        for slot in SUBAGENT_SLOTS:
            if slot in effective.subagent_routes:
                lines.append(
                    f"- `{slot}` ({effective.subagent_sources[slot]}): "
                    f"{_format_profile_chain(effective.subagent_routes[slot])}"
                )
    else:
        lines.append("## Subagent routes\n- None configured.")

    if effective.primary_workflows:
        lines.append("## Primary workflow routes")
        for wf in sorted(effective.primary_workflows):
            lines.append(
                f"- `{wf}` ({effective.primary_workflow_sources[wf]}): "
                f"{_format_profile_chain(effective.primary_workflows[wf])}"
            )
    else:
        lines.append("## Primary workflow routes\n- None configured.")

    if effective.panels:
        lines.append("## Panels")
        for name in sorted(effective.panels):
            panel = effective.panels[name]
            members = ", ".join(f"`{m.slug}`" for m in panel.members)
            chair_suffix = (
                f", chair=`{panel.chair.slug}`" if panel.chair is not None else ""
            )
            lines.append(
                f"- `{name}` ({effective.panel_sources[name]}): "
                f"members=[{members}]{chair_suffix}"
            )
    return "\n".join(lines)
