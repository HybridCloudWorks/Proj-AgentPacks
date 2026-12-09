"""Tests for clean_worktrees.py. Each test builds a throwaway repository with worktrees and branches.

Run from the repository root: python -m unittest discover -s tooling/tests -v
"""
from __future__ import annotations

import contextlib
import io
import shutil
import subprocess  # nosec B404 - runs git with fixed arguments in a throwaway repository
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tooling"))

import clean_worktrees  # noqa: E402

IDENTITY = ["-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
            "-c", "init.defaultBranch=main", "-c", "core.autocrlf=false"]


class CleanWorktreesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="clean-wt-"))
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.commit("README.md", "base\n", "base")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def git(self, *args: str, cwd: Path | None = None) -> str:
        command = [clean_worktrees.find_git(), *IDENTITY, "-C", str(cwd or self.repo), *args]
        proc = subprocess.run(command, capture_output=True, text=True, check=False)  # nosec B603
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout.strip()

    def commit(self, name: str, text: str, message: str, cwd: Path | None = None) -> str:
        where = cwd or self.repo
        (where / name).write_text(text, encoding="utf-8")
        self.git("add", name, cwd=where)
        self.git("commit", "-q", "-m", message, cwd=where)
        return self.git("rev-parse", "HEAD", cwd=where)

    def worktree(self, branch: str) -> Path:
        path = self.tmp / branch
        self.git("worktree", "add", "-q", "-b", branch, str(path))
        return path

    def branches(self) -> set[str]:
        return set(self.git("for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines())

    def run_tool(self, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = clean_worktrees.main(["--repo", str(self.repo), "--base", "main", *args])
        return code, out.getvalue()

    def decisions(self) -> dict[str, tuple[bool, str]]:
        items = clean_worktrees.plan(self.repo, "main")
        return {Path(i.name).name if i.kind == "worktree" else i.name: (i.remove, i.reason) for i in items}

    def test_merged_worktree_and_branch_are_removed(self) -> None:
        path = self.worktree("feature")
        self.commit("a.txt", "a\n", "feature work", cwd=path)
        self.git("merge", "-q", "--ff-only", "feature")
        code, _ = self.run_tool("--apply")
        self.assertEqual(code, 0)
        self.assertFalse(path.exists())
        self.assertEqual(self.branches(), {"main"})

    def test_squash_merged_branch_is_removed(self) -> None:
        path = self.worktree("squashed")
        self.commit("a.txt", "a\n", "one", cwd=path)
        self.commit("b.txt", "b\n", "two", cwd=path)
        self.git("merge", "-q", "--squash", "squashed")
        self.git("commit", "-q", "-m", "squash")
        self.assertEqual(self.decisions()["squashed"], (True, "squash-merged into the base"))
        self.run_tool("--apply")
        self.assertNotIn("squashed", self.branches())

    def test_cherry_picked_branch_without_worktree_is_removed(self) -> None:
        self.git("switch", "-q", "-c", "picked")
        sha = self.commit("a.txt", "a\n", "pick me")
        self.git("switch", "-q", "main")
        self.commit("other.txt", "x\n", "main moves on")
        self.git("cherry-pick", sha)
        self.assertEqual(self.decisions()["picked"], (True, "every commit's change is in the base"))

    def test_unmerged_work_is_kept(self) -> None:
        path = self.worktree("unmerged")
        self.commit("a.txt", "a\n", "not in main", cwd=path)
        self.run_tool("--apply")
        self.assertTrue(path.exists())
        self.assertIn("unmerged", self.branches())

    def test_work_changed_again_on_the_base_is_kept(self) -> None:
        path = self.worktree("revised")
        self.commit("a.txt", "a\n", "first draft", cwd=path)
        self.git("merge", "-q", "--squash", "revised")
        (self.repo / "a.txt").write_text("a, revised\n", encoding="utf-8")
        self.git("add", "a.txt")
        self.git("commit", "-q", "-m", "squash with edits")
        self.assertFalse(self.decisions()["revised"][0])

    def test_uncommitted_and_untracked_changes_keep_worktree(self) -> None:
        dirty = self.worktree("dirty")
        untracked = self.worktree("untracked")
        (dirty / "README.md").write_text("edited\n", encoding="utf-8")
        (untracked / "new.txt").write_text("new\n", encoding="utf-8")
        self.run_tool("--apply")
        self.assertTrue(dirty.exists() and untracked.exists())
        self.assertLessEqual({"dirty", "untracked"}, self.branches())

    def test_locked_worktree_is_kept(self) -> None:
        path = self.worktree("locked")
        self.git("worktree", "lock", str(path))
        self.assertEqual(self.decisions()["locked"], (False, "locked"))
        self.git("worktree", "unlock", str(path))

    def test_base_and_current_branch_are_never_removed(self) -> None:
        self.git("branch", "master")
        decisions = self.decisions()
        self.assertFalse(decisions["master"][0])
        self.assertFalse(decisions["repo"][0])  # the main worktree, with main checked out

    def test_missing_folder_is_pruned_but_unmerged_branch_kept(self) -> None:
        path = self.worktree("vanished")
        self.commit("a.txt", "a\n", "unmerged", cwd=path)
        shutil.rmtree(path)
        self.run_tool("--apply")
        self.assertNotIn(str(path).replace("\\", "/"), self.git("worktree", "list", "--porcelain"))
        self.assertIn("vanished", self.branches())

    def test_dry_run_changes_nothing(self) -> None:
        path = self.worktree("merged")
        code, out = self.run_tool()
        self.assertEqual(code, 0)
        self.assertIn("Dry run", out)
        self.assertIn("remove  worktree", out)
        self.assertTrue(path.exists())
        self.assertIn("merged", self.branches())

    def test_unknown_base_is_an_error(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(out):
            code = clean_worktrees.main(["--repo", str(self.repo), "--base", "no-such-branch"])
        self.assertEqual(code, 2)
        self.assertIn("error", out.getvalue())

    def test_missing_git_is_an_error(self) -> None:
        clean_worktrees.find_git.cache_clear()
        self.addCleanup(clean_worktrees.find_git.cache_clear)
        err = io.StringIO()
        with mock.patch.object(clean_worktrees.shutil, "which", return_value=None), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = clean_worktrees.main(["--repo", str(self.repo)])
        self.assertEqual(code, 2)
        self.assertIn("git was not found", err.getvalue())


if __name__ == "__main__":
    unittest.main()
