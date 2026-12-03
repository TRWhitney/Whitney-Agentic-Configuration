#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
from pathlib import Path

# Keep standalone installation working with Python's isolated mode.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import navigation as core
import project
import sessions
import settings as user_settings

DELIVERY_EXTRA_REASONS: frozenset[str] = frozenset(
    {"council", "pr-watch", "mechanical-cleanup"}
)
DELIVERY_RETURN_SOFT_WARN_AT = 2
DELIVERY_RETURN_STRONG_WARN_AT = 3
DELIVERY_RETURN_BLOCK_AT = 4


def nav_command(*arguments: str) -> str:
    return " ".join(
        shlex.quote(value)
        for value in ("python3", str(Path(__file__).resolve()), *arguments)
    )


def route_command(
    workflow_name: str, state_name: str, destination: str, reason: str
) -> str:
    if state_name == "delivery" and reason == "ticket-delivered":
        return nav_command(
            "move", workflow_name, state_name, destination, "--reason", reason
        )
    return nav_command("move", workflow_name, state_name, destination)


def bind_commands(output: str, conversation: str | None) -> str:
    if conversation is None:
        return output

    def bind(match: re.Match[str]) -> str:
        value = match.group(1)
        parts = shlex.split(value)
        if parts and parts[0] == "scripts/navigate.py":
            value = nav_command(*parts[1:])
            parts = shlex.split(value)
        if (
            len(parts) > 2
            and parts[1]
            in {str(Path(__file__).resolve()), str(Path(core.__file__).resolve())}
            and parts[2] not in {"provider", "settings"}
            and "--conversation" not in parts
        ):
            value += " --conversation " + shlex.quote(conversation)
        return f"`{value}`"

    return re.sub(r"`((?:python3 |scripts/navigate.py )[^`\n]+)`", bind, output)


def substates_for(
    workflow: dict[str, object], state: str
) -> list[core.ProcedureAccess]:
    configured = core.mapping(
        core.state_for(workflow, state).get("substates", {}), "substates"
    )
    return [
        core.parse_access(name, {"status": "allowed", **core.mapping(raw, name)})
        for name, raw in configured.items()
    ]


def substate_for(
    workflow: dict[str, object], state: str, name: str
) -> core.ProcedureAccess:
    for access in substates_for(workflow, state):
        if access.name == name:
            return access
    raise core.NavigationError(f"Substate {name} is unavailable in {state}.")


def render_substate(
    provider: project.Provider,
    workflow: dict[str, object],
    state: str,
    name: str,
    effective: user_settings.EffectiveSettings,
) -> str:
    access = substate_for(workflow, state, name)
    sections = [
        provider.resource("substates", name)
        or core.read_markdown(core.REFERENCES_ROOT / "substates" / f"{name}.md", name)
    ]
    if name == "pr-watch":
        sections.append(user_settings.render_merge_policy(effective))
    related = core.render_related_procedures(
        core.text(workflow["name"], "workflow"),
        state,
        core.procedures_for(workflow, state),
        access,
    )
    if related:
        sections.append(related)
    for format_access in access.formats:
        sections.append(
            provider.resource("formats", format_access.name)
            or core.read_markdown(
                core.FORMATS_ROOT / f"{format_access.name}.md", format_access.name
            )
        )
    if name == "wayfinding":
        command = nav_command(
            "reply",
            "--decided",
            "<n>",
            "--ready",
            "<n>",
            "--unspecified",
            "<topics or none>",
            "--body",
            "<facts and recommendation>",
            "--question",
            "<next decision question>",
        )
        sections.append(
            f"Build the final reply with `{command}`. Send its output unchanged."
        )
    sections.append(f"Leave this substate with `{nav_command('substate', 'leave')}`.")
    return "\n\n".join(sections)


def render_reply(
    decided: int,
    ready: int,
    unspecified: str,
    body: str,
    question: str | None,
    blocked_by: str | None,
    recap: bool = False,
) -> str:
    if decided < 0 or ready < 0:
        raise core.NavigationError("Decision counts cannot be negative.")
    if recap:
        if question is not None or blocked_by is not None:
            raise core.NavigationError("A recap uses its body without a next question.")
        ending = ""
    elif ready:
        if not question or blocked_by:
            raise core.NavigationError("Ask the next ready question with --question.")
        ending = question.strip()
    else:
        if not blocked_by or question:
            raise core.NavigationError(
                "Use --blocked-by when no question is ready, "
                "or leave finished wayfinding."
            )
        ending = blocked_by.strip()
    topics = unspecified.strip()
    discussion = body.strip()
    if not topics or not discussion or (not recap and not ending):
        raise core.NavigationError("Reply fields cannot be blank.")
    result = (
        f"Planning: {decided} decided, {ready} ready, unspecified: {topics}\n\n"
        f"{discussion}"
    )
    return result + f"\n\n{ending}" if ending else result


