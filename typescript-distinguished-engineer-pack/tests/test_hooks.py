"""Offline tests for the helper hooks: a hook must fail when the check it runs fails. No network or host session."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess  # nosec B404 - runs the pack's own hook scripts with fixed arguments
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
POST_REVIEW = ROOT / "hooks" / "post-engineering-review.ps1"
COMPLETION_LINE = "Post-review complete."
VALID_REPORT = """# Engineering completion report

Status: IMPLEMENTATION_PREPARED_NOT_VERIFIED

- Acceptance criteria: one, unverified.
- Files changed: none.
- Checks and results: none run.
- Security review: not requested.
- Unverified items: everything.
- Residual risk: unknown.
"""
# Every required concept is present; only the completion status is missing, so the validator alone rejects it.
INVALID_REPORT = VALID_REPORT.replace("IMPLEMENTATION_PREPARED_NOT_VERIFIED", "done")
PWSH = shutil.which("pwsh")


@unittest.skipUnless(PWSH, "pwsh is not on PATH; the PowerShell hook was not run")
class PostReviewHookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="ts-hook-test-")
        self.addCleanup(self.tmp.cleanup)
        # The hook calls `python`; put this interpreter first so the test does not depend on what else is on PATH.
        self.env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                        PATH=os.pathsep.join([str(Path(sys.executable).parent), os.environ.get("PATH", "")]))
        if not shutil.which("python", path=self.env["PATH"]):
            self.skipTest("no `python` command on PATH; the hook calls it by that name")

    def run_hook(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([PWSH, "-NoProfile", "-NonInteractive", "-File", str(POST_REVIEW), *args],  # nosec B603
                              cwd=self.tmp.name, env=self.env, capture_output=True, text=True, timeout=120)

    def write_report(self, text: str, name: str = "report.md") -> str:
        path = Path(self.tmp.name) / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def test_valid_report_exits_zero_and_prints_the_completion_line(self):
        result = self.run_hook(self.write_report(VALID_REPORT))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("valid engineering report", result.stdout)
        self.assertIn(COMPLETION_LINE, result.stdout)

    def test_invalid_report_exits_with_the_validator_code_and_no_completion_line(self):
        result = self.run_hook(self.write_report(INVALID_REPORT))
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("no supported completion status found", result.stdout)
        self.assertNotIn(COMPLETION_LINE, result.stdout)

    def test_missing_report_exits_non_zero_and_no_completion_line(self):
        result = self.run_hook(str(Path(self.tmp.name) / "absent.md"))
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn(COMPLETION_LINE, result.stdout)

    def test_default_report_name_is_read_from_the_working_directory(self):
        self.write_report(VALID_REPORT, "engineering-completion-report.md")
        self.assertEqual(self.run_hook().returncode, 0)
        self.write_report(INVALID_REPORT, "engineering-completion-report.md")
        self.assertEqual(self.run_hook().returncode, 2)


@unittest.skipUnless(PWSH, "pwsh is not on PATH; the PowerShell hook was not run")
class PreReviewHookTests(unittest.TestCase):
    PRE_REVIEW = ROOT / "hooks" / "pre-engineering-review.ps1"
    COMPLETION = "Pre-review complete."

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="ts-hook-test-")
        self.addCleanup(self.tmp.cleanup)
        self.env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                        PATH=os.pathsep.join([str(Path(sys.executable).parent), os.environ.get("PATH", "")]))
        if not shutil.which("python", path=self.env["PATH"]):
            self.skipTest("no `python` command on PATH; the hook calls it by that name")

    def run_hook(self, target: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([PWSH, "-NoProfile", "-NonInteractive", "-File", str(self.PRE_REVIEW), target],  # nosec B603
                              cwd=self.tmp.name, env=self.env, capture_output=True, text=True, timeout=120)

    def test_a_valid_directory_exits_zero_and_prints_the_completion_line(self):
        (Path(self.tmp.name) / "package.json").write_text("{}", encoding="utf-8")
        result = self.run_hook(self.tmp.name)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"package.json"', result.stdout)
        self.assertIn(self.COMPLETION, result.stdout)

    def test_a_missing_directory_exits_non_zero_without_the_completion_line(self):
        result = self.run_hook(str(Path(self.tmp.name) / "absent"))
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn(self.COMPLETION, result.stdout)

    def test_a_file_path_exits_non_zero_without_the_completion_line(self):
        target = Path(self.tmp.name) / "package.json"
        target.write_text("{}", encoding="utf-8")
        result = self.run_hook(str(target))
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn(self.COMPLETION, result.stdout)


if __name__ == "__main__":
    unittest.main()
