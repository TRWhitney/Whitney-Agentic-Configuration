from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).parents[1]
WORK_SYSTEM_SCRIPTS = REPO_ROOT / "skills/work-system/scripts"
NAVIGATOR_PATH = WORK_SYSTEM_SCRIPTS / "navigate.py"


class WorkSystemSettingsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.root = Path(self.tempdir.name).resolve()
        self.repo = self.root / "app"
        self.repo.mkdir()
        self.user_settings = self.root / "user-settings.json"
        self.codex_home = self.root / "codex-home"
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        subprocess.run(
            ["git", "config", "user.name", "Test User"], cwd=self.repo, check=True
        )
        subprocess.run(
            ["git", "config", "user.email", "test@example.com"],
            cwd=self.repo,
            check=True,
        )
        (self.repo / "README.txt").write_text("hi\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.repo, check=True)
        subprocess.run(["git", "commit", "-qm", "init"], cwd=self.repo, check=True)

    def _env(self) -> dict[str, str]:
        base = {
            k: v
            for k, v in os.environ.items()
            if k
            not in {
                "T3CODE_THREAD_ID",
                "CODEX_THREAD_ID",
                "CLAUDE_CODE_SESSION_ID",
                "ANTIGRAVITY_CONVERSATION_ID",
                "ANTIGRAVITY_AGENT",
                "WORK_SYSTEM_STATE_DIR",
                "WORK_SYSTEM_SETTINGS",
                "XDG_CONFIG_HOME",
                "CODEX_HOME",
            }
        }
        base["CODEX_HOME"] = str(self.codex_home)
        base["CODEX_THREAD_ID"] = str(uuid.uuid4())
        base["WORK_SYSTEM_SETTINGS"] = str(self.user_settings)
        return base

    def run_nav(
        self,
        *args: str,
        expected_returncode: int = 0,
    ) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            [sys.executable, str(NAVIGATOR_PATH), *args],
            cwd=self.repo,
            env=self._env(),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, expected_returncode, result.stderr)
        return result

    def test_remote_normalization_worktree_and_separate_gitdir_keys(self) -> None:
        sys.path.insert(0, str(WORK_SYSTEM_SCRIPTS))
        try:
            import settings as ws_settings

            self.assertEqual(
                ws_settings.normalize_remote_url("git@github.com:Whitney/MyRepo.git"),
                "github.com/whitney/myrepo",
            )
            self.assertEqual(
                ws_settings.normalize_remote_url(
                    "https://GitHub.com/Whitney/MyRepo.git/"
                ),
                "github.com/whitney/myrepo",
            )
            self.assertEqual(
                ws_settings.normalize_remote_url(
                    "ssh://git@gitlab.com/Org/Sub/Project.git"
                ),
                "gitlab.com/org/sub/project",
            )
            self.assertIsNone(ws_settings.normalize_remote_url("/tmp/bare.git"))
            self.assertIsNone(ws_settings.normalize_remote_url("file:///tmp/bare.git"))
            self.assertIsNone(ws_settings.normalize_remote_url("https://[::1"))

            worktree = self.root / "app-wt"
            subprocess.run(
                ["git", "worktree", "add", "-q", "--detach", str(worktree)],
                cwd=self.repo,
                check=True,
            )
            main_key = ws_settings.repository_key(self.repo)
            wt_key = ws_settings.repository_key(worktree)
            self.assertEqual(main_key, self.repo.as_posix())
            self.assertEqual(wt_key, main_key)

            separate_work = self.root / "separate-work"
            separate_meta = self.root / "custom-git-meta"
            separate_work.mkdir()
            subprocess.run(
                ["git", "init", "-q", f"--separate-git-dir={separate_meta}"],
                cwd=separate_work,
                check=True,
            )
            subprocess.run(
                ["git", "config", "user.name", "Test User"],
                cwd=separate_work,
                check=True,
            )
            subprocess.run(
                ["git", "config", "user.email", "test@example.com"],
                cwd=separate_work,
                check=True,
            )
            (separate_work / "f.txt").write_text("x\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=separate_work, check=True)
            subprocess.run(
                ["git", "commit", "-qm", "init"], cwd=separate_work, check=True
            )
            separate_wt = self.root / "separate-wt"
            subprocess.run(
                ["git", "worktree", "add", "-q", "--detach", str(separate_wt)],
                cwd=separate_work,
                check=True,
            )
            self.assertEqual(
                ws_settings.repository_key(separate_work),
                separate_meta.as_posix(),
            )
            self.assertEqual(
                ws_settings.repository_key(separate_wt),
                separate_meta.as_posix(),
            )
            subprocess.run(
                [
                    "git",
                    "config",
                    "--file",
                    str(separate_meta / "config"),
                    "core.worktree",
                    str(separate_work),
                ],
                cwd=separate_work,
                check=True,
            )
            self.assertEqual(
                ws_settings.repository_key(separate_work),
                separate_work.as_posix(),
            )
            self.assertEqual(
                ws_settings.repository_key(separate_wt),
                separate_work.as_posix(),
            )

            subprocess.run(
                [
                    "git",
                    "remote",
                    "add",
                    "origin",
                    "git@github.com:Whitney/Config-Repo.git",
                ],
                cwd=self.repo,
                check=True,
            )
            self.assertEqual(
                ws_settings.repository_key(self.repo),
                "github.com/whitney/config-repo",
            )
            self.assertEqual(
                ws_settings.repository_key(worktree),
                "github.com/whitney/config-repo",
            )
        finally:
            sys.path.remove(str(WORK_SYSTEM_SCRIPTS))

    def test_cli_settings_crud_precedence_and_null_clearing(self) -> None:
        subprocess.run(
            ["git", "remote", "add", "origin", "https://github.com/Whitney/Ledger.git"],
            cwd=self.repo,
            check=True,
        )

        self.run_nav(
            "settings",
            "set-profile",
            "codex-gpt-6.2-sol-high",
            "--provider",
            "codex",
            "--model",
            "gpt-6.2-sol",
            "--option",
            "reasoningEffort=high",
            "--option",
            "fastMode=false",
        )
        self.run_nav(
            "settings",
            "set-profile",
            "antigravity-gemini-4-neon-high",
            "--provider",
            "antigravity",
            "--model",
            "gemini-4-neon",
            "--option",
            "thought_level=high",
        )
        self.run_nav(
            "settings",
            "set-route",
            "research",
            "codex-gpt-6.2-sol-high",
            "antigravity-gemini-4-neon-high",
        )
        self.run_nav(
            "settings",
            "set-route",
            "review.engineering",
            "codex-gpt-6.2-sol-high",
            "antigravity-gemini-4-neon-high",
        )
        self.run_nav(
            "settings",
            "set-route",
            "primary.novel-work",
            "antigravity-gemini-4-neon-high",
        )
        self.run_nav("settings", "set-merge-policy", "manual")
        self.run_nav("settings", "set-merge-policy", "when-ready", "--repo")
        self.run_nav(
            "settings",
            "set-route",
            "research",
            "antigravity-gemini-4-neon-high",
            "--repo",
        )
        self.run_nav("settings", "set-primary-mode", "advise", "--repo")
        self.run_nav("settings", "set-review-cross-family", "false", "--repo")

        shown = self.run_nav("settings", "show").stdout
        self.assertIn("Detected repository key: `github.com/whitney/ledger`", shown)
        self.assertIn(
            "Merge policy: `when-ready` (repo override (github.com/whitney/ledger):",
            shown,
        )
        self.assertIn("Primary mode: `advise` (repo override", shown)
        self.assertIn("Review prefer cross-family: `false` (repo override", shown)
        self.assertIn("`research` (repo override", shown)
        self.assertIn("`codex-gpt-6.2-sol-high`", shown)
        self.assertIn('"fastMode": false', shown)

        status = subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=self.repo,
            text=True,
        ).strip()
        self.assertEqual(status, "")

        (self.repo / ".git/work-system.json").write_text(
            json.dumps(
                {
                    "tracker": "local",
                    "merge_policy": "manual",
                    "agents": {"primary": {"mode": "off"}},
                }
            ),
            encoding="utf-8",
        )
        legacy_shown = self.run_nav("settings", "show").stdout
        self.assertIn("Merge policy: `manual` (project settings:", legacy_shown)
        self.assertIn("Primary mode: `advise` (repo override", legacy_shown)
        mutated_under_legacy = self.run_nav(
            "settings", "set-merge-policy", "when-ready", "--repo"
        ).stdout
        self.assertIn("Merge policy: `manual` (project settings:", mutated_under_legacy)

        foreign_shown = self.run_nav(
            "settings", "show", "--repo-key", "github.com/other/repo"
        ).stdout
        self.assertNotIn("project settings:", foreign_shown)
        self.assertIn("Merge policy: `manual` (user settings:", foreign_shown)

        (self.repo / ".git/work-system.json").write_text(
            json.dumps({"tracker": "local", "merge_policy": None}),
            encoding="utf-8",
        )
        err = self.run_nav("settings", "show", expected_returncode=2)
        self.assertIn("Invalid merge_policy", err.stderr)
        warned = self.run_nav("settings", "set-merge-policy", "when-ready").stdout
        self.assertIn("Warning: could not read legacy project settings", warned)
        (self.repo / ".git/work-system.json").write_bytes(b"\xff\xfe")
        warned_utf8 = self.run_nav("settings", "set-merge-policy", "when-ready").stdout
        self.assertIn("Warning: could not read legacy project settings", warned_utf8)
        (self.repo / ".git/work-system.json").write_text(
            '{"tracker": "local", "n": ' + ("9" * 5000) + "}",
            encoding="utf-8",
        )
        warned_huge = self.run_nav("settings", "set-merge-policy", "when-ready").stdout
        self.assertIn("Warning: could not read legacy project settings", warned_huge)
        (self.repo / ".git/work-system.json").unlink()
        self.run_nav("settings", "set-merge-policy", "manual")

        self.run_nav(
            "settings",
            "set-merge-policy",
            "when-ready",
            "--repo-key",
            "",
            expected_returncode=2,
        )

        self.run_nav("settings", "unset", "research", "--repo")
        after_clear = self.run_nav("settings", "show").stdout
        self.assertNotIn("- `research`", after_clear)

        self.run_nav("settings", "unset", "repo", "--repo")
        restored = self.run_nav("settings", "show").stdout
        self.assertIn("Merge policy: `manual` (user settings:", restored)
        self.assertIn("Primary mode: `switch` (default)", restored)
        self.assertIn("Review prefer cross-family: `true` (default)", restored)
        self.assertIn("`research` (user settings:", restored)

        before_bytes = self.user_settings.read_bytes()
        err = self.run_nav(
            "settings",
            "remove-profile",
            "codex-gpt-6.2-sol-high",
            expected_returncode=2,
        )
        self.assertIn("Unknown profile 'codex-gpt-6.2-sol-high'", err.stderr)
        self.assertEqual(self.user_settings.read_bytes(), before_bytes)

        self.run_nav("settings", "unset", "research")
        self.run_nav("settings", "unset", "review.engineering")
        self.run_nav("settings", "remove-profile", "codex-gpt-6.2-sol-high")
        final_show = self.run_nav("settings", "show").stdout
        self.assertNotIn("codex-gpt-6.2-sol-high", final_show)

    def test_recursive_repo_override_merges_profile_options_and_panel_chair(
        self,
    ) -> None:
        subprocess.run(
            ["git", "remote", "add", "origin", "https://github.com/Whitney/Ledger.git"],
            cwd=self.repo,
            check=True,
        )
        self.user_settings.write_text(
            json.dumps(
                {
                    "agents": {
                        "profiles": {
                            "sol": {
                                "provider": "codex",
                                "model": "gpt-6.2-sol",
                                "options": {
                                    "reasoningEffort": "high",
                                    "serviceTier": "priority",
                                },
                            },
                            "neon": {
                                "provider": "antigravity",
                                "model": "gemini-4-neon",
                                "options": {"thought_level": "high"},
                            },
                        },
                        "panels": {
                            "council": {"members": ["sol", "neon"], "chair": "sol"}
                        },
                    },
                    "repositories": {
                        "github.com/whitney/ledger": {
                            "agents": {
                                "profiles": {
                                    "sol": {
                                        "options": {
                                            "reasoningEffort": "medium",
                                            "serviceTier": None,
                                        }
                                    }
                                },
                                "panels": {"council": {"chair": "neon"}},
                            }
                        }
                    },
                }
            ),
            encoding="utf-8",
        )
        shown = self.run_nav("settings", "show").stdout
        self.assertIn(
            "`sol` (provider=`codex`, model=`gpt-6.2-sol`, "
            'options={"reasoningEffort": "medium"})',
            shown,
        )
        self.assertNotIn("serviceTier", shown)
        self.assertIn(
            "`council` (repo override (github.com/whitney/ledger):",
            shown,
        )
        self.assertIn("members=[`sol`, `neon`], chair=`neon`", shown)

    def test_validation_rejects_bad_inputs_coarse_aliases_and_non_finite_floats(
        self,
    ) -> None:
        for alias in ("pro", "flash", "flash_lite", "inherit"):
            with self.subTest(alias=alias):
                err = self.run_nav(
                    "settings",
                    "set-profile",
                    f"bad-{alias}",
                    "--provider",
                    "antigravity",
                    "--model",
                    alias,
                    expected_returncode=2,
                )
                self.assertIn("coarse size aliases", err.stderr)

        for non_finite in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(value=non_finite):
                err = self.run_nav(
                    "settings",
                    "set-profile",
                    "bad-float",
                    "--provider",
                    "codex",
                    "--model",
                    "gpt-6.2-sol",
                    "--option",
                    f"temp={non_finite}",
                    expected_returncode=2,
                )
                self.assertIn("finite number", err.stderr)

        bad_docs = [
            ("unknown-top-key", {"bogus": 1}, "Unknown keys"),
            (
                "dangling-panel-chair",
                {
                    "agents": {
                        "profiles": {
                            "sol": {"provider": "codex", "model": "gpt-6.2-sol"},
                            "neon": {
                                "provider": "antigravity",
                                "model": "gemini-4-neon",
                            },
                        },
                        "panels": {
                            "c": {"members": ["sol", "neon"], "chair": "missing"}
                        },
                    }
                },
                "Unknown profile 'missing'",
            ),
            (
                "empty-route-list",
                {"agents": {"subagents": {"research": []}}},
                "non-empty list",
            ),
            (
                "unknown-primary-workflow",
                {
                    "agents": {
                        "profiles": {
                            "sol": {"provider": "codex", "model": "gpt-6.2-sol"}
                        },
                        "primary": {"workflows": {"subagent-implementation": ["sol"]}},
                    }
                },
                "Unknown workflow",
            ),
            (
                "bad-option-type",
                {
                    "agents": {
                        "profiles": {
                            "sol": {
                                "provider": "codex",
                                "model": "gpt-6.2-sol",
                                "options": {"nested": {"a": 1}},
                            }
                        }
                    }
                },
                "Invalid option 'nested'",
            ),
        ]
        for name, doc, expected_error in bad_docs:
            with self.subTest(case=name):
                self.user_settings.write_text(json.dumps(doc), encoding="utf-8")
                err = self.run_nav("settings", "show", expected_returncode=2)
                self.assertIn(expected_error, err.stderr)

    def test_concurrent_updates_and_replace_failure_preserve_settings(self) -> None:
        self.run_nav(
            "settings",
            "set-profile",
            "sol",
            "--provider",
            "codex",
            "--model",
            "gpt-6.2-sol",
        )
        env = self._env()
        p1 = subprocess.Popen(
            [
                sys.executable,
                str(NAVIGATOR_PATH),
                "settings",
                "set-merge-policy",
                "when-ready",
            ],
            cwd=self.repo,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        p2 = subprocess.Popen(
            [
                sys.executable,
                str(NAVIGATOR_PATH),
                "settings",
                "set-route",
                "research",
                "sol",
            ],
            cwd=self.repo,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _, err1 = p1.communicate(timeout=15)
        _, err2 = p2.communicate(timeout=15)
        self.assertEqual(p1.returncode, 0, err1)
        self.assertEqual(p2.returncode, 0, err2)
        saved = json.loads(self.user_settings.read_text(encoding="utf-8"))
        self.assertEqual(saved["merge_policy"], "when-ready")
        self.assertEqual(saved["agents"]["subagents"]["research"], ["sol"])

        original = self.user_settings.read_bytes()
        script = (
            "import sys\n"
            "from unittest.mock import patch\n"
            "sys.path.insert(0, sys.argv[1])\n"
            "import navigate\n"
            "sys.argv = ['navigate.py', 'settings', 'set-merge-policy', 'manual']\n"
            "with patch('os.replace', side_effect=OSError('replace failed')):\n"
            "    raise SystemExit(navigate.main())\n"
        )
        failed = subprocess.run(
            [sys.executable, "-c", script, str(WORK_SYSTEM_SCRIPTS)],
            cwd=self.repo,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(failed.returncode, 2, failed.stderr)
        self.assertEqual(self.user_settings.read_bytes(), original)
        self.assertEqual(list(self.user_settings.parent.glob("*.tmp")), [])

    def test_scoped_routing_rendering_and_global_settings_procedure(self) -> None:
        self.user_settings.write_text(
            json.dumps(
                {"agents": {"subagents": {"review": {"prefer_cross_family": False}}}}
            ),
            encoding="utf-8",
        )
        cross_family_only = self.run_nav("resume", "tweak", "delivery").stdout
        self.assertIn("## Agent routing (review)", cross_family_only)
        self.assertIn("`prefer_cross_family`: `false`", cross_family_only)
        self.assertNotIn("If no listed profile is available, stop", cross_family_only)

        self.user_settings.write_text(
            json.dumps(
                {"agents": {"subagents": {"review": {"prefer_cross_family": True}}}}
            ),
            encoding="utf-8",
        )
        cross_family_true_only = self.run_nav("resume", "tweak", "delivery").stdout
        self.assertIn("## Agent routing (review)", cross_family_true_only)
        self.assertIn("`prefer_cross_family`: `true`", cross_family_true_only)
        self.assertNotIn("first available profile", cross_family_true_only)
        self.assertNotIn(
            "If no listed profile is available, stop", cross_family_true_only
        )

        self.user_settings.write_text(
            json.dumps(
                {
                    "merge_policy": "when-ready",
                    "agents": {
                        "profiles": {
                            "codex-gpt-6.2-sol-high": {
                                "provider": "codex",
                                "model": "gpt-6.2-sol",
                                "options": {"reasoningEffort": "high"},
                            },
                            "antigravity-gemini-4-neon-high": {
                                "provider": "antigravity",
                                "model": "gemini-4-neon",
                                "options": {"thought_level": "high"},
                            },
                        },
                        "subagents": {
                            "research": [
                                "codex-gpt-6.2-sol-high",
                                "antigravity-gemini-4-neon-high",
                            ],
                            "implementation": ["codex-gpt-6.2-sol-high"],
                            "review": {
                                "prefer_cross_family": True,
                                "intent": [
                                    "codex-gpt-6.2-sol-high",
                                    "antigravity-gemini-4-neon-high",
                                ],
                                "engineering": [
                                    "codex-gpt-6.2-sol-high",
                                    "antigravity-gemini-4-neon-high",
                                ],
                            },
                        },
                        "primary": {
                            "mode": "switch",
                            "workflows": {
                                "novel-work": [
                                    "antigravity-gemini-4-neon-high",
                                    "codex-gpt-6.2-sol-high",
                                ]
                            },
                        },
                    },
                }
            ),
            encoding="utf-8",
        )

        novel = self.run_nav("resume", "novel-work", "planning").stdout
        self.assertIn("## Primary agent routing", novel)
        self.assertIn("antigravity-gemini-4-neon-high", novel)
        self.assertIn("Mode: `switch`", novel)
        self.assertNotIn("## Agent routing (research)", novel)

        tweak = self.run_nav("resume", "tweak", "discovery").stdout
        self.assertNotIn("## Primary agent routing", tweak)

        research = self.run_nav(
            "procedure", "novel-work", "planning", "research"
        ).stdout
        self.assertIn("## Agent routing (research)", research)
        self.assertIn("`codex-gpt-6.2-sol-high`", research)
        self.assertIn("`antigravity-gemini-4-neon-high`", research)
        self.assertIn("coarse native size tier", research)

        delegate = self.run_nav(
            "procedure", "novel-work", "implementation", "delegate"
        ).stdout
        self.assertIn("## Agent routing (delegate)", delegate)
        self.assertIn("`implementation`", delegate)

        delivery = self.run_nav("resume", "novel-work", "delivery").stdout
        self.assertIn("## Agent routing (review)", delivery)
        self.assertIn("`prefer_cross_family`: `true`", delivery)
        self.assertIn("`intent`", delivery)
        self.assertIn("`engineering`", delivery)

        self.run_nav("settings", "set-primary-mode", "off")
        novel_off = self.run_nav("resume", "novel-work", "planning").stdout
        self.assertNotIn("## Primary agent routing", novel_off)

        self.assertIn(
            "procedure question discovery settings",
            self.run_nav("resume", "question", "discovery").stdout,
        )
        loaded_settings = self.run_nav(
            "procedure", "question", "discovery", "settings"
        ).stdout
        self.assertIn("Procedure status: triggered", loaded_settings)
        self.assertIn("# Work-system settings", loaded_settings)
        self.assertIn("settings show", loaded_settings)
        self.assertNotIn(
            "`settings`",
            self.run_nav(
                "resume", "subagent-implementation", "subagent-implementation"
            ).stdout,
        )
        self.run_nav(
            "procedure",
            "subagent-implementation",
            "subagent-implementation",
            "settings",
            expected_returncode=2,
        )

    def test_panel_optional_chair_cli_and_council_routing(self) -> None:
        self.run_nav(
            "settings",
            "set-profile",
            "sol",
            "--provider",
            "codex",
            "--model",
            "gpt-6.2-sol",
            "--option",
            "reasoningEffort=high",
        )
        self.run_nav(
            "settings",
            "set-profile",
            "neon",
            "--provider",
            "antigravity",
            "--model",
            "gemini-4-neon",
            "--option",
            "thought_level=high",
        )
        self.run_nav(
            "settings",
            "set-profile",
            "opus",
            "--provider",
            "antigravity",
            "--model",
            "claude-opus-5-5",
            "--option",
            "thought_level=high",
        )

        single = self.run_nav(
            "settings", "set-panel", "default", "sol", expected_returncode=2
        )
        self.assertIn("at least 2", single.stderr)

        created = self.run_nav(
            "settings", "set-panel", "default", "sol", "neon", "opus"
        ).stdout
        self.assertIn("members=[`sol`, `neon`, `opus`]", created)
        self.assertNotIn("chair=", created)

        blocked = self.run_nav(
            "settings", "remove-profile", "opus", expected_returncode=2
        )
        self.assertIn("Unknown profile 'opus'", blocked.stderr)

        council = self.run_nav("procedure", "novel-work", "delivery", "council").stdout
        self.assertIn("Procedure status: triggered", council)
        self.assertIn("## Agent routing (council)", council)
        self.assertIn("`default`", council)
        self.assertIn("`sol`", council)
        self.assertIn("`neon`", council)
        self.assertIn("`opus`", council)
        self.assertIn("at least 2", council)
        self.assertIn("coarse native size tier", council)
        self.assertIn(
            "procedure question discovery council",
            self.run_nav("resume", "question", "discovery").stdout,
        )
        self.assertNotIn(
            "`council`",
            self.run_nav(
                "resume", "subagent-implementation", "subagent-implementation"
            ).stdout,
        )
        self.run_nav(
            "procedure",
            "subagent-implementation",
            "subagent-implementation",
            "council",
            expected_returncode=2,
        )

        self.run_nav(
            "settings",
            "set-profile",
            "chair_only",
            "--provider",
            "codex",
            "--model",
            "gpt-6.2-astra",
        )

        with_chair = self.run_nav(
            "settings",
            "set-panel",
            "default",
            "sol",
            "neon",
            "opus",
            "--chair",
            "chair_only",
        ).stdout
        self.assertIn("chair=`chair_only`", with_chair)
        council_with_chair = self.run_nav(
            "procedure", "novel-work", "planning", "council"
        ).stdout
        self.assertIn("chair: `chair_only`", council_with_chair)

        blocked_chair = self.run_nav(
            "settings", "remove-profile", "chair_only", expected_returncode=2
        )
        self.assertIn("Unknown profile 'chair_only'", blocked_chair.stderr)
        self.assertIn("agents.panels.default.chair", blocked_chair.stderr)

        repo_override = self.run_nav(
            "settings", "set-panel", "default", "sol", "neon", "--repo"
        ).stdout
        self.assertIn("members=[`sol`, `neon`], chair=`chair_only`", repo_override)

        cleared_chair = self.run_nav(
            "settings", "unset", "panel-chair.default", "--repo"
        ).stdout
        self.assertIn("members=[`sol`, `neon`]", cleared_chair)
        self.assertNotIn("chair=`chair_only`", cleared_chair)

        cleared_panel = self.run_nav(
            "settings", "unset", "panel.default", "--repo"
        ).stdout
        self.assertNotIn("## Panels", cleared_panel)
        council_unconfigured = self.run_nav(
            "procedure", "novel-work", "delivery", "council"
        ).stdout
        self.assertNotIn("## Agent routing (council)", council_unconfigured)

        revive_blocked = self.run_nav(
            "settings",
            "unset",
            "panel-chair.default",
            "--repo",
            expected_returncode=2,
        )
        self.assertIn("is unset in repository override", revive_blocked.stderr)

        no_chair_repo = self.run_nav(
            "settings",
            "set-panel",
            "default",
            "sol",
            "neon",
            "--no-chair",
            "--repo",
        ).stdout
        self.assertIn("members=[`sol`, `neon`]", no_chair_repo)
        self.assertNotIn("chair=`chair_only`", no_chair_repo)

        no_chair_user = self.run_nav(
            "settings", "set-panel", "default", "sol", "neon", "--no-chair"
        ).stdout
        self.assertNotIn("chair=`chair_only`", no_chair_user)

        self.run_nav("settings", "set-panel", "qa", "sol", "neon")
        self.run_nav("settings", "set-panel", "qa.chair", "sol", "opus")
        after_dot_remove = self.run_nav("settings", "unset", "panel.qa.chair").stdout
        self.assertNotIn("`qa.chair`", after_dot_remove)
        self.assertIn("`qa`", after_dot_remove)

        raw = json.loads(self.user_settings.read_text(encoding="utf-8"))
        repo_key = self.repo.resolve().as_posix()
        raw.setdefault("repositories", {}).setdefault(repo_key, {}).setdefault(
            "agents", {}
        )["panels"] = None
        self.user_settings.write_text(json.dumps(raw), encoding="utf-8")
        blocked_under_null = self.run_nav(
            "settings",
            "set-panel",
            "local_only",
            "sol",
            "neon",
            "--repo",
            expected_returncode=2,
        )
        self.assertIn("Panels are disabled (null)", blocked_under_null.stderr)

        raw["repositories"][repo_key]["agents"] = None
        self.user_settings.write_text(json.dumps(raw), encoding="utf-8")
        blocked_chair_agents_null = self.run_nav(
            "settings",
            "unset",
            "panel-chair.default",
            "--repo",
            expected_returncode=2,
        )
        self.assertIn("Agents are unset", blocked_chair_agents_null.stderr)
        still_masked = self.run_nav(
            "settings", "unset", "panel.default", "--repo"
        ).stdout
        self.assertNotIn("## Panels", still_masked)
        self.assertIn("## Profiles\n- None configured.", still_masked)

        self.user_settings.write_text(
            json.dumps(
                {
                    "agents": {
                        "profiles": {
                            "sol": {"provider": "codex", "model": "gpt-6.2-sol"},
                            "neon": {
                                "provider": "antigravity",
                                "model": "gemini-4-neon",
                            },
                        },
                        "panels": {"legacy": {"members": ["sol"]}},
                    }
                }
            ),
            encoding="utf-8",
        )
        self.run_nav("resume", "novel-work", "planning")
        legacy_council = self.run_nav(
            "procedure", "novel-work", "delivery", "council"
        ).stdout
        self.assertIn("ineligible: fewer than 2 configured members", legacy_council)
        repaired = self.run_nav("settings", "set-panel", "legacy", "sol", "neon").stdout
        self.assertIn("members=[`sol`, `neon`]", repaired)
        removed_user = self.run_nav("settings", "unset", "panel.legacy").stdout
        self.assertNotIn("## Panels", removed_user)

    def test_starter_defaults_include_three_member_council_panel(self) -> None:
        starter_path = REPO_ROOT / "config" / "work-system-settings.json"
        self.user_settings.write_text(
            starter_path.read_text(encoding="utf-8"), encoding="utf-8"
        )
        shown = self.run_nav("settings", "show").stdout
        self.assertIn(
            "`antigravity-claude-opus-5-5-high` (provider=`antigravity`, "
            'model=`claude-opus-5-5`, options={"thought_level": "high"})',
            shown,
        )
        self.assertIn(
            "members=[`codex-gpt-6.2-sol-high`, `antigravity-gemini-4-neon-high`, "
            "`antigravity-claude-opus-5-5-high`]",
            shown,
        )
        self.assertNotIn("chair=", shown)


if __name__ == "__main__":
    unittest.main()
