"""Check that the notice after an edit really asks the project's formatter."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/harness/post-edit-notice.py"
spec = importlib.util.spec_from_file_location("post_edit_notice", SCRIPT)
assert spec and spec.loader
notice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notice)

CHECKS = ["scripts-lint", "scripts-format"]


packaged = unittest.skipUnless(
    (ROOT / "frontend" / notice.OXFMT_BIN).is_file(), "the packages are not installed"
)


class PostEditNotice(unittest.TestCase):
    def told(self, name: str, text: str) -> list[str]:
        """The notices for a file in another checkout with hostile settings."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "frontend").mkdir()
            (root / "frontend" / notice.OXFMT).write_text("not the settings in use")
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode())
            return notice.notices(path, root, time.monotonic() + 30)

    @packaged
    def test_it_names_a_badly_formatted_file_of_the_package(self):
        found = self.told("frontend/a.ts", "export const a = {b:1}\n")
        self.assertEqual(len(found), 1)
        self.assertIn("oxfmt (frontend/a.ts)", found[0])

    @packaged
    def test_it_is_silent_on_a_good_file_and_outside_the_package(self):
        self.assertEqual(self.told("frontend/a.ts", "export const a = { b: 1 };\n"), [])
        self.assertEqual(self.told("a.json", '{"a":\n1}\n'), [])

    def test_a_worktree_inside_this_folder_runs_none_of_its_own_programs(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            package = Path(folder).resolve() / "frontend"
            for name in (notice.OXLINT_BIN, notice.OXFMT_BIN):
                (package / name).parent.mkdir(parents=True)
                (package / name).write_text("process.exit(1)")
            (package / notice.OXLINT).write_text("{}")
            (package / notice.OXFMT).write_text("{}")
            (package / "src").mkdir()
            (package / "src/a.ts").write_bytes(b"export const a = 1;\n")
            end = time.monotonic() + 30
            found = notice.notices(package / "src/a.ts", package.parent, end)
        self.assertEqual(found, [])

    def test_types_and_rust_are_checked_in_this_checkout_only(self):
        other = ROOT.parent
        script, rust = "scripts/lib/a.py", "src-tauri/src/a.rs"
        checks = notice.project_checks
        self.assertEqual(list(checks(ROOT / script, ROOT)), [*CHECKS, "scripts-types"])
        self.assertEqual(list(checks(other / script, other)), CHECKS)
        self.assertEqual(list(checks(ROOT / rust, ROOT)), ["rustfmt"])
        self.assertEqual(checks(other / rust, other), {})

    def test_the_other_files_of_the_repository_have_their_linters(self):
        def names(name: str) -> list[str]:
            return list(notice.project_checks(ROOT / name, ROOT))

        flow = ["yaml-lint", "workflow-lint", "workflow-security"]
        self.assertEqual(names(".github/workflows/project-ci.yml"), flow)
        self.assertEqual(names(".github/dependabot.yml"), [flow[0], flow[2]])
        self.assertEqual(names("scripts/ws.sh"), ["shell-lint"])
        self.assertEqual(names("scripts/harness/git-hooks/pre-push"), ["shell-lint"])
        self.assertEqual(names("ruff.toml"), [])
        argv = notice.project_checks(ROOT / "scripts/ws.sh", ROOT)["shell-lint"]
        self.assertEqual(argv[-1], "gcc")

    def test_the_shell_check_names_every_shell_script(self):
        listed = ["git", "ls-files", "*.sh", "scripts/harness/git-hooks/"]
        done = subprocess.run(listed, cwd=ROOT, capture_output=True, text=True)
        binding = json.loads((ROOT / notice.BINDING).read_text(encoding="utf-8"))
        checks = [c for p in binding["profiles"] for c in p["checks"]]
        argv = next(c["argv"] for c in checks if c["check_id"] == "shell-lint")
        named = argv[argv.index("gcc") + 1 :]
        self.assertEqual(sorted(named), sorted(done.stdout.split()))

    @unittest.skipUnless(shutil.which("uvx"), "uv is not installed")
    def test_it_names_a_secret_and_never_repeats_it(self):
        # Built from parts, so that this file holds no key.
        key = "AKIA" + "Q3ZX7LMN2PVR8TKD"
        # Not every code page of Windows can read this text.
        found = self.told("notes/메모.md", f'한글 뷁\naws = "{key}"\n')
        self.assertEqual(len(found), 1)
        self.assertIn("AWS Access Key", found[0])
        self.assertNotIn(key, found[0])
        self.assertEqual(self.told("notes/메모.md", "한글 뷁\n"), [])
        # Ruff would show the line, and this file does not parse.
        for name, text in {"scripts/a.py": "f(password=X)", "a.json": "{X"}.items():
            found = "\n".join(self.told(name, text.replace("X", f'"{key}"') + "\n"))
            self.assertIn("AWS Access Key", found)
            self.assertNotIn(key, found)

    @unittest.skipUnless(shutil.which("uvx"), "uv is not installed")
    def test_a_scan_that_cannot_run_leaves_the_other_notices(self):
        with mock.patch.object(notice, "CHECKS", "missing.py"):
            found = self.told("scripts/a.py", "def f(x=[]):\n    return  x\n")
        names = [line.split(" ")[0] for line in found]
        self.assertEqual(names, [*CHECKS, "secret-scan"])
        self.assertIn("FileNotFoundError", found[-1])

    def test_a_program_that_does_not_end_is_left_in_time(self):
        slow = "import time; time.sleep(6)"
        child = (
            f"import subprocess, sys; subprocess.run([sys.executable, '-c', {slow!r}])"
        )
        start = time.monotonic()
        told = notice.run([sys.executable, "-c", child], ROOT, start + 1)
        self.assertEqual(told, (0, ""))
        self.assertLess(time.monotonic() - start, 4)

    def test_the_tests_of_the_screen_are_linted_too(self):
        def linted(name: str) -> bool:
            return notice.oxlint(ROOT / name, ROOT) is not None

        there = (ROOT / "frontend" / notice.OXLINT_BIN).is_file()
        self.assertEqual(linted("frontend/src/a.ts"), there)
        self.assertEqual(linted("frontend/tests/a.test.ts"), there)
        self.assertFalse(linted("frontend/tests/fixtures/wrong.ts"))

    @unittest.skipUnless(shutil.which("uvx"), "uv is not installed")
    def test_it_asks_ruff_with_the_settings_of_this_checkout(self):
        found = self.told("scripts/a.py", "def f(x=[]):\n    return  x\n")
        self.assertEqual([line.split(" ")[0] for line in found], CHECKS)
        self.assertIn("B006", found[0])
        self.assertEqual(self.told("scripts/lib/a.py", "import os\n"), [])


if __name__ == "__main__":
    unittest.main()
