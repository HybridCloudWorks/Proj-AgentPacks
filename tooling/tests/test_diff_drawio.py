"""Tests for diff_drawio.py, the read-only semantic-diff validator of each pack's own diagram-validation-and-evidence skill.

Each test builds an original and an updated file in a temporary folder, writes the change manifest an agent would
have had approved, and checks how every difference is classified. No committed diagram is edited: the AWS and Azure
skeletons are copied first.

Run from the repository root: python -m unittest discover -s tooling/tests -v
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# Each pack owns its copy of the diagram skills; there is no central copy. The suite runs against one pack's copy,
# named by DIAGRAM_SKILLS_PACK. test_tooling.py reruns it for every pack whose copy differs from the default.
PACK = os.environ.get("DIAGRAM_SKILLS_PACK", "aws-expert-designer-pack")
SKILLS = REPO / PACK / ".apm" / "skills"


def _skill(name: str) -> Path:
    """This pack's folder for a diagram skill: the usual name, or the one renamed folder that ends with it."""
    renamed = sorted(path for path in SKILLS.glob(f"*-{name}") if path.is_dir())
    return renamed[0] if len(renamed) == 1 and not (SKILLS / name).is_dir() else SKILLS / name


SCRIPTS = _skill("diagram-validation-and-evidence") / "scripts"
DIFF = SCRIPTS / "diff_drawio.py"
_spec = importlib.util.spec_from_file_location("diff_drawio", DIFF)
diff_drawio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(diff_drawio)

AWS_SKELETON = REPO / "aws-expert-designer-pack" / "templates" / "aws-diagram-skeleton.drawio"
AZURE_SKELETON = REPO / "azure-expert-designer-pack" / "templates" / "azure-diagram-skeleton.drawio"
EC2 = ("sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor=#ED7100;strokeColor=none;dashed=0;"
       "verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;aspect=fixed;pointerEvents=1;"
       "shape=mxgraph.aws4.instance2;")
LEGACY = "outlineConnect=0;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;" \
         "shape=mxgraph.aws3.ec2;fillColor=#F58534;gradientColor=none;"
EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;"

