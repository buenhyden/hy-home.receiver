"""Tests for impact_paths filtering, push secret scan dedup, and PR title check in scripts/project/checks.py.

Enforces docs/00.workspace/04.quality/0007-validation-lifecycle.md (tiered execution,
no duplicate push secret scan) and docs/00.workspace/03.process/0006-git-workflow.md (PR titles).

Run: python -m unittest discover -s tests
"""

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location(
    "checks", REPO / "scripts/project/checks.py"
)
assert SPEC and SPEC.loader
checks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checks)


class ImpactAndDedupTests(unittest.TestCase):
    def test_matches_impact_globs_including_dotfiles(self):
        self.assertTrue(
            checks.matches_impact(
                ["frontend/src/features/wiki/SendPanel.tsx"],
                ["frontend/src/**"],
            )
        )
        self.assertTrue(
            checks.matches_impact(
                ["scripts/harness/git-delivery-guard.py"],
                ["scripts/**/*.py"],
            )
        )
        self.assertTrue(
            checks.matches_impact(
                [".github/workflows/nightly.yml"],
                ["**/*.yml"],
            )
        )
        # Dotfile handling: leading ./ stripped without corrupting leading dot.
        self.assertTrue(checks.matches_impact([".yamllint"], ["**/.yamllint"]))
        self.assertTrue(checks.matches_impact(["./.cz.toml"], [".cz.toml"]))
        self.assertFalse(checks.matches_impact(["cz.toml"], [".cz.toml"]))
        self.assertFalse(
            checks.matches_impact(
                ["docs/03.specs/0008-wiki-sending/spec.md"],
                ["frontend/src/**", "src-tauri/src/**", "modules/**"],
            )
        )
        # Conservative fallbacks.
        self.assertTrue(checks.matches_impact(["README.md"], []))
        self.assertTrue(checks.matches_impact(None, ["frontend/src/**"]))

    def test_push_stage_does_not_run_full_tree_secret_scan(self):
        self.assertNotIn("push", checks.SECRET_SCAN_STAGES)

    def test_runner_control_files_force_full_stage(self):
        with mock.patch.object(
            checks, "_git_name_only", return_value=["scripts/project/checks.py"]
        ):
            self.assertIsNone(
                checks.changed_files_for_stage(
                    "commit", staged_only=True, run_all=False
                )
            )
        with (
            mock.patch.object(
                checks,
                "_git_name_only",
                return_value=[".agents/config/stack-profile-bindings.json"],
            ),
            mock.patch.dict(os.environ, {"GITHUB_BASE_REF": "main"}, clear=False),
        ):
            self.assertIsNone(
                checks.changed_files_for_stage("pr", staged_only=False, run_all=False)
            )

    def test_commit_and_pr_diff_pass_no_renames_and_fail_closed_on_git_error(self):
        with mock.patch.object(checks, "_git_name_only", return_value=None) as mocked:
            self.assertIsNone(
                checks.changed_files_for_stage(
                    "commit", staged_only=True, run_all=False
                )
            )
            mocked.assert_called_once_with(
                "diff", "--cached", "--name-only", "--no-renames", "-z"
            )
        with (
            mock.patch.object(
                checks, "_git_name_only", return_value=["a.ts"]
            ) as mocked,
            mock.patch.dict(os.environ, {"GITHUB_BASE_REF": "main"}, clear=False),
        ):
            self.assertEqual(
                checks.changed_files_for_stage("pr", staged_only=False, run_all=False),
                ["a.ts"],
            )
            mocked.assert_called_once_with(
                "diff", "--name-only", "--no-renames", "-z", "origin/main...HEAD"
            )

    def test_doc_only_commit_skips_unimpacted_checks_and_all_overrides_clean_index(
        self,
    ):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / ".agents/config").mkdir(parents=True)
            (root / "frontend").mkdir()
            (root / "frontend/package-lock.json").write_text("{}", encoding="utf-8")
            binding = {
                "profiles": [
                    {
                        "profile_id": "tauri-frontend",
                        "enabled": True,
                        "package_root": "frontend",
                        "lockfiles": ["frontend/package-lock.json"],
                        "dependency_profile_ids": [],
                        "install": ["npm", "ci"],
                        "checks": [
                            {
                                "check_id": "tauri-frontend-lint",
                                "stages": ["commit", "pr"],
                                "impact_paths": ["frontend/src/**"],
                                "argv": ["node", "oxlint"],
                                "cwd": "frontend",
                                "timeout_seconds": 60,
                                "required": True,
                            }
                        ],
                    }
                ]
            }
            binding_path = root / ".agents/config/stack-profile-bindings.json"
            binding_path.write_text(json.dumps(binding), encoding="utf-8")

            called: list[list[str]] = []

            def fake_call(argv, cwd, timeout):
                called.append(argv)
                return 0

            with (
                mock.patch.object(checks, "ROOT", root),
                mock.patch.object(checks, "BINDING", binding_path),
                mock.patch.object(checks, "secret_scan", return_value=0),
                mock.patch.object(
                    checks, "staged_files", return_value=["docs/README.md"]
                ),
                mock.patch.object(
                    checks, "_git_name_only", return_value=["docs/README.md"]
                ),
                mock.patch.object(checks, "call", side_effect=fake_call),
            ):
                code = checks.main(["run", "--stage", "commit", "--staged"])

            self.assertEqual(code, 0)
            self.assertFalse(any("oxlint" in argv for argv in called))
            self.assertFalse(any(argv == ["npm", "ci"] for argv in called))

            # --all must NOT short-circuit when staged index is empty.
            called.clear()
            with (
                mock.patch.object(checks, "ROOT", root),
                mock.patch.object(checks, "BINDING", binding_path),
                mock.patch.object(checks, "secret_scan", return_value=0),
                mock.patch.object(checks, "staged_files", return_value=[]),
                mock.patch.object(checks, "call", side_effect=fake_call),
            ):
                code_all = checks.main(
                    ["run", "--stage", "commit", "--staged", "--installed", "--all"]
                )
            self.assertEqual(code_all, 0)
            self.assertTrue(any("oxlint" in argv for argv in called))

    def test_install_stage_pr_includes_scripts_test_frontend_dependency(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / ".agents/config").mkdir(parents=True)
            (root / "frontend").mkdir()
            (root / "frontend/package-lock.json").write_text("{}", encoding="utf-8")
            binding = {
                "profiles": [
                    {
                        "profile_id": "tauri-frontend",
                        "enabled": True,
                        "package_root": "frontend",
                        "lockfiles": ["frontend/package-lock.json"],
                        "dependency_profile_ids": [],
                        "install": ["npm", "ci"],
                        "checks": [
                            {
                                "check_id": "tauri-frontend-lint",
                                "stages": ["pr"],
                                "impact_paths": ["frontend/src/**"],
                                "argv": ["node", "oxlint"],
                                "cwd": "frontend",
                                "timeout_seconds": 60,
                                "required": True,
                            }
                        ],
                    },
                    {
                        "profile_id": "scripts",
                        "enabled": True,
                        "package_root": ".",
                        "lockfiles": [],
                        "dependency_profile_ids": [],
                        "install": [],
                        "checks": [
                            {
                                "check_id": "scripts-test",
                                "stages": ["pr"],
                                "impact_paths": ["scripts/**/*.py"],
                                "argv": ["@python", "-m", "unittest"],
                                "cwd": ".",
                                "timeout_seconds": 60,
                                "required": True,
                            }
                        ],
                    },
                ]
            }
            binding_path = root / ".agents/config/stack-profile-bindings.json"
            binding_path.write_text(json.dumps(binding), encoding="utf-8")

            called: list[list[str]] = []

            def fake_call(argv, cwd, timeout):
                called.append(argv)
                return 0

            with (
                mock.patch.object(checks, "ROOT", root),
                mock.patch.object(checks, "BINDING", binding_path),
                mock.patch.object(
                    checks,
                    "changed_files_for_stage",
                    return_value=["scripts/harness/post-edit-notice.py"],
                ),
                mock.patch.object(checks, "call", side_effect=fake_call),
            ):
                code = checks.main(["install", "--stage", "pr"])

            self.assertEqual(code, 0)
            self.assertIn(["npm", "ci"], called)

    def test_pr_triage_validates_pr_title_strictly_against_cz_toml(self):
        for bad in (
            "bad title without conventional prefix",
            "Merge branch 'main' into feat/x",
            'Revert "feat(ui): add button"',
        ):
            with mock.patch.dict(
                os.environ,
                {
                    "PR_TITLE": bad,
                    "CZ_TOML": str(REPO / ".cz.toml"),
                    "GITHUB_BASE_REF": "",
                    "GITHUB_HEAD_REF": "feat/test",
                },
                clear=False,
            ):
                self.assertEqual(checks.pr_triage(), 1, f"expected rejection for {bad}")

        with mock.patch.dict(
            os.environ,
            {
                "PR_TITLE": "chore(ci): add cargo and uv caching",
                "CZ_TOML": str(REPO / ".cz.toml"),
                "GITHUB_BASE_REF": "",
                "GITHUB_HEAD_REF": "chore/ci-cache",
            },
            clear=False,
        ):
            self.assertEqual(checks.pr_triage(), 0)

    def test_push_stage_empty_commits_falls_back_when_manual_and_uses_to_ref(self):
        with (
            mock.patch.object(checks, "_git_name_only", return_value=[]),
            mock.patch.dict(
                os.environ,
                {"PRE_COMMIT_REMOTE_NAME": "", "PRE_COMMIT_TO_REF": ""},
                clear=False,
            ),
        ):
            self.assertIsNone(
                checks.changed_files_for_stage("push", staged_only=False, run_all=False)
            )
        with (
            mock.patch.object(checks, "_git_name_only", return_value=[]) as mocked,
            mock.patch.dict(
                os.environ,
                {
                    "PRE_COMMIT_REMOTE_NAME": "origin",
                    "PRE_COMMIT_TO_REF": "abc1234",
                },
                clear=False,
            ),
        ):
            self.assertEqual(
                checks.changed_files_for_stage(
                    "push", staged_only=False, run_all=False
                ),
                [],
            )
            mocked.assert_called_once_with(
                "rev-list", "HEAD", "abc1234", "--branches", "--not", "--remotes=origin"
            )

    def test_resolve_at_python_returns_current_executable(self):
        self.assertEqual(checks.resolve(["@python", "-V"], REPO), sys.executable)


if __name__ == "__main__":
    unittest.main()
