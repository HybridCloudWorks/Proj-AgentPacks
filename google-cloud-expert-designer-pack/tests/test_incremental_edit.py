"""Guards for incremental editing in this pack. Offline: standard library only, no draw.io or network access.

An existing diagram is changed under an approved change manifest and compared with its original by the
semantic diff this pack ships (diagram-validation-and-evidence/scripts/diff_drawio.py). These tests run that
script, as installed in this pack, on copies of the pack's own skeleton: a targeted edit passes, a change the
manifest does not name fails, and a rebuild or an unapproved manifest is refused. They also check that the
agent and the prompts route an existing diagram to that workflow, and that the Google Cloud skills leave what the
manifest does not name alone: a legacy icon, a boundary style, a VPC network that is already drawn inside a region.
The pack's diagrams are never modified. The editor that makes such a change is covered in test_targeted_edit.py.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / ".apm" / "skills" / "diagram-validation-and-evidence" / "scripts"
DIFF = SCRIPTS / "diff_drawio.py"
SKELETON = sorted((ROOT / "templates").glob("*skeleton*.drawio"))[0]
OPERATIONS = ("CREATE", "UPDATE", "REPAIR", "REFLOW", "REVIEW", "EXPORT", "REBUILD")


def diff(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(DIFF), *args], capture_output=True, text=True, cwd=cwd, timeout=120)


class Workspace(unittest.TestCase):
    """A scratch folder holding a copy of the skeleton, and the two labelled cells the edits use."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.text = SKELETON.read_bytes().decode("utf-8")
        (self.dir / "original.drawio").write_bytes(self.text.encode("utf-8"))
        root = ET.fromstring(self.text)
        page = root.find("diagram")
        self.page = page.get("id")
        labelled = [c for c in page.iter("mxCell") if c.get("vertex") == "1" and c.get("value") and c.get("id")
                    and self.text.count(f'id="{c.get("id")}" value="') == 1]
        self.assertGreaterEqual(len(labelled), 2, "the skeleton needs two labelled vertices")
        self.assertEqual("google-cloud-skeleton", self.page)
        ids = [c.get("id") for c in labelled]
        # The Cloud SQL instance and the Cloud NAT gateway: two Google Cloud cells in different frames.
        self.assertLessEqual({"sql_main", "nat_region"}, set(ids), "the skeleton no longer has the two cells these tests relabel")
        self.first, self.second = "sql_main", "nat_region"
        inventory = diff("--inventory", "original.drawio", cwd=self.dir)
        self.assertEqual(inventory.returncode, 0, inventory.stdout + inventory.stderr)
        self.sha = re.search(r"^sha256: ([0-9a-f]{64})$", inventory.stdout, re.M).group(1)

    def tearDown(self):
        self._tmp.cleanup()

    def relabel(self, text: str, cell: str) -> str:
        marker = f'id="{cell}" value="'
        return text.replace(marker, marker + "Changed: ")

    def write(self, name: str, text: str) -> None:
        (self.dir / name).write_bytes(text.encode("utf-8"))

    def manifest(self, operation: str = "UPDATE", approve: bool = True) -> None:
        body = {
            "schema_version": "1.0", "operation": operation,
            "source_diagram": {"path": "original.drawio", "sha256": self.sha},
            "target_diagram": {"path": "updated.drawio"},
            "target_pages": [{"id": self.page}],
            "target_cell_ids": [{"page": self.page, "cell": self.first}],
            "authorized_additions": [], "authorized_deletions": [],
            "authorized_modifications": [{"page": self.page, "cell": self.first, "properties": ["label"]}],
            "permitted_dependent_changes": [], "approval_status": "PROPOSED",
        }
        path = self.dir / "manifest.json"
        path.write_text(json.dumps(body), encoding="utf-8")
        if approve:
            digest = diff("--digest", "manifest.json", cwd=self.dir).stdout.split()[-1]
            body.update(approval_status="APPROVED", approval_reference="test", approved_by="test",
                        approved_at="2026-12-08T10:00:00Z", manifest_sha256=digest)
            path.write_text(json.dumps(body), encoding="utf-8")

    def compare(self) -> subprocess.CompletedProcess:
        return diff("original.drawio", "updated.drawio", "--manifest", "manifest.json", cwd=self.dir)


