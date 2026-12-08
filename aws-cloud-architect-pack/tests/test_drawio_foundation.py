"""Smoke test for two of the provider-neutral draw.io skills this pack owns and ships. Offline: standard library only, no draw.io, network or
AWS access.

It runs this pack's own copies of the targeted editor (drawio-xml-authoring/scripts/edit_drawio.py) and the visual
checker (drawio-visual-quality-and-preservation/scripts/check_visual.py) on a temporary copy of the pack's fixture,
written as bytes. The fixture itself is never modified. The full regression suite for both scripts is in the repository's
tooling tests and in the AWS Expert Designer pack; this file proves that the copies installed with this pack work
together with the validator installed beside them, and that the pack routes diagram work to them.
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
DIFF = SKILLS / "diagram-validation-and-evidence" / "scripts" / "diff_drawio.py"
EDITOR = SKILLS / "drawio-xml-authoring" / "scripts" / "edit_drawio.py"
VISUAL = SKILLS / "drawio-visual-quality-and-preservation" / "scripts" / "check_visual.py"
FIXTURE_PATH = ROOT / "tests" / "fixtures" / "minimal.drawio"
FIXTURE = FIXTURE_PATH.read_bytes()
PAGE = "aws-minimal"
NEW_SKILLS = ("drawio-xml-authoring", "drawio-visual-quality-and-preservation")


def run(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(script), *args], capture_output=True, text=True, cwd=cwd, timeout=120)


class FoundationSmoke(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        (self.dir / "original.drawio").write_bytes(FIXTURE)

    def manifest(self, approve: bool, **cells: list[str]) -> None:
        inventory = run(DIFF, "--inventory", "original.drawio", cwd=self.dir)
        self.assertEqual(inventory.returncode, 0, inventory.stdout + inventory.stderr)
        body = {
            "schema_version": "1.0", "operation": "UPDATE",
            "source_diagram": {"path": "original.drawio", "sha256": re.search(r"^sha256: ([0-9a-f]{64})$", inventory.stdout, re.M).group(1)},
            "target_diagram": {"path": "updated.drawio"}, "target_pages": [{"id": PAGE}],
            "target_cell_ids": [{"page": PAGE, "cell": cell} for cell in cells], "authorized_additions": [], "authorized_deletions": [],
            "authorized_modifications": [{"page": PAGE, "cell": cell, "properties": properties} for cell, properties in cells.items()],
            "permitted_dependent_changes": [], "approval_status": "PROPOSED",
            "approval_reference": "to be approved in the test conversation, 2026-12-08",
        }
        path = self.dir / "manifest.json"
        path.write_text(json.dumps(body), encoding="utf-8")
        if approve:
            digest = run(DIFF, "--digest", "manifest.json", cwd=self.dir).stdout.split()[-1]
            body.update(approval_status="APPROVED", approved_by="diagram owner", approved_at="2026-12-08T10:00:00Z", manifest_sha256=digest)
            path.write_text(json.dumps(body), encoding="utf-8")

    def edit(self, *edits: dict) -> tuple[int, dict]:
        (self.dir / "edits.json").write_text(json.dumps({"edits": list(edits)}), encoding="utf-8")
        result = run(EDITOR, "--manifest", "manifest.json", "--edits", "edits.json", "--json", cwd=self.dir)
        return result.returncode, json.loads(result.stdout)

    def test_scripts_ship_with_the_pack(self):
        for path in (EDITOR, VISUAL, DIFF):
            self.assertTrue(path.is_file(), f"{path.relative_to(ROOT).as_posix()} is not in this pack")

    def test_a_targeted_label_edit_changes_one_line(self):
        self.manifest(True, s3=["label"])
        status, report = self.edit({"op": "set_label", "page": PAGE, "cell": "s3", "value": "Amazon S3: uploads"})
        self.assertEqual((0, "PASS"), (status, report["result"]), json.dumps(report)[:2000])
        result = (self.dir / "updated.drawio").read_bytes()
        self.assertEqual(FIXTURE.replace(b'id="s3" value="Amazon S3"', b'id="s3" value="Amazon S3: uploads"'), result)
        self.assertEqual(FIXTURE, (self.dir / "original.drawio").read_bytes())
        self.assertEqual(FIXTURE, FIXTURE_PATH.read_bytes())

    def test_an_edit_outside_the_manifest_is_withdrawn(self):
        self.manifest(True, s3=["label"])
        status, report = self.edit({"op": "set_label", "page": PAGE, "cell": "s3", "value": "Amazon S3: uploads"},
                                   {"op": "set_label", "page": PAGE, "cell": "lambda", "value": "Changed"})
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertIn("UNEXPECTED", report["semantic_diff"])
        self.assertFalse((self.dir / "updated.drawio").exists())

    def test_an_unapproved_manifest_writes_nothing(self):
        self.manifest(False, s3=["label"])
        status, report = self.edit({"op": "set_label", "page": PAGE, "cell": "s3", "value": "Amazon S3: uploads"})
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse((self.dir / "updated.drawio").exists())
        self.assertEqual(FIXTURE, (self.dir / "original.drawio").read_bytes())

    def test_mode_selection_and_matrix(self):
        default = json.loads(run(VISUAL, "--select-mode", "--json", cwd=self.dir).stdout)
        self.assertEqual(("STANDARD", "default"), (default["mode"], default["source"]))
        existing = json.loads(run(VISUAL, "--select-mode", "original.drawio", "--requested", "DETAILED", "--json", cwd=self.dir).stdout)
        self.assertEqual(("DETAILED", "requested", "COMPACT", True),
                         (existing["mode"], existing["source"], existing["inferred_mode"], existing["changes_mode"]))
        matrix = json.loads(run(VISUAL, "--matrix", "original.drawio", "--json", cwd=self.dir).stdout)
        row = {r["edge"]: r for r in matrix["rows"]}["edge_s3_lambda"]
        self.assertEqual(("not stated", "not stated"), (row["protocol"], row["port"]))

    def test_pack_routes_to_both_skills(self):
        for parts in ((".apm", "agents", "aws-cloud-architect.agent.md"), (".apm", "skills", "aws-architecture-visualization", "SKILL.md"),
                      (".apm", "prompts", "create-aws-architecture-diagram.prompt.md"), ("docs", "SKILL_INVENTORY.md"),
                      ("docs", "PROMPT_INVENTORY.md"), ("docs", "DESIGN_DECISIONS.md"), ("compatibility", "capability-map.yml"),
                      ("tests", "capability-coverage.yml"), ("tests", "trigger-cases.yml")):
            text = ROOT.joinpath(*parts).read_text(encoding="utf-8")
            for skill in NEW_SKILLS:
                self.assertIn(skill, text, f"{'/'.join(parts)} does not name {skill}")


if __name__ == "__main__":
    unittest.main()
