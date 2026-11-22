#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.sync_navigators import NavigatorSyncError, sync_navigators

STATE_FILENAME = ".whitney-workflow-deployment.json"
STATE_VERSION = 1
EXTERNAL_SKILLS_FILENAME = "external-skills.json"
SETTINGS_TEMPLATE_FILENAME = "work-system-settings.json"
SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_NAME_PATTERN = re.compile(
    r"^name:\s*[\"']?([^\"'\s]+)[\"']?\s*$", re.MULTILINE
)
FRONTMATTER_PATTERN = re.compile(
    r"\A---\r?\n(?P<frontmatter>.*?)\r?\n---(?:\r?\n|\Z)", re.DOTALL
)


@dataclass(frozen=True)
class Application:
    instructions: str
    skills: Path
    state_filename: str = STATE_FILENAME
    legacy_instructions: tuple[str, ...] = ()


APPLICATIONS = {
    "codex": Application("AGENTS.md", Path("skills")),
    "claude": Application("CLAUDE.md", Path("skills")),
    "gemini": Application(
        "GEMINI.md", Path("skills"), ".whitney-workflow-deployment-gemini.json"
    ),
    "antigravity": Application(
        "GEMINI.md",
        Path("config/skills"),
        legacy_instructions=("AGENTS.md",),
    ),
}


class DeploymentError(RuntimeError):
    pass


@dataclass(frozen=True)
class ExternalSkillSpec:
    name: str
    submodule: Path
    path: Path


def _fail(message: str) -> NoReturn:
    raise DeploymentError(message)


def _reject_symlinks(path: Path) -> None:
    if path.is_symlink():
        _fail(f"Refusing symlinked deployment path: {path}")
    if not path.exists():
        return
    for child in path.rglob("*"):
        if child.is_symlink():
            _fail(f"Refusing symlinked source or target content: {child}")


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _hash_tree(path: Path) -> str:
    digest = hashlib.sha256()
    for child in sorted(path.rglob("*")):
        relative_path = child.relative_to(path)
        if "__pycache__" in relative_path.parts or child.suffix in {".pyc", ".pyo"}:
            continue
        digest.update(relative_path.as_posix().encode())
        if child.is_dir():
            digest.update(b"\0directory\0")
        else:
            digest.update(b"\0file\0")
            with child.open("rb") as source:
                for chunk in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(chunk)
    return digest.hexdigest()


def _validate_skill(name: str, skill_dir: Path) -> None:
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        _fail(f"Skill {name} must contain SKILL.md")
    skill_text = skill_file.read_text(encoding="utf-8")
    frontmatter_match = FRONTMATTER_PATTERN.match(skill_text)
    name_match = (
        FRONTMATTER_NAME_PATTERN.search(frontmatter_match.group("frontmatter"))
        if frontmatter_match is not None
        else None
    )
    if name_match is None or name_match.group(1) != name:
        _fail(f"Skill frontmatter name must match directory name: {name}")


def _validate_sources(
    source_root: Path,
    external_skills: Mapping[str, Path] | None = None,
) -> tuple[Path, dict[str, Path]]:
    instructions = source_root / "config" / "global-agents.md"
    skills_root = source_root / "skills"
    if not instructions.is_file():
        _fail(f"Missing global instruction source: {instructions}")
    if not skills_root.is_dir():
        _fail(f"Missing skills source directory: {skills_root}")
    _reject_symlinks(instructions)
    _reject_symlinks(skills_root)

    skills: dict[str, Path] = {}
    for skill_dir in sorted(skills_root.iterdir()):
        if not skill_dir.is_dir() or skill_dir.name.startswith("."):
            continue
        name = skill_dir.name
        if SKILL_NAME_PATTERN.fullmatch(name) is None:
            _fail(f"Invalid skill directory name: {name}")
        _validate_skill(name, skill_dir)
        skills[name] = skill_dir
    for name, skill_dir in sorted((external_skills or {}).items()):
        if name in skills:
            _fail(f"External skill conflicts with repository skill: {name}")
        _reject_symlinks(skill_dir)
        _validate_skill(name, skill_dir)
        skills[name] = skill_dir
    if not skills:
        _fail("No deployable skills found")
    try:
        sync_navigators(source_root, check=True)
    except NavigatorSyncError as error:
        _fail(str(error))
    return instructions, skills