def procedure_guidance(provider: project.Provider, name: str) -> str:
    return provider.resource("procedures", name) or core.read_markdown(
        core.PROCEDURES_ROOT / f"{name}.md", name
    )


def provider_command(workflow: str, state: str) -> str:
    arguments = ["python3", str(Path(__file__).resolve()), "provider", workflow, state]
    return " ".join(shlex.quote(value) for value in arguments) + " <provider>"


REPORTING_STATES = frozenset(
    {("question", "answer"), ("subagent-implementation", "subagent-handoff")}
)


def render_project_context(*, include_guidance: bool = True) -> str:
    record = project.project_record()
    status = "Project record" if record.is_file() else "Project record not present"
    if not include_guidance:
        return f"{status}: `{record}`"
    guidance = core.read_markdown(
        core.REFERENCES_ROOT / "project-agreements.md", "project agreements"
    )
    return f"{guidance}\n\n{status}: `{record}`"


def render_state(
    provider: project.Provider,
    settings: Path,
    project_data: dict[str, object] | None,
    name: str,
    workflow: dict[str, object],
    state_name: str,
    *,
    include_record: bool,
    session: sessions.Session | None = None,
    conversation: str | None = None,
) -> str:
    state = core.state_for(workflow, state_name)
    procedures = core.procedures_for(workflow, state_name)
    effective = user_settings.load_effective(settings, project_data=project_data)
    include_project_guidance = (
        include_record and (name, state_name) not in REPORTING_STATES
    )
    sections = [
        core.read_markdown(core.STATES_ROOT / f"{state_name}.md", state_name),
        render_project_context(include_guidance=include_project_guidance),
    ]
    primary_routing = user_settings.render_primary_routing(effective, name)
    if primary_routing is not None:
        sections.append(primary_routing)
    sections.append("## Procedures")
    for procedure in procedures:
        sections.append(f"- `{procedure.name}` ({procedure.status}): {procedure.cue}")
        if procedure.status != "required":
            command = core.procedure_command(name, state_name, procedure.name)
            sections.append(f"  Load with `{command}`")
    formats = core.render_formats(
        name, state_name, core.formats_for_state(workflow, state_name), None
    )
    if formats:
        sections.append(formats)
    required = [item for item in procedures if item.status == "required"]
    if required:
        sections.append("## Required procedure guidance")
        for item in required:
            sections.append(procedure_guidance(provider, item.name))
            if item.name == "publish":
                sections.append(user_settings.render_merge_policy(effective))
            subagent_routing = user_settings.render_subagent_routing(
                effective, item.name
            )
            if subagent_routing is not None:
                sections.append(subagent_routing)
            formats = core.render_formats(name, state_name, item.formats, item.name)
            if formats:
                sections.append(formats)
    if provider.applies(name):
        if include_record:
            sections.extend(("## Project settings", f"`{settings}`"))
            record = provider.resource("records", name)
            if record:
                sections.extend(("## Workflow record", record))
        else:
            sections.append(f"Project settings: `{settings}`")
    sections.append(f"Tracker: `{provider.directory.name}`")
    substates = substates_for(workflow, state_name)
    if substates:
        sections.append("## Optional substates")
        for substate in substates:
            sections.append(
                f"- `{substate.name}`: {substate.cue}\n"
                f"  Enter with `{nav_command('substate', 'enter', substate.name)}`"
            )
    if session:
        if state_name == "delivery" and session.delivery_returns > 0:
            if session.delivery_returns < DELIVERY_RETURN_SOFT_WARN_AT:
                sections.append(
                    "Review pass: bounded correction review (1 return from delivery "
                    "already used; keep review bounded to the correction changes and "
                    "avoid starting another loop for non-substantive findings, or "
                    "proceed to commit after validation if this return was "
                    "mechanical cleanup after a completed correction review)."
                )
            elif session.delivery_returns < DELIVERY_RETURN_STRONG_WARN_AT:
                sections.append(
                    "Review pass: bounded correction review "
                    f"({session.delivery_returns} returns from delivery already used; "
                    "keep review bounded to the correction changes and evaluate "
                    "whether remaining findings are real defects or pedantic changes, "
                    "or proceed to commit after validation if this return was "
                    "mechanical cleanup)."
                )
            else:
                sections.append(
                    f"Review pass: {session.delivery_returns} returns from delivery "
                    "already used. Proceed to commit after validation without "
                    "another correction review if this return was mechanical "
                    "cleanup; otherwise run a final bounded correction review over "
                    "the correction changes and stop and ask the user if a "
                    "substantive blocker remains (another review return from "
                    "delivery will be blocked without explicit user authorization)."
                )
        if session.record:
            sections.append(f"Read the work record before continuing: {session.record}")
        if session.substate:
            sections.append(
                render_substate(
                    provider,
                    workflow,
                    state_name,
                    session.substate,
                    effective,
                )
            )
    resume = (
        core.resume_command(name, state_name)
        if session is None
        else nav_command("resume")
    )
    sections.extend(
        (
            "## Resume",
            f"Continue this state with `{resume}`",
            core.render_routes(name, state_name, state, command_builder=route_command),
        )
    )
    return bind_commands("\n\n".join(sections), conversation)


