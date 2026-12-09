#!/usr/bin/env python3
"""Remove local worktrees and branches whose work is already in the base branch.

    python tooling/clean_worktrees.py                  # report only: what would be removed and what is kept
    python tooling/clean_worktrees.py --apply          # remove what the report marks "remove"
    python tooling/clean_worktrees.py --fetch --apply  # git fetch --prune first, so the base is current
    python tooling/clean_worktrees.py --base origin/release   # compare with another base (default origin/main)

Parallel agents each get a worktree under .claude/worktrees/ and a branch, and both stay behind after the
work merges. This removes them only when nothing would be lost. A worktree and its branch are removed when:

  - the worktree is not the main one, not the one this runs in, and not locked;
  - it has no uncommitted or untracked changes (ignored files do not count);
  - its work is in the base: the branch is an ancestor of the base, every commit's change is in the base
    (rebased or cherry-picked), or the branch's whole change equals one commit in the base (squash merge).

A branch with no worktree is removed on the same test. The base branch, main, master and the checked-out
branch are never removed. Anything else is kept and the report says why: work that landed in the base and
was then changed there cannot be proven safe, so it is kept for a person to check. Worktree records whose
folder is gone are pruned. Nothing on a remote is touched, and git worktree remove runs without --force.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

PROTECTED = {"main", "master"}


class GitError(RuntimeError):
    pass


def run_git(repo: Path, *args: str, stdin: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], input=stdin, capture_output=True, check=False)


def git(repo: Path, *args: str) -> str:
    proc = run_git(repo, *args)
    if proc.returncode != 0:
        raise GitError(f"git {' '.join(args)}: {proc.stderr.decode('utf-8', 'replace').strip()}")
    return proc.stdout.decode("utf-8", "replace").strip()


@dataclass
class Worktree:
    path: str
    head: str = ""
    branch: str | None = None
    locked: bool = False
    prunable: bool = False


@dataclass
class Item:
    kind: str  # "worktree" or "branch"
    name: str
    remove: bool
    reason: str
    branch: str | None = None  # for a worktree: its branch, removed with it
    pruned: bool = False  # a worktree record whose folder is gone; git worktree prune removes it


def parse_worktrees(porcelain: str) -> list[Worktree]:
    trees: list[Worktree] = []
    for line in porcelain.splitlines():
        key, _, value = line.partition(" ")
        if key == "worktree":
            trees.append(Worktree(path=value))
        elif trees and key == "HEAD":
            trees[-1].head = value
        elif trees and key == "branch":
            trees[-1].branch = value.removeprefix("refs/heads/")
        elif trees and key == "locked":
            trees[-1].locked = True
        elif trees and key == "prunable":
            trees[-1].prunable = True
    return trees


def patch_id(repo: Path, patch: bytes) -> set[str]:
    out = run_git(repo, "patch-id", "--stable", stdin=patch).stdout.decode("utf-8", "replace")
    return {line.split()[0] for line in out.splitlines() if line.strip()}


def squash_merged(repo: Path, base: str, rev: str) -> bool:
    """True when the branch's whole change, as one patch, equals a commit made on the base since they split."""
    fork = git(repo, "merge-base", base, rev)
    whole = patch_id(repo, run_git(repo, "diff", "--binary", fork, rev).stdout)
    if not whole:
        return True  # no net change against the base
    landed = patch_id(repo, run_git(repo, "log", "-p", "--binary", "--no-merges", f"{fork}..{base}").stdout)
    return bool(whole & landed)


def work_in_base(repo: Path, base: str, rev: str) -> str | None:
    """Why rev's work is already in base, or None when that cannot be shown."""
    if run_git(repo, "merge-base", "--is-ancestor", rev, base).returncode == 0:
        return "merged into the base"
    cherry = git(repo, "cherry", base, rev).splitlines()
    if cherry and not any(line.startswith("+") for line in cherry):
        return "every commit's change is in the base"
    if squash_merged(repo, base, rev):
        return "squash-merged into the base"
    return None


def is_dirty(path: str) -> bool:
    return bool(git(Path(path), "status", "--porcelain"))