def _relative_path(value: object, *, field: str, name: str) -> Path:
    if not isinstance(value, str) or not value:
        _fail(f"External skill {name} has invalid {field}")
    path = Path(value)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        _fail(f"External skill {name} has unsafe {field}: {value}")
    return path


def _load_external_skill_specs(source_root: Path) -> tuple[ExternalSkillSpec, ...]:
    manifest = source_root / "config" / EXTERNAL_SKILLS_FILENAME
    if not manifest.exists():
        return ()
    if manifest.is_symlink() or not manifest.is_file():
        _fail(f"Invalid external skill manifest: {manifest}")
    try:
        loaded = json.loads(manifest.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        _fail(f"Cannot read external skill manifest {manifest}: {error}")
    if not isinstance(loaded, dict):
        _fail(f"External skill manifest must contain an object: {manifest}")

    specs: list[ExternalSkillSpec] = []
    for name, value in sorted(loaded.items()):
        if not isinstance(name, str) or SKILL_NAME_PATTERN.fullmatch(name) is None:
            _fail(f"Invalid external skill name in {manifest}: {name}")
        if not isinstance(value, dict) or set(value) != {"path", "submodule"}:
            _fail(f"External skill {name} must define path and submodule")
        specs.append(
            ExternalSkillSpec(
                name=name,
                submodule=_relative_path(
                    value["submodule"], field="submodule", name=name
                ),
                path=_relative_path(value["path"], field="path", name=name),
            )
        )
    return tuple(specs)


def _git(
    repository: Path,
    arguments: Sequence[str],
    *,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(
            ["git", "-c", "protocol.file.allow=always", *arguments],
            cwd=repository,
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as error:
        _fail(f"Cannot run Git in {repository}: {error}")
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "unknown Git error"
        _fail(f"Git command failed in {repository}: {detail}")
    return result


def _submodule_configuration(source_root: Path, path: Path) -> tuple[str, str | None]:
    modules_file = source_root / ".gitmodules"
    if modules_file.is_symlink() or not modules_file.is_file():
        _fail(f"External skill submodule is not configured: {path}")
    configured = _git(
        source_root,
        [
            "config",
            "--file",
            str(modules_file),
            "--get-regexp",
            r"^submodule\..*\.path$",
        ],
    ).stdout.splitlines()
    key = next(
        (
            line.split(maxsplit=1)[0]
            for line in configured
            if len(line.split(maxsplit=1)) == 2
            and line.split(maxsplit=1)[1] == path.as_posix()
        ),
        None,
    )
    if key is None:
        _fail(f"External skill submodule is not configured: {path}")
    prefix = key.removesuffix(".path")
    url = _git(
        source_root,
        ["config", "--file", str(modules_file), "--get", f"{prefix}.url"],
    ).stdout.strip()
    if not url:
        _fail(f"External skill submodule has no URL: {path}")
    branch_result = _git(
        source_root,
        ["config", "--file", str(modules_file), "--get", f"{prefix}.branch"],
        check=False,
    )
    branch = branch_result.stdout.strip() if branch_result.returncode == 0 else None
    return url, branch


def _submodule_is_initialized(path: Path) -> bool:
    if not path.is_dir():
        return False
    result = _git(path, ["rev-parse", "--show-toplevel"], check=False)
    return (
        result.returncode == 0
        and Path(result.stdout.strip()).resolve() == path.resolve()
    )


def _require_clean_submodule(path: Path) -> None:
    changes = _git(path, ["status", "--porcelain"]).stdout.strip()
    if changes:
        _fail(f"Refusing to use locally modified external skill submodule: {path}")


def _submodule_revision(path: Path) -> str:
    return _git(path, ["rev-parse", "HEAD"]).stdout.strip()


def _pinned_submodule_revision(source_root: Path, path: Path) -> str:
    result = _git(source_root, ["ls-files", "--stage", "--", path.as_posix()])
    fields = result.stdout.split()
    if (
        len(fields) < 3
        or fields[0] != "160000"
        or not re.fullmatch(r"[0-9a-fA-F]{40,64}", fields[1])
    ):
        _fail(f"External skill path is not a tracked Git submodule: {path}")
    return fields[1]


def _clone_submodule(
    source_root: Path,
    spec: ExternalSkillSpec,
    destination: Path,
    *,
    update: bool,
) -> Path:
    url, branch = _submodule_configuration(source_root, spec.submodule)
    clone_arguments = ["clone", "--quiet"]
    if update and branch:
        clone_arguments.extend(["--branch", branch, "--single-branch"])
    clone_arguments.extend(["--", url, str(destination)])
    _git(source_root, clone_arguments)
    if not update:
        revision = _pinned_submodule_revision(source_root, spec.submodule)
        _git(destination, ["checkout", "--quiet", "--detach", revision])
    return destination


def _external_skill_path(submodule: Path, spec: ExternalSkillSpec) -> Path:
    if submodule.is_symlink():
        _fail(f"Refusing symlinked external skill path: {submodule}")
    skill = submodule
    for part in spec.path.parts:
        skill /= part
        if skill.is_symlink():
            _fail(f"Refusing symlinked external skill path: {skill}")
    resolved_submodule = submodule.resolve()
    resolved_skill = skill.resolve()
    if (
        resolved_skill != resolved_submodule
        and resolved_submodule not in resolved_skill.parents
    ):
        _fail(f"External skill path escapes its submodule: {skill}")
    return skill


@contextmanager
def _external_skill_sources(
    source_root: Path,
    *,
    update: bool,
    dry_run: bool,
) -> Iterator[tuple[dict[str, Path], tuple[str, ...]]]:
    specs = _load_external_skill_specs(source_root)
    if not specs:
        yield {}, ()
        return

    submodules = sorted({spec.submodule for spec in specs})
    pinned_revisions: dict[Path, str] = {}
    current_revisions: dict[Path, str | None] = {}
    for submodule in submodules:
        _submodule_configuration(source_root, submodule)
        pinned_revisions[submodule] = _pinned_submodule_revision(source_root, submodule)
        checked_out = source_root / submodule
        if _submodule_is_initialized(checked_out):
            _require_clean_submodule(checked_out)
            current_revisions[submodule] = _submodule_revision(checked_out)
        else:
            current_revisions[submodule] = None

    with tempfile.TemporaryDirectory(prefix="external-skills-") as temporary_name:
        temporary_root = Path(temporary_name)
        prepared: dict[Path, Path] = {}
        actions: list[str] = []
        if dry_run:
            for spec in specs:
                if spec.submodule in prepared:
                    continue
                checked_out = source_root / spec.submodule
                current_revision = current_revisions[spec.submodule]
                pinned_revision = pinned_revisions[spec.submodule]
                if not update and current_revision == pinned_revision:
                    prepared[spec.submodule] = checked_out
                else:
                    clone_destination = temporary_root / f"submodule-{len(prepared)}"
                    prepared[spec.submodule] = _clone_submodule(
                        source_root,
                        spec,
                        clone_destination,
                        update=update,
                    )
                desired_revision = _submodule_revision(prepared[spec.submodule])
                if current_revision is None:
                    actions.append(f"INITIALIZE external source {spec.submodule}")
                elif current_revision != desired_revision:
                    verb = "UPDATE" if update else "RESET"
                    actions.append(f"{verb} external source {spec.submodule}")
        else:
            paths = [path.as_posix() for path in submodules]
            arguments = ["submodule", "update", "--init"]
            if update:
                arguments.append("--remote")
            arguments.extend(["--checkout", "--", *paths])
            _git(source_root, arguments)
            for submodule in submodules:
                checked_out = source_root / submodule
                if not _submodule_is_initialized(checked_out):
                    _fail(
                        f"Git did not initialize external skill submodule: {submodule}"
                    )
                _require_clean_submodule(checked_out)
                prepared[submodule] = checked_out
                new_revision = _submodule_revision(checked_out)
                old_revision = current_revisions[submodule]
                if old_revision is None:
                    actions.append(f"INITIALIZE external source {submodule}")
                elif old_revision != new_revision:
                    verb = "UPDATE" if update else "RESET"
                    actions.append(f"{verb} external source {submodule}")

        sources = {
            spec.name: _external_skill_path(prepared[spec.submodule], spec)
            for spec in specs
        }
        yield sources, tuple(actions)


def _load_state(path: Path) -> tuple[str | None, dict[str, str]]:
    if not path.exists():
        return None, {}
    if path.is_symlink() or not path.is_file():
        _fail(f"Invalid deployment state path: {path}")
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        _fail(f"Cannot read deployment state {path}: {error}")
    if not isinstance(loaded, dict) or loaded.get("version") != STATE_VERSION:
        _fail(f"Unsupported deployment state in {path}")
    managed = loaded.get("managed_skills")
    if not isinstance(managed, dict) or not all(
        isinstance(name, str) and isinstance(tree_hash, str)
        for name, tree_hash in managed.items()
    ):
        _fail(f"Invalid managed skill state in {path}")
    for name in managed:
        if SKILL_NAME_PATTERN.fullmatch(name) is None:
            _fail(f"Invalid managed skill name in {path}: {name}")
    instructions_hash = loaded.get("instructions_hash")
    if instructions_hash is not None and not isinstance(instructions_hash, str):
        _fail(f"Invalid instruction state in {path}")
    return instructions_hash, dict(managed)


def _atomic_copy_file(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", dir=destination.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(file_descriptor, "wb") as target, source.open("rb") as origin:
            shutil.copyfileobj(origin, target)
            target.flush()
            os.fsync(target.fileno())
        os.chmod(temporary, stat.S_IMODE(source.stat().st_mode))
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def _atomic_write_json(destination: Path, value: object) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", dir=destination.parent, text=True
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as target:
            json.dump(value, target, indent=2, sort_keys=True)
            target.write("\n")
            target.flush()
            os.fsync(target.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def _atomic_replace_tree(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(
        tempfile.mkdtemp(prefix=f".{destination.name}.new.", dir=destination.parent)
    )
    backup = destination.parent / f".{destination.name}.previous"
    shutil.rmtree(temporary)
    shutil.copytree(
        source,
        temporary,
        copy_function=shutil.copy2,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
    )
    try:
        if destination.exists():
            if backup.exists():
                _fail(f"Stale deployment backup requires inspection: {backup}")
            os.replace(destination, backup)
        try:
            os.replace(temporary, destination)
        except OSError:
            if backup.exists() and not destination.exists():
                os.replace(backup, destination)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)


def _resolve_config_home(source_root: Path, config_home: Path) -> Path:
    expanded_config_home = config_home.expanduser()
    if expanded_config_home.is_symlink():
        _fail(f"Refusing symlinked configuration home: {expanded_config_home}")
    resolved_config_home = expanded_config_home.resolve()
    unsafe_targets = {
        Path(resolved_config_home.anchor),
        Path.home().resolve(),
        source_root.resolve(),
    }
    if (
        resolved_config_home in unsafe_targets
        or source_root.resolve() in resolved_config_home.parents
    ):
        _fail(f"Unsafe configuration home target: {resolved_config_home}")
    return resolved_config_home


def _application(name: str) -> Application:
    try:
        return APPLICATIONS[name]
    except KeyError:
        _fail(f"Unsupported application: {name}")


def _skills_destination(config_home: Path, application: str) -> Path:
    directory = config_home
    for part in _application(application).skills.parts:
        directory = directory / part
        if directory.is_symlink():
            _fail(f"Refusing symlinked skills destination: {directory}")
    return directory


def purge_skills(
    source_root: Path,
    config_home: Path,
    *,
    application: str = "codex",
    dry_run: bool = False,
    force: bool = False,
) -> tuple[str, ...]:
    config_home = _resolve_config_home(source_root, config_home)

    state_path = config_home / _application(application).state_filename
    instructions_hash, managed_skills = _load_state(state_path)
    destination_skills = _skills_destination(config_home, application)
    if destination_skills.is_symlink():
        _fail(f"Refusing symlinked skills destination: {destination_skills}")

    removals: list[tuple[str, Path]] = []
    for name, deployed_hash in sorted(managed_skills.items()):
        destination = destination_skills / name
        if destination.is_symlink():
            _fail(f"Invalid skill destination: {destination}")
        if not destination.exists():
            continue
        if not destination.is_dir():
            _fail(f"Invalid skill destination: {destination}")
        _reject_symlinks(destination)
        if _hash_tree(destination) != deployed_hash and not force:
            message = (
                f"Refusing to remove locally modified managed skill {name}; "
                "rerun with --force"
            )
            _fail(message)
        removals.append((name, destination))

    actions = tuple(f"REMOVE managed skill {name}" for name, _ in removals)

    if dry_run:
        return actions

    for _, destination in removals:
        shutil.rmtree(destination)
    if managed_skills:
        _atomic_write_json(
            state_path,
            {
                "instructions_hash": instructions_hash,
                "managed_skills": {},
                "version": STATE_VERSION,
            },
        )
    return actions


def _managed_instruction_hashes(
    config_home: Path,
    application: str,
    previous_instructions_hash: str | None,
) -> set[str]:
    hashes = (
        {previous_instructions_hash}
        if previous_instructions_hash is not None
        else set()
    )
    app_spec = _application(application)
    for other_name, other_spec in APPLICATIONS.items():
        if (
            other_name == application
            or other_spec.instructions != app_spec.instructions
            or other_spec.state_filename == app_spec.state_filename
        ):
            continue
        other_state = config_home / other_spec.state_filename
        if other_state.is_file() and not other_state.is_symlink():
            other_hash, _ = _load_state(other_state)
            if other_hash is not None:
                hashes.add(other_hash)
    return hashes


def _deploy_validated(
    source_root: Path,
    config_home: Path,
    instructions: Path,
    source_skills: Mapping[str, Path],
    *,
    application: str = "codex",
    dry_run: bool = False,
    force: bool = False,
) -> tuple[str, ...]:
    app_spec = _application(application)
    state_path = config_home / app_spec.state_filename
    previous_instructions_hash, previous_hashes = _load_state(state_path)
    managed_instruction_hashes = _managed_instruction_hashes(
        config_home, application, previous_instructions_hash
    )
    destination_skills = _skills_destination(config_home, application)
    if destination_skills.is_symlink():
        _fail(f"Refusing symlinked skills destination: {destination_skills}")
    source_hashes = {
        name: _hash_tree(skill_dir) for name, skill_dir in source_skills.items()
    }
    source_instructions_hash = _hash_file(instructions)
    actions: list[str] = []

    instruction_name = app_spec.instructions
    destination_instructions = config_home / instruction_name
    if destination_instructions.is_symlink():
        _fail(f"Invalid global instruction destination: {destination_instructions}")
    if not destination_instructions.exists():
        actions.append(f"CREATE global {instruction_name}")
    elif not destination_instructions.is_file():
        _fail(f"Invalid global instruction destination: {destination_instructions}")
    elif not managed_instruction_hashes and source_instructions_hash == _hash_file(
        destination_instructions
    ):
        actions.append(f"ADOPT identical global {instruction_name}")
    elif source_instructions_hash != _hash_file(destination_instructions):
        destination_instructions_hash = _hash_file(destination_instructions)
        if not managed_instruction_hashes and not force:
            _fail(
                f"Refusing to overwrite unowned {instruction_name}; rerun with --force"
            )
        if (
            destination_instructions_hash not in managed_instruction_hashes
            and not force
        ):
            _fail(
                f"Refusing to overwrite locally modified {instruction_name}; "
                "rerun with --force"
            )
        actions.append(f"UPDATE global {instruction_name}")

    legacy_removals: list[Path] = []
    for legacy_name in app_spec.legacy_instructions:
        legacy_path = config_home / legacy_name
        if not legacy_path.exists() and not legacy_path.is_symlink():
            continue
        if legacy_path.is_symlink() or not legacy_path.is_file():
            actions.append(f"KEEP non-regular obsolete global {legacy_name}")
            continue
        matches_previous = (
            previous_instructions_hash is not None
            and _hash_file(legacy_path) == previous_instructions_hash
        )
        if matches_previous or force:
            actions.append(f"REMOVE obsolete global {legacy_name}")
            legacy_removals.append(legacy_path)
        else:
            actions.append(
                f"KEEP unowned or locally modified obsolete global {legacy_name} "
                "(rerun with --force to remove)"
            )

    for name, source_hash in source_hashes.items():
        destination = destination_skills / name
        if destination.is_symlink():
            _fail(f"Invalid skill destination: {destination}")
        if not destination.exists():
            actions.append(f"INSTALL skill {name}")
            continue
        if not destination.is_dir():
            _fail(f"Invalid skill destination: {destination}")
        _reject_symlinks(destination)
        destination_hash = _hash_tree(destination)
        if destination_hash == source_hash:
            if name not in previous_hashes:
                actions.append(f"ADOPT identical skill {name}")
            continue
        previous_hash = previous_hashes.get(name)
        if previous_hash is None and not force:
            _fail(f"Refusing to overwrite unowned skill {name}; rerun with --force")
        if (
            previous_hash is not None
            and destination_hash != previous_hash
            and not force
        ):
            message = (
                f"Refusing to overwrite locally modified skill {name}; "
                "rerun with --force"
            )
            _fail(message)
        actions.append(f"UPDATE skill {name}")

    for name, previous_hash in sorted(previous_hashes.items()):
        if name in source_skills:
            continue
        destination = destination_skills / name
        if destination.is_symlink():
            _fail(f"Invalid obsolete skill destination: {destination}")
        if not destination.exists():
            continue
        if not destination.is_dir():
            _fail(f"Invalid obsolete skill destination: {destination}")
        destination_hash = _hash_tree(destination)
        if destination_hash != previous_hash and not force:
            message = (
                f"Refusing to remove locally modified managed skill {name}; "
                "rerun with --force"
            )
            _fail(message)
        actions.append(f"REMOVE managed skill {name}")

    if dry_run:
        return tuple(actions)

    config_home.mkdir(parents=True, exist_ok=True)
    if any(
        action
        in {f"CREATE global {instruction_name}", f"UPDATE global {instruction_name}"}
        for action in actions
    ):
        _atomic_copy_file(instructions, destination_instructions)
    for legacy_path in legacy_removals:
        legacy_path.unlink(missing_ok=True)
    for name, skill_dir in source_skills.items():
        if any(
            action in {f"INSTALL skill {name}", f"UPDATE skill {name}"}
            for action in actions
        ):
            _atomic_replace_tree(skill_dir, destination_skills / name)
    for name in previous_hashes.keys() - source_skills.keys():
        if f"REMOVE managed skill {name}" in actions:
            shutil.rmtree(destination_skills / name)
    desired_state = {
        "instructions_hash": source_instructions_hash,
        "managed_skills": source_hashes,
        "version": STATE_VERSION,
    }
    current_state = (
        json.loads(state_path.read_text(encoding="utf-8"))
        if state_path.is_file()
        else None
    )
    if current_state != desired_state:
        _atomic_write_json(state_path, desired_state)
    return tuple(actions)


def _configure_compaction_hook(
    skill: Path | None, config_home: Path, *, application: str, dry_run: bool
) -> tuple[str, ...]:
    if skill is None or not (skill / "scripts/compaction.py").is_file():
        return ()
    arguments = [
        sys.executable,
        "-B",
        str(skill / "scripts/compaction.py"),
        "configure",
        "--application",
        application,
        "--config-home",
        str(config_home),
        "--recovery-script",
        str(config_home / "skills/work-system/scripts/compaction.py"),
    ]
    if dry_run:
        arguments.append("--dry-run")
    try:
        result = subprocess.run(
            arguments, capture_output=True, text=True, timeout=20, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        _fail(f"Cannot configure compaction recovery: {error}")
    if result.returncode:
        _fail(f"Cannot configure compaction recovery: {result.stderr.strip()}")
    target = config_home / ("hooks.json" if application == "codex" else "settings.json")
    if dry_run:
        proposed = json.loads(result.stdout)
        if target.is_file() and json.loads(target.read_text()) == proposed:
            return ()
    return (f"CONFIGURE {application.title()} compaction hook",)


def _default_work_system_settings_path() -> Path:
    explicit = os.environ.get("WORK_SYSTEM_SETTINGS")
    if explicit:
        return Path(explicit).expanduser()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    return base / "work-system" / "settings.json"


def _resolve_settings_destination(source_root: Path, raw_target: Path) -> Path:
    absolute = raw_target if raw_target.is_absolute() else (Path.cwd() / raw_target)
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current = current / part
        if current.is_symlink():
            _fail(f"Refusing symlinked work-system settings path: {current}")
    resolved = absolute.resolve()
    resolved_source = source_root.resolve()
    if resolved == resolved_source or resolved_source in resolved.parents:
        _fail(f"Refusing work-system settings path inside source checkout: {resolved}")
    return resolved


def _read_and_validate_settings_template(
    template: Path, work_system_skill: Path | None
) -> bytes:
    if template.is_symlink() or not template.is_file():
        _fail(f"Invalid work-system settings template: {template}")
    if (
        work_system_skill is None
        or not (work_system_skill / "scripts/settings.py").is_file()
    ):
        _fail(
            "Cannot validate work-system settings template without "
            "work-system/scripts/settings.py"
        )
    try:
        raw_bytes = template.read_bytes()
    except OSError as error:
        _fail(f"Cannot read work-system settings template {template}: {error}")
    script = (
        "import json, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "import settings\n"
        "raw = json.loads(sys.stdin.buffer.read().decode('utf-8'))\n"
        "if not isinstance(raw, dict):\n"
        "    raise SystemExit('Work-system settings template must be a JSON object')\n"
        "settings.validate_user_document(raw, sys.argv[2])\n"
    )
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-c",
                script,
                str(work_system_skill / "scripts"),
                str(template),
            ],
            input=raw_bytes,
            capture_output=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        _fail(f"Cannot validate work-system settings template: {error}")
    if result.returncode:
        detail = (
            result.stderr.decode("utf-8", errors="replace").strip()
            or result.stdout.decode("utf-8", errors="replace").strip()
            or "validation failed"
        )
        _fail(f"Invalid work-system settings template {template}: {detail}")
    return raw_bytes


@contextmanager
def _locked_settings_destination(destination: Path) -> Iterator[None]:
    import fcntl

    lock_path = destination.parent / f".{destination.name}.lock"
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def _verify_settings_dir_fd(source_root: Path, raw_target: Path, dir_fd: int) -> Path:
    verified = _resolve_settings_destination(source_root, raw_target)
    fd_stat = os.fstat(dir_fd)
    path_stat = os.stat(verified.parent)
    if (fd_stat.st_dev, fd_stat.st_ino) != (path_stat.st_dev, path_stat.st_ino):
        _fail(f"Work-system settings directory changed during seed: {verified}")
    return verified


def _atomic_create_if_absent(
    source_root: Path, raw_target: Path, content: bytes
) -> Path | None:
    destination = _resolve_settings_destination(source_root, raw_target)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination = _resolve_settings_destination(source_root, raw_target)
    with _locked_settings_destination(destination):
        destination = _resolve_settings_destination(source_root, raw_target)
        dir_flags = (
            os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
        )
        dir_fd = os.open(destination.parent, dir_flags)
        try:
            verified = _verify_settings_dir_fd(source_root, raw_target, dir_fd)
            if verified.exists():
                if not verified.is_file():
                    _fail(f"Invalid work-system settings destination: {verified}")
                return None
            temp_name = f".{verified.name}.{os.getpid()}.{os.urandom(6).hex()}.tmp"
            temp_flags = (
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
            )
            temp_fd = os.open(temp_name, temp_flags, 0o600, dir_fd=dir_fd)
            try:
                with os.fdopen(temp_fd, "wb") as target:
                    target.write(content)
                    target.flush()
                    os.fsync(target.fileno())
                verified = _verify_settings_dir_fd(source_root, raw_target, dir_fd)
                try:
                    os.link(
                        temp_name,
                        verified.name,
                        src_dir_fd=dir_fd,
                        dst_dir_fd=dir_fd,
                    )
                except FileExistsError:
                    return None
                return verified
            finally:
                with suppress(FileNotFoundError):
                    os.unlink(temp_name, dir_fd=dir_fd)
        finally:
            os.close(dir_fd)


def _plan_work_system_settings_seed(
    source_root: Path,
    work_system_skill: Path | None,
) -> tuple[Path, Path, bytes] | None:
    template = source_root / "config" / SETTINGS_TEMPLATE_FILENAME
    if not template.exists() and not template.is_symlink():
        return None
    if not {os.open, os.link, os.unlink}.issubset(os.supports_dir_fd):
        _fail("Work-system settings seeding requires directory-descriptor support.")
    content = _read_and_validate_settings_template(template, work_system_skill)
    raw_target = _default_work_system_settings_path()
    target = _resolve_settings_destination(source_root, raw_target)
    if target.exists():
        if not target.is_file():
            _fail(f"Invalid work-system settings destination: {target}")
        return None
    return raw_target, target, content


def deploy(
    source_root: Path,
    config_home: Path,
    *,
    application: str = "codex",
    dry_run: bool = False,
    force: bool = False,
    update_external_skills: bool = False,
) -> tuple[str, ...]:
    return deploy_targets(
        source_root,
        [(application, config_home)],
        dry_run=dry_run,
        force=force,
        update_external_skills=update_external_skills,
    )


def deploy_targets(
    source_root: Path,
    targets: Sequence[tuple[str, Path]],
    *,
    dry_run: bool = False,
    force: bool = False,
    update_external_skills: bool = False,
) -> tuple[str, ...]:
    source_root = source_root.resolve()
    resolved = [(app, _resolve_config_home(source_root, home)) for app, home in targets]
    with _external_skill_sources(
        source_root,
        update=update_external_skills,
        dry_run=dry_run,
    ) as (external_skills, external_actions):
        instructions, source_skills = _validate_sources(source_root, external_skills)
        actions = list(external_actions)
        hooks: list[tuple[str, Path]] = []
        for app, home in resolved:
            hook_actions = (
                _configure_compaction_hook(
                    source_skills.get("work-system"),
                    home,
                    application=app,
                    dry_run=True,
                )
                if app in {"codex", "claude"}
                else ()
            )
            changes = _deploy_validated(
                source_root,
                home,
                instructions,
                source_skills,
                application=app,
                dry_run=True,
                force=force,
            )
            prefix = f"{app}: " if len(resolved) > 1 else ""
            actions.extend(prefix + action for action in (*changes, *hook_actions))
            if hook_actions:
                hooks.append((app, home))
        planned_seed = _plan_work_system_settings_seed(
            source_root, source_skills.get("work-system")
        )
        if dry_run:
            if planned_seed is not None:
                actions.append(f"SEED work-system settings {planned_seed[1]}")
            return tuple(actions)
        for app, home in resolved:
            _deploy_validated(
                source_root,
                home,
                instructions,
                source_skills,
                application=app,
                force=force,
            )
        for app, home in hooks:
            _configure_compaction_hook(
                source_skills.get("work-system"),
                home,
                application=app,
                dry_run=False,
            )
        if planned_seed is not None:
            raw_target, _, seed_bytes = planned_seed
            created = _atomic_create_if_absent(source_root, raw_target, seed_bytes)
            if created is not None:
                actions.append(f"SEED work-system settings {created}")
        return tuple(actions)


def _parse_args(arguments: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Deploy repository-owned agent instructions and skills, or purge only "
            "the skills."
        )
    )
    parser.add_argument(
        "--application",
        choices=("all", *APPLICATIONS),
        default="all",
        help="Deployment target (default: all supported applications).",
    )
    parser.add_argument(
        "--gemini-home",
        type=Path,
        default=Path.home() / ".gemini",
        help=(
            "Global Gemini and Antigravity configuration directory "
            "(default: ~/.gemini)."
        ),
    )
    parser.add_argument(
        "--claude-home",
        type=Path,
        default=Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")),
        help=(
            "Claude Code configuration directory "
            "(default: CLAUDE_CONFIG_DIR or ~/.claude)."
        ),
    )
    parser.add_argument(
        "--codex-home",
        type=Path,
        default=Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")),
        help="Codex configuration directory (default: CODEX_HOME or ~/.codex).",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Show changes without writing them."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite conflicting content or remove modified managed skills.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--purge-skills",
        action="store_true",
        help="Remove repository-managed skills without removing global instructions.",
    )
    mode.add_argument(
        "--update-external-skills",
        action="store_true",
        help=(
            "Advance external skill submodules to their tracked branches, deploy "
            "them, and leave the new revisions for commit."
        ),
    )
    return parser.parse_args(arguments)


def main(
    arguments: Sequence[str] | None = None,
    *,
    repository_root: Path | None = None,
) -> int:
    options = _parse_args(sys.argv[1:] if arguments is None else arguments)
    if repository_root is None:
        repository_root = Path(__file__).resolve().parents[1]
    homes = {
        "codex": options.codex_home,
        "claude": options.claude_home,
        "gemini": options.gemini_home,
        "antigravity": options.gemini_home,
    }
    applications = (
        list(APPLICATIONS) if options.application == "all" else [options.application]
    )
    targets = [(app, homes[app]) for app in applications]
    try:
        if options.purge_skills:
            collected: list[str] = []
            for app, home in targets:
                changes = purge_skills(
                    repository_root,
                    home,
                    application=app,
                    dry_run=True,
                    force=options.force,
                )
                prefix = f"{app}: " if len(targets) > 1 else ""
                collected.extend(prefix + change for change in changes)
            if not options.dry_run:
                for app, home in targets:
                    purge_skills(
                        repository_root, home, application=app, force=options.force
                    )
            actions = tuple(collected)
        else:
            actions = deploy_targets(
                repository_root,
                targets,
                dry_run=options.dry_run,
                force=options.force,
                update_external_skills=options.update_external_skills,
            )
    except DeploymentError as error:
        print(f"Deployment failed: {error}", file=sys.stderr)
        return 1
    if not actions:
        message = (
            "No repository-managed skills are installed."
            if options.purge_skills
            else "Selected agent configurations are already current."
        )
        print(message)
        return 0
    prefix = "Would " if options.dry_run else ""
    for action in actions:
        print(f"{prefix}{action}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