def render_procedure(
    provider: project.Provider,
    workflow: dict[str, object],
    state: str,
    name: str,
    settings: Path,
    project_data: dict[str, object] | None,
) -> str:
    workflow_name = core.text(workflow["name"], "workflow name")
    access = core.procedure_for(workflow, state, name)
    effective = user_settings.load_effective(settings, project_data=project_data)
    sections = [
        f"Procedure status: {access.status}",
        procedure_guidance(provider, name),
    ]
    if name == "publish":
        sections.append(user_settings.render_merge_policy(effective))
    subagent_routing = user_settings.render_subagent_routing(effective, name)
    if subagent_routing is not None:
        sections.append(subagent_routing)
    if name == "settings":
        sections.append(user_settings.render_settings_summary(effective))
        sections.append(
            f"Inspect or update settings with `{nav_command('settings', 'show')}` "
            f"(or `{nav_command('settings')} <subcommand> ...`)."
        )
    related = core.render_related_procedures(
        workflow_name, state, core.procedures_for(workflow, state), access
    )
    if related:
        sections.append(related)
    formats = core.render_formats(workflow_name, state, access.formats, name)
    if formats:
        sections.append(formats)
    if name == "tracking":
        sections.append(f"Provider setup: `{provider_command(workflow_name, state)}`")
    return "\n\n".join(sections)