class IncrementalEdit(Workspace):
    def test_validator_ships_with_its_reference(self):
        self.assertTrue(DIFF.is_file(), "diff_drawio.py is not in this pack")
        self.assertTrue((SCRIPTS / "check_drawio.py").is_file())
        self.assertTrue((SCRIPTS.parent / "references" / "change-manifest.md").is_file())

    def test_authorized_label_change_passes(self):
        self.manifest()
        self.assertEqual(diff("--preflight", "original.drawio", "--manifest", "manifest.json", cwd=self.dir).returncode, 0)
        self.write("updated.drawio", self.relabel(self.text, self.first))
        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("result: PASS", result.stdout)
        self.assertNotIn("UNEXPECTED", result.stdout)

    def test_change_outside_the_manifest_fails(self):
        self.manifest()
        self.write("updated.drawio", self.relabel(self.relabel(self.text, self.first), self.second))
        result = self.compare()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, rf"UNEXPECTED\s+\[{re.escape(self.page)}\] {re.escape(self.second)}: label changed")

    def test_renamed_ids_fail(self):
        """What a regeneration does: the same drawing under new cell IDs."""
        self.manifest()
        marker = f'"{self.second}"'
        self.write("updated.drawio", self.relabel(self.text, self.first).replace(marker, f'"{self.second}_regenerated"'))
        result = self.compare()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("UNEXPECTED", result.stdout)

    def test_rebuild_manifest_is_refused(self):
        self.manifest(operation="REBUILD", approve=False)
        self.write("updated.drawio", self.text)
        result = self.compare()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("SEMANTIC_DIFF_NOT_RUN", result.stdout + result.stderr)

    def test_unapproved_manifest_is_refused(self):
        self.manifest(approve=False)
        self.write("updated.drawio", self.relabel(self.text, self.first))
        result = self.compare()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("SEMANTIC_DIFF_NOT_RUN", result.stdout + result.stderr)

    def test_a_frame_moved_into_another_scope_fails_even_with_its_label_authorized(self):
        """The manifest lets the Cloud SQL label change. Moving the VPC network frame into a region frame is not in it."""
        self.manifest()
        moved = re.sub(r'(<mxCell id="vpc_main"[^>]*? parent=")project_workload(")', r"\1region_managed\2", self.relabel(self.text, self.first))
        self.assertIn('parent="region_managed"', re.search(r'<mxCell id="vpc_main"[^>]*>', moved).group(0))
        self.write("updated.drawio", moved)
        result = self.compare()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, rf"UNEXPECTED\s+\[{re.escape(self.page)}\] vpc_main: parent changed")
        self.assertNotRegex(result.stdout, rf"UNEXPECTED\s+\[{re.escape(self.page)}\] {self.first}\b")

    def test_a_legacy_icon_swapped_in_outside_the_manifest_fails(self):
        self.manifest()
        swapped = self.relabel(self.text, self.first).replace("shape=mxgraph.gcp3.networking;fillColor=#9aa0a6", "shape=mxgraph.gcp2.cloud_nat", 1)
        self.write("updated.drawio", swapped)
        result = self.compare()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, rf"UNEXPECTED\s+\[{re.escape(self.page)}\] lb_external: style changed")

    def test_an_added_page_outside_the_manifest_fails(self):
        self.manifest()
        page = ('  <diagram id="detail" name="Detail">\n    <mxGraphModel><root><mxCell id="0" /><mxCell id="1" parent="0" /></root>'
                "</mxGraphModel>\n  </diagram>\n")
        updated = self.relabel(self.text, self.first).replace("</mxfile>", page + "</mxfile>")
        self.write("updated.drawio", updated)
        result = self.compare()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("UNEXPECTED", result.stdout)
        self.assertIn("detail", result.stdout)

    def test_inventory_lists_the_page_the_cells_and_a_digest(self):
        inventory = diff("--inventory", "original.drawio", cwd=self.dir)
        self.assertEqual(inventory.returncode, 0, inventory.stdout + inventory.stderr)
        for needle in ("google-cloud-skeleton", "sql_main", "vpc_main", "edge_vm_a_sql", f"sha256: {self.sha}"):
            self.assertIn(needle, inventory.stdout)

    def test_skeleton_is_untouched(self):
        self.manifest()
        self.write("updated.drawio", self.relabel(self.text, self.first))
        self.compare()
        self.assertEqual(SKELETON.read_bytes().decode("utf-8"), self.text)


