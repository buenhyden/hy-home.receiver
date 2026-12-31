"""Ways in which the secret scan of scripts/project/checks.py once missed a secret.

Run: python -m unittest discover -s tests (needs git and uvx on PATH).
"""

import contextlib
import importlib.util
import io
import os
import shutil
import subprocess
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
# Built from parts, so that this file holds no key.
FAKE_KEY = 'aws = "' + "AKIA" + "Q3ZX7LMN2PVR8TKD" + '"\n'

# A Git hook passes the real repository in these, and the tests make their own.
for name in [name for name in os.environ if name.startswith("GIT_")]:
    del os.environ[name]


class SecretScan(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "-q", "-b", "main")
        shutil.copy(REPO / ".secrets.baseline", self.root)
        for patch in (
            mock.patch.object(checks, "ROOT", self.root),
            mock.patch.dict(os.environ),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        for name in ("PRE_COMMIT_TO_REF", "PRE_COMMIT_REMOTE_NAME"):
            os.environ.pop(name, None)
        self.commit({"문서.md": "# 한글 뷁\n"})

    def git(self, *args, stdin=None):
        name = (
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",
            "-c",
            "core.hooksPath=",
            "-c",
            "core.protectNTFS=false",
            "-c",
            "core.autocrlf=false",
        )
        done = subprocess.run(
            ["git", *name, *args],
            cwd=self.root,
            check=True,
            capture_output=True,
            input=stdin,
        )
        return done.stdout.decode().strip()

    def commit(self, files):
        for name, text in files.items():
            (self.root / name).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    def commit_tree(self, names):
        """A commit on HEAD with names that this file system may not hold."""
        blob = self.git("hash-object", "-w", "--stdin", stdin=FAKE_KEY.encode())
        clean = self.git("hash-object", "-w", "--stdin", stdin=b"clean\n")
        rows = "".join(
            f"100644 blob {blob if secret else clean}\t{name}\0"
            for name, secret in names
        )
        tree = self.git("mktree", "-z", stdin=rows.encode())
        return self.git("commit-tree", tree, "-p", "HEAD", "-m", "x")

    def finds(self, scan, text="AWS Access Key"):
        """The scan fails and names the reason; any other failure is not enough."""
        real, seen = subprocess.run, []

        def run(argv, **options):
            if "detect-secrets-hook" not in argv:
                return real(argv, **options)
            done = real(argv, **options, capture_output=True, encoding="utf-8")
            seen.append(done.stdout)
            return done

        with (
            mock.patch.object(subprocess, "run", run),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            code = scan()
        self.assertNotEqual(code, 0)
        self.assertIn(text, "".join(seen) + errors.getvalue())

    def test_clean_korean_files_pass(self):
        self.assertEqual(checks.secret_scan(), 0)
        self.assertEqual(checks.pushed_secret_scan(), 0)

    def test_korean_text_and_name(self):
        self.commit({"메모.txt": "한글 뷁\n" + FAKE_KEY})
        self.finds(checks.secret_scan)

    def test_deleted_by_a_later_commit(self):
        self.commit({"메모.txt": FAKE_KEY})
        self.commit({"메모.txt": "지움\n"})
        self.assertEqual(checks.secret_scan(), 0)
        self.finds(checks.pushed_secret_scan)

    def test_branch_that_is_not_checked_out(self):
        self.git("switch", "-q", "-c", "other")
        self.commit({"a.txt": FAKE_KEY})
        self.git("switch", "-q", "main")
        self.finds(checks.pushed_secret_scan)

    def test_commit_the_remote_has_is_not_scanned_again(self):
        self.commit({"a.txt": FAKE_KEY})
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.assertEqual(checks.pushed_secret_scan(), 0)
        os.environ["PRE_COMMIT_REMOTE_NAME"] = "public"
        self.finds(checks.pushed_secret_scan)

    def test_names_that_meet_on_windows(self):
        os.environ["PRE_COMMIT_TO_REF"] = self.commit_tree(
            [("A.txt", True), ("a.txt", False)]
        )
        self.finds(checks.pushed_secret_scan)

    def test_name_that_leaves_the_folder(self):
        with (
            tempfile.TemporaryDirectory() as parent,
            mock.patch.object(tempfile, "tempdir", parent),
        ):
            os.environ["PRE_COMMIT_TO_REF"] = self.commit_tree(
                [("..\\..\\escaped.txt", True)]
            )
            self.finds(checks.pushed_secret_scan)
            self.assertEqual(
                list(Path(parent).parent.glob("escaped.txt"))
                + list(Path(parent).iterdir()),
                [],
            )

    def test_name_that_reads_as_an_option(self):
        self.commit({"--version": FAKE_KEY})
        self.finds(checks.secret_scan)

    def test_name_of_the_baseline(self):
        self.commit({"baseline.json": FAKE_KEY})
        self.finds(checks.pushed_secret_scan)
        (self.root / "sub").mkdir()
        self.commit({"sub/.secrets.baseline": FAKE_KEY})
        self.finds(checks.secret_scan, "named like the baseline")

    def test_missing_file(self):
        (self.root / "문서.md").unlink()
        self.finds(checks.secret_scan, "not on disk")

    def commit_bytes(self, name, data):
        (self.root / name).parent.mkdir(parents=True, exist_ok=True)
        (self.root / name).write_bytes(data)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    def test_accepted_files_pass_only_as_they_are(self):
        # Synthetic hashes and a made-up account in two files that other receivers share.
        folder = "modules/vault-receiver/tests/data/"
        for name in ("item-id-v1.vectors.json", "note-output-v1.vectors.json"):
            with self.subTest(name):
                data = (REPO / folder / name).read_bytes()
                self.commit_bytes(folder + name, data)
                self.assertEqual(checks.secret_scan(), 0)
                self.assertEqual(checks.pushed_secret_scan(), 0)

                self.commit_bytes(folder + name, data + b"\n")
                self.finds(checks.secret_scan, "Hex High Entropy String")
                self.finds(checks.pushed_secret_scan, "Hex High Entropy String")
                self.git("reset", "-q", "--hard", "HEAD~1")

                # Staged with a change that the working tree no longer shows.
                (self.root / folder / name).write_bytes(data + b"\n")
                self.git("add", "-A")
                (self.root / folder / name).write_bytes(data)
                self.finds(
                    lambda: checks.secret_scan(staged_only=True),
                    "Hex High Entropy String",
                )
                self.git("reset", "-q", "--hard")

                self.commit_bytes("other/" + name, data)
                self.finds(checks.secret_scan, "Hex High Entropy String")
                self.finds(checks.pushed_secret_scan, "Hex High Entropy String")
                self.git("reset", "-q", "--hard", "HEAD~1")


if __name__ == "__main__":
    unittest.main()
