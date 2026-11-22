from __future__ import annotations

import json
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from scripts.deploy import STATE_FILENAME, DeploymentError, deploy, main, purge_skills
from scripts.sync_navigators import sync_navigators

REPO_ROOT = Path(__file__).parents[1]


def write_skill(source_root: Path, name: str, body: str = "initial") -> None:
    skill_dir = source_root / "skills" / name
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        "---\n"
        f"name: {name}\n"
        "description: Use when testing deployment.\n"
        "---\n\n"
        f"{body}\n",
        encoding="utf-8",
    )
    metadata_dir = skill_dir / "agents"
    metadata_dir.mkdir()
    (metadata_dir / "openai.yaml").write_text(
        "interface:\n"
        f'  display_name: "{name.title()}"\n'
        '  short_description: "Deploy test skill metadata"\n'
        f'  default_prompt: "Use ${name} for deployment testing."\n'
        "policy:\n"
        "  allow_implicit_invocation: true\n",
        encoding="utf-8",
    )


def run_git(repository: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "git",
            "-c",
            "protocol.file.allow=always",
            "-c",
            "user.name=Deploy Tests",
            "-c",
            "user.email=deploy-tests@example.com",
            *arguments,
        ],
        cwd=repository,
        check=True,
        capture_output=True,
        text=True,
    )


class DeployTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        temporary_root = Path(self.temporary_directory.name)
        self.source_root = temporary_root / "source"
        self.codex_home = temporary_root / "codex-home"
        (self.source_root / "config").mkdir(parents=True)
        (self.source_root / "config" / "global-agents.md").write_text(
            "global instructions\n",
            encoding="utf-8",
        )
        write_skill(self.source_root, "alpha")
        write_skill(self.source_root, "beta")

    def test_antigravity_deployment_uses_native_global_paths(self) -> None:
        self.add_work_system()
        home = self.codex_home.with_name("gemini-home")
        with redirect_stdout(StringIO()):
            result = main(
                ["--application", "antigravity", "--gemini-home", str(home)],
                repository_root=self.source_root,
            )
        self.assertEqual(result, 0)
        self.assertEqual((home / "GEMINI.md").read_text(), "global instructions\n")
        self.assertFalse((home / "AGENTS.md").exists())
        self.assertTrue((home / "config/skills/work-system/SKILL.md").is_file())
        self.assertFalse((home / "hooks.json").exists())
        self.assertFalse((home / "settings.json").exists())
        with redirect_stdout(StringIO()):
            self.assertEqual(
                main(
                    [
                        "--application",
                        "antigravity",
                        "--gemini-home",
                        str(home),
                        "--purge-skills",
                    ],
                    repository_root=self.source_root,
                ),
                0,
            )
        self.assertFalse((home / "config/skills/alpha").exists())
        self.assertTrue((home / "GEMINI.md").is_file())

    def test_antigravity_upgrade_removes_managed_legacy_agents_md_only(self) -> None:
        home = self.codex_home.with_name("gemini-home")
        home.mkdir()
        legacy = home / "AGENTS.md"
        legacy.write_text("global instructions\n", encoding="utf-8")
        from scripts.deploy import _hash_file

        (home / STATE_FILENAME).write_text(
            json.dumps(
                {
                    "instructions_hash": _hash_file(legacy),
                    "managed_skills": {},
                    "version": 1,
                }
            ),
            encoding="utf-8",
        )
        dry_actions = deploy(
            self.source_root, home, application="antigravity", dry_run=True
        )
        self.assertIn("REMOVE obsolete global AGENTS.md", dry_actions)
        self.assertTrue(legacy.exists())

        actions = deploy(self.source_root, home, application="antigravity")
        self.assertIn("CREATE global GEMINI.md", actions)
        self.assertIn("REMOVE obsolete global AGENTS.md", actions)
        self.assertFalse(legacy.exists())
        self.assertEqual((home / "GEMINI.md").read_text(), "global instructions\n")

        legacy.write_text("custom user rules\n", encoding="utf-8")
        (self.source_root / "config" / "global-agents.md").write_text(
            "updated instructions\n", encoding="utf-8"
        )
        actions = deploy(self.source_root, home, application="antigravity")
        self.assertNotIn("REMOVE obsolete global AGENTS.md", actions)
        self.assertIn(
            "KEEP unowned or locally modified obsolete global AGENTS.md "
            "(rerun with --force to remove)",
            actions,
        )
        self.assertEqual(legacy.read_text(), "custom user rules\n")
        self.assertEqual((home / "GEMINI.md").read_text(), "updated instructions\n")

        forced_actions = deploy(
            self.source_root, home, application="antigravity", force=True
        )
        self.assertIn("REMOVE obsolete global AGENTS.md", forced_actions)
        self.assertFalse(legacy.exists())

        unowned_home = self.codex_home.with_name("gemini-unowned-home")
        unowned_home.mkdir()
        unowned_legacy = unowned_home / "AGENTS.md"
        unowned_legacy.write_text("personal legacy rules\n", encoding="utf-8")
        unowned_actions = deploy(
            self.source_root, unowned_home, application="antigravity"
        )
        self.assertIn(
            "KEEP unowned or locally modified obsolete global AGENTS.md "
            "(rerun with --force to remove)",
            unowned_actions,
        )
        self.assertTrue(unowned_legacy.is_file())
        forced_unowned = deploy(
            self.source_root, unowned_home, application="antigravity", force=True
        )
        self.assertIn("REMOVE obsolete global AGENTS.md", forced_unowned)
        self.assertFalse(unowned_legacy.exists())

    def test_shared_gemini_instructions_update_across_gemini_and_antigravity(
        self,
    ) -> None:
        home = self.codex_home.with_name("gemini-home")
        deploy(self.source_root, home, application="gemini")
        deploy(self.source_root, home, application="antigravity")
        (self.source_root / "config" / "global-agents.md").write_text(
            "second revision\n", encoding="utf-8"
        )
        deploy(self.source_root, home, application="antigravity")
        (self.source_root / "config" / "global-agents.md").write_text(
            "third revision\n", encoding="utf-8"
        )
        actions = deploy(self.source_root, home, application="gemini")
        self.assertIn("UPDATE global GEMINI.md", actions)
        self.assertEqual((home / "GEMINI.md").read_text(), "third revision\n")

    def test_deploy_accepts_skills_without_openai_metadata(self) -> None:
        skill_dir = self.source_root / "skills" / "neutral"
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(
            "---\nname: neutral\ndescription: Vendor-neutral skill.\n---\n\nbody\n",
            encoding="utf-8",
        )
        actions = deploy(self.source_root, self.codex_home, application="codex")
        self.assertIn("INSTALL skill neutral", actions)
        self.assertTrue((self.codex_home / "skills/neutral/SKILL.md").is_file())

    def test_antigravity_updates_are_managed_and_dry_run_writes_nothing(self) -> None:
        home = self.codex_home.with_name("gemini-home")
        deploy(self.source_root, home, application="antigravity", dry_run=True)
        self.assertFalse(home.exists())
        deploy(self.source_root, home, application="antigravity")
        self.assertEqual(deploy(self.source_root, home, application="antigravity"), ())
        installed = home / "config/skills/alpha/SKILL.md"
        installed.write_text("local edit")
        with self.assertRaises(DeploymentError):
            deploy(self.source_root, home, application="antigravity")
        self.assertEqual(installed.read_text(), "local edit")

    def all_target_arguments(self) -> list[str]:
        return [
            "--codex-home",
            str(self.codex_home),
            "--claude-home",
            str(self.codex_home.with_name("claude-home")),
            "--gemini-home",
            str(self.codex_home.with_name("gemini-home")),
        ]

    def test_default_deployment_covers_all_native_locations(self) -> None:
        self.add_work_system()
        arguments = self.all_target_arguments()
        with redirect_stdout(StringIO()):
            self.assertEqual(
                main([*arguments, "--dry-run"], repository_root=self.source_root), 0
            )
        self.assertFalse(self.codex_home.exists())
        with redirect_stdout(StringIO()):
            self.assertEqual(main(arguments, repository_root=self.source_root), 0)
        homes = self.codex_home.parent
        for path in (
            "codex-home/AGENTS.md",
            "claude-home/CLAUDE.md",
            "gemini-home/GEMINI.md",
        ):
            self.assertEqual((homes / path).read_text(), "global instructions\n")
        self.assertFalse((homes / "gemini-home/AGENTS.md").exists())
        for path in (
            "codex-home/skills",
            "claude-home/skills",
            "gemini-home/skills",
            "gemini-home/config/skills",
        ):
            self.assertTrue((homes / path / "work-system/SKILL.md").is_file())
        hook = json.loads((homes / "claude-home/settings.json").read_text())
        command = shlex.split(hook["hooks"]["SessionStart"][0]["hooks"][0]["command"])
        self.assertEqual(
            Path(command[1]),
            homes / "claude-home/skills/work-system/scripts/compaction.py",
        )
        with redirect_stdout(StringIO()):
            self.assertEqual(
                main([*arguments, "--purge-skills"], repository_root=self.source_root),
                0,
            )
        for path in (
            "codex-home/skills",
            "claude-home/skills",
            "gemini-home/skills",
            "gemini-home/config/skills",
        ):
            self.assertFalse((homes / path / "alpha").exists())
        self.assertTrue((homes / "gemini-home/GEMINI.md").is_file())

    def test_all_targets_are_checked_before_deployment_writes(self) -> None:
        gemini = self.codex_home.with_name("gemini-home")
        gemini.mkdir()
        (gemini / "GEMINI.md").write_text("personal instructions")
        from contextlib import redirect_stderr

        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            result = main(self.all_target_arguments(), repository_root=self.source_root)
        self.assertEqual(result, 1)
        self.assertFalse(self.codex_home.exists())
        self.assertEqual((gemini / "GEMINI.md").read_text(), "personal instructions")

    def test_gemini_and_antigravity_ownership_are_independent(self) -> None:
        home = self.codex_home.with_name("gemini-home")
        deploy(self.source_root, home, application="antigravity")
        deploy(self.source_root, home, application="gemini")
        purge_skills(self.source_root, home, application="gemini")
        self.assertTrue((home / "config/skills/alpha/SKILL.md").is_file())
        self.assertEqual(deploy(self.source_root, home, application="antigravity"), ())
        self.assertTrue((home / "GEMINI.md").is_file())

    def test_runtime_bytecode_does_not_block_skill_updates(self) -> None:
        deploy(self.source_root, self.codex_home)
        cache = self.codex_home / "skills/alpha/__pycache__"
        cache.mkdir()
        (cache / "module.cpython-310.pyc").write_bytes(b"runtime cache")
        (self.source_root / "skills/alpha/SKILL.md").write_text(
            "---\nname: alpha\ndescription: Test.\n---\nUpdated skill\n"
        )
        actions = deploy(self.source_root, self.codex_home)
        self.assertIn("UPDATE skill alpha", actions)
        self.assertIn(
            "Updated skill", (self.codex_home / "skills/alpha/SKILL.md").read_text()
        )
        self.assertFalse(cache.exists())

    def add_work_system(self) -> None:
        shutil.copytree(
            REPO_ROOT / "skills/work-system",
            self.source_root / "skills/work-system",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        (self.source_root / "scripts").mkdir(exist_ok=True)
        shutil.copy2(
            REPO_ROOT / "scripts/navigator_source.py",
            self.source_root / "scripts/navigator_source.py",
        )

    def test_deploy_configures_and_repairs_hook_in_selected_home(self) -> None:
        self.add_work_system()
        self.codex_home = self.codex_home.with_name("custom codex home")
        self.codex_home.mkdir()
        target = self.codex_home / "hooks.json"
        existing = {
            "hooks": {
                "Stop": [{"hooks": [{"type": "command", "command": "existing-review"}]}]
            }
        }
        target.write_text(json.dumps(existing))
        before = target.read_bytes()
        deploy(self.source_root, self.codex_home, dry_run=True)
        self.assertEqual(target.read_bytes(), before)
        self.assertFalse((self.codex_home / "skills").exists())

        deploy(self.source_root, self.codex_home)
        updated = json.loads(target.read_text())
        self.assertEqual(updated["hooks"]["Stop"], existing["hooks"]["Stop"])
        group = updated["hooks"]["SessionStart"][0]
        self.assertEqual(group["matcher"], "^compact$")
        command = shlex.split(group["hooks"][0]["command"])
        self.assertEqual(
            Path(command[1]),
            self.codex_home / "skills/work-system/scripts/compaction.py",
        )
        self.assertEqual(command[-1], str(self.codex_home))
        self.assertNotIn("bypass_hook_trust", target.read_text())
        self.assertEqual(deploy(self.source_root, self.codex_home), ())
        target.write_text(json.dumps(existing))
        deploy(self.source_root, self.codex_home)
        self.assertIn("SessionStart", json.loads(target.read_text())["hooks"])

    def test_hook_dry_run_leaves_new_home_absent(self) -> None:
        self.add_work_system()
        deploy(self.source_root, self.codex_home, dry_run=True)
        self.assertFalse(self.codex_home.exists())

    def test_invalid_hook_configuration_prevents_deployment(self) -> None:
        self.add_work_system()
        self.codex_home.mkdir()
        target = self.codex_home / "hooks.json"
        target.write_text("{invalid")
        with self.assertRaises(DeploymentError):
            deploy(self.source_root, self.codex_home)
        self.assertEqual(target.read_text(), "{invalid")
        self.assertFalse((self.codex_home / "AGENTS.md").exists())

    def configure_external_unslop(self, body: str = "external initial") -> Path:
        upstream = Path(self.temporary_directory.name) / "pstack"
        upstream.mkdir()
        run_git(upstream, "init", "--initial-branch=main")
        skill = upstream / "skills" / "unslop"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\n"
            "name: unslop\n"
            "description: Remove AI tells from writing.\n"
            "---\n\n"
            f"{body}\n",
            encoding="utf-8",
        )
        run_git(upstream, "add", ".")
        run_git(upstream, "commit", "-m", "Initial external skill")

        (self.source_root / "config" / "external-skills.json").write_text(
            json.dumps(
                {
                    "unslop": {
                        "path": "skills/unslop",
                        "submodule": "external/pstack",
                    }
                }
            ),
            encoding="utf-8",
        )
        run_git(self.source_root, "init", "--initial-branch=main")
        run_git(self.source_root, "add", ".")
        run_git(self.source_root, "commit", "-m", "Initial sources")
        run_git(
            self.source_root,
            "submodule",
            "add",
            "--branch",
            "main",
            str(upstream),
            "external/pstack",
        )
        run_git(self.source_root, "add", ".gitmodules", "external/pstack")
        run_git(self.source_root, "commit", "-m", "Reference external skills")
        return upstream

    def test_dry_run_reports_changes_without_writing(self) -> None:
        actions = deploy(self.source_root, self.codex_home, dry_run=True)

        self.assertIn("CREATE global AGENTS.md", actions)
        self.assertIn("INSTALL skill alpha", actions)
        self.assertIn("INSTALL skill beta", actions)
        self.assertFalse(self.codex_home.exists())

    def test_deploy_installs_instructions_skills_and_state(self) -> None:
        deploy(self.source_root, self.codex_home)

        self.assertEqual(
            (self.codex_home / "AGENTS.md").read_text(encoding="utf-8"),
            "global instructions\n",
        )
        self.assertTrue((self.codex_home / "skills" / "alpha" / "SKILL.md").is_file())
        state = json.loads(
            (self.codex_home / STATE_FILENAME).read_text(encoding="utf-8")
        )
        self.assertEqual(set(state), {"instructions_hash", "managed_skills", "version"})
        self.assertEqual(set(state["managed_skills"]), {"alpha", "beta"})
        self.assertEqual(state["version"], 1)

    def test_redeploy_updates_sources_and_removes_only_managed_skills(self) -> None:
        deploy(self.source_root, self.codex_home)
        unrelated = self.codex_home / "skills" / "unrelated"
        unrelated.mkdir()
        (unrelated / "keep.txt").write_text("keep\n", encoding="utf-8")
        system_skill = self.codex_home / "skills" / ".system" / "built-in"
        system_skill.mkdir(parents=True)
        (system_skill / "keep.txt").write_text("keep\n", encoding="utf-8")

        (self.source_root / "config" / "global-agents.md").write_text(
            "updated instructions\n",
            encoding="utf-8",
        )
        shutil.rmtree(self.source_root / "skills" / "beta")
        (self.source_root / "skills" / "alpha" / "SKILL.md").write_text(
            "---\n"
            "name: alpha\n"
            "description: Use when testing deployment.\n"
            "---\n\n"
            "updated\n",
            encoding="utf-8",
        )

        actions = deploy(self.source_root, self.codex_home)

        self.assertIn("UPDATE global AGENTS.md", actions)
        self.assertIn("UPDATE skill alpha", actions)
        self.assertIn("REMOVE managed skill beta", actions)
        self.assertFalse((self.codex_home / "skills" / "beta").exists())
        self.assertTrue((unrelated / "keep.txt").is_file())
        self.assertTrue((system_skill / "keep.txt").is_file())

    def test_identical_redeploy_is_a_no_op(self) -> None:
        deploy(self.source_root, self.codex_home)

        self.assertEqual(deploy(self.source_root, self.codex_home), ())

    def test_deploy_installs_a_skill_from_a_git_submodule(self) -> None:
        self.configure_external_unslop()

        actions = deploy(self.source_root, self.codex_home)

        self.assertIn("INSTALL skill unslop", actions)
        installed = self.codex_home / "skills" / "unslop" / "SKILL.md"
        self.assertIn("external initial", installed.read_text(encoding="utf-8"))
        state = json.loads(
            (self.codex_home / STATE_FILENAME).read_text(encoding="utf-8")
        )
        self.assertIn("unslop", state["managed_skills"])

    def test_purge_removes_an_installed_external_skill(self) -> None:
        self.configure_external_unslop()
        deploy(self.source_root, self.codex_home)

        actions = purge_skills(self.source_root, self.codex_home)

        self.assertIn("REMOVE managed skill unslop", actions)
        self.assertFalse((self.codex_home / "skills" / "unslop").exists())

    def test_update_external_skills_advances_and_deploys_the_submodule(self) -> None:
        upstream = self.configure_external_unslop()
        deploy(self.source_root, self.codex_home)
        upstream_skill = upstream / "skills" / "unslop" / "SKILL.md"
        upstream_skill.write_text(
            upstream_skill.read_text(encoding="utf-8").replace(
                "external initial", "external updated"
            ),
            encoding="utf-8",
        )
        run_git(upstream, "add", ".")
        run_git(upstream, "commit", "-m", "Update external skill")

        actions = deploy(
            self.source_root,
            self.codex_home,
            update_external_skills=True,
        )

        self.assertIn("UPDATE external source external/pstack", actions)
        self.assertIn("UPDATE skill unslop", actions)
        installed = self.codex_home / "skills" / "unslop" / "SKILL.md"
        self.assertIn("external updated", installed.read_text(encoding="utf-8"))
        self.assertEqual(
            run_git(
                self.source_root / "external" / "pstack", "rev-parse", "HEAD"
            ).stdout,
            run_git(upstream, "rev-parse", "HEAD").stdout,
        )

    def test_external_update_dry_run_does_not_move_the_submodule(self) -> None:
        upstream = self.configure_external_unslop()
        deploy(self.source_root, self.codex_home)
        submodule = self.source_root / "external" / "pstack"
        original_revision = run_git(submodule, "rev-parse", "HEAD").stdout
        upstream_skill = upstream / "skills" / "unslop" / "SKILL.md"
        upstream_skill.write_text(
            upstream_skill.read_text(encoding="utf-8").replace(
                "external initial", "external updated"
            ),
            encoding="utf-8",
        )
        run_git(upstream, "add", ".")
        run_git(upstream, "commit", "-m", "Update external skill")

        actions = deploy(
            self.source_root,
            self.codex_home,
            dry_run=True,
            update_external_skills=True,
        )

        self.assertIn("UPDATE skill unslop", actions)
        self.assertEqual(
            run_git(submodule, "rev-parse", "HEAD").stdout, original_revision
        )
        installed = self.codex_home / "skills" / "unslop" / "SKILL.md"
        self.assertIn("external initial", installed.read_text(encoding="utf-8"))

    def test_normal_dry_run_uses_the_pinned_submodule_revision(self) -> None:
        upstream = self.configure_external_unslop()
        deploy(self.source_root, self.codex_home)
        pinned_revision = run_git(
            self.source_root / "external" / "pstack", "rev-parse", "HEAD"
        ).stdout
        upstream_skill = upstream / "skills" / "unslop" / "SKILL.md"
        upstream_skill.write_text(
            upstream_skill.read_text(encoding="utf-8").replace(
                "external initial", "external updated"
            ),
            encoding="utf-8",
        )
        run_git(upstream, "add", ".")
        run_git(upstream, "commit", "-m", "Update external skill")
        run_git(
            self.source_root,
            "submodule",
            "update",
            "--remote",
            "--checkout",
            "--",
            "external/pstack",
        )

        actions = deploy(self.source_root, self.codex_home, dry_run=True)

        self.assertNotIn("UPDATE skill unslop", actions)
        self.assertEqual(
            run_git(
                self.source_root / "external" / "pstack", "rev-parse", "HEAD"
            ).stdout,
            run_git(upstream, "rev-parse", "HEAD").stdout,
        )
        self.assertNotEqual(
            run_git(upstream, "rev-parse", "HEAD").stdout,
            pinned_revision,
        )

    def test_external_update_reports_a_submodule_only_change(self) -> None:
        upstream = self.configure_external_unslop()
        deploy(self.source_root, self.codex_home)
        (upstream / "unrelated.txt").write_text("updated\n", encoding="utf-8")
        run_git(upstream, "add", ".")
        run_git(upstream, "commit", "-m", "Update unrelated content")

        actions = deploy(
            self.source_root,
            self.codex_home,
            dry_run=True,
            update_external_skills=True,
        )

        self.assertIn("UPDATE external source external/pstack", actions)
        self.assertNotIn("UPDATE skill unslop", actions)

    def test_external_skill_cannot_escape_through_an_ancestor_symlink(self) -> None:
        upstream = self.configure_external_unslop()
        outside = Path(self.temporary_directory.name) / "outside"
        outside_skill = outside / "unslop"
        outside_skill.mkdir(parents=True)
        (outside_skill / "SKILL.md").write_text(
            "---\nname: unslop\ndescription: Escaped test skill.\n---\n\nescaped\n",
            encoding="utf-8",
        )
        (upstream / "escape").symlink_to(outside, target_is_directory=True)
        run_git(upstream, "add", ".")
        run_git(upstream, "commit", "-m", "Add escaping skill path")
        manifest = self.source_root / "config" / "external-skills.json"
        manifest.write_text(
            json.dumps(
                {
                    "unslop": {
                        "path": "escape/unslop",
                        "submodule": "external/pstack",
                    }
                }
            ),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(DeploymentError, "symlinked external skill path"):
            deploy(
                self.source_root,
                self.codex_home,
                dry_run=True,
                update_external_skills=True,
            )

    def test_dry_run_reads_an_uninitialized_submodule_without_initializing_it(
        self,
    ) -> None:
        self.configure_external_unslop()
        run_git(self.source_root, "submodule", "deinit", "--force", "external/pstack")
        submodule_skill = self.source_root / "external" / "pstack" / "skills" / "unslop"
        self.assertFalse(submodule_skill.exists())

        actions = deploy(self.source_root, self.codex_home, dry_run=True)

        self.assertIn("INSTALL skill unslop", actions)
        self.assertFalse(submodule_skill.exists())
        self.assertFalse(self.codex_home.exists())

    def test_purge_removes_only_managed_skills_and_preserves_instructions(
        self,
    ) -> None:
        deploy(self.source_root, self.codex_home)
        instructions = self.codex_home / "AGENTS.md"
        instructions.write_text("locally edited instructions\n", encoding="utf-8")
        unrelated = self.codex_home / "skills" / "unrelated"
        unrelated.mkdir()
        (unrelated / "keep.txt").write_text("keep\n", encoding="utf-8")
        system_skill = self.codex_home / "skills" / ".system" / "built-in"
        system_skill.mkdir(parents=True)
        (system_skill / "keep.txt").write_text("keep\n", encoding="utf-8")

        actions = purge_skills(self.source_root, self.codex_home)

        self.assertEqual(
            actions,
            ("REMOVE managed skill alpha", "REMOVE managed skill beta"),
        )
        self.assertFalse((self.codex_home / "skills" / "alpha").exists())
        self.assertFalse((self.codex_home / "skills" / "beta").exists())
        self.assertTrue((unrelated / "keep.txt").is_file())
        self.assertTrue((system_skill / "keep.txt").is_file())
        self.assertEqual(
            instructions.read_text(encoding="utf-8"), "locally edited instructions\n"
        )
        state = json.loads(
            (self.codex_home / STATE_FILENAME).read_text(encoding="utf-8")
        )
        self.assertEqual(state["managed_skills"], {})
        self.assertIsInstance(state["instructions_hash"], str)

    def test_purge_dry_run_reports_removals_without_writing(self) -> None:
        deploy(self.source_root, self.codex_home)
        state_before = (self.codex_home / STATE_FILENAME).read_text(encoding="utf-8")

        actions = purge_skills(self.source_root, self.codex_home, dry_run=True)

        self.assertEqual(
            actions,
            ("REMOVE managed skill alpha", "REMOVE managed skill beta"),
        )
        self.assertTrue((self.codex_home / "skills" / "alpha").is_dir())
        self.assertTrue((self.codex_home / "skills" / "beta").is_dir())
        self.assertEqual(
            (self.codex_home / STATE_FILENAME).read_text(encoding="utf-8"),
            state_before,
        )

    def test_purge_requires_force_for_a_locally_modified_managed_skill(
        self,
    ) -> None:
        deploy(self.source_root, self.codex_home)
        first_skill = self.codex_home / "skills" / "alpha"
        modified_skill = self.codex_home / "skills" / "beta"
        (modified_skill / "SKILL.md").write_text("locally modified\n", encoding="utf-8")

        with self.assertRaisesRegex(
            DeploymentError, "locally modified managed skill beta"
        ):
            purge_skills(self.source_root, self.codex_home)

        self.assertTrue(first_skill.is_dir())
        self.assertTrue(modified_skill.is_dir())
        actions = purge_skills(self.source_root, self.codex_home, force=True)
        self.assertIn("REMOVE managed skill beta", actions)
        self.assertFalse(first_skill.exists())
        self.assertFalse(modified_skill.exists())

    def test_purge_rejects_the_repository_as_a_codex_home(self) -> None:
        with self.assertRaisesRegex(DeploymentError, "Unsafe configuration home"):
            purge_skills(self.source_root, self.source_root, dry_run=True)

    def test_purge_rejects_symlinked_managed_skill_content(self) -> None:
        deploy(self.source_root, self.codex_home)
        external = Path(self.temporary_directory.name) / "external"
        external.mkdir()
        (self.codex_home / "skills" / "alpha" / "linked").symlink_to(
            external, target_is_directory=True
        )

        with self.assertRaisesRegex(DeploymentError, "symlinked source or target"):
            purge_skills(self.source_root, self.codex_home, force=True)

        self.assertTrue((self.codex_home / "skills" / "alpha").is_dir())
        self.assertTrue((self.codex_home / "skills" / "beta").is_dir())

    def test_invalid_skill_fails_before_writing(self) -> None:
        (self.source_root / "skills" / "alpha" / "SKILL.md").write_text(
            "---\nname: wrong-name\ndescription: Use when invalid.\n---\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(DeploymentError, "must match directory name"):
            deploy(self.source_root, self.codex_home)

        self.assertFalse(self.codex_home.exists())

    def test_corrupted_state_cannot_escape_skills_directory(self) -> None:
        self.codex_home.mkdir()
        (self.codex_home / STATE_FILENAME).write_text(
            json.dumps(
                {
                    "instructions_hash": None,
                    "managed_skills": {"../../outside": "hash"},
                    "version": 1,
                }
            ),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(DeploymentError, "Invalid managed skill name"):
            deploy(self.source_root, self.codex_home, dry_run=True)

    def test_symlinked_destinations_are_rejected(self) -> None:
        external = Path(self.temporary_directory.name) / "external"
        external.mkdir()
        self.codex_home.mkdir()
        (self.codex_home / "skills").symlink_to(external, target_is_directory=True)

        with self.assertRaisesRegex(DeploymentError, "symlinked skills destination"):
            deploy(self.source_root, self.codex_home, dry_run=True)

        (self.codex_home / "skills").unlink()
        (self.codex_home / "AGENTS.md").symlink_to(external / "missing")
        with self.assertRaisesRegex(DeploymentError, "instruction destination"):
            deploy(self.source_root, self.codex_home, dry_run=True)

    def test_unsafe_codex_home_targets_are_rejected(self) -> None:
        for unsafe_target in {
            Path("/"),
            Path.home(),
            self.source_root,
            self.source_root / "nested-codex-home",
        }:
            with (
                self.subTest(target=unsafe_target),
                self.assertRaisesRegex(DeploymentError, "Unsafe configuration home"),
            ):
                deploy(self.source_root, unsafe_target, dry_run=True)

    def test_unowned_skill_collision_requires_force(self) -> None:
        collision = self.codex_home / "skills" / "alpha"
        collision.mkdir(parents=True)
        (collision / "SKILL.md").write_text("unowned\n", encoding="utf-8")

        with self.assertRaisesRegex(DeploymentError, "unowned skill alpha"):
            deploy(self.source_root, self.codex_home)

        self.assertEqual(
            (collision / "SKILL.md").read_text(encoding="utf-8"), "unowned\n"
        )

    def test_unowned_instructions_require_force(self) -> None:
        self.codex_home.mkdir()
        destination = self.codex_home / "AGENTS.md"
        destination.write_text("unowned instructions\n", encoding="utf-8")

        with self.assertRaisesRegex(DeploymentError, "unowned AGENTS.md"):
            deploy(self.source_root, self.codex_home)

        self.assertEqual(
            destination.read_text(encoding="utf-8"), "unowned instructions\n"
        )
        actions = deploy(self.source_root, self.codex_home, force=True)
        self.assertIn("UPDATE global AGENTS.md", actions)

    def test_identical_unowned_instructions_are_adopted(self) -> None:
        self.codex_home.mkdir()
        destination = self.codex_home / "AGENTS.md"
        destination.write_text("global instructions\n", encoding="utf-8")

        actions = deploy(self.source_root, self.codex_home, dry_run=True)

        self.assertIn("ADOPT identical global AGENTS.md", actions)
        self.assertFalse((self.codex_home / STATE_FILENAME).exists())

    def test_locally_modified_managed_skill_requires_force(self) -> None:
        deploy(self.source_root, self.codex_home)
        destination = self.codex_home / "skills" / "alpha" / "SKILL.md"
        destination.write_text("locally modified\n", encoding="utf-8")
        (self.source_root / "skills" / "alpha" / "SKILL.md").write_text(
            "---\n"
            "name: alpha\n"
            "description: Use when testing deployment.\n"
            "---\n\n"
            "source changed\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(DeploymentError, "locally modified skill alpha"):
            deploy(self.source_root, self.codex_home)

        actions = deploy(self.source_root, self.codex_home, force=True)
        self.assertIn("UPDATE skill alpha", actions)
        self.assertIn("source changed", destination.read_text(encoding="utf-8"))

    def test_locally_modified_instructions_require_force(self) -> None:
        deploy(self.source_root, self.codex_home)
        destination = self.codex_home / "AGENTS.md"
        destination.write_text("local instructions\n", encoding="utf-8")
        (self.source_root / "config" / "global-agents.md").write_text(
            "source instructions\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(DeploymentError, "locally modified AGENTS.md"):
            deploy(self.source_root, self.codex_home)

        actions = deploy(self.source_root, self.codex_home, force=True)
        self.assertIn("UPDATE global AGENTS.md", actions)
        self.assertEqual(
            destination.read_text(encoding="utf-8"), "source instructions\n"
        )

    def test_main_deploys_an_isolated_repository_to_an_isolated_home(self) -> None:
        self.configure_external_unslop()
        output = StringIO()

        with redirect_stdout(output):
            return_code = main(
                ["--application", "codex", "--codex-home", str(self.codex_home)],
                repository_root=self.source_root,
            )

        self.assertEqual(return_code, 0, output.getvalue())
        self.assertTrue((self.codex_home / "AGENTS.md").is_file())
        self.assertEqual(
            {
                path.name
                for path in (self.codex_home / "skills").iterdir()
                if path.is_dir()
            },
            {"alpha", "beta", "unslop"},
        )

    def test_deploy_rejects_stale_navigators_before_writing_even_with_force(
        self,
    ) -> None:
        scripts = self.source_root / "scripts"
        scripts.mkdir()
        shutil.copy2(REPO_ROOT / "scripts" / "navigator_source.py", scripts)
        write_skill(self.source_root, "work-system")
        targets = sync_navigators(self.source_root)
        deploy(self.source_root, self.codex_home)
        before = {
            path.relative_to(self.codex_home): path.read_bytes()
            for path in self.codex_home.rglob("*")
            if path.is_file()
        }
        (self.source_root / "config" / "global-agents.md").write_text(
            "new instructions\n"
        )
        targets[0].write_text("stale navigator\n")
        for dry_run in (False, True):
            for force in (False, True):
                with (
                    self.subTest(dry_run=dry_run, force=force),
                    self.assertRaisesRegex(DeploymentError, "sync_navigators.py"),
                ):
                    deploy(
                        self.source_root,
                        self.codex_home,
                        dry_run=dry_run,
                        force=force,
                    )
        self.assertEqual(
            before,
            {
                path.relative_to(self.codex_home): path.read_bytes()
                for path in self.codex_home.rglob("*")
                if path.is_file()
            },
        )
        self.assertEqual(targets[0].read_text(), "stale navigator\n")

    def test_deploy_requires_navigator_source_and_copy_but_purge_does_not(self) -> None:
        write_skill(self.source_root, "note-system")
        with self.assertRaisesRegex(DeploymentError, "navigator source"):
            deploy(self.source_root, self.codex_home)
        self.assertFalse(self.codex_home.exists())
        scripts = self.source_root / "scripts"
        scripts.mkdir()
        shutil.copy2(REPO_ROOT / "scripts" / "navigator_source.py", scripts)
        with self.assertRaisesRegex(DeploymentError, "Missing or stale"):
            deploy(self.source_root, self.codex_home)
        self.assertFalse(self.codex_home.exists())
        sync_navigators(self.source_root)
        deploy(self.source_root, self.codex_home)
        shutil.rmtree(scripts)
        actions = purge_skills(self.source_root, self.codex_home)
        self.assertIn("REMOVE managed skill note-system", actions)

    def test_deploy_seeds_work_system_settings_only_when_missing(self) -> None:
        from unittest.mock import patch

        from scripts.deploy import _atomic_create_if_absent

        self.add_work_system()
        template = self.source_root / "config" / "work-system-settings.json"
        shutil.copy2(REPO_ROOT / "config" / "work-system-settings.json", template)
        settings_dest = self.codex_home.with_name("xdg") / "work-system/settings.json"

        with patch.dict("os.environ", {"WORK_SYSTEM_SETTINGS": str(settings_dest)}):
            dry_actions = deploy(self.source_root, self.codex_home, dry_run=True)
            self.assertIn(f"SEED work-system settings {settings_dest}", dry_actions)
            self.assertFalse(settings_dest.exists())

            actions = deploy(self.source_root, self.codex_home)
            self.assertIn(f"SEED work-system settings {settings_dest}", actions)
            self.assertEqual(settings_dest.read_text(), template.read_text())

            custom = json.dumps({"merge_policy": "when-ready"}) + "\n"
            settings_dest.write_text(custom, encoding="utf-8")
            second = deploy(self.source_root, self.codex_home, force=True)
            self.assertFalse(
                any("SEED work-system settings" in action for action in second)
            )
            self.assertEqual(settings_dest.read_text(), custom)
            self.assertIsNone(
                _atomic_create_if_absent(self.source_root, settings_dest, b"{}\n")
            )
            self.assertEqual(settings_dest.read_text(), custom)

        dangling_link = self.codex_home.with_name("dangling-settings.json")
        dangling_target = self.codex_home.with_name("redirected.json")
        dangling_link.symlink_to(dangling_target)
        with (
            patch.dict("os.environ", {"WORK_SYSTEM_SETTINGS": str(dangling_link)}),
            self.assertRaisesRegex(DeploymentError, "symlinked"),
        ):
            deploy(self.source_root, self.codex_home.with_name("codex-dangling"))
        self.assertFalse(dangling_target.exists())

        symlinked_parent = self.codex_home.with_name("xdg-linked")
        real_parent = self.codex_home.with_name("real-dir")
        real_parent.mkdir()
        (symlinked_parent / "work-system").parent.mkdir(parents=True)
        (symlinked_parent / "work-system").symlink_to(real_parent)
        with (
            patch.dict(
                "os.environ",
                {"XDG_CONFIG_HOME": str(symlinked_parent), "WORK_SYSTEM_SETTINGS": ""},
            ),
            self.assertRaisesRegex(DeploymentError, "symlinked"),
        ):
            deploy(self.source_root, self.codex_home.with_name("codex-parent-link"))

        inside_source = self.source_root / "nested/settings.json"
        with (
            patch.dict("os.environ", {"WORK_SYSTEM_SETTINGS": str(inside_source)}),
            self.assertRaisesRegex(DeploymentError, "inside source checkout"),
        ):
            deploy(self.source_root, self.codex_home.with_name("codex-inside"))

        fresh_home = self.codex_home.with_name("codex-invalid-template")
        fresh_settings = self.codex_home.with_name("fresh-settings.json")
        template.write_text(json.dumps({"merge_policy": "invalid"}), encoding="utf-8")
        with (
            patch.dict("os.environ", {"WORK_SYSTEM_SETTINGS": str(fresh_settings)}),
            self.assertRaisesRegex(DeploymentError, "Invalid work-system settings"),
        ):
            deploy(self.source_root, fresh_home)
        self.assertFalse(fresh_home.exists())
        self.assertFalse(fresh_settings.exists())

        shutil.copy2(REPO_ROOT / "config" / "work-system-settings.json", template)
        shutil.rmtree(self.source_root / "skills" / "work-system")
        with (
            patch.dict("os.environ", {"WORK_SYSTEM_SETTINGS": str(fresh_settings)}),
            self.assertRaisesRegex(DeploymentError, "without work-system/scripts"),
        ):
            deploy(self.source_root, fresh_home)
        self.assertFalse(fresh_home.exists())
        self.assertFalse(fresh_settings.exists())

    def test_cli_purges_repository_skills_without_removing_agents_file(self) -> None:
        deploy(self.source_root, self.codex_home)

        result = subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "deploy.py"),
                "--application",
                "codex",
                "--codex-home",
                str(self.codex_home),
                "--purge-skills",
            ],
            cwd=REPO_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("REMOVE managed skill alpha", result.stdout)
        self.assertIn("REMOVE managed skill beta", result.stdout)
        self.assertTrue((self.codex_home / "AGENTS.md").is_file())
        self.assertFalse((self.codex_home / "skills" / "alpha").exists())
        self.assertFalse((self.codex_home / "skills" / "beta").exists())


if __name__ == "__main__":
    unittest.main()