def render_format(
    provider: project.Provider,
    workflow: dict[str, object],
    state: str,
    name: str,
    procedure: str | None,
) -> str:
    formats = (
        core.formats_for_state(workflow, state)
        if procedure is None
        else core.procedure_for(workflow, state, procedure).formats
    )
    if name not in {item.name for item in formats}:
        raise core.NavigationError(
            f"Format {name} is unavailable through {procedure or state}."
        )
    return provider.resource("formats", name) or core.read_markdown(
        core.FORMATS_ROOT / f"{name}.md", name
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Navigate work-system states and procedures."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name in (
        "start",
        "adopt",
        "resume",
        "move",
        "procedure",
        "format",
        "cancel",
        "substate",
        "reply",
        "commit",
        "project",
        "settings",
    ):
        item = commands.add_parser(name)
        if name != "settings":
            item.add_argument("--conversation")
        if name == "settings":
            actions = item.add_subparsers(dest="action", required=True)
            show_cmd = actions.add_parser("show")
            show_cmd.add_argument("--repo-key")

            def add_scope_flags(sub: argparse.ArgumentParser) -> None:
                sub.add_argument("--repo", action="store_true")
                sub.add_argument("--repo-key")

            mp = actions.add_parser("set-merge-policy")
            mp.add_argument("policy")
            add_scope_flags(mp)

            sp = actions.add_parser("set-profile")
            sp.add_argument("slug")
            sp.add_argument("--provider", required=True)
            sp.add_argument("--model", required=True)
            sp.add_argument("--option", action="append", default=[])
            add_scope_flags(sp)

            rp = actions.add_parser("remove-profile")
            rp.add_argument("slug")
            add_scope_flags(rp)

            sr = actions.add_parser("set-route")
            sr.add_argument("slot")
            sr.add_argument("profiles", nargs="+")
            add_scope_flags(sr)

            pm = actions.add_parser("set-primary-mode")
            pm.add_argument("mode")
            add_scope_flags(pm)

            rcf = actions.add_parser("set-review-cross-family")
            rcf.add_argument("enabled", choices=("true", "false"))
            add_scope_flags(rcf)

            spn = actions.add_parser("set-panel")
            spn.add_argument("name")
            spn.add_argument("members", nargs="+")
            chair_group = spn.add_mutually_exclusive_group()
            chair_group.add_argument("--chair")
            chair_group.add_argument("--no-chair", action="store_true")
            add_scope_flags(spn)

            unset_cmd = actions.add_parser("unset")
            unset_cmd.add_argument("key")
            add_scope_flags(unset_cmd)
        elif name == "commit":
            actions = item.add_subparsers(dest="action", required=True)
            add = actions.add_parser("add")
            add.add_argument("revision")
            add.add_argument("--replaces", action="append", default=[])
            listing = actions.add_parser("list")
            remove = actions.add_parser("remove")
            remove.add_argument("commits", nargs="+")
            for action in (add, listing, remove):
                action.add_argument("--conversation", default=argparse.SUPPRESS)
        elif name == "start":
            item.add_argument("workflow")
            item.add_argument("--record")
        elif name == "adopt":
            item.add_argument("workflow")
            item.add_argument("state")
            item.add_argument("--substate")
            item.add_argument("--record")
        elif name == "resume":
            item.add_argument("workflow", nargs="?")
            item.add_argument("state", nargs="?")
        elif name == "reply":
            item.add_argument("--decided", type=int, required=True)
            item.add_argument("--ready", type=int, required=True)
            item.add_argument("--unspecified", required=True)
            item.add_argument("--body", required=True)
            ending = item.add_mutually_exclusive_group(required=True)
            ending.add_argument("--question")
            ending.add_argument("--blocked-by")
            ending.add_argument("--recap", action="store_true")
        elif name == "substate":
            item.add_argument("action", choices=("enter", "leave"))
            item.add_argument("name", nargs="?")
        elif name not in {"cancel", "project"}:
            item.add_argument("workflow")
            item.add_argument("state")
            if name == "move":
                item.add_argument("destination")
                item.add_argument("--reason")
                item.add_argument("--allow-review-return", action="store_true")
            elif name == "procedure":
                item.add_argument("procedure")
            else:
                item.add_argument("format")
                sources = item.add_mutually_exclusive_group()
                sources.add_argument("--procedure")
                sources.add_argument("--substate")
    return parser


def recovery_guidance(provider: project.Provider) -> str:
    records = core.mapping(provider.manifest.get("records", {}), "records")
    paths = dict.fromkeys(
        provider.resource_path(core.text(value, "work-record guidance"))
        for value in records.values()
    )
    sections = [f"Tracker: {provider.directory.name}"]
    sections.extend(f"Work-record guidance: {path}" for path in paths)
    if paths:
        sections.append(
            "Read this guidance to find the work record and explain how it can help "
            "recovery. "
            "Leave the damaged state unchanged."
        )
    return "\n".join(sections)


def git_value(*arguments: str) -> str:
    result = subprocess.run(["git", *arguments], capture_output=True, text=True)
    if result.returncode:
        raise core.NavigationError(result.stderr.strip() or "Git command failed.")
    return result.stdout.strip()


def commit_hash(revision: str) -> str:
    if not revision:
        raise core.NavigationError("Supply a commit revision.")
    return git_value(
        "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"
    )


