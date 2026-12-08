"""Smoke test for the provider-neutral draw.io editing skills this pack owns and ships. Offline: standard library only.

This pack carries drawio-xml-authoring (the targeted editor), diagram-validation-and-evidence (the semantic diff) and
drawio-visual-quality-and-preservation (layout modes, visual check, communication matrix) unchanged from the shared
foundation. The full regression suite for them is in the Azure Expert Designer pack and in the repository's tooling
tests. These tests only show that this pack's own copies are complete and work together on a temporary copy of
tests/fixtures/minimal.drawio; the fixture itself is never modified.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".apm" / "skills"
EDITOR = SKILLS / "drawio-xml-authoring" / "scripts" / "edit_drawio.py"
DIFF = SKILLS / "diagram-validation-and-evidence" / "scripts" / "diff_drawio.py"
VISUAL = SKILLS / "drawio-visual-quality-and-preservation" / "scripts" / "check_visual.py"
FIXTURE = ROOT / "tests" / "fixtures" / "minimal.drawio"
PAGE = "azure-minimal"
RELABEL = {"op": "set_label", "page": PAGE, "cell": "storage", "value": "Storage account (orders)"}


def run(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(script), *args], capture_output=True, text=True, cwd=cwd, timeout=120)


class TargetedEditSmoke(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.original = FIXTURE.read_bytes()
        self.addCleanup(lambda: self.assertEqual(self.original, FIXTURE.read_bytes(), "the fixture was modified"))
        (self.dir / "original.drawio").write_bytes(self.original)

    def manifest(self, approve: bool = True) -> None:
        inventory = run(DIFF, "--inventory", "original.drawio", cwd=self.dir)
        self.assertEqual(0, inventory.returncode, inventory.stdout + inventory.stderr)
        body = {
            "schema_version": "1.0", "operation": "UPDATE",
            "source_diagram": {"path": "original.drawio",
                               "sha256": re.search(r"^sha256: ([0-9a-f]{64})$", inventory.stdout, re.M).group(1)},
            "target_diagram": {"path": "updated.drawio"}, "target_pages": [{"id": PAGE}],
            "target_cell_ids": [{"page": PAGE, "cell": "storage"}], "authorized_additions": [], "authorized_deletions": [],
            "authorized_modifications": [{"page": PAGE, "cell": "storage", "properties": ["label"]}],
            "permitted_dependent_changes": [], "approval_status": "PROPOSED",
            "approval_reference": "approved in the test conversation, 2026-12-08",
        }
        path = self.dir / "manifest.json"
        path.write_bytes(json.dumps(body).encode("utf-8"))
        if approve:
            digest = run(DIFF, "--digest", "manifest.json", cwd=self.dir).stdout.split()[-1]
            body.update(approval_status="APPROVED", approved_by="repository owner", approved_at="2026-12-08T10:00:00Z",
                        manifest_sha256=digest)
            path.write_bytes(json.dumps(body).encode("utf-8"))

    def edit(self, *edits: dict) -> subprocess.CompletedProcess:
        (self.dir / "edits.json").write_bytes(json.dumps({"edits": list(edits)}).encode("utf-8"))
        return run(EDITOR, "--manifest", "manifest.json", "--edits", "edits.json", cwd=self.dir)

    def test_scripts_ship(self):
        for path in (EDITOR, DIFF, VISUAL):
            self.assertTrue(path.is_file(), path.relative_to(ROOT).as_posix())

    def test_approved_label_edit_changes_one_line(self):
        self.manifest()
        result = self.edit(RELABEL)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: PASS", result.stdout)
        before = self.original.splitlines(keepends=True)
        after = (self.dir / "updated.drawio").read_bytes().splitlines(keepends=True)
        self.assertEqual(len(before), len(after))
        changed = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
        self.assertEqual(1, len(changed), changed)
        self.assertIn(b'id="storage" value="Storage account (orders)"', after[changed[0]])

    def test_unapproved_manifest_and_strayed_edit_write_nothing(self):
        self.manifest(approve=False)
        refused = self.edit(RELABEL)
        self.assertEqual(2, refused.returncode, refused.stdout + refused.stderr)
        self.assertIn("EDIT_NOT_APPLIED", refused.stdout + refused.stderr)
        self.manifest()
        strayed = self.edit(RELABEL, {"op": "set_label", "page": PAGE, "cell": "app_service", "value": "Orders API"})
        self.assertEqual(1, strayed.returncode, strayed.stdout + strayed.stderr)
        self.assertIn("UNEXPECTED", strayed.stdout)
        self.assertFalse((self.dir / "updated.drawio").exists())
        self.assertEqual(self.original, (self.dir / "original.drawio").read_bytes())

    def test_mode_selection_and_matrix_run(self):
        chosen = json.loads(run(VISUAL, "--select-mode", "original.drawio", "--requested", "DETAILED", "--json", cwd=self.dir).stdout)
        self.assertEqual(("DETAILED", "requested", True), (chosen["mode"], chosen["source"], chosen["changes_mode"]))
        self.assertEqual("STANDARD", json.loads(run(VISUAL, "--select-mode", "--json", cwd=self.dir).stdout)["mode"])
        rows = json.loads(run(VISUAL, "--matrix", "original.drawio", "--json", cwd=self.dir).stdout)["rows"]
        self.assertEqual([("edge_app_storage", "HTTPS", "not stated")], [(r["edge"], r["protocol"], r["port"]) for r in rows])


if __name__ == "__main__":
    unittest.main()