# Two pages. Page one has a second layer, a container, a legacy icon, an edge with waypoints and a label cell, and a
# cell wrapped in an object element.
SAMPLE = f"""<mxfile host="drawio" compressed="false">
  <diagram id="p1" name="Runtime">
    <mxGraphModel dx="800" dy="600" grid="1" gridSize="10" page="1" pageWidth="1100" pageHeight="850">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="notes" value="Notes" parent="0" />
        <mxCell id="box" value="Subnet" style="rounded=0;container=1;collapsible=0;html=1;" vertex="1" parent="1">
          <mxGeometry x="100" y="100" width="300" height="200" as="geometry" />
        </mxCell>
        <mxCell id="app" value="Amazon EC2 app" style="{EC2}" vertex="1" parent="box">
          <mxGeometry x="40" y="60" width="48" height="48" as="geometry" />
        </mxCell>
        <mxCell id="old" value="Amazon EC2 legacy" style="{LEGACY}" vertex="1" parent="box">
          <mxGeometry x="200" y="60" width="48" height="48" as="geometry" />
        </mxCell>
        <object id="db" label="Database" owner="data-team">
          <mxCell style="shape=cylinder3;html=1;" vertex="1" parent="1">
            <mxGeometry x="500" y="160" width="60" height="80" as="geometry" />
          </mxCell>
        </object>
        <mxCell id="e1" value="" style="{EDGE}" edge="1" parent="1" source="app" target="db">
          <mxGeometry relative="1" as="geometry">
            <Array as="points">
              <mxPoint x="300" y="184" />
              <mxPoint x="300" y="200" />
            </Array>
          </mxGeometry>
        </mxCell>
        <mxCell id="e1_label" value="SQL" style="edgeLabel;html=1;align=center;" vertex="1" connectable="0" parent="e1">
          <mxGeometry x="-0.2" relative="1" as="geometry">
            <mxPoint as="offset" />
          </mxGeometry>
        </mxCell>
        <mxCell id="note1" value="Reviewed" style="text;html=1;" vertex="1" parent="notes">
          <mxGeometry x="100" y="320" width="120" height="20" as="geometry" />
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
  <diagram id="p2" name="Network">
    <mxGraphModel dx="800" dy="600" grid="1" gridSize="10" page="1" pageWidth="1100" pageHeight="850">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="vpc" value="VPC" style="rounded=0;html=1;" vertex="1" parent="1">
          <mxGeometry x="60" y="60" width="200" height="120" as="geometry" />
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""


def refs(page: str, *cells: str) -> list[dict]:
    return [{"page": page, "cell": cell} for cell in cells]


class Case(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="diff-drawio-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.original = self.tmp / "original.drawio"
        self.updated = self.tmp / "updated.drawio"
        self.original.write_text(SAMPLE, encoding="utf-8")

    def edit(self, *pairs: tuple[str, str], source: str | None = None) -> None:
        """Write the updated file: the original text with each exact fragment replaced once."""
        text = self.original.read_text(encoding="utf-8") if source is None else source
        for before, after in pairs:
            self.assertEqual(1, text.count(before), f"fragment not found exactly once: {before[:60]}")
            text = text.replace(before, after)
        self.updated.write_text(text, encoding="utf-8")

    def manifest(self, operation: str = "UPDATE", pages: tuple[str, ...] = ("p1",), status: str = "APPROVED",
                 **fields) -> Path:
        body = {"schema_version": "1.0", "operation": operation,
                "source_diagram": {"path": "original.drawio", "sha256": diff_drawio.digest_of_file(self.original)},
                "target_diagram": {"path": "updated.drawio"}, "target_pages": [{"id": p} for p in pages],
                "target_cell_ids": [], "authorized_additions": [], "authorized_modifications": [],
                "authorized_deletions": [], "permitted_dependent_changes": [], "approval_status": status,
                "approval_reference": "approved in the test conversation, 2026-12-08"}
        body.update(fields)
        if status == "APPROVED":
            body.update({"approved_by": "repository owner", "approved_at": "2026-12-08T10:00:00Z"})
            body.setdefault("manifest_sha256", diff_drawio.digest_of_manifest(body))
        path = self.tmp / "manifest.json"
        path.write_text(json.dumps(body, indent=2), encoding="utf-8")
        return path

    def diff(self, manifest: Path | None) -> dict:
        return diff_drawio.run_diff(self.original, self.updated, manifest)

    def kinds(self, report: dict) -> dict:
        return {(c["cell"], c["change"].split(" (")[0]): c["classification"] for c in report["changes"]}

    def assertPass(self, report: dict) -> None:
        self.assertEqual("PASS", report["result"], diff_drawio.render_diff(report))

    def assertFail(self, report: dict, *unexpected: tuple) -> None:
        self.assertEqual("FAIL", report["result"], diff_drawio.render_diff(report))
        kinds = self.kinds(report)
        for item in unexpected:
            self.assertEqual("UNEXPECTED", kinds.get(item), diff_drawio.render_diff(report))


class TargetedEdits(Case):
    def test_label_change_keeps_everything_else(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 application server"'))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}]))
        self.assertPass(report)
        self.assertEqual({("app", "label changed"): "AUTHORIZED"}, self.kinds(report))

    def test_label_change_on_another_cell_is_unexpected(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 application server"'), ('label="Database"', 'label="DB"'))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}]))
        self.assertFail(report, ("db", "label changed"))

    def test_icon_correction_changes_only_the_style_and_resolves_the_finding(self):
        self.edit((LEGACY, EC2))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "old"), authorized_modifications=[
            {"page": "p1", "cell": "old", "properties": ["style"]}]))
        self.assertPass(report)
        self.assertEqual({("old", "style changed"): "AUTHORIZED"}, self.kinds(report))
        self.assertEqual(1, len(report["baseline"]["resolved"]))
        self.assertEqual([], report["baseline"]["introduced"])

    def test_resource_addition_with_container_growth(self):
        new_cell = (f'<mxCell id="cache" value="Amazon EC2 cache" style="{EC2}" vertex="1" parent="box">'
                    '<mxGeometry x="40" y="180" width="48" height="48" as="geometry" /></mxCell>\n'
                    f'<mxCell id="e_cache" value="" style="{EDGE}" edge="1" parent="1" source="app" target="cache">'
                    '<mxGeometry relative="1" as="geometry" /></mxCell>\n        <mxCell id="note1"')
        self.edit(('<mxCell id="note1"', new_cell),
                  ('<mxGeometry x="100" y="100" width="300" height="200" as="geometry" />',
                   '<mxGeometry x="100" y="100" width="300" height="280" as="geometry" />'))
        fields = {"target_cell_ids": refs("p1", "box"), "authorized_additions": [
            {"id": "cache", "page": "p1", "parent": "box", "kind": "vertex", "purpose": "Add the cache"},
            {"id": "e_cache", "page": "p1", "parent": "1", "kind": "edge", "purpose": "Application to cache"}]}
        report = self.diff(self.manifest(permitted_dependent_changes=["container_resize"], **fields))
        self.assertPass(report)
        self.assertEqual({("cache", "cell added"): "AUTHORIZED", ("e_cache", "cell added"): "AUTHORIZED",
                          ("box", "geometry changed"): "DEPENDENT"}, self.kinds(report))
        self.assertFail(self.diff(self.manifest(**fields)), ("box", "geometry changed"))

    def test_addition_that_was_not_authorized_or_went_elsewhere(self):
        new_cell = (f'<mxCell id="cache" value="Amazon EC2 cache" style="{EC2}" vertex="1" parent="1">'
                    '<mxGeometry x="40" y="400" width="48" height="48" as="geometry" /></mxCell>\n'
                    '        <mxCell id="note1"')
        self.edit(('<mxCell id="note1"', new_cell))
        self.assertFail(self.diff(self.manifest()), ("cache", "cell added"))
        wrong_parent = self.manifest(authorized_additions=[
            {"id": "cache", "page": "p1", "parent": "box", "kind": "vertex", "purpose": "Add the cache"}])
        self.assertFail(self.diff(wrong_parent), ("cache", "cell added"))

    def test_authorized_addition_that_is_missing_fails(self):
        self.edit()
        report = self.diff(self.manifest(authorized_additions=[
            {"id": "cache", "page": "p1", "parent": "box", "kind": "vertex", "purpose": "Add the cache"}]))
        self.assertEqual("FAIL", report["result"])
        self.assertEqual(["addition of 'cache' on page 'p1'"], report["not_applied"])

    def test_connector_waypoint_change(self):
        self.edit(('<mxPoint x="300" y="200" />', '<mxPoint x="300" y="220" />'))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "e1"), authorized_modifications=[
            {"page": "p1", "cell": "e1", "properties": ["waypoints"]}]))
        self.assertPass(report)
        self.assertEqual({("e1", "waypoints changed"): "AUTHORIZED"}, self.kinds(report))
        self.assertFail(self.diff(self.manifest()), ("e1", "waypoints changed"))

    def test_deletion_takes_its_edge_and_label_cell(self):
        text = self.original.read_text(encoding="utf-8")
        start, end = text.index('<object id="db"'), text.index('<mxCell id="note1"')
        self.updated.write_text(text[:start] + text[end:], encoding="utf-8")
        fields = {"target_cell_ids": refs("p1", "db", "e1", "e1_label"),
                  "authorized_deletions": refs("p1", "db", "e1")}
        report = self.diff(self.manifest(permitted_dependent_changes=["label_cell_follow"], **fields))
        self.assertPass(report)
        self.assertEqual("DEPENDENT", self.kinds(report)[("e1_label", "cell removed")])
        self.assertFail(self.diff(self.manifest(**fields)), ("e1_label", "cell removed"))


class Reflow(Case):
    MOVE = ('<mxGeometry x="500" y="160" width="60" height="80" as="geometry" />',
            '<mxGeometry x="560" y="160" width="60" height="80" as="geometry" />')
    ROUTE = ('<mxPoint x="300" y="200" />', '<mxPoint x="330" y="200" />')

    def test_localized_reflow_moves_one_cell_and_reroutes_its_edge(self):
        self.edit(self.MOVE, self.ROUTE)
        fields = {"target_cell_ids": refs("p1", "db", "e1"), "authorized_modifications": [
            {"page": "p1", "cell": "db", "properties": ["geometry"]}]}
        report = self.diff(self.manifest("REFLOW", permitted_dependent_changes=["edge_reroute_incident"], **fields))
        self.assertPass(report)
        self.assertEqual({("db", "geometry changed"): "AUTHORIZED", ("e1", "waypoints changed"): "DEPENDENT"},
                         self.kinds(report))
        self.assertFail(self.diff(self.manifest("REFLOW", **fields)), ("e1", "waypoints changed"))

    def test_reflow_that_moves_an_unlisted_cell_fails(self):
        self.edit(self.MOVE, ('<mxGeometry x="40" y="60" width="48" height="48" as="geometry" />',
                              '<mxGeometry x="60" y="60" width="48" height="48" as="geometry" />'))
        report = self.diff(self.manifest("REFLOW", target_cell_ids=refs("p1", "db"), authorized_modifications=[
            {"page": "p1", "cell": "db", "properties": ["geometry"]}]))
        self.assertFail(report, ("app", "geometry changed"))

    def test_reflow_cannot_authorize_a_change_of_meaning(self):
        self.edit(self.MOVE)
        for properties, addition in ((["geometry", "label"], []), (["geometry", "parent"], []), (["geometry"], [
                {"id": "x", "page": "p1", "parent": "1", "kind": "vertex", "purpose": "new"}])):
            with self.subTest(properties=properties, addition=bool(addition)):
                manifest = self.manifest("REFLOW", target_cell_ids=refs("p1", "db"), authorized_additions=addition,
                                         authorized_modifications=[{"page": "p1", "cell": "db", "properties": properties}])
                with self.assertRaises(diff_drawio.NotRun) as caught:
                    self.diff(manifest)
                self.assertIn("REFLOW", str(caught.exception))

    def test_reparenting_keeps_the_absolute_position(self):
        self.edit(('vertex="1" parent="box">\n          <mxGeometry x="40" y="60" width="48" height="48" as="geometry" />',
                   'vertex="1" parent="1">\n          <mxGeometry x="140" y="160" width="48" height="48" as="geometry" />'))
        fields = {"target_cell_ids": refs("p1", "app"), "authorized_modifications": [
            {"page": "p1", "cell": "app", "properties": ["parent"]}]}
        report = self.diff(self.manifest(permitted_dependent_changes=["child_follow_parent"], **fields))
        self.assertPass(report)
        self.assertEqual("DEPENDENT", self.kinds(report)[("app", "geometry changed")])
        self.assertFail(self.diff(self.manifest(**fields)), ("app", "geometry changed"))


class Rebuild(Case):
    def test_a_regenerated_file_fails_an_update_manifest(self):
        text = self.original.read_text(encoding="utf-8").replace('value="Amazon EC2 app"', 'value="Amazon EC2 server"')
        for number, cell in enumerate(("box", "app", "old", "db", "e1_label", "e1", "note1"), 2):
            text = text.replace(f'"{cell}"', f'"cell-{number}"')
        self.updated.write_text(text, encoding="utf-8")
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}]))
        self.assertEqual("FAIL", report["result"])
        self.assertGreaterEqual(report["counts"]["UNEXPECTED"], 12)
        renamed = [c["change"] for c in report["changes"] if "its id changed" in c["change"]]
        self.assertTrue(any("'cell-2'" in change for change in renamed), renamed)

    def test_a_manifest_cannot_authorize_a_rebuild(self):
        self.edit()
        with self.assertRaises(diff_drawio.NotRun) as caught:
            self.diff(self.manifest("REBUILD"))
        self.assertIn("explicit rebuild authorization", str(caught.exception))
        self.assertEqual(diff_drawio.NOT_RUN, diff_drawio.run_preflight(self.original, self.manifest("REBUILD"))["result"])


class PagesAndLayers(Case):
    PAGE_TWO = ('<mxGeometry x="60" y="60" width="200" height="120" as="geometry" />',
                '<mxGeometry x="80" y="60" width="200" height="120" as="geometry" />')

    def test_a_change_on_a_page_outside_the_manifest_fails(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 server"'), self.PAGE_TWO)
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}]))
        self.assertFail(report, ("vpc", "geometry changed"))
        reason = next(c["reason"] for c in report["changes"] if c["cell"] == "vpc")
        self.assertIn("target_pages", reason)

    def test_removing_renaming_or_reordering_a_page_needs_authorization(self):
        text = self.original.read_text(encoding="utf-8")
        split = text.index('  <diagram id="p2"')
        first, second = text[text.index('  <diagram id="p1"'):split], text[split:text.index("</mxfile>")]
        cases = {"page removed": text[:split] + "</mxfile>\n",
                 "page renamed from 'Network' to 'Net'": text.replace('name="Network"', 'name="Net"'),
                 "page moved in the page order": text[:text.index('  <diagram id="p1"')] + second + first + "</mxfile>\n"}
        for change, updated in cases.items():
            with self.subTest(change=change):
                self.updated.write_text(updated, encoding="utf-8")
                report = self.diff(self.manifest())
                self.assertEqual("FAIL", report["result"])
                self.assertTrue(any(c["change"].startswith(change) and c["classification"] == "UNEXPECTED"
                                    for c in report["changes"]), diff_drawio.render_diff(report))

    def test_an_authorized_page_addition_and_rename(self):
        page = ('  <diagram id="p3" name="Detail">\n    <mxGraphModel>\n      <root>\n        <mxCell id="0" />\n'
                '        <mxCell id="1" parent="0" />\n        <mxCell id="t" value="Detail" style="text;html=1;" '
                'vertex="1" parent="1"><mxGeometry x="10" y="10" width="100" height="20" as="geometry" /></mxCell>\n'
                '      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>')
        self.edit(("</mxfile>", page), ('name="Network"', 'name="Network view"'))
        fields = {"authorized_page_changes": [{"action": "add", "id": "p3", "name": "Detail"},
                                              {"action": "rename", "id": "p2", "name": "Network view"}],
                  "authorized_additions": [{"id": "t", "page": "p3", "parent": "1", "kind": "vertex", "purpose": "Title"}]}
        self.assertPass(self.diff(self.manifest(**fields)))
        del fields["authorized_additions"]
        self.assertFail(self.diff(self.manifest(**fields)), ("t", "cell added on the new page"))

    def test_layers_are_preserved(self):
        cases = {"parent": ('vertex="1" parent="notes">', 'vertex="1" parent="1">'),
                 "visibility": ('<mxCell id="notes" value="Notes" parent="0" />',
                                '<mxCell id="notes" value="Notes" parent="0" visible="0" />'),
                 "locked": ('<mxCell id="notes" value="Notes" parent="0" />',
                            '<mxCell id="notes" value="Notes" style="locked=1;" parent="0" />')}
        for prop, pair in cases.items():
            with self.subTest(property=prop):
                self.edit(pair)
                cell = "note1" if prop == "parent" else "notes"
                self.assertFail(self.diff(self.manifest()), (cell, f"{prop} changed"))
                allowed = self.manifest(target_cell_ids=refs("p1", cell), authorized_modifications=[
                    {"page": "p1", "cell": cell, "properties": [prop]}])
                report = self.diff(allowed)
                self.assertEqual("AUTHORIZED", self.kinds(report)[(cell, f"{prop} changed")])

    def test_removing_a_layer_is_unexpected(self):
        self.edit(('        <mxCell id="notes" value="Notes" parent="0" />\n', ""), ('parent="notes"', 'parent="1"'))
        self.assertFail(self.diff(self.manifest()), ("notes", "cell removed"), ("note1", "parent changed"))


class Baseline(Case):
    def test_an_existing_legacy_icon_is_reported_and_does_not_fail(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 server"'))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}]))
        self.assertPass(report)
        existing = [f for f in report["baseline"]["existing"] if f["cell"] == "old"]
        self.assertEqual(1, len(existing), report["baseline"])
        self.assertIn("legacy", existing[0]["message"])
        self.assertEqual([], report["baseline"]["introduced"])

    def test_modernizing_a_legacy_icon_the_manifest_does_not_name_fails(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 server"'), (LEGACY, EC2))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}]))
        self.assertFail(report, ("old", "style changed"))

    def test_a_new_cell_with_a_legacy_icon_is_an_introduced_finding(self):
        new_cell = (f'<mxCell id="cache" value="Amazon EC2 cache" style="{LEGACY}" vertex="1" parent="1">'
                    '<mxGeometry x="40" y="400" width="48" height="48" as="geometry" /></mxCell>\n'
                    '        <mxCell id="note1"')
        self.edit(('<mxCell id="note1"', new_cell))
        report = self.diff(self.manifest(authorized_additions=[
            {"id": "cache", "page": "p1", "parent": "1", "kind": "vertex", "purpose": "Add the cache"}]))
        self.assertEqual("FAIL", report["result"])
        self.assertNotIn("UNEXPECTED", report["counts"])
        self.assertEqual(["cache"], [f["cell"] for f in report["baseline"]["introduced"]])

    def test_an_authorized_deletion_that_leaves_a_dangling_edge_fails(self):
        text = self.original.read_text(encoding="utf-8")
        start, end = text.index('<object id="db"'), text.index('<mxCell id="e1"')
        self.updated.write_text(text[:start] + text[end:], encoding="utf-8")
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "db"), authorized_deletions=refs("p1", "db")))
        self.assertEqual("FAIL", report["result"])
        self.assertTrue(any("does not exist" in f["message"] for f in report["baseline"]["introduced"]))


class UnexpectedChanges(Case):
    def test_every_property_is_watched(self):
        geometry = '<mxGeometry x="40" y="60" width="48" height="48" as="geometry" />'
        cases = {
            ("app", "label"): ('value="Amazon EC2 app"', 'value="EC2"'),
            ("db", "style"): ("shape=cylinder3;html=1;", "shape=cylinder3;html=1;fillColor=#ff0000;"),
            ("app", "geometry"): (geometry, geometry.replace('x="40"', 'x="41"')),
            ("app", "parent"): (f'style="{EC2}" vertex="1" parent="box"', f'style="{EC2}" vertex="1" parent="1"'),
            ("e1", "source"): ('source="app" target="db"', 'source="old" target="db"'),
            ("e1", "target"): ('source="app" target="db"', 'source="app" target="old"'),
            ("e1", "waypoints"): ('<mxPoint x="300" y="184" />', '<mxPoint x="310" y="184" />'),
            ("notes", "visibility"): ('value="Notes" parent="0"', 'value="Notes" parent="0" visible="0"'),
            ("notes", "locked"): ('value="Notes" parent="0"', 'value="Notes" style="locked=1;" parent="0"'),
            ("db", "metadata"): ('owner="data-team"', 'owner="platform-team"'),
            ("e1_label", "metadata"): ('connectable="0" parent="e1"', 'connectable="1" parent="e1"'),
        }
        for (cell, prop), pair in cases.items():
            with self.subTest(cell=cell, property=prop):
                self.edit(pair)
                self.assertFail(self.diff(self.manifest()), (cell, f"{prop} changed"))

    def test_drawing_order_is_watched(self):
        text = self.original.read_text(encoding="utf-8")
        start, end = text.index('        <mxCell id="note1"'), text.index("      </root>")
        block = text[start:end]
        moved = text[:start] + text[end:]
        anchor = '        <mxCell id="box"'
        self.updated.write_text(moved.replace(anchor, block + anchor, 1), encoding="utf-8")
        self.assertFail(self.diff(self.manifest()), ("note1", "order changed"))

    def test_diagram_level_attributes_cannot_be_authorized(self):
        self.edit(('pageWidth="1100" pageHeight="850">\n      <root>\n        <mxCell id="0" />\n        <mxCell id="1" '
                   'parent="0" />\n        <mxCell id="notes"',
                   'pageWidth="1600" pageHeight="850">\n      <root>\n        <mxCell id="0" />\n        <mxCell id="1" '
                   'parent="0" />\n        <mxCell id="notes"'))
        report = self.diff(self.manifest())
        self.assertEqual("FAIL", report["result"])
        self.assertTrue(any("model.pageWidth" in c["change"] for c in report["changes"]))

    def test_formatting_alone_is_no_change_of_meaning_and_still_not_an_edit(self):
        text = self.original.read_text(encoding="utf-8")
        text = text.replace('<mxGeometry x="100" y="100" width="300" height="200" as="geometry" />',
                            '<mxGeometry as="geometry" height="200.0" width="300" y="100" x="100"/>')
        text = text.replace("rounded=0;container=1;collapsible=0;html=1;", "html=1;collapsible=0;container=1;rounded=0")
        self.updated.write_text(text.replace("\n", "\r\n"), encoding="utf-8", newline="")
        report = self.diff(self.manifest())
        self.assertEqual([], report["changes"])
        self.assertEqual("FAIL", report["result"])  # the file was written again, which no manifest authorizes
        self.assertIn("re-serialized", " ".join(report["failures"]))
        self.assertIn({"page": "p1", "cell": "box"}, report["rewritten"])
        self.assertIn("REWRITTEN", diff_drawio.render_diff(report))
        lenient = diff_drawio.run_diff(self.original, self.updated, self.manifest(), meaning_only=True)
        self.assertPass(lenient)
        self.assertEqual(report["rewritten"], lenient["rewritten"])

    def test_text_around_the_cells_is_compared_whether_or_not_a_page_change_is_authorized(self):
        rename = {"authorized_page_changes": [{"action": "rename", "id": "p1", "name": "Runtime v2"}]}
        text = self.original.read_text(encoding="utf-8")
        renamed = text.replace('<diagram id="p1" name="Runtime">', '<diagram id="p1" name="Runtime v2">')
        self.assertNotEqual(text, renamed)
        self.updated.write_text(renamed, encoding="utf-8")
        report = self.diff(self.manifest(**rename))
        self.assertPass(report)
        self.assertEqual([], report["rewritten"])
        cases = {
            "an mxfile attribute": (renamed.replace('<mxfile host="drawio"', '<mxfile host="other"'), "-"),
            "a comment outside the pages": (renamed.replace("<mxfile", "<!-- generated -->\n<mxfile", 1), "-"),
            "a space at the end of the last page's line": (renamed.replace("</diagram>\n</mxfile>", "</diagram> \n</mxfile>"), "-"),
            "the indentation of the page's root": (renamed.replace("\n      <root>", "\n  <root>", 1), "p1"),
            "a comment inside the page": (renamed.replace("      </root>", "      <!-- note -->\n      </root>", 1), "p1"),
            "another attribute order on the model": (renamed.replace('<mxGraphModel dx="800" dy="600"', '<mxGraphModel dy="600" dx="800"', 1), None),
        }
        for name, (changed, page) in cases.items():
            with self.subTest(case=name):
                self.assertNotEqual(renamed, changed)
                self.updated.write_text(changed, encoding="utf-8")
                report = self.diff(self.manifest(**rename))
                if page is None:  # the opening tags of a page whose change is authorized are that change's to rewrite
                    self.assertPass(report)
                    continue
                self.assertEqual("FAIL", report["result"])
                self.assertEqual([page], [found["page"] for found in report["rewritten"]])
        # Without the page change, the same opening tag is text like any other.
        self.updated.write_text(text.replace('<mxGraphModel dx="800" dy="600"', '<mxGraphModel dy="600" dx="800"', 1), encoding="utf-8")
        report = self.diff(self.manifest())
        self.assertEqual("FAIL", report["result"])
        self.assertEqual(["p1"], [found["page"] for found in report["rewritten"]])

    def test_a_diagram_element_inside_a_cell_does_not_shift_the_pages(self):
        text = self.original.read_text(encoding="utf-8")
        marker = '<mxCell id="notes" value="Notes" parent="0" />'
        self.assertEqual(1, text.count(marker))
        nested = text.replace(marker, '<mxCell id="notes" value="Notes" parent="0"><diagram id="inner" /></mxCell>')
        self.original.write_text(nested, encoding="utf-8")
        self.assertIn('<diagram id="p2"', nested)
        self.updated.write_text(nested.replace('<diagram id="p2"', '<diagram  id="p2"'), encoding="utf-8")
        report = self.diff(self.manifest())
        self.assertEqual("FAIL", report["result"])
        self.assertEqual(["p2"], [found["page"] for found in report["rewritten"]])

    def test_spacing_inside_a_comment_is_text(self):
        text = self.original.read_text(encoding="utf-8").replace("<mxfile", "<!-- reviewed by the platform team -->\n<mxfile", 1)
        self.original.write_text(text, encoding="utf-8")
        self.updated.write_text(text.replace("reviewed by the platform team", "reviewedbytheplatformteam"), encoding="utf-8")
        report = self.diff(self.manifest())
        self.assertEqual("FAIL", report["result"])
        self.assertEqual(["-"], [found["page"] for found in report["rewritten"]])

    def test_a_file_written_again_by_a_serializer_fails_under_any_manifest(self):
        tree = ET.ElementTree(ET.fromstring(self.original.read_bytes()))
        tree.write(self.updated, encoding="utf-8", xml_declaration=True)
        self.assertEqual("FAIL", self.diff(self.manifest())["result"])
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 web"'))
        one_label = self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}])
        report = self.diff(one_label)
        self.assertPass(report)
        self.assertEqual([], report["rewritten"])  # a targeted edit rewrites nothing else
        indented = self.updated.read_text(encoding="utf-8").replace('        <mxCell id="notes"', '    <mxCell id="notes"')
        self.updated.write_text(indented, encoding="utf-8")
        self.assertEqual([{"page": "p1", "cell": "notes"}], self.diff(one_label)["rewritten"])


class ManifestGate(Case):
    def one_label(self, **fields) -> Path:
        return self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}], **fields)

    def not_run(self, manifest: Path) -> str:
        with self.assertRaises(diff_drawio.NotRun) as caught:
            self.diff(manifest)
        return str(caught.exception)

    def test_the_manifest_must_be_approved_first(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 server"'))
        self.assertIn("PROPOSED, not APPROVED", self.not_run(self.one_label(status="PROPOSED")))
        preflight = diff_drawio.run_preflight(self.original, self.one_label(status="PROPOSED"))
        self.assertEqual("FAIL", preflight["result"])
        self.assertEqual("PASS", diff_drawio.run_preflight(self.original, self.one_label())["result"])

    def test_the_manifest_is_bound_to_one_version_of_the_original(self):
        manifest = self.one_label()
        self.original.write_text(SAMPLE.replace("Reviewed", "Reviewed twice"), encoding="utf-8")
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 server"'))
        self.assertIn("different version of the original", self.not_run(manifest))

    def test_a_manifest_changed_after_approval_is_refused(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 server"'), ('label="Database"', 'label="DB"'))
        path = self.one_label()
        body = json.loads(path.read_text(encoding="utf-8"))
        body["target_cell_ids"].append({"page": "p1", "cell": "db"})
        body["authorized_modifications"].append({"page": "p1", "cell": "db", "properties": ["label"]})
        path.write_text(json.dumps(body), encoding="utf-8")
        self.assertIn("changed after it was approved", self.not_run(path))

    def test_malformed_manifests_are_refused_with_reasons(self):
        self.edit()
        cases = {"schema_version": {"schema_version": "9.9"}, "not one of UPDATE": {"operation": "EDIT"},
                 "not listed in target_cell_ids": {"authorized_modifications": [
                     {"page": "p1", "cell": "app", "properties": ["label"]}]},
                 "unknown properties": {"target_cell_ids": refs("p1", "app"), "authorized_modifications": [
                     {"page": "p1", "cell": "app", "properties": ["colour"]}]},
                 "is not on page": {"target_cell_ids": refs("p1", "ghost")},
                 "already exists": {"authorized_additions": [
                     {"id": "app", "page": "p1", "parent": "1", "kind": "vertex", "purpose": "x"}]},
                 "cannot carry authorized_structural_repairs": {"authorized_structural_repairs": [
                     {"page": "p1", "class": "compressed_page"}]},
                 "is not one of container_resize": {"permitted_dependent_changes": ["anything"]}}
        for expected, fields in cases.items():
            with self.subTest(expected=expected):
                self.assertIn(expected, self.not_run(self.manifest(**fields)))
        path = self.tmp / "broken.json"
        path.write_text("{not json", encoding="utf-8")
        self.assertIn("not valid JSON", self.not_run(path))

    def test_the_validator_never_writes(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 server"'))
        manifest = self.one_label()
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.tmp.iterdir()}
        self.assertPass(self.diff(manifest))
        diff_drawio.run_preflight(self.original, manifest)
        diff_drawio.run_inventory(self.original)
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.tmp.iterdir()})

    def test_comparing_a_file_with_itself_is_refused(self):
        with self.assertRaises(diff_drawio.NotRun):
            diff_drawio.run_diff(self.original, self.original, self.one_label())

    def test_command_line_exit_codes(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 server"'))
        manifest = self.one_label()

        def run(*args: str) -> subprocess.CompletedProcess:
            return subprocess.run([sys.executable, "-B", str(DIFF), *args], capture_output=True, text=True)

        passed = run(str(self.original), str(self.updated), "--manifest", str(manifest))
        self.assertEqual((0, "result: PASS"), (passed.returncode, passed.stdout.strip().splitlines()[-1]), passed.stdout)
        listed = run(str(self.original), str(self.updated))
        self.assertEqual(2, listed.returncode)
        self.assertIn("UNCLASSIFIED", listed.stdout)
        self.assertIn(diff_drawio.NOT_RUN, listed.stdout)
        failed = run(str(self.original), str(self.updated), "--manifest", str(self.manifest()), "--json")
        self.assertEqual(1, failed.returncode)
        self.assertEqual("FAIL", json.loads(failed.stdout)["result"])
        missing = run(str(self.tmp / "absent.drawio"), str(self.updated), "--manifest", str(manifest))
        self.assertEqual(2, missing.returncode)
        self.assertIn(diff_drawio.NOT_RUN, missing.stdout)
        self.assertEqual(0, run("--preflight", str(self.original), "--manifest", str(manifest)).returncode)
        digest = run("--digest", str(manifest))
        self.assertEqual(json.loads(manifest.read_text(encoding="utf-8"))["manifest_sha256"], digest.stdout.strip())
        inventory = run("--inventory", str(self.original))
        self.assertEqual(0, inventory.returncode)
        self.assertIn("page id=p2 name='Network'", inventory.stdout)


class StructuralRepairs(Case):
    def compressed(self, text: str) -> str:
        import base64
        import zlib
        from urllib.parse import quote
        start = text.index("<mxGraphModel", text.index('<diagram id="p2"'))
        end = text.index("</mxGraphModel>", start) + len("</mxGraphModel>")
        deflater = zlib.compressobj(9, zlib.DEFLATED, -15)
        packed = deflater.compress(quote(text[start:end], safe="~()*!.'").encode("utf-8")) + deflater.flush()
        return text[:start] + base64.b64encode(packed).decode("ascii") + text[end:]

    def test_decoding_a_compressed_page_changes_nothing_else(self):
        self.original.write_text(self.compressed(SAMPLE), encoding="utf-8")
        self.updated.write_text(SAMPLE, encoding="utf-8")
        repair = {"authorized_structural_repairs": [{"page": "p2", "class": "compressed_page"}]}
        report = self.diff(self.manifest("REPAIR", pages=("p2",), **repair))
        self.assertPass(report)
        self.assertEqual(["page decoded from compressed to inline XML"], [c["change"] for c in report["changes"]])
        self.updated.write_text(SAMPLE.replace('value="VPC"', 'value="VPC 10.0.0.0/16"'), encoding="utf-8")
        self.assertFail(self.diff(self.manifest("REPAIR", pages=("p2",), **repair)), ("vpc", "label changed"))
        self.assertFail(self.diff(self.manifest(pages=("p2",))))
        preflight = diff_drawio.run_preflight(self.original, self.manifest(pages=("p2",)))
        self.assertEqual(diff_drawio.NOT_RUN, preflight["result"])

    def test_an_original_with_duplicate_ids_needs_a_repair_first(self):
        duplicate = SAMPLE.replace('<mxCell id="note1"', '<mxCell id="app" value="copy" style="text;" vertex="1" '
                                   'parent="1"><mxGeometry width="10" height="10" as="geometry" /></mxCell>\n'
                                   '        <mxCell id="note1"')
        self.original.write_text(duplicate, encoding="utf-8")
        self.updated.write_text(duplicate.replace('<mxCell id="app" value="copy"', '<mxCell id="app_copy" value="copy"'),
                                encoding="utf-8")
        with self.assertRaises(diff_drawio.NotRun) as caught:
            self.diff(self.manifest())
        self.assertIn("duplicate_id", str(caught.exception))
        report = self.diff(self.manifest("REPAIR", authorized_structural_repairs=[
            {"page": "p1", "class": "duplicate_id", "cell": "app", "occurrence": 2, "new_id": "app_copy"}]))
        self.assertEqual({("app_copy", "id changed from duplicate 'app'"): "AUTHORIZED"}, self.kinds(report))
        self.assertEqual(0, report["counts"].get("UNEXPECTED", 0))

    def test_a_dangling_parent_repair_authorizes_only_that_parent(self):
        broken = SAMPLE.replace('vertex="1" parent="notes">', 'vertex="1" parent="gone">')
        self.original.write_text(broken, encoding="utf-8")
        self.updated.write_text(SAMPLE, encoding="utf-8")
        report = self.diff(self.manifest("REPAIR", authorized_structural_repairs=[
            {"page": "p1", "class": "dangling_parent", "cell": "note1"}]))
        self.assertPass(report)
        self.assertEqual({("note1", "parent changed"): "AUTHORIZED"}, self.kinds(report))
        self.assertEqual(1, len(report["baseline"]["resolved"]))

    def test_an_unparseable_original_cannot_be_diff_verified(self):
        self.original.write_text(SAMPLE.replace("</mxfile>", ""), encoding="utf-8")
        self.updated.write_text(SAMPLE, encoding="utf-8")
        with self.assertRaises(diff_drawio.NotRun) as caught:
            self.diff(self.manifest("REPAIR", authorized_structural_repairs=[{"class": "unparseable_xml"}]))
        self.assertIn("not diff-verified", str(caught.exception))


class ReviewFindings(Case):
    """False passes and crashes an independent review found on 2026-12-08. Each test repeats a case that review confirmed by running the script."""

    LABEL = {"target_cell_ids": refs("p1", "app"),
             "authorized_modifications": [{"page": "p1", "cell": "app", "properties": ["label"]}]}

    def assertOther(self, report: dict, fragment: str) -> None:
        self.assertEqual("FAIL", report["result"], diff_drawio.render_diff(report))
        self.assertTrue(any(c["classification"] == "UNEXPECTED" and fragment in c["change"] for c in report["changes"]),
                        diff_drawio.render_diff(report))

    def test_a_second_root_or_model_beside_the_cells_is_seen(self):
        second = '</root>\n      <root><mxCell id="0" /><mxCell id="1" parent="0" /></root>\n    </mxGraphModel>\n  </diagram>\n  <diagram id="p2"'
        self.edit(('</root>\n    </mxGraphModel>\n  </diagram>\n  <diagram id="p2"', second))
        self.assertOther(self.diff(self.manifest()), "other than cells")
        self.edit(('</mxGraphModel>\n  </diagram>\n  <diagram id="p2"',
                   '</mxGraphModel>\n    <mxGraphModel><root><mxCell id="0" /></root></mxGraphModel>\n  </diagram>\n  <diagram id="p2"'))
        self.assertOther(self.diff(self.manifest()), "diagram-level attributes")

    def test_text_beside_an_inline_model_is_seen(self):
        self.edit(('<diagram id="p1" name="Runtime">', '<diagram id="p1" name="Runtime">AAAA'))
        self.assertOther(self.diff(self.manifest()), "diagram-level attributes")
        self.edit(('<mxCell id="notes" value="Notes" parent="0" />', '<mxCell id="notes" value="Notes" parent="0">payload</mxCell>'))
        self.assertFail(self.diff(self.manifest()), ("notes", "metadata changed"))

    def test_numbers_are_compared_as_draw_io_reads_them(self):
        for spelling in ("5_00", "\uff15\uff10\uff10", " 500", "0x1F4"):
            with self.subTest(spelling=spelling):
                self.edit(('<mxGeometry x="500" y="160"', f'<mxGeometry x="{spelling}" y="160"'))
                self.assertFail(self.diff(self.manifest()), ("db", "geometry changed"))
        self.edit(('<mxPoint x="300" y="184" />', '<mxPoint x="3_00" y="184" />'))
        self.assertFail(self.diff(self.manifest()), ("e1", "waypoints changed"))
        nan = SAMPLE.replace('<mxGeometry x="500" y="160"', '<mxGeometry x="NaN" y="160"')
        self.original.write_text(nan, encoding="utf-8")
        self.updated.write_text(nan, encoding="utf-8")
        self.assertEqual([], self.diff(self.manifest())["changes"])

    def test_style_whitespace_is_a_change(self):
        self.edit(('style="shape=cylinder3;html=1;"', 'style="shape= cylinder3 ; html = 1;"'))
        self.assertFail(self.diff(self.manifest()), ("db", "style changed"))

    def test_container_resize_must_grow_and_change_nothing_else(self):
        cache = (f'<mxCell id="cache" value="Amazon EC2 cache" style="{EC2}" vertex="1" parent="box">'
                 '<mxGeometry x="40" y="120" width="48" height="48" as="geometry" /></mxCell>\n        <mxCell id="note1"')
        fields = {"target_cell_ids": refs("p1", "box"), "permitted_dependent_changes": ["container_resize"],
                  "authorized_additions": [{"id": "cache", "page": "p1", "parent": "box", "kind": "vertex", "purpose": "Cache"}]}
        self.edit(('<mxCell id="note1"', cache), ('<mxGeometry x="100" y="100" width="300" height="200" as="geometry" />',
                                                 '<mxGeometry x="100" y="100" width="300" height="200" relative="1" as="geometry" />'))
        self.assertFail(self.diff(self.manifest(**fields)), ("box", "geometry changed"))
        self.edit(('<mxCell id="note1"', cache), ('<mxGeometry x="100" y="100" width="300" height="200" as="geometry" />',
                                                 '<mxGeometry x="100" y="100" width="300" height="260" relative="1" as="geometry" />'))
        self.assertFail(self.diff(self.manifest(**fields)), ("box", "geometry changed"))

    def test_child_follow_parent_changes_only_the_position(self):
        self.edit(('vertex="1" parent="box">\n          <mxGeometry x="40" y="60" width="48" height="48" as="geometry" />',
                   'vertex="1" parent="1">\n          <mxGeometry x="140" y="160" width="48" height="48" as="geometry">'
                   '<mxPoint x="300" y="300" as="offset" /></mxGeometry>'))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "app"), permitted_dependent_changes=["child_follow_parent"],
                                         authorized_modifications=[{"page": "p1", "cell": "app", "properties": ["parent"]}]))
        self.assertFail(report, ("app", "geometry changed"))

    def test_a_label_cell_follows_only_a_rerouted_edge(self):
        self.edit((f'style="{EDGE}" edge="1"', f'style="{EDGE}dashed=1;" edge="1"'),
                  ('<mxGeometry x="-0.2" relative="1" as="geometry">', '<mxGeometry x="0.9" relative="1" as="geometry">'))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "e1", "e1_label"), permitted_dependent_changes=["label_cell_follow"],
                                         authorized_modifications=[{"page": "p1", "cell": "e1", "properties": ["style"]}]))
        self.assertFail(report, ("e1_label", "geometry changed"))

    PAGE = ('  <diagram id="p3" name="{name}">\n    <mxGraphModel>\n      <root>\n        <mxCell id="0" />\n'
            '        {one}\n        {cell}\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>')
    TITLE = ('<mxCell id="t" value="Detail" style="text;html=1;" vertex="1" parent="1">'
             '<mxGeometry x="10" y="10" width="100" height="20" as="geometry" /></mxCell>')

    def new_page(self, **parts) -> dict:
        values = {"name": "Detail", "one": '<mxCell id="1" parent="0" />', "cell": self.TITLE}
        values.update(parts)
        self.edit(("</mxfile>", self.PAGE.format(**values)))
        return self.diff(self.manifest(
            authorized_page_changes=[{"action": "add", "id": "p3", "name": "Detail"}],
            authorized_additions=[{"id": "t", "page": "p3", "parent": "1", "kind": "vertex", "purpose": "Title"}]))

    def test_a_new_page_is_checked_like_any_addition(self):
        self.assertPass(self.new_page())
        self.assertFail(self.new_page(name="Something else"), (None, "page added"))
        loaded = f'<mxCell id="1" value="Hidden" style="{EC2}" vertex="1" parent="0"><mxGeometry width="300" height="300" as="geometry" /></mxCell>'
        self.assertFail(self.new_page(one=loaded), ("1", "cell added on the new page"))
        as_edge = f'<mxCell id="t" value="" style="{EDGE}" edge="1" parent="0"><mxGeometry relative="1" as="geometry" /></mxCell>'
        self.assertFail(self.new_page(cell=as_edge), ("t", "cell added on the new page"))

    def test_addition_kinds_are_checked(self):
        for kind, cell in (("layer", '<mxCell id="n" value="L" style="rounded=0;" vertex="1" parent="0">'
                                     '<mxGeometry width="900" height="900" as="geometry" /></mxCell>'),
                           ("edge", f'<mxCell id="n" style="{EDGE}" edge="1" vertex="1" parent="0" source="app" target="db">'
                                    '<mxGeometry relative="1" as="geometry" /></mxCell>'),
                           ("label", '<mxCell id="n" value="x" style="text;html=1;" vertex="1" parent="0">'
                                     '<mxGeometry width="10" height="10" as="geometry" /></mxCell>')):
            with self.subTest(kind=kind):
                self.edit(('<mxCell id="note1"', cell + '\n        <mxCell id="note1"'))
                report = self.diff(self.manifest(authorized_additions=[
                    {"id": "n", "page": "p1", "parent": "0", "kind": kind, "purpose": "probe"}]))
                self.assertFail(report, ("n", "cell added"))

    def test_an_authorized_page_rename_keeps_the_baseline(self):
        self.edit(('name="Runtime"', 'name="Runtime v2"'))
        report = self.diff(self.manifest(authorized_page_changes=[{"action": "rename", "id": "p1", "name": "Runtime v2"}]))
        self.assertPass(report)
        self.assertEqual([], report["baseline"]["introduced"])
        self.assertEqual(2, len(report["baseline"]["existing"]))

    def test_page_keys_do_not_collide(self):
        text = SAMPLE.replace('<diagram id="p1"', '<diagram id="#2"').replace('<diagram id="p2" ', '<diagram ')
        self.original.write_text(text, encoding="utf-8")
        self.assertEqual(2, len(diff_drawio.read_document(self.original)["pages"]))
        self.edit(('value="Amazon EC2 app"', 'value="Changed"'))
        self.assertFail(self.diff(self.manifest(pages=("#1",))), ("app", "label changed"))

    def test_manifest_details_are_checked(self):
        cases = {"approved_at": ({"approved_at": "yesterday-ish"}, "YYYY-MM-DD"),
                 "blank approver": ({"approved_by": "  "}, "approved_by"),
                 "misspelt field": ({"authorised_deletions": []}, "unknown field"),
                 "rename without name": ({"authorized_page_changes": [{"action": "rename", "id": "p2"}]}, "needs the page's name"),
                 "repair page type": ({"operation": "REPAIR", "authorized_structural_repairs": [
                     {"class": "unparseable_xml", "page": ["p1"]}]}, "page is not a string")}
        self.edit()
        for name, (change, expected) in cases.items():
            with self.subTest(case=name):
                path = self.manifest()
                body = json.loads(path.read_text(encoding="utf-8"))
                body.update(change)
                body["manifest_sha256"] = diff_drawio.digest_of_manifest(body)
                path.write_text(json.dumps(body), encoding="utf-8")
                with self.assertRaises(diff_drawio.NotRun) as caught:
                    self.diff(path)
                self.assertIn(expected, str(caught.exception))

    def test_a_repair_cannot_change_what_the_diagram_says(self):
        self.edit(('value="Amazon EC2 app"', 'value="Changed"'))
        for fields, expected in (({**self.LABEL}, "REPAIR cannot change label"),
                                 ({"authorized_deletions": refs("p1", "app"), "target_cell_ids": refs("p1", "app")}, "cannot add or delete")):
            with self.subTest(expected=expected):
                with self.assertRaises(diff_drawio.NotRun) as caught:
                    self.diff(self.manifest("REPAIR", **fields))
                self.assertIn(expected, str(caught.exception))

    def test_deep_nesting_ends_cleanly(self):
        deep = self.tmp / "deep.json"
        deep.write_text("[" * 200000, encoding="utf-8")
        self.edit()
        with self.assertRaises(diff_drawio.NotRun):
            self.diff(deep)
        nested = "<a>" * 3000 + "</a>" * 3000
        self.edit(('<mxCell id="notes" value="Notes" parent="0" />', f'<mxCell id="notes" value="Notes" parent="0">{nested}</mxCell>'))
        self.assertIn(self.diff(self.manifest())["result"], ("FAIL",))

    def test_an_unparseable_original_has_a_digest_and_a_gated_repair(self):
        self.original.write_text(SAMPLE.replace("</mxfile>", ""), encoding="utf-8")
        with self.assertRaises(diff_drawio.NotRun) as caught:
            diff_drawio.run_inventory(self.original)
        self.assertIn(diff_drawio.digest_of_file(self.original), str(caught.exception))
        repair = self.manifest("REPAIR", authorized_structural_repairs=[{"class": "unparseable_xml"}])
        report = diff_drawio.run_preflight(self.original, repair)
        self.assertEqual("PASS", report["result"], report)
        self.assertIn("not diff-verified", report["note"])
        self.assertEqual(diff_drawio.NOT_RUN, diff_drawio.run_preflight(self.original, self.manifest("REPAIR"))["result"])
        in_place = self.manifest("REPAIR", authorized_structural_repairs=[{"class": "unparseable_xml"}], target_diagram={
            "path": "original.drawio"}, source_diagram={"path": "original.drawio", "sha256": diff_drawio.digest_of_file(
                self.original), "original": {"kept_copy": "original.kept.drawio"}})
        self.assertEqual(diff_drawio.NOT_RUN, diff_drawio.run_preflight(self.original, in_place)["result"])
        proposed = self.manifest("REPAIR", status="PROPOSED", authorized_structural_repairs=[{"class": "unparseable_xml"}])
        self.assertEqual("FAIL", diff_drawio.run_preflight(self.original, proposed)["result"])


class ClosureFindings(Case):
    """Paths the manifest records, page identity, and pages that share a name."""

    def one_label(self, **fields) -> Path:
        return self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}], **fields)

    def reasons(self, original: Path, updated: Path, manifest: Path) -> str:
        with self.assertRaises(diff_drawio.NotRun) as caught:
            diff_drawio.run_diff(original, updated, manifest)
        return str(caught.exception)

    def test_the_updated_file_must_be_the_file_the_manifest_names(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 web"'))
        manifest = self.one_label()
        self.assertPass(self.diff(manifest))
        elsewhere = self.tmp / "another.drawio"
        shutil.copy(self.updated, elsewhere)
        self.assertIn("target_diagram.path", self.reasons(self.original, elsewhere, manifest))

    def test_the_original_must_be_the_file_the_manifest_names(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 web"'))
        manifest = self.one_label()
        copy = self.tmp / "copy-of-original.drawio"
        shutil.copy(self.original, copy)  # the same bytes, so only the path differs
        self.assertIn("ORIGINAL is", self.reasons(copy, self.updated, manifest))
        self.assertEqual(diff_drawio.NOT_RUN, diff_drawio.run_preflight(copy, manifest)["result"])
        self.assertEqual("PASS", diff_drawio.run_preflight(self.original, manifest)["result"])

    def test_an_absolute_path_and_a_path_from_the_working_directory_are_accepted(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 web"'))
        absolute = self.one_label(target_diagram={"path": str(self.updated)}, source_diagram={
            "path": str(self.original), "sha256": diff_drawio.digest_of_file(self.original)})
        self.assertPass(self.diff(absolute))
        folder = self.tmp / "manifests"
        folder.mkdir()
        moved = folder / "manifest.json"
        shutil.copy(self.one_label(), moved)  # relative paths no longer resolve from the manifest's folder
        self.assertIn("target_diagram.path", self.reasons(self.original, self.updated, moved))
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(self.tmp)
        self.assertPass(diff_drawio.run_diff(self.original, self.updated, moved))

    def test_an_edit_in_place_is_compared_with_its_kept_copy(self):
        diagram = self.tmp / "diagram.drawio"
        shutil.copy(self.original, diagram)
        fields = {"target_diagram": {"path": "diagram.drawio"}, "source_diagram": {
            "path": "diagram.drawio", "sha256": diff_drawio.digest_of_file(self.original),
            "original": {"kept_copy": "original.drawio"}}}
        manifest = self.one_label(**fields)
        self.assertEqual("PASS", diff_drawio.run_preflight(diagram, manifest)["result"])
        self.assertEqual("PASS", diff_drawio.run_preflight(self.original, manifest)["result"])  # the kept copy
        elsewhere = self.tmp / "elsewhere.drawio"
        shutil.copy(self.original, elsewhere)
        self.assertEqual(diff_drawio.NOT_RUN, diff_drawio.run_preflight(elsewhere, manifest)["result"])
        diagram.write_text(SAMPLE.replace('value="Amazon EC2 app"', 'value="Amazon EC2 web"'), encoding="utf-8")
        self.assertPass(diff_drawio.run_diff(self.original, diagram, manifest))
        stray = self.tmp / "stray.drawio"
        shutil.copy(self.original, stray)
        self.assertIn("kept_copy", self.reasons(stray, diagram, manifest))
        fields["source_diagram"]["original"] = {"git_revision": "0123abc"}
        by_revision = self.one_label(**fields)  # the revision is written to a scratch file; its sha256 binds it
        self.assertPass(diff_drawio.run_diff(stray, diagram, by_revision))

    def test_a_target_page_name_must_match_the_original(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 web"'))
        self.assertPass(self.diff(self.one_label(target_pages=[{"id": "p1", "name": "Runtime"}])))
        stale = self.one_label(target_pages=[{"id": "p1", "name": "Network"}])
        self.assertIn("is named 'Runtime' in the original", self.reasons(self.original, self.updated, stale))
        twice = self.one_label(target_pages=[{"id": "p1"}, {"id": "p1"}])
        self.assertIn("more than once", self.reasons(self.original, self.updated, twice))

    def test_pages_without_ids_keep_their_identity_when_a_page_is_removed_or_added(self):
        bare = SAMPLE.replace('<diagram id="p1" ', "<diagram ").replace('<diagram id="p2" ', "<diagram ")
        self.original.write_text(bare, encoding="utf-8")
        first, second = bare.index("  <diagram "), bare.index('  <diagram name="Network"')
        self.updated.write_text(bare[:first] + bare[second:], encoding="utf-8")
        removal = self.manifest(pages=(), authorized_page_changes=[{"action": "remove", "id": "#1"}])
        report = self.diff(removal)
        self.assertPass(report)
        self.assertEqual(["#1"], [c["page"] for c in report["changes"]])
        unauthorized = self.diff(self.manifest(pages=()))
        self.assertEqual("FAIL", unauthorized["result"])
        self.assertEqual([("#1", None)], [(c["page"], c["cell"]) for c in unauthorized["changes"]])
        intro = ('  <diagram id="intro" name="Intro">\n    <mxGraphModel>\n      <root>\n        <mxCell id="0" />\n'
                 '        <mxCell id="1" parent="0" />\n      </root>\n    </mxGraphModel>\n  </diagram>\n')
        self.updated.write_text(bare[:first] + intro + bare[first:], encoding="utf-8")
        added = self.diff(self.manifest(pages=(), authorized_page_changes=[
            {"action": "add", "id": "intro", "name": "Intro"}]))
        self.assertPass(added)
        self.assertEqual(["intro"], [c["page"] for c in added["changes"]])
        self.assertEqual(2, len(added["baseline"]["existing"]))
        self.assertEqual([], added["baseline"]["introduced"])

    def test_a_page_without_an_id_that_changes_is_still_compared(self):
        bare = SAMPLE.replace('<diagram id="p1" ', "<diagram ").replace('<diagram id="p2" ', "<diagram ")
        self.original.write_text(bare, encoding="utf-8")
        first, second = bare.index("  <diagram "), bare.index('  <diagram name="Network"')
        self.updated.write_text(bare[:first] + bare[second:].replace('value="VPC"', 'value="Changed"'), encoding="utf-8")
        report = self.diff(self.manifest(pages=(), authorized_page_changes=[{"action": "remove", "id": "#1"}]))
        self.assertFail(report, ("vpc", "label changed"))

    def test_findings_on_pages_that_share_a_name_are_not_mixed_up(self):
        twin = f'''<mxCell id="old" value="Amazon EC2 legacy" style="{EC2}" vertex="1" parent="1">
          <mxGeometry x="300" y="60" width="48" height="48" as="geometry" />
        </mxCell>
        <mxCell id="vpc"'''
        same = SAMPLE.replace('name="Network"', 'name="Runtime"').replace('<mxCell id="vpc"', twin)
        self.original.write_text(same, encoding="utf-8")
        before = diff_drawio.run_inventory(self.original)["baseline"]
        self.assertEqual({"p1"}, {f["page"] for f in before if f["cell"] == "old"})
        # The legacy icon is corrected on page one and the same mistake is made on page two: same name, id and message.
        moved = same.replace(f'style="{LEGACY}"', "style=@@").replace(
            f'value="Amazon EC2 legacy" style="{EC2}"', f'value="Amazon EC2 legacy" style="{LEGACY}"').replace(
            "style=@@", f'style="{EC2}"')
        self.updated.write_text(moved, encoding="utf-8")
        report = self.diff(self.manifest(pages=("p1", "p2"), target_cell_ids=refs("p1", "old") + refs("p2", "old"),
                                         authorized_modifications=[{"page": "p1", "cell": "old", "properties": ["style"]},
                                                                   {"page": "p2", "cell": "old", "properties": ["style"]}]))
        self.assertEqual("FAIL", report["result"], diff_drawio.render_diff(report))
        self.assertEqual({"p2"}, {f["page"] for f in report["baseline"]["introduced"]})
        self.assertEqual({"p1"}, {f["page"] for f in report["baseline"]["resolved"]})
        self.assertEqual(0, report["counts"].get("UNEXPECTED", 0))

    def test_the_checker_reports_the_position_of_each_page(self):
        same = SAMPLE.replace('name="Network"', 'name="Runtime"').replace("rounded=0;html=1;", LEGACY)
        self.original.write_text(same, encoding="utf-8")
        report = diff_drawio.check_drawio.check(self.original, diff_drawio.load_index())
        self.assertEqual(["Runtime", "Runtime"], report["pages"])
        self.assertEqual({1, 2}, {item["page_number"] for item in report["warnings"] + report["errors"]})
        self.assertEqual({1, 2}, {item["page_number"] for item in report["icons"]})


class SecondReview(Case):
    """Defects an independent review of the closure fixes found."""

    BARE = SAMPLE.replace('<diagram id="p1" ', "<diagram ").replace('<diagram id="p2" ', "<diagram ")

    def one_label(self, **fields) -> Path:
        return self.manifest(target_cell_ids=refs("p1", "app"), authorized_modifications=[
            {"page": "p1", "cell": "app", "properties": ["label"]}], **fields)

    def cli(self, *args: str, cwd: Path | None = None, script: Path = DIFF, flags: tuple = ("-B",)):
        return subprocess.run([sys.executable, *flags, str(script), *args], capture_output=True, text=True, timeout=120,
                              cwd=cwd)

    def test_a_malformed_target_page_is_not_run_and_never_a_traceback(self):
        self.edit()
        for pages in ([{"name": "x"}], [{"id": ["a"]}], ["p1"]):
            with self.subTest(pages=pages):
                done = self.cli(str(self.original), str(self.updated), "--manifest", str(self.manifest(target_pages=pages)))
                self.assertEqual((2, ""), (done.returncode, done.stderr), done.stdout)
                self.assertIn(diff_drawio.NOT_RUN, done.stdout)

    def test_a_changed_diagram_id_is_seen_when_the_id_does_not_identify_the_page(self):
        twins = SAMPLE.replace('id="p1" name', 'id="dup" name').replace('id="p2" name', 'id="dup" name')
        for before, after in ((twins, twins.replace('id="dup" name', 'id="other" name')), (twins, self.BARE),
                              (self.BARE, self.BARE.replace('<diagram name="Runtime"', '<diagram id="#zzz" name="Runtime"'))):
            with self.subTest(after=after[60:120]):
                self.original.write_text(before, encoding="utf-8")
                self.updated.write_text(after, encoding="utf-8")
                report = self.diff(self.manifest(pages=()))
                self.assertEqual("FAIL", report["result"], diff_drawio.render_diff(report))
                self.assertTrue(any("(diagram id)" in c["change"] for c in report["changes"]))

    def test_the_script_leaves_no_bytecode_beside_itself(self):
        scripts = self.tmp / "scripts"
        shutil.copytree(SCRIPTS, scripts, ignore=shutil.ignore_patterns("__pycache__"))
        done = self.cli("--inventory", str(self.original), script=scripts / "diff_drawio.py", flags=())
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertEqual(sorted(p.name for p in SCRIPTS.iterdir() if p.name != "__pycache__"),
                         sorted(p.name for p in scripts.iterdir()))

    def test_a_relative_path_that_names_two_files_is_refused(self):
        self.edit(('value="VPC"', 'value="Changed outside the manifest"'))
        manifest = self.manifest()
        elsewhere = self.tmp / "cwd"
        elsewhere.mkdir()
        shutil.copy(self.original, elsewhere / "updated.drawio")  # a clean decoy with the target's name
        shutil.copy(self.original, elsewhere / "original.drawio")
        honest = self.cli(str(self.original), str(self.updated), "--manifest", str(manifest), cwd=self.tmp)
        self.assertEqual(1, honest.returncode, honest.stdout)
        decoy = self.cli(str(self.original), "updated.drawio", "--manifest", str(manifest), cwd=elsewhere)
        self.assertEqual(2, decoy.returncode, decoy.stdout)
        self.assertIn("names one file from the working directory and another beside the manifest", decoy.stdout)

    def test_an_edit_in_place_is_recognized_however_the_path_is_spelt(self):
        sha = diff_drawio.digest_of_file(self.original)
        for spelling in ("./original.drawio", str(self.original), "sub/../original.drawio"):
            with self.subTest(spelling=spelling):
                manifest = self.one_label(source_diagram={"path": "original.drawio", "sha256": sha},
                                          target_diagram={"path": spelling})
                report = diff_drawio.run_preflight(self.original, manifest)
                self.assertEqual(diff_drawio.NOT_RUN, report["result"])
                self.assertIn("same file", " ".join(report["reasons"]))

    def test_a_swap_passes_whichever_of_the_two_the_manifest_names(self):
        first, second = SAMPLE.index('  <diagram id="p1"'), SAMPLE.index('  <diagram id="p2"')
        end = SAMPLE.index("</mxfile>")
        self.updated.write_text(SAMPLE[:first] + SAMPLE[second:end] + SAMPLE[first:second] + SAMPLE[end:], encoding="utf-8")
        for page in ("p1", "p2"):
            with self.subTest(page=page):
                self.assertPass(self.diff(self.manifest(pages=(), authorized_page_changes=[{"action": "reorder", "id": page}])))
        self.assertEqual("FAIL", self.diff(self.manifest(pages=()))["result"])
        box = SAMPLE[SAMPLE.index('        <mxCell id="box"'):SAMPLE.index('        <mxCell id="app"')]
        notes = '        <mxCell id="notes" value="Notes" parent="0" />\n'
        self.updated.write_text(SAMPLE.replace(notes + box, box + notes), encoding="utf-8")
        for cell in ("notes", "box"):
            with self.subTest(cell=cell):
                self.assertPass(self.diff(self.manifest(target_cell_ids=refs("p1", cell), authorized_modifications=[
                    {"page": "p1", "cell": cell, "properties": ["order"]}])))
        self.assertEqual("FAIL", self.diff(self.manifest())["result"])

    def test_a_page_added_in_front_of_pages_without_ids_has_a_named_key(self):
        self.original.write_text(self.BARE, encoding="utf-8")
        first = self.BARE.index("  <diagram ")
        intro = ('  <diagram name="Intro">\n    <mxGraphModel>\n      <root>\n        <mxCell id="0" />\n'
                 '        <mxCell id="1" parent="0" />\n      </root>\n    </mxGraphModel>\n  </diagram>\n')
        self.updated.write_text(self.BARE[:first] + intro + self.BARE[first:], encoding="utf-8")
        report = self.diff(self.manifest(pages=(), authorized_page_changes=[{"action": "add", "id": "#new-1", "name": "Intro"}]))
        self.assertPass(report)
        self.assertEqual(["#new-1"], [c["page"] for c in report["changes"]])

    def test_a_manifest_saved_with_a_byte_order_mark_is_read(self):
        self.edit(('value="Amazon EC2 app"', 'value="Amazon EC2 web"'))
        manifest = self.one_label()
        manifest.write_bytes(b"\xef\xbb\xbf" + manifest.read_bytes())
        self.assertPass(self.diff(manifest))
        self.assertEqual("PASS", diff_drawio.run_preflight(self.original, manifest)["result"])
        digest = subprocess.run([sys.executable, "-B", str(DIFF), "--digest", str(manifest)], capture_output=True, text=True, timeout=120)
        self.assertEqual((0, json.loads(manifest.read_text(encoding="utf-8-sig"))["manifest_sha256"]), (digest.returncode, digest.stdout.strip()))
        huge = self.manifest()
        huge.write_text('{"schema_version": ' + "9" * 5000 + "}", encoding="utf-8")
        with self.assertRaises(diff_drawio.NotRun):
            self.diff(huge)

    def test_preflight_of_a_kept_copy_sees_that_the_file_to_edit_has_drifted(self):
        kept = self.tmp / "kept.drawio"
        kept.write_bytes(self.original.read_bytes())
        manifest = self.one_label(target_diagram={"path": "original.drawio"}, source_diagram={
            "path": "original.drawio", "sha256": diff_drawio.digest_of_file(self.original), "original": {"kept_copy": "kept.drawio"}})
        self.assertEqual("PASS", diff_drawio.run_preflight(kept, manifest)["result"])
        self.original.write_bytes(self.original.read_bytes().replace(b'value="Amazon EC2 app"', b'value="Someone else"'))
        report = diff_drawio.run_preflight(kept, manifest)
        self.assertNotEqual("PASS", report["result"])
        self.assertIn("no longer the version", " ".join(report["reasons"]))
        self.assertEqual("PASS", diff_drawio.run_preflight(kept, manifest, restart=True)["result"])

    def test_an_authorized_hide_is_not_charged_as_a_new_finding(self):
        self.edit(('<mxCell id="notes" value="Notes" parent="0" />', '<mxCell id="notes" value="Notes" parent="0" visible="0" />'))
        report = self.diff(self.manifest(target_cell_ids=refs("p1", "notes"), authorized_modifications=[
            {"page": "p1", "cell": "notes", "properties": ["visibility"]}]))
        self.assertPass(report)
        self.assertEqual(["notes"], [f["cell"] for f in report["baseline"]["authorized"]])
        self.assertEqual("FAIL", self.diff(self.manifest())["result"])

    def test_an_element_in_front_of_the_model_is_compared(self):
        stray = SAMPLE.replace('<diagram id="p1" name="Runtime">', '<diagram id="p1" name="Runtime"><foo a="1" />')
        self.original.write_text(stray, encoding="utf-8")
        self.updated.write_text(stray.replace('<foo a="1" />', '<foo a="2" />'), encoding="utf-8")
        self.assertEqual("FAIL", self.diff(self.manifest())["result"])
        self.updated.write_text(stray.replace('value="Amazon EC2 app"', 'value="Amazon EC2 web"'), encoding="utf-8")
        self.assertPass(self.diff(self.one_label()))


class SkeletonRegression(unittest.TestCase):
    """The committed AWS and Azure skeletons, copied and edited the way an UPDATE would edit them."""

    CASES = {
        "aws": (AWS_SKELETON, "aws-skeleton", "app_a", 'value="Amazon EC2 instance a"', "subnet_private_a",
                '<mxGeometry x="340" y="40" width="300" height="190" as="geometry" />',
                '<mxGeometry x="340" y="40" width="300" height="200" as="geometry" />', EC2, "igw_main"),
        "azure": (AZURE_SKELETON, "azure-skeleton-runtime", "svc_workload",
                  'value="[Resource deployed into this subnet]"', "snet_workload", None, None,
                  "image;aspect=fixed;html=1;align=center;fontSize=12;image=img/lib/azure2/compute/Virtual_Machine.svg;",
                  "ingress_global"),
    }

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="diff-skeleton-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_case(self, provider: str, edit, **fields) -> dict:
        skeleton, page = self.CASES[provider][:2]
        original, updated = self.tmp / "original.drawio", self.tmp / "updated.drawio"
        shutil.copyfile(skeleton, original)
        text = original.read_text(encoding="utf-8")
        updated.write_text(edit(text), encoding="utf-8")
        body = {"schema_version": "1.0", "operation": "UPDATE",
                "source_diagram": {"path": "original.drawio", "sha256": diff_drawio.digest_of_file(original)},
                "target_diagram": {"path": "updated.drawio"}, "target_pages": [{"id": page}], "target_cell_ids": [],
                "authorized_additions": [], "authorized_modifications": [], "authorized_deletions": [],
                "permitted_dependent_changes": [], "approval_status": "APPROVED",
                "approval_reference": "approved in the test conversation, 2026-12-08",
                "approved_by": "repository owner", "approved_at": "2026-12-08T10:00:00Z"}
        body.update(fields)
        body["manifest_sha256"] = diff_drawio.digest_of_manifest(body)
        manifest = self.tmp / "manifest.json"
        manifest.write_text(json.dumps(body), encoding="utf-8")
        return diff_drawio.run_diff(original, updated, manifest)

    def test_the_skeletons_were_not_modified_by_these_tests(self):
        for skeleton in (AWS_SKELETON, AZURE_SKELETON):
            status = subprocess.run(["git", "status", "--porcelain", "--", str(skeleton)], cwd=REPO,
                                    capture_output=True, text=True)
            if status.returncode == 0:
                self.assertEqual("", status.stdout.strip())

    def test_label_update(self):
        for provider, (_, page, cell, label, *_rest) in self.CASES.items():
            with self.subTest(provider=provider):
                report = self.run_case(provider, lambda t: t.replace(label, 'value="Application tier"', 1),
                                       target_cell_ids=refs(page, cell), authorized_modifications=[
                                           {"page": page, "cell": cell, "properties": ["label"]}])
                self.assertEqual("PASS", report["result"], diff_drawio.render_diff(report))
                self.assertEqual(1, len(report["changes"]))
                self.assertEqual([], report["baseline"]["introduced"])

    def test_resource_addition(self):
        for provider, (_, page, cell, _label, container, before, after, style, target) in self.CASES.items():
            with self.subTest(provider=provider):
                new = (f'        <mxCell id="worker_new" value="Worker" style="{style}" vertex="1" parent="{container}">\n'
                       '          <mxGeometry x="20" y="130" width="48" height="48" as="geometry" />\n        </mxCell>\n'
                       f'        <mxCell id="edge_worker_new" value="HTTPS" style="{EDGE}" edge="1" parent="1" '
                       f'source="{target}" target="worker_new">\n          <mxGeometry relative="1" as="geometry" />\n'
                       '        </mxCell>\n      </root>')

                def edit(text: str) -> str:
                    text = text.replace("      </root>", new, 1)
                    return text.replace(before, after, 1) if before else text

                fields = {"target_cell_ids": refs(page, container), "permitted_dependent_changes": ["container_resize"],
                          "authorized_additions": [
                              {"id": "worker_new", "page": page, "parent": container, "kind": "vertex", "purpose": "Worker"},
                              {"id": "edge_worker_new", "page": page, "parent": "1", "kind": "edge", "purpose": "Ingress"}]}
                report = self.run_case(provider, edit, **fields)
                self.assertEqual("PASS", report["result"], diff_drawio.render_diff(report))
                self.assertEqual(2, report["counts"]["AUTHORIZED"])
                self.assertEqual(1 if before else 0, report["counts"].get("DEPENDENT", 0))

    def test_unrelated_change_is_rejected(self):
        for provider, (_, page, cell, label, *_rest) in self.CASES.items():
            with self.subTest(provider=provider):
                def edit(text: str) -> str:
                    return text.replace(label, 'value="Application tier"', 1).replace('value="HTTPS', 'value="TLS', 1)

                report = self.run_case(provider, edit, target_cell_ids=refs(page, cell), authorized_modifications=[
                    {"page": page, "cell": cell, "properties": ["label"]}])
                self.assertEqual("FAIL", report["result"])
                self.assertEqual(1, report["counts"]["UNEXPECTED"])

    def test_regenerated_skeleton_is_rejected(self):
        for provider, (_, page, cell, label, *_rest) in self.CASES.items():
            with self.subTest(provider=provider):
                def edit(text: str) -> str:
                    document = diff_drawio.read_document(self.tmp / "original.drawio")
                    for number, cid in enumerate(document["pages"][page]["cells"]):
                        if cid not in ("0", "1"):
                            text = text.replace(f'"{cid}"', f'"n{number}"')
                    return text

                report = self.run_case(provider, edit, target_cell_ids=refs(page, cell), authorized_modifications=[
                    {"page": page, "cell": cell, "properties": ["label"]}])
                self.assertEqual("FAIL", report["result"])
                self.assertGreater(report["counts"]["UNEXPECTED"], 30)


if __name__ == "__main__":
    unittest.main()