def run_settings(args: argparse.Namespace) -> str:
    detected_key = user_settings.repository_key()
    explicit_key: str | None = args.repo_key
    if explicit_key is not None and not explicit_key.strip():
        raise core.NavigationError("Repository key cannot be blank.")
    repo_key = explicit_key.strip() if explicit_key is not None else detected_key
    is_foreign = explicit_key is not None and repo_key != detected_key
    action = args.action
    if action == "show":
        legacy_path = None if is_foreign else project.settings_path()
        effective = user_settings.load_effective(legacy_path, repo_key=repo_key)
        return user_settings.render_settings_summary(effective)

    use_repo = bool(args.repo or explicit_key is not None)
    if action == "set-merge-policy":
        updated_path = user_settings.set_merge_policy(
            args.policy, repo=use_repo, repo_key=repo_key
        )
    elif action == "set-profile":
        options = dict(
            user_settings.parse_option_assignment(item) for item in args.option
        )
        updated_path = user_settings.set_profile(
            args.slug,
            provider=args.provider,
            model=args.model,
            options=options,
            repo=use_repo,
            repo_key=repo_key,
        )
    elif action == "remove-profile":
        updated_path = user_settings.remove_profile(
            args.slug, repo=use_repo, repo_key=repo_key
        )
    elif action == "set-route":
        updated_path = user_settings.set_route(
            args.slot, args.profiles, repo=use_repo, repo_key=repo_key
        )
    elif action == "set-primary-mode":
        updated_path = user_settings.set_primary_mode(
            args.mode, repo=use_repo, repo_key=repo_key
        )
    elif action == "set-review-cross-family":
        updated_path = user_settings.set_review_cross_family(
            args.enabled == "true", repo=use_repo, repo_key=repo_key
        )
    elif action == "set-panel":
        updated_path = user_settings.set_panel(
            args.name,
            args.members,
            chair=args.chair,
            clear_chair=args.no_chair,
            repo=use_repo,
            repo_key=repo_key,
        )
    else:
        updated_path = user_settings.unset_setting(
            args.key, repo=use_repo, repo_key=repo_key
        )

    warning: str | None = None
    if is_foreign:
        effective = user_settings.load_effective(None, repo_key=repo_key)
    else:
        try:
            legacy_path = project.settings_path()
            effective = user_settings.load_effective(legacy_path, repo_key=repo_key)
        except core.NavigationError as error:
            effective = user_settings.load_effective(None, repo_key=repo_key)
            warning = f"Warning: could not read legacy project settings ({error})."
    scope = f"repository override ({repo_key})" if use_repo else "user defaults"
    header = f"Updated {scope} in `{updated_path}`."
    if warning is not None:
        header += f"\n{warning}"
    return f"{header}\n\n" + user_settings.render_settings_summary(effective)


def run(arguments: list[str]) -> str:
    if arguments and arguments[0] == "provider":
        command = argparse.ArgumentParser(
            description="Read setup for the requested provider."
        )
        command.add_argument("command")
        command.add_argument("workflow")
        command.add_argument("state")
        command.add_argument("provider")
        args = command.parse_args(arguments)
        workflow = core.load_workflow(args.workflow)
        core.procedure_for(workflow, args.state, "tracking")
        provider = project.load_named(args.provider)
        return f"Settings: `{project.settings_path()}`\n\n" + provider.read(
            core.text(provider.manifest.get("setup"), "provider setup")
        )

    args = build_parser().parse_args(arguments)
    if args.command == "project":
        return render_project_context()
    if args.command == "settings":
        return run_settings(args)
    if args.command == "commit":
        repository = str(Path(git_value("rev-parse", "--git-common-dir")).resolve())
        with sessions.locked_store(args.conversation) as store:
            if args.action == "add":
                commit = commit_hash(args.revision)
                store.update_commits(repository, [commit], args.replaces)
                return f"Recorded commit: {commit}"
            if args.action == "remove":
                store.update_commits(repository, [], args.commits)
                return "Removed recorded commits:\n" + "\n".join(args.commits)
            commits = store.commits(repository)
            return "Commits made in this session for this repository:\n" + (
                "\n".join(commits) if commits else "None."
            )
    provider, settings, project_data = project.selected()
    if args.command == "resume" and bool(args.workflow) != bool(args.state):
        raise core.NavigationError("Supply both workflow and state, or neither.")
    if args.command == "resume" and args.workflow:
        output = render_state(
            provider,
            settings,
            project_data,
            args.workflow,
            provider.workflow(args.workflow),
            args.state,
            include_record=True,
            conversation=args.conversation,
        )
        return bind_commands(
            output + "\n\nNamed-location guidance does not move the saved workflow. "
            f"Restore it with `{nav_command('resume')}`.",
            args.conversation,
        )
    try:
        return run_saved(args, provider, settings, project_data)
    except sessions.ConversationIdError:
        raise
    except (core.NavigationError, OSError) as error:
        if args.command != "resume":
            raise
        raise core.NavigationError(
            f"{error}\n\n{recovery_guidance(provider)}"
        ) from error


