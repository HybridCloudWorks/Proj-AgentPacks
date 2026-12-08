"""Regression tests for this pack's copies of the shared draw.io editor and visual-quality scripts.

The scripts are loaded from this pack's own `.apm/skills` folders, so the tests fail if a copy is missing or no longer
works beside the pack's validator. Every edit runs on a temporary copy of `tests/fixtures/minimal.drawio`; the fixture
itself is only read. Everything runs offline with the standard library.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".apm" / "skills"
EDITOR = SKILLS / "drawio-xml-authoring" / "scripts" / "edit_drawio.py"
VALIDATOR = SKILLS / "diagram-validation-and-evidence" / "scripts" / "diff_drawio.py"
VISUAL = SKILLS / "drawio-visual-quality-and-preservation" / "scripts" / "check_visual.py"
FIXTURE = ROOT / "tests" / "fixtures" / "minimal.drawio"
PAGE = "gcp-minimal"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True  # no __pycache__ folder inside an installed skill
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


edit_drawio = _load("gcp_pack_edit_drawio", EDITOR)
diff_drawio = _load("gcp_pack_diff_drawio", VALIDATOR)
check_visual = _load("gcp_pack_check_visual", VISUAL)


class TargetedEditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture_bytes = FIXTURE.read_bytes()
        self.tmp = Path(tempfile.mkdtemp(prefix="gcp-drawio-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.addCleanup(lambda: self.assertEqual(self.fixture_bytes, FIXTURE.read_bytes(), "the fixture was modified"))
        self.original = self.tmp / "original.drawio"
        self.target = self.tmp / "updated.drawio"
        self.original.write_bytes(self.fixture_bytes)

    def manifest(self, *cells: str) -> Path:
        """An APPROVED change manifest that authorizes a new label on each named cell and nothing else."""
        body = {"schema_version": "1.0", "operation": "UPDATE",
                "source_diagram": {"path": "original.drawio", "sha256": diff_drawio.digest_of_file(self.original)},
                "target_diagram": {"path": "updated.drawio"}, "target_pages": [{"id": PAGE}],
                "target_cell_ids": [{"page": PAGE, "cell": cell} for cell in cells], "authorized_additions": [],
                "authorized_modifications": [{"page": PAGE, "cell": cell, "properties": ["label"]} for cell in cells],
                "authorized_deletions": [], "permitted_dependent_changes": [], "approval_status": "APPROVED",
                "approval_reference": "approved in the test conversation, 2026-12-08",
                "approved_by": "repository owner", "approved_at": "2026-12-08T10:00:00Z"}
        body["manifest_sha256"] = diff_drawio.digest_of_manifest(body)
        path = self.tmp / "manifest.json"
        path.write_bytes(json.dumps(body, indent=2).encode("utf-8"))
        return path

    def edits(self, **labels: str) -> Path:
        path = self.tmp / "edits.json"
        edits = [{"op": "set_label", "page": PAGE, "cell": cell, "value": value} for cell, value in labels.items()]
        path.write_bytes(json.dumps({"edits": edits}).encode("utf-8"))
        return path

    def cli(self, manifest: Path, edits: Path) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", "-B", str(EDITOR), "--manifest", str(manifest), "--edits", str(edits)],
                              capture_output=True, text=True, encoding="utf-8", cwd=self.tmp, timeout=60)

    def test_an_approved_label_edit_changes_one_line_and_passes(self):
        report = edit_drawio.run(self.manifest("cloud_run"), self.edits(cloud_run="Cloud Run<br>orders-api"), VALIDATOR, False)
        self.assertEqual("PASS", report["result"], edit_drawio.render(report))
        self.assertTrue(report["written"])
        before, after = self.fixture_bytes.split(b"\n"), self.target.read_bytes().split(b"\n")
        self.assertEqual(len(before), len(after))
        changed = [(old, new) for old, new in zip(before, after) if old != new]
        self.assertEqual(1, len(changed), "exactly one line may differ")
        old, new = changed[0]
        self.assertIn(b'id="cloud_run"', old)
        self.assertEqual(old.replace(b'value="Cloud Run&lt;br&gt;example-service"', b'value="Cloud Run&lt;br&gt;orders-api"'), new)
        self.assertEqual(self.fixture_bytes, self.original.read_bytes(), "the source of the edit was modified")

    def test_the_command_line_exits_zero_for_the_same_edit(self):
        done = self.cli(self.manifest("cloud_run"), self.edits(cloud_run="Cloud Run<br>orders-api"))
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertIn("result: PASS", done.stdout)
        self.assertTrue(self.target.is_file())

    def test_an_edit_to_a_cell_the_manifest_does_not_name_is_withdrawn(self):
        manifest = self.manifest("cloud_run")
        edits = self.edits(cloud_run="Cloud Run<br>orders-api", vm="Compute Engine VM<br>changed without approval")
        report = edit_drawio.run(manifest, edits, VALIDATOR, False)
        self.assertEqual("FAIL", report["result"])
        self.assertFalse(report["written"])
        self.assertIn("UNEXPECTED", report["semantic_diff"])
        self.assertFalse(self.target.exists(), "a failed edit left a target behind")
        self.assertEqual(self.fixture_bytes, self.original.read_bytes())
        # An earlier, valid result of the same manifest is put back when a later run fails.
        accepted = edit_drawio.run(manifest, self.edits(cloud_run="Cloud Run<br>orders-api"), VALIDATOR, False)
        self.assertEqual("PASS", accepted["result"], edit_drawio.render(accepted))
        earlier = self.target.read_bytes()
        edits = self.edits(cloud_run="Cloud Run<br>orders-api", vm="Compute Engine VM<br>changed without approval")
        done = self.cli(manifest, edits)
        self.assertEqual(1, done.returncode, done.stdout + done.stderr)
        self.assertIn("result: FAIL", done.stdout)
        self.assertEqual(earlier, self.target.read_bytes(), "a failed edit did not put the target back")

    def test_a_file_at_the_target_that_this_manifest_did_not_produce_is_left_alone(self):
        manifest = self.manifest("cloud_run")
        self.target.write_bytes(b"somebody else's work")
        done = self.cli(manifest, self.edits(cloud_run="Cloud Run<br>orders-api"))
        self.assertEqual(2, done.returncode, done.stdout + done.stderr)
        self.assertIn("EDIT_NOT_APPLIED", done.stdout + done.stderr)
        self.assertEqual(b"somebody else's work", self.target.read_bytes())
        self.assertEqual(self.fixture_bytes, self.original.read_bytes())

    def test_an_unapproved_manifest_applies_nothing(self):
        manifest = self.manifest("cloud_run")
        body = json.loads(manifest.read_bytes().decode("utf-8"))
        body["approval_status"] = "DRAFT"
        manifest.write_bytes(json.dumps(body, indent=2).encode("utf-8"))
        done = self.cli(manifest, self.edits(cloud_run="Cloud Run<br>orders-api"))
        self.assertEqual(2, done.returncode, done.stdout + done.stderr)
        self.assertIn("result: EDIT_NOT_APPLIED", done.stdout)
        self.assertFalse(self.target.exists())


class LayoutModeSelectionTests(unittest.TestCase):
    def cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", "-B", str(VISUAL), "--select-mode", *args],
                              capture_output=True, text=True, encoding="utf-8", timeout=60)

    def test_a_new_diagram_is_standard_by_default(self):
        chosen = check_visual.select_mode(None)
        self.assertEqual(("STANDARD", "default", False), (chosen["mode"], chosen["source"], chosen["changes_mode"]))
        done = self.cli()
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertIn("mode: STANDARD", done.stdout)

    def test_a_requested_mode_is_honoured(self):
        for mode in ("COMPACT", "STANDARD", "DETAILED"):
            with self.subTest(mode=mode):
                chosen = check_visual.select_mode(None, requested=mode)
                self.assertEqual((mode, "requested"), (chosen["mode"], chosen["source"]))
                done = self.cli("--requested", mode)
                self.assertEqual(0, done.returncode, done.stdout + done.stderr)
                self.assertIn(f"mode: {mode}", done.stdout)

    def test_an_unknown_mode_is_refused(self):
        done = self.cli("--requested", "HUGE")
        self.assertEqual(2, done.returncode, done.stdout + done.stderr)
        self.assertIn("result: VISUAL_CHECK_NOT_RUN", done.stdout)

    def test_an_existing_diagram_keeps_its_mode_unless_another_is_requested(self):
        checker = check_visual.load_checker(check_visual.DEFAULT_CHECKER)
        index, _note = check_visual.load_index(checker, check_visual.DEFAULT_CHECKER)
        document = check_visual.read_document(FIXTURE, checker, index)
        kept = check_visual.select_mode(document, audience="network and security engineers")
        self.assertEqual("inferred", kept["source"])
        self.assertFalse(kept["changes_mode"])
        other = next(mode for mode in ("COMPACT", "DETAILED") if mode != kept["mode"])
        changed = check_visual.select_mode(document, requested=other)
        self.assertEqual((other, "requested", True), (changed["mode"], changed["source"], changed["changes_mode"]))


if __name__ == "__main__":
    unittest.main()
