"""The secret scan of scripts/project/checks.py must not pass a file it did not read.

Run: python -m unittest discover -s tests (needs git and detect-secrets on PATH).
"""

import importlib.util
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("checks", REPO / "scripts/project/checks.py")
checks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checks)
# Built from parts, so that this file holds no key.
FAKE_KEY = 'aws = "' + "AKIA" + "Q3ZX7LMN2PVR8TKD" + '"\n'


class SecretScan(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.git("init", "-q")
        shutil.copy(REPO / ".secrets.baseline", self.root)
        for target, value in ((checks, {"ROOT": self.root}), (os.environ, None)):
            patch = mock.patch.multiple(target, **value) if value else mock.patch.dict(target)
            patch.start()
            self.addCleanup(patch.stop)
        os.environ.pop("PRE_COMMIT_TO_REF", None)
        self.commit("README.md", "# 문서\n")

    def git(self, *args):
        name = ("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=")
        subprocess.run(["git", *name, *args], cwd=self.root, check=True, capture_output=True)

    def commit(self, name, text):
        (self.root / name).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    def test_clean_repository_passes(self):
        self.assertEqual(checks.secret_scan(), 0)
        self.assertEqual(checks.pushed_secret_scan(), 0)

    def test_korean_text_and_file_name_are_read(self):
        self.commit("메모.txt", "한글 뷁\n" + FAKE_KEY)
        self.assertNotEqual(checks.secret_scan(), 0)

    def test_secret_deleted_by_a_later_commit_is_found(self):
        self.commit("메모.txt", FAKE_KEY)
        self.commit("메모.txt", "지움\n")
        self.assertEqual(checks.secret_scan(), 0)
        self.assertNotEqual(checks.pushed_secret_scan(), 0)

    def test_missing_file_fails(self):
        (self.root / "README.md").unlink()
        self.assertNotEqual(checks.secret_scan(), 0)


if __name__ == "__main__":
    unittest.main()