def run_saved(
    args: argparse.Namespace,
    provider: project.Provider,
    settings: Path,
    project_data: dict[str, object] | None,
) -> str:
    left_substate: str | None = None
    move_warning: str | None = None
    with sessions.locked_store(args.conversation) as store:
        session = store.load()
        if args.command == "start":
            workflow = provider.workflow(args.workflow)
            if session and session.workflow != args.workflow:
                raise core.NavigationError(
                    "A workflow is active in this conversation. Restore, complete, "
                    "or cancel it before starting another."
                )
            if session is None:
                session = sessions.Session(
                    args.workflow,
                    core.text(workflow["entry-state"], "entry state"),
                )
            if args.record is not None:
                session.record = sessions.record_location(args.record)
        elif args.command == "adopt":
            workflow = provider.workflow(args.workflow)
            core.state_for(workflow, args.state)
            if session is not None:
                raise core.NavigationError(
                    "A workflow is active in this conversation. Restore, complete, "
                    "or cancel it before adopting another."
                )
            if args.substate is not None:
                substate_for(workflow, args.state, args.substate)
            record: str | None = None
            if args.record is not None:
                record = sessions.record_location(args.record)
                if "://" not in record and not Path(record).is_file():
                    raise core.NavigationError(f"Work record not found: {record}")
            elif workflow.get("persistence") == "durable":
                raise core.NavigationError(
                    f"Adopting {args.workflow} requires --record <path-or-url>."
                )
            session = sessions.Session(
                args.workflow,
                args.state,
                substate=args.substate,
                record=record,
            )
        elif args.command in {"procedure", "format", "move"}:
            workflow = provider.workflow(args.workflow)
            if session and (session.workflow, session.state) != (
                args.workflow,
                args.state,
            ):
                raise core.NavigationError(
                    f"The saved state is {session.workflow}.{session.state}. "
                    "Restore it before continuing."
                )
            if args.command == "procedure":
                output = render_procedure(
                    provider,
                    workflow,
                    args.state,
                    args.procedure,
                    settings,
                    project_data,
                )
                resume = (
                    nav_command("resume")
                    if session
                    else core.resume_command(args.workflow, args.state)
                )
                return bind_commands(
                    output + f"\n\nReturn with `{resume}`.", args.conversation
                )
            if args.command == "format":
                if args.substate:
                    access = substate_for(workflow, args.state, args.substate)
                    if args.format not in {item.name for item in access.formats}:
                        raise core.NavigationError(
                            "Format unavailable through this substate."
                        )
                    return provider.resource(
                        "formats", args.format
                    ) or core.read_markdown(
                        core.FORMATS_ROOT / f"{args.format}.md", args.format
                    )
                return render_format(
                    provider, workflow, args.state, args.format, args.procedure
                )
            if session is None:
                session = sessions.Session(args.workflow, args.state)
            if session.substate:
                raise core.NavigationError(
                    "Leave the active substate before moving to another state."
                )
            source = core.state_for(workflow, args.state)
            transitions = core.mapping(source.get("transitions"), "transitions")
            destination = args.destination
            if destination not in transitions.values():
                raise core.NavigationError(
                    f"Cannot move from {args.workflow}.{args.state} to {destination}."
                )
            is_delivery_impl = (
                args.state == "delivery" and destination == "implementation"
            )
            reason = args.reason
            if reason is not None:
                valid_reasons = {
                    key for key, value in transitions.items() if value == destination
                }
                if is_delivery_impl:
                    valid_reasons |= DELIVERY_EXTRA_REASONS
                if reason not in valid_reasons:
                    allowed = ", ".join(sorted(valid_reasons))
                    raise core.NavigationError(
                        f"Invalid reason {reason!r} for {args.workflow}.{args.state} "
                        f"-> {destination}. Valid reasons: {allowed}."
                    )
            is_counted_return = is_delivery_impl and reason in {
                None,
                "implementation-defect",
                "mechanical-cleanup",
            }
            if args.allow_review_return and not is_counted_return:
                raise core.NavigationError(
                    "--allow-review-return applies only when returning from delivery "
                    "to implementation for a review defect or mechanical cleanup."
                )
            if destination == "complete":
                if store.path.exists():
                    store.clear()
                return f"Workflow complete: {session.workflow}"
            next_workflow, next_state = (
                destination.split(".", 1)
                if "." in destination
                else (args.workflow, destination)
            )
            if is_counted_return:
                next_returns = session.delivery_returns + 1
                if (
                    next_returns >= DELIVERY_RETURN_BLOCK_AT
                    and not args.allow_review_return
                ):
                    raise core.NavigationError(
                        f"Refusing review return {next_returns} from delivery to "
                        "implementation. Repeated returns from delivery indicate an "
                        "unbounded review loop. Stop and escalate the remaining "
                        "blocker or tradeoff to the user (or return to planning or "
                        "discovery to narrow requirements). Pass "
                        "--allow-review-return only after the user explicitly "
                        "authorizes another return."
                    )
                session.delivery_returns = next_returns
                if next_returns >= DELIVERY_RETURN_BLOCK_AT:
                    move_warning = (
                        f"Warning: Review return {next_returns} from delivery to "
                        "implementation allowed via --allow-review-return. Keep "
                        "changes tightly scoped to the user-authorized defect."
                    )
                elif reason == "mechanical-cleanup":
                    move_warning = (
                        "Mechanical cleanup return: apply only non-behavioral "
                        "cleanup (formatting, typos, lint, comments, or type "
                        "annotations), re-validate, and commit without another "
                        "correction review."
                    )
                elif next_returns == DELIVERY_RETURN_STRONG_WARN_AT:
                    move_warning = (
                        "Warning: Review return 3 from delivery to implementation. "
                        "Returning from delivery a third time looks like review "
                        "pedantry or a review loop and is a dangerous transition. "
                        "Stop and ask the user before continuing unless this is a "
                        "substantial redesign or real defect, and do not chase "
                        "speculative edge cases. A fourth return from delivery will "
                        "be blocked unless the user explicitly authorizes it."
                    )
                elif next_returns == DELIVERY_RETURN_SOFT_WARN_AT:
                    move_warning = (
                        "Note: Review return 2 from delivery to implementation. "
                        "Evaluate whether the reviews are pushing pedantic or "
                        "speculative changes instead of real defects before "
                        "implementing further edits. Keep changes tightly scoped to "
                        "real defects; a third return from delivery will trigger a "
                        "strong warning to stop and ask the user."
                    )
            elif is_delivery_impl or next_workflow != args.workflow:
                session.delivery_returns = 0
            session.workflow, session.state = next_workflow, next_state
        elif session is None:
            if args.command == "resume":
                return (
                    render_project_context() + "\n\nNo active workflow. "
                    "Use the work-system skill to choose a workflow."
                )
            raise core.NavigationError("No active workflow. Start one first.")
        if args.command == "reply":
            if session.substate != "wayfinding":
                raise core.NavigationError("Reply building requires active wayfinding.")
            substate_for(
                provider.workflow(session.workflow), session.state, "wayfinding"
            )
            return render_reply(
                args.decided,
                args.ready,
                args.unspecified,
                args.body,
                args.question,
                args.blocked_by,
                args.recap,
            )
        if args.command == "cancel":
            store.clear()
            return (
                f"Workflow cancelled: {session.workflow}. Its work record is unchanged."
            )
        workflow = provider.workflow(session.workflow)
        if args.command == "substate":
            if args.action == "enter":
                if not args.name:
                    raise core.NavigationError("Name the substate to enter.")
                substate_for(workflow, session.state, args.name)
                if session.substate and session.substate != args.name:
                    raise core.NavigationError(
                        "Leave the current substate before entering another."
                    )
                session.substate = args.name
            else:
                if args.name or not session.substate:
                    raise core.NavigationError(
                        "Use substate leave with an active substate and no name."
                    )
                left_substate = session.substate
                session.substate = None
        include_record = args.command in {"start", "resume", "adopt"}
        if args.command == "move":
            include_record = session.workflow != args.workflow
        output = render_state(
            provider,
            settings,
            project_data,
            session.workflow,
            workflow,
            session.state,
            include_record=include_record,
            session=session,
            conversation=args.conversation,
        )
        if args.command != "resume":
            store.save(session)
        if move_warning:
            output = f"{move_warning}\n\n{output}"
        if left_substate and session.record:
            output += (
                f"\n\n{left_substate} has ended. Update {session.record} with the "
                "current workflow state and next step."
            )
        return output


def main() -> int:
    try:
        output = run(sys.argv[1:])
        print(
            output.replace(
                str(Path(core.__file__).resolve()), str(Path(__file__).resolve())
            )
        )
    except (core.NavigationError, OSError) as error:
        print(f"Navigation error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