def judge_worktree(repo: Path, base: str, tree: Worktree, keep_paths: set[str]) -> Item:
    if tree.prunable:
        # Only the stale record goes; its branch is judged on its own, like any branch without a worktree.
        return Item("worktree", tree.path, True, "folder is gone; record pruned", pruned=True)
    item = Item("worktree", tree.path, False, "", tree.branch)
    if tree.path in keep_paths:
        item.reason = "main worktree or the one this runs in"
    elif tree.locked:
        item.reason = "locked"
    elif tree.branch in PROTECTED:
        item.reason = f"has protected branch {tree.branch} checked out"
    elif is_dirty(tree.path):
        item.reason = "has uncommitted or untracked changes"
    else:
        found = work_in_base(repo, base, tree.head)
        item.remove, item.reason = found is not None, found or "has work that is not in the base"
    return item


def judge_branch(repo: Path, base: str, branch: str, protected: set[str]) -> Item:
    if branch in protected:
        return Item("branch", branch, False, "protected or checked out")
    found = work_in_base(repo, base, f"refs/heads/{branch}")
    return Item("branch", branch, found is not None, found or "has work that is not in the base")


def plan(repo: Path, base: str) -> list[Item]:
    trees = parse_worktrees(git(repo, "worktree", "list", "--porcelain"))
    here = Path(git(repo, "rev-parse", "--show-toplevel")).resolve()
    keep_paths = {trees[0].path} | {t.path for t in trees if Path(t.path).resolve() == here}
    protected = PROTECTED | {base.rsplit("/", 1)[-1]}
    protected |= {t.branch for t in trees if t.branch and t.path in keep_paths}
    items = [judge_worktree(repo, base, t, keep_paths) for t in trees]
    in_trees = {t.branch for t in trees if t.branch and not t.prunable}
    for t, item in zip(trees, items):
        if t.branch and not item.remove:
            protected.add(t.branch)  # a kept worktree keeps its branch
    for branch in git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines():
        if branch not in in_trees:
            items.append(judge_branch(repo, base, branch, protected))
    return items


def apply(repo: Path, items: list[Item]) -> list[str]:
    failures: list[str] = []
    git(repo, "worktree", "prune")  # first, so a branch that was checked out in a vanished folder can be deleted
    for item in items:
        if not item.remove or item.pruned:
            continue
        if item.kind == "worktree":
            proc = run_git(repo, "worktree", "remove", item.name)
            if proc.returncode != 0:
                failures.append(f"worktree {item.name}: {proc.stderr.decode('utf-8', 'replace').strip()}")
                continue
            if item.branch:
                failures += delete_branch(repo, item.branch)
        else:
            failures += delete_branch(repo, item.name)
    return failures


def delete_branch(repo: Path, branch: str) -> list[str]:
    # -D, not -d: a squash-merged branch is not an ancestor of the base, and work_in_base already proved it landed.
    proc = run_git(repo, "branch", "-D", branch)
    return [] if proc.returncode == 0 else [f"branch {branch}: {proc.stderr.decode('utf-8', 'replace').strip()}"]


def report(items: list[Item]) -> str:
    lines = []
    for item in sorted(items, key=lambda i: (not i.remove, i.kind, i.name)):
        extra = f" + branch {item.branch}" if item.kind == "worktree" and item.remove and item.branch else ""
        lines.append(f"{'remove' if item.remove else 'keep':6}  {item.kind:8}  {item.name}{extra}  ({item.reason})")
    removed = sum(i.remove for i in items)
    lines.append(f"{removed} to remove, {len(items) - removed} kept")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", default="origin/main", help="branch the work must already be in (default origin/main)")
    parser.add_argument("--apply", action="store_true", help="remove; without it nothing is changed")
    parser.add_argument("--fetch", action="store_true", help="run git fetch --prune first")
    parser.add_argument("--repo", default=".", help="repository to clean (default: the current folder)")
    args = parser.parse_args(argv)
    repo = Path(args.repo)
    try:
        if args.fetch:
            git(repo, "fetch", "--prune")
        git(repo, "rev-parse", "--verify", f"{args.base}^{{commit}}")
        items = plan(repo, args.base)
    except GitError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(report(items))
    if not args.apply:
        print("Dry run: nothing was changed. Rerun with --apply to remove.")
        return 0
    failures = apply(repo, items)
    for failure in failures:
        print(f"failed: {failure}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