class Routing(unittest.TestCase):
    def read(self, *parts: str) -> str:
        return ROOT.joinpath(*parts).read_text(encoding="utf-8")

    def test_agent_names_every_operation_and_the_diff(self):
        for path in sorted((ROOT / ".apm" / "agents").glob("*.agent.md")):
            text = path.read_text(encoding="utf-8")
            for operation in OPERATIONS:
                self.assertIn(operation, text, f"{path.name} does not name {operation}")
            self.assertIn("diff_drawio.py", text)
            self.assertIn("change manifest", text)
            self.assertNotIn("design, reconstruction, review, or export", text)

    def test_update_prompt_requires_manifest_before_edit(self):
        prompts = sorted((ROOT / ".apm" / "prompts").glob("update-*-diagram.prompt.md"))
        self.assertEqual(len(prompts), 1, "one update prompt is expected")
        text = prompts[0].read_text(encoding="utf-8")
        for needle in ("--inventory", "PROPOSED", "--preflight", "--manifest", "wait for approval", "Never regenerate"):
            self.assertIn(needle, text)
        self.assertLess(text.index("--preflight"), text.index("to make the change at cell level"))

    def test_edit_prompts_use_the_manifest_and_create_prompts_do_not_overwrite(self):
        for path in sorted((ROOT / ".apm" / "prompts").glob("*.prompt.md")):
            text = path.read_text(encoding="utf-8")
            if re.search(r"(repair|reflow)", path.name):
                self.assertIn("change manifest", text, path.name)
                self.assertIn("diff_drawio.py", text, path.name)
                self.assertRegex(text, r"[Nn]ever (run an automatic layout over the file, and never )?rebuild", path.name)
            if re.search(r"(design|derive|from-infrastructure|model-)", path.name):
                self.assertIn("is a CREATE", text, path.name)
            self.assertNotIn("later regeneration", text, path.name)

    def test_contract_reports_the_semantic_diff(self):
        for path in sorted((ROOT / ".apm" / "instructions").glob("*-contract.instructions.md")):
            text = path.read_text(encoding="utf-8")
            self.assertIn("SEMANTIC_DIFF_NOT_RUN", text)
            self.assertIn("before the first write", text)

    def test_provider_skills_bound_edits_by_the_manifest(self):
        bounded = [p for p in sorted((ROOT / ".apm" / "skills").glob("*/SKILL.md"))
                   if "## Editing an existing diagram" in p.read_text(encoding="utf-8")]
        self.assertEqual(["google-cloud-icons-and-visual-language", "google-cloud-layout-and-composition", "google-cloud-xml-authoring"],
                         [p.parent.name for p in bounded])
        for path in bounded:
            self.assertIn("approved change manifest", path.read_text(encoding="utf-8"), path.parent.name)
            self.assertIn("diff_drawio.py", path.read_text(encoding="utf-8"), path.parent.name)

    def test_google_cloud_skills_leave_what_the_manifest_does_not_name(self):
        icons = self.read(".apm", "skills", "google-cloud-icons-and-visual-language", "SKILL.md")
        self.assertIn("A cell the manifest does not name keeps its style exactly, including a legacy `gcp2` icon", icons)
        self.assertIn("do not modernize it", icons)
        self.assertIn("Replacing legacy icons across a diagram is its own request, with every affected cell named in the manifest.", icons)
        xml = self.read(".apm", "skills", "google-cloud-xml-authoring", "SKILL.md")
        self.assertIn("such as a VPC network frame inside a region frame, is reported, not fixed", xml)
        self.assertIn("Move a resource to another zone, subnet, region or project with `set_parent`", xml)
        layout = self.read(".apm", "skills", "google-cloud-layout-and-composition", "SKILL.md")
        self.assertIn("Do not move, resize or reroute anything else. Existing waypoints are kept unless the manifest names that edge.", layout)
        for path in sorted((ROOT / ".apm" / "agents").glob("*.agent.md")):
            text = path.read_text(encoding="utf-8")
            self.assertIn("cell IDs, labels, styles, geometry, parents, connector endpoints and waypoints, pages and layers", text)
            self.assertIn("Do not modernize legacy icons, restyle boundaries or tidy layout that the request did not name.", text)

    def test_update_prompt_places_a_new_resource_in_its_google_cloud_scope(self):
        text = self.read(".apm", "prompts", "update-google-cloud-diagram.prompt.md")
        self.assertIn("Decide which project, VPC network, region, subnet and zone a new or moved resource belongs to", text)
        self.assertIn("whether it is zonal, regional or global, and with Shared VPC which project owns it", text)
        self.assertIn("its ID, label, style, geometry, parent, connector endpoints and waypoints, and every page and layer", text)


if __name__ == "__main__":
    unittest.main()
