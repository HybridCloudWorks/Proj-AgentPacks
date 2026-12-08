"""Tests for edit_drawio.py, the targeted editor of each pack's own drawio-xml-authoring skill.

Each test copies a small diagram into a temporary folder, writes the approved change manifest and the edits file an
agent would write, runs the editor and checks two things: the semantic diff passed, and every byte outside the
edited cells is the byte the original had. No committed diagram is edited.

Run from the repository root: python -m unittest discover -s tooling/tests -v
"""
from __future__ import annotations

import base64
import difflib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from urllib.parse import quote

REPO = Path(__file__).resolve().parents[2]
# Each pack owns its copy of the diagram skills; there is no central copy. The suite runs against one pack's copy,
# named by DIAGRAM_SKILLS_PACK. test_tooling.py reruns it for every pack whose copy differs from the default.
PACK = os.environ.get("DIAGRAM_SKILLS_PACK", "aws-expert-designer-pack")
SKILLS = REPO / PACK / ".apm" / "skills"


def _skill(name: str) -> Path:
    """This pack's folder for a diagram skill: the usual name, or the one renamed folder that ends with it."""
    renamed = sorted(path for path in SKILLS.glob(f"*-{name}") if path.is_dir())
    return renamed[0] if len(renamed) == 1 and not (SKILLS / name).is_dir() else SKILLS / name


EDITOR = _skill("drawio-xml-authoring") / "scripts" / "edit_drawio.py"
VALIDATOR = _skill("diagram-validation-and-evidence") / "scripts" / "diff_drawio.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


edit_drawio = _load("edit_drawio", EDITOR)
diff_drawio = _load("diff_drawio_for_edit", VALIDATOR)

AWS_SKELETON = REPO / "aws-expert-designer-pack" / "templates" / "aws-diagram-skeleton.drawio"
AZURE_SKELETON = REPO / "azure-expert-designer-pack" / "templates" / "azure-diagram-skeleton.drawio"
EC2 = ("sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor=#ED7100;strokeColor=none;dashed=0;"
       "verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;aspect=fixed;pointerEvents=1;"
       "shape=mxgraph.aws4.instance2;")
LEGACY = "outlineConnect=0;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;" \
         "shape=mxgraph.aws3.ec2;fillColor=#F58534;gradientColor=none;"
EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;"
SAMPLE = f"""<mxfile host="drawio" compressed="false">
  <!-- reviewed by the platform team -->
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
        <mxCell id="e2" value="" style="{EDGE}" edge="1" parent="1" source="old" target="db">
          <mxGeometry relative="1" as="geometry" />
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


def mods(page: str, **cells: list[str]) -> dict:
    return {"target_cell_ids": refs(page, *cells), "authorized_modifications": [
        {"page": page, "cell": cell, "properties": properties} for cell, properties in cells.items()]}


class Case(unittest.TestCase):
    text = SAMPLE

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="edit-drawio-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.original = self.tmp / "original.drawio"
        self.target = self.tmp / "updated.drawio"
        self.original.write_bytes(self.text.encode("utf-8"))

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
            body["manifest_sha256"] = diff_drawio.digest_of_manifest(body)
        path = self.tmp / "manifest.json"
        path.write_text(json.dumps(body, indent=2), encoding="utf-8")
        return path

    def run_edits(self, manifest: Path, *edits: dict, dry_run: bool = False) -> dict:
        path = self.tmp / "edits.json"
        path.write_text(json.dumps({"edits": list(edits)}), encoding="utf-8")
        return edit_drawio.run(manifest, path, VALIDATOR, dry_run)

    def passed(self, manifest: Path, *edits: dict) -> str:
        report = self.run_edits(manifest, *edits)
        self.assertEqual("PASS", report["result"], edit_drawio.render(report))
        return self.target.read_bytes().decode("utf-8")

    def refused(self, manifest: Path, *edits: dict) -> str:
        with self.assertRaises(edit_drawio.NotApplied) as caught:
            self.run_edits(manifest, *edits)
        self.assertFalse(self.target.exists(), "a refused edit wrote the target")
        return str(caught.exception)

    def assertOnlyLinesChanged(self, result: str, *fragments: str) -> None:
        """Every line of the original that holds none of the fragments is in the result, unchanged and in order."""
        old, new = self.text.splitlines(), result.splitlines()
        for tag, start, end, _, _ in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if tag in ("replace", "delete"):
                for line in old[start:end]:
                    self.assertTrue(any(f in line for f in fragments), f"line lost or changed: {line.strip()[:80]}")

    def write(self, text: str) -> None:
        self.original.write_bytes(text.encode("utf-8"))


class TargetedCellEdits(Case):
    def test_a_label_change_rewrites_one_attribute(self):
        result = self.passed(self.manifest(**mods("p1", app=["label"])),
                             {"op": "set_label", "page": "p1", "cell": "app", "value": 'Web <tier> & "API"'})
        self.assertEqual(self.text.replace('value="Amazon EC2 app"', 'value="Web &lt;tier&gt; &amp; &quot;API&quot;"'), result)

    def test_a_wrapped_cell_keeps_its_wrapper_and_metadata(self):
        result = self.passed(self.manifest(**mods("p1", db=["label"])),
                             {"op": "set_label", "page": "p1", "cell": "db", "value": "Orders database"})
        self.assertEqual(self.text.replace('label="Database" owner="data-team"', 'label="Orders database" owner="data-team"'),
                         result)

    def test_an_icon_correction_changes_only_the_style(self):
        result = self.passed(self.manifest(**mods("p1", old=["style"])),
                             {"op": "set_style", "page": "p1", "cell": "old", "style": EC2})
        self.assertEqual(self.text.replace(LEGACY, EC2), result)

    def test_single_style_keys_are_changed_in_place(self):
        result = self.passed(self.manifest(**mods("p1", box=["style"])), {
            "op": "set_style", "page": "p1", "cell": "box", "set": {"rounded": "1", "dashed": "1", "shadow": None},
            "remove": ["collapsible"]})
        self.assertEqual(self.text.replace("rounded=0;container=1;collapsible=0;html=1;",
                                           "rounded=1;container=1;html=1;dashed=1;shadow;"), result)

    def test_geometry_changes_touch_the_named_numbers_only(self):
        result = self.passed(self.manifest(**mods("p1", note1=["geometry"])),
                             {"op": "set_geometry", "page": "p1", "cell": "note1", "x": 140, "width": 160.5})
        self.assertEqual(self.text.replace('x="100" y="320" width="120"', 'x="140" y="320" width="160.5"'), result)

    def test_an_edit_outside_the_manifest_is_withdrawn(self):
        report = self.run_edits(self.manifest(**mods("p1", app=["label"])),
                                {"op": "set_label", "page": "p1", "cell": "app", "value": "Web"},
                                {"op": "set_label", "page": "p2", "cell": "vpc", "value": "Changed"})
        self.assertEqual("FAIL", report["result"])
        self.assertIn("UNEXPECTED", report["semantic_diff"])
        self.assertFalse(self.target.exists())

    def test_a_withdrawn_edit_puts_an_existing_target_back(self):
        manifest = self.manifest(**mods("p1", app=["label"]))
        earlier = self.passed(manifest, {"op": "set_label", "page": "p1", "cell": "app", "value": "Web"})
        report = self.run_edits(manifest, {"op": "set_label", "page": "p1", "cell": "old", "value": "Stray"})
        self.assertEqual("FAIL", report["result"])
        self.assertEqual(earlier, self.target.read_bytes().decode("utf-8"))

    def test_a_target_that_is_not_a_result_of_this_manifest_is_never_replaced(self):
        manifest = self.manifest(**mods("p1", app=["label"]))
        edit = {"op": "set_label", "page": "p1", "cell": "app", "value": "Web"}
        for theirs in (b"my notes", self.text.replace('value="Subnet"', 'value="Hand edited"').encode("utf-8")):
            self.target.write_bytes(theirs)
            with self.assertRaises(edit_drawio.NotApplied) as caught:
                self.run_edits(manifest, edit)
            self.assertIn("already exists and is not a result of this manifest", str(caught.exception))
            self.assertEqual(theirs, self.target.read_bytes())
        self.target.unlink()
        self.target.mkdir()
        with self.assertRaises(edit_drawio.NotApplied):
            self.run_edits(manifest, edit)

    def test_any_failure_after_the_write_withdraws_the_result(self):
        stub = self.tmp / "stub_validator.py"
        stub.write_text("\n".join((
            "import importlib.util",
            f"_spec = importlib.util.spec_from_file_location('real_diff', {str(VALIDATOR)!r})",
            "_real = importlib.util.module_from_spec(_spec)",
            "_spec.loader.exec_module(_real)",
            "globals().update({k: v for k, v in vars(_real).items() if not k.startswith('__')})",
            "def run_diff(*args, **kwargs):",
            "    raise RuntimeError('the validator broke')", "")), encoding="utf-8")
        edits = self.tmp / "edits.json"
        edits.write_text(json.dumps({"edits": [{"op": "set_label", "page": "p1", "cell": "app", "value": "Web"}]}), encoding="utf-8")
        with self.assertRaises(edit_drawio.NotApplied) as caught:
            edit_drawio.run(self.manifest(**mods("p1", app=["label"])), edits, stub, False)
        self.assertIn("withdrawn", str(caught.exception))
        self.assertFalse(self.target.exists())
        diagram = self.tmp / "diagram.drawio"
        shutil.copy(self.original, diagram)
        in_place = self.manifest(target_diagram={"path": "diagram.drawio"}, source_diagram={
            "path": "diagram.drawio", "sha256": diff_drawio.digest_of_file(diagram), "original": {"kept_copy": "keep.drawio"}},
            **mods("p1", app=["label"]))
        with self.assertRaises(edit_drawio.NotApplied):
            edit_drawio.run(in_place, edits, stub, False)
        self.assertEqual(self.text, diagram.read_bytes().decode("utf-8"))
        self.assertFalse((self.tmp / "keep.drawio").exists())

    def test_fields_of_the_wrong_shape_are_refused_without_a_traceback(self):
        manifest = self.manifest(**mods("p1", app=["label", "geometry"]))
        bad = ({"op": "set_endpoints", "page": "p1", "cell": "e1", "source": ["app"]},
               {"op": "set_geometry", "page": "p1", "cell": "app", "x": int("9" * 401)},
               {"op": "set_label", "page": ["p1"], "cell": "app", "value": "Web"},
               {"op": "set_style", "page": "p1", "cell": "app", "set": ["fontSize"]},
               {"op": "set_waypoints", "page": "p1", "cell": "e1", "points": [[1, "two"]]})
        for edit in bad:
            with self.subTest(edit=edit["op"]), self.assertRaises(edit_drawio.NotApplied):
                self.run_edits(manifest, edit)
        self.assertFalse(self.target.exists())
        many = [{"op": "set_label", "page": "p1", "cell": "app", "value": str(n)} for n in range(edit_drawio.MAX_EDITS + 1)]
        with self.assertRaises(edit_drawio.NotApplied) as caught:
            self.run_edits(manifest, *many)
        self.assertIn("at most", str(caught.exception))

    def test_an_added_cell_cannot_carry_a_second_cell(self):
        manifest = self.manifest(authorized_additions=[{"page": "p1", "id": "n", "kind": "vertex", "parent": "1"}])
        geometry = '<mxGeometry x="900" y="900" width="80" height="40" as="geometry" />'
        smuggled = (f'<mxCell id="n" value="New" style="rounded=1;" vertex="1" parent="1">{geometry}'
                    '<mxCell id="hidden" value="smuggled" vertex="1" parent="1" /></mxCell>',
                    f'<object id="n" label="New"><mxCell style="rounded=1;" vertex="1" parent="1">{geometry}</mxCell>'
                    f'<mxCell style="rounded=1;" vertex="1" parent="1">{geometry}</mxCell></object>',
                    f'<mxCell id="n" value="New" vertex="1" parent="1">{geometry}<script>x</script></mxCell>')
        for xml in smuggled:
            with self.subTest(xml=xml[:40]), self.assertRaises(edit_drawio.NotApplied):
                self.run_edits(manifest, {"op": "add_cell", "page": "p1", "xml": xml})
        self.assertFalse(self.target.exists())

    def test_a_corrected_edit_starts_from_the_original_again(self):
        manifest = self.manifest(**mods("p1", app=["label"]))
        self.passed(manifest, {"op": "set_label", "page": "p1", "cell": "app", "value": "First try"})
        result = self.passed(manifest, {"op": "set_label", "page": "p1", "cell": "app", "value": "Second try"})
        self.assertEqual(self.text.replace('value="Amazon EC2 app"', 'value="Second try"'), result)


class ConnectorsAndWaypoints(Case):
    def test_waypoints_are_replaced_and_nothing_else_about_the_edge(self):
        result = self.passed(self.manifest(**mods("p1", e1=["waypoints"])),
                             {"op": "set_waypoints", "page": "p1", "cell": "e1", "points": [[320, 184], [320, 220], [480, 220]]})
        self.assertOnlyLinesChanged(result, "<mxPoint x=")
        self.assertIn('              <mxPoint x="480" y="220" />\n            </Array>', result)
        self.assertEqual(4, result.count("<mxPoint"))  # three waypoints and the untouched label offset

    def test_waypoints_are_added_to_an_edge_that_had_none_and_removed_again(self):
        manifest = self.manifest(**mods("p1", e2=["waypoints"]))
        result = self.passed(manifest, {"op": "set_waypoints", "page": "p1", "cell": "e2", "points": [[420, 84]]})
        self.assertIn('''          <mxGeometry relative="1" as="geometry">
            <Array as="points">
              <mxPoint x="420" y="84" />
            </Array>
          </mxGeometry>
        </mxCell>
        <mxCell id="e1_label"''', result)
        self.assertOnlyLinesChanged(result, '<mxGeometry relative="1" as="geometry" />')
        self.target.unlink()
        self.refused(manifest, {"op": "set_waypoints", "page": "p1", "cell": "e2", "points": []})  # changes nothing
        cleared = self.passed(self.manifest(**mods("p1", e1=["waypoints"])),
                              {"op": "set_waypoints", "page": "p1", "cell": "e1", "points": []})
        self.assertNotIn("<Array", cleared)

    def test_moving_a_node_leaves_its_connectors_byte_for_byte(self):
        result = self.passed(self.manifest(**mods("p1", db=["geometry"])),
                             {"op": "set_geometry", "page": "p1", "cell": "db", "x": 520, "y": 180})
        for edge in ("e1", "e2", "e1_label"):
            start = self.text.index(f'<mxCell id="{edge}"')
            block = self.text[start:self.text.index("</mxCell>", start)]
            self.assertIn(block, result)

    def test_an_edge_is_reattached_without_being_recreated(self):
        result = self.passed(self.manifest(**mods("p1", e2=["source"])),
                             {"op": "set_endpoints", "page": "p1", "cell": "e2", "source": "app"})
        self.assertEqual(self.text.replace('source="old" target="db"', 'source="app" target="db"'), result)
        self.target.unlink()
        self.assertIn("not a cell on page", self.refused(self.manifest(**mods("p1", e2=["source"])), {
            "op": "set_endpoints", "page": "p1", "cell": "e2", "source": "vpc"}))

    def test_deleting_a_node_does_not_take_its_edges_silently(self):
        fields = {"target_cell_ids": refs("p1", "old"), "authorized_deletions": refs("p1", "old")}
        report = self.run_edits(self.manifest(**fields), {"op": "delete_cell", "page": "p1", "cell": "old"})
        self.assertEqual("FAIL", report["result"])  # e2 is left dangling: an introduced finding
        fields = {"target_cell_ids": refs("p1", "old", "e2"), "authorized_deletions": refs("p1", "old", "e2")}
        result = self.passed(self.manifest(**fields), {"op": "delete_cell", "page": "p1", "cell": "old"},
                             {"op": "delete_cell", "page": "p1", "cell": "e2"})
        self.assertNotIn('id="e2"', result)
        self.assertEqual(len(self.text.splitlines()) - 6, len(result.splitlines()))
        self.assertOnlyLinesChanged(result, 'id="old"', 'id="e2"', '<mxGeometry x="200" y="60"',
                                    '<mxGeometry relative="1" as="geometry" />', "</mxCell>")


class StructureAndOrder(Case):
    def test_a_resource_is_added_beside_its_neighbours(self):
        xml = f'''<mxCell id="cache" value="Amazon EC2 cache" style="{EC2}" vertex="1" parent="box">
                    <mxGeometry x="120" y="60" width="48" height="48" as="geometry" />
                  </mxCell>'''
        fields = {"authorized_additions": [{"id": "cache", "page": "p1", "parent": "box", "kind": "vertex", "purpose": "cache"}]}
        result = self.passed(self.manifest(**fields), {"op": "add_cell", "page": "p1", "after": "app", "xml": xml})
        self.assertOnlyLinesChanged(result)
        self.assertIn(f'''        </mxCell>
        <mxCell id="cache" value="Amazon EC2 cache" style="{EC2}" vertex="1" parent="box">
          <mxGeometry x="120" y="60" width="48" height="48" as="geometry" />
        </mxCell>
        <mxCell id="old"''', result)
        self.target.unlink()
        self.assertIn("already exists", self.refused(self.manifest(**fields), {"op": "add_cell", "page": "p1", "xml": xml.replace(
            'id="cache"', 'id="app"')}))

    def test_reparenting_keeps_the_cell_and_its_id(self):
        fields = mods("p1", app=["parent", "geometry"])
        result = self.passed(self.manifest(permitted_dependent_changes=["child_follow_parent"], **fields),
                             {"op": "set_parent", "page": "p1", "cell": "app", "parent": "1"},
                             {"op": "set_geometry", "page": "p1", "cell": "app", "x": 140, "y": 160})
        self.assertOnlyLinesChanged(result, 'id="app"', '<mxGeometry x="40" y="60"')
        self.assertIn(f'<mxCell id="app" value="Amazon EC2 app" style="{EC2}" vertex="1" parent="1">', result)

    def test_drawing_order_moves_one_cell(self):
        result = self.passed(self.manifest(**mods("p1", note1=["order"])),
                             {"op": "move_cell", "page": "p1", "cell": "note1", "before": "box"})
        self.assertLess(result.index('id="note1"'), result.index('id="box"'))
        self.assertEqual(sorted(self.text.splitlines()), sorted(result.splitlines()))

    def test_other_pages_and_layers_are_untouched(self):
        result = self.passed(self.manifest(pages=("p2",), **mods("p2", vpc=["label"])),
                             {"op": "set_label", "page": "p2", "cell": "vpc", "value": "Hub VPC"})
        first_page = self.text[:self.text.index('<diagram id="p2"')]
        self.assertTrue(result.startswith(first_page))
        self.assertIn("<!-- reviewed by the platform team -->", result)
        self.target.unlink()  # another manifest's result is never replaced: each change gets its own target
        layer = self.passed(self.manifest(**mods("p1", notes=["visibility"])),
                            {"op": "set_visibility", "page": "p1", "cell": "notes", "visible": False})
        self.assertEqual(self.text.replace('<mxCell id="notes" value="Notes" parent="0" />',
                                           '<mxCell id="notes" value="Notes" parent="0" visible="0" />'), layer)

    def test_pages_are_renamed_added_and_removed_whole(self):
        changes = [{"action": "rename", "id": "p2", "name": "Hub"}, {"action": "add", "id": "p3", "name": "Data"},
                   {"action": "remove", "id": "p1"}]
        result = self.passed(self.manifest(pages=(), authorized_page_changes=changes),
                             {"op": "rename_page", "page": "p2", "name": "Hub"},
                             {"op": "add_page", "id": "p3", "name": "Data"}, {"op": "remove_page", "page": "p1"})
        second = self.text[self.text.index('  <diagram id="p2"'):self.text.index("</mxfile>")]
        self.assertIn(second.replace('name="Network"', 'name="Hub"'), result)
        self.assertIn('''  <diagram id="p3" name="Data">
    <mxGraphModel>
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>''', result)
        self.assertNotIn('id="p1"', result)


class WhitespaceAroundCells(Case):
    """An approved edit passes its own semantic diff whatever whitespace stands in front of the cells it works beside."""

    NOTE = '<mxCell id="extra" value="Extra" style="text;html=1;" vertex="1" parent="1"><mxGeometry x="700" y="40" ' \
           'width="80" height="20" as="geometry" /></mxCell>'
    ADD = {"authorized_additions": [{"id": "extra", "page": "p1", "parent": "1", "kind": "vertex", "purpose": "a note"}]}

    def spaced(self, cell: str, gap: str = "\n") -> None:
        marker = f'        <mxCell id="{cell}"'
        self.assertEqual(1, SAMPLE.count(marker))
        self.text = SAMPLE.replace(marker, gap + marker)
        self.write(self.text)

    def test_deleting_a_cell_that_has_a_blank_line_in_front_of_it(self):
        self.spaced("note1")
        fields = {"target_cell_ids": refs("p1", "note1"), "authorized_deletions": refs("p1", "note1")}
        result = self.passed(self.manifest(**fields), {"op": "delete_cell", "page": "p1", "cell": "note1"})
        self.assertNotIn('id="note1"', result)
        block = '\n\n        <mxCell id="note1" value="Reviewed" style="text;html=1;" vertex="1" parent="notes">\n' \
                '          <mxGeometry x="100" y="320" width="120" height="20" as="geometry" />\n        </mxCell>'
        self.assertEqual(1, self.text.count(block))
        self.assertEqual(self.text.replace(block, ""), result, "only the cell and the whitespace in front of it may go")

    def test_adding_a_cell_before_one_that_has_a_blank_line_in_front_of_it(self):
        for gap in ("\n", "\r\n", "\n\n   \n"):
            with self.subTest(gap=gap):
                self.spaced("box", gap)
                if self.target.exists():
                    self.target.unlink()
                result = self.passed(self.manifest(**self.ADD), {"op": "add_cell", "page": "p1", "before": "box", "xml": self.NOTE})
                self.assertLess(result.index('id="extra"'), result.index('id="box"'))
                self.assertOnlyLinesChanged(result)

    def test_moving_a_cell_before_one_that_has_a_blank_line_in_front_of_it(self):
        self.spaced("box")
        result = self.passed(self.manifest(**mods("p1", note1=["order"])),
                             {"op": "move_cell", "page": "p1", "cell": "note1", "before": "box"})
        self.assertLess(result.index('id="note1"'), result.index('id="box"'))

    def test_adding_before_a_cell_that_shares_its_line_with_the_root(self):
        self.text = SAMPLE.replace('<root>\n        <mxCell id="0" />', '<root><mxCell id="0" />')
        self.assertNotEqual(SAMPLE, self.text)
        self.write(self.text)
        result = self.passed(self.manifest(**self.ADD), {"op": "add_cell", "page": "p1", "before": "1", "xml": self.NOTE})
        self.assertIn('id="extra"', result)

    def test_a_wrapped_cell_carries_its_id_on_the_wrapper_only(self):
        xml = '<object id="extra" label="Extra"><mxCell id="app" style="text;html=1;" vertex="1" parent="1">' \
              '<mxGeometry x="700" y="40" width="80" height="20" as="geometry" /></mxCell></object>'
        self.assertIn("not on the mxCell inside", self.refused(self.manifest(**self.ADD), {"op": "add_cell", "page": "p1", "xml": xml}))

    def test_an_edits_file_with_a_byte_order_mark_is_read(self):
        manifest = self.manifest(**mods("p1", app=["label"]))
        edits = self.tmp / "edits.json"
        edits.write_bytes(b"\xef\xbb\xbf" + json.dumps({"edits": [
            {"op": "set_label", "page": "p1", "cell": "app", "value": "Amazon EC2 api"}]}).encode("utf-8"))
        report = edit_drawio.run(manifest, edits, VALIDATOR, False)
        self.assertEqual("PASS", report["result"], edit_drawio.render(report))


class Serialization(Case):
    NOTE = ('<mxCell id="n" value="n" style="text;html=1;" vertex="1" parent="1">\n'
            '  <mxGeometry x="10" y="10" width="40" height="20" as="geometry" />\n</mxCell>')

    def test_line_endings_and_a_byte_order_mark_survive(self):
        self.original.write_bytes(b"\xef\xbb\xbf" + self.text.replace("\n", "\r\n").encode("utf-8"))
        fields = {"authorized_additions": [{"id": "n", "page": "p1", "parent": "1", "kind": "vertex", "purpose": "note"}],
                  **mods("p1", app=["label"], e2=["waypoints"])}
        report = self.run_edits(self.manifest(**fields),
                                {"op": "set_label", "page": "p1", "cell": "app", "value": "Web"},
                                {"op": "set_waypoints", "page": "p1", "cell": "e2", "points": [[420, 84]]},
                                {"op": "add_cell", "page": "p1", "xml": self.NOTE})
        self.assertEqual("PASS", report["result"], edit_drawio.render(report))
        data = self.target.read_bytes()
        self.assertTrue(data.startswith(b"\xef\xbb\xbf<mxfile"))
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""))
        self.assertEqual(data.count(b"\r\n"), self.text.count("\n") + 4 + 3)

    def test_a_file_on_one_line_stays_on_one_line(self):
        flat = "".join(line.strip() for line in self.text.splitlines())
        self.write(flat)
        fields = {"authorized_additions": [{"id": "n", "page": "p1", "parent": "1", "kind": "vertex", "purpose": "note"}],
                  **mods("p1", e2=["waypoints"])}
        report = self.run_edits(self.manifest(**fields),
                                {"op": "set_waypoints", "page": "p1", "cell": "e2", "points": [[420, 84]]},
                                {"op": "add_cell", "page": "p1", "after": "e2", "xml": "".join(
                                    line.strip() for line in self.NOTE.splitlines())})
        self.assertEqual("PASS", report["result"], edit_drawio.render(report))
        result = self.target.read_text(encoding="utf-8")
        self.assertNotIn("\n", result)
        self.assertIn('<Array as="points"><mxPoint x="420" y="84" /></Array></mxGeometry></mxCell><mxCell id="n"', result)

    def test_a_doctype_is_refused(self):
        self.write('<!DOCTYPE mxfile [<!ENTITY a "b">]>\n' + self.text)
        with self.assertRaises(edit_drawio.NotApplied):
            self.run_edits(self.manifest(**mods("p1", app=["label"])),
                           {"op": "set_label", "page": "p1", "cell": "app", "value": "Web"})
        with self.assertRaises(edit_drawio.NotApplied):
            edit_drawio.apply_edits(self.original.read_bytes(), [{"op": "set_label", "page": "p1", "cell": "app", "value": "x"}])
        self.assertFalse(self.target.exists())


class Gate(Case):
    LABEL = {"op": "set_label", "page": "p1", "cell": "app", "value": "Web"}

    def test_nothing_is_written_without_an_approved_manifest(self):
        proposed = self.manifest(status="PROPOSED", **mods("p1", app=["label"]))
        self.assertIn("PROPOSED", self.refused(proposed, self.LABEL))
        report = self.run_edits(proposed, self.LABEL, dry_run=True)
        self.assertEqual(("DRY_RUN", False, False), (report["result"], report["written"], report["approved"]))
        self.assertTrue(any(line.startswith("+") and 'value="Web"' in line for line in report["text_diff"]))
        self.assertFalse(self.target.exists())

    def test_a_manifest_for_another_version_of_the_file_is_refused(self):
        manifest = self.manifest(**mods("p1", app=["label"]))
        self.write(self.text.replace("Reviewed", "Reviewed twice"))
        self.assertIn("different version", self.refused(manifest, self.LABEL))

    def test_a_rebuild_cannot_go_through_the_editor(self):
        self.assertIn("REBUILD", self.refused(self.manifest("REBUILD"), self.LABEL))

    def test_bad_edits_are_refused_before_anything_is_written(self):
        manifest = self.manifest(**mods("p1", app=["label"]))
        for edit, expected in (({"op": "regenerate"}, "'op' must be one of"),
                               ({**self.LABEL, "cell": "ghost"}, "is not on page"),
                               ({**self.LABEL, "page": "p9"}, "is not in the file"),
                               ({**self.LABEL, "valu": "typo"}, "unknown field"),
                               ({"op": "set_geometry", "page": "p1", "cell": "app", "x": "wide"}, "must be a number"),
                               ({"op": "delete_cell", "page": "p1", "cell": "1"}, "never deleted"),
                               ({"op": "set_waypoints", "page": "p1", "cell": "app", "points": [[1, 2]]}, "not an edge")):
            with self.subTest(edit=edit):
                self.assertIn(expected, self.refused(manifest, edit))

    def test_the_validator_must_be_present(self):
        path = self.tmp / "edits.json"
        path.write_text(json.dumps([self.LABEL]), encoding="utf-8")
        with self.assertRaises(edit_drawio.NotApplied) as caught:
            edit_drawio.run(self.manifest(**mods("p1", app=["label"])), path, self.tmp / "absent.py", False)
        self.assertIn("validator was not found", str(caught.exception))

    def test_a_stale_kept_copy_stops_the_run_before_anything_is_written(self):
        diagram = self.tmp / "diagram.drawio"
        shutil.copy(self.original, diagram)
        self.target = diagram

        def in_place(kept: str) -> Path:
            return self.manifest(target_diagram={"path": "diagram.drawio"}, source_diagram={
                "path": "diagram.drawio", "sha256": diff_drawio.digest_of_file(diagram), "original": {"kept_copy": kept}},
                **mods("p1", app=["label"]))

        stale = self.tmp / "keep.drawio"
        stale.write_bytes(b"<mxfile><!-- left from other work --></mxfile>")
        writes = []
        real = edit_drawio.write_atomically
        self.addCleanup(setattr, edit_drawio, "write_atomically", real)
        edit_drawio.write_atomically = lambda path, data: (writes.append(path), real(path, data))[1]
        for kept, wording in (("keep.drawio", "not the original this manifest names"), ("diagram.drawio", "the diagram itself"),
                              ("./DIAGRAM.drawio" if os.name == "nt" else "./diagram.drawio", "the diagram itself")):
            with self.subTest(kept=kept):
                with self.assertRaises(edit_drawio.NotApplied) as caught:
                    self.run_edits(in_place(kept), self.LABEL)
                self.assertIn(wording, str(caught.exception))
                self.assertEqual([], writes, "a file was written before the stale copy was found")
                self.assertEqual(self.text, diagram.read_text(encoding="utf-8"))
                self.assertEqual(b"<mxfile><!-- left from other work --></mxfile>", stale.read_bytes())
        (self.tmp / "folder.drawio").mkdir()
        with self.assertRaises(edit_drawio.NotApplied) as caught:
            self.run_edits(in_place("folder.drawio"), self.LABEL)
        self.assertIn("not a file", str(caught.exception))
        self.assertEqual([], writes)

    def test_a_target_that_changes_while_the_edits_are_prepared_is_not_replaced(self):
        manifest = self.manifest(**mods("p1", app=["label"]))
        self.passed(manifest, self.LABEL)  # an earlier result of this manifest: replaceable, as far as the first look goes
        loaded = edit_drawio.load_validator
        self.addCleanup(setattr, edit_drawio, "load_validator", loaded)
        target = self.target

        class Interfering:
            """The real validator; after its look at the earlier result, someone else writes the target."""

            def __init__(self, module) -> None:
                self.module = module

            def __getattr__(self, name: str):
                return getattr(self.module, name)

            def run_diff(self, *args, **kwargs):
                report = self.module.run_diff(*args, **kwargs)
                target.write_bytes(b"written by someone else meanwhile")
                return report

        edit_drawio.load_validator = lambda path: Interfering(loaded(path))
        with self.assertRaises(edit_drawio.NotApplied) as caught:
            self.run_edits(manifest, {**self.LABEL, "value": "Amazon EC2 another label"})
        self.assertIn("changed while the edits were being prepared", str(caught.exception))
        self.assertEqual(b"written by someone else meanwhile", self.target.read_bytes())

    def test_an_edit_in_place_never_replaces_bytes_it_did_not_check(self):
        diagram = self.tmp / "diagram.drawio"
        shutil.copy(self.original, diagram)
        self.target = diagram
        manifest = self.manifest(target_diagram={"path": "diagram.drawio"}, source_diagram={
            "path": "diagram.drawio", "sha256": diff_drawio.digest_of_file(diagram), "original": {"kept_copy": "keep.drawio"}},
            **mods("p1", app=["label"]))
        foreign = self.text.replace('value="Notes"', 'value="FOREIGN"').encode("utf-8")
        self.assertNotEqual(self.text.encode("utf-8"), foreign)
        real = edit_drawio.apply_edits
        self.addCleanup(setattr, edit_drawio, "apply_edits", real)

        def interfere(before: bytes, edits: list) -> bytes:
            diagram.write_bytes(foreign)
            return real(before, edits)

        # A fresh run: someone changes the diagram while the edits are prepared.
        edit_drawio.apply_edits = interfere
        with self.assertRaises(edit_drawio.NotApplied) as caught:
            self.run_edits(manifest, self.LABEL)
        self.assertIn("changed while the edits were being prepared", str(caught.exception))
        self.assertEqual(foreign, diagram.read_bytes(), "someone's change was discarded")
        self.assertFalse((self.tmp / "keep.drawio").exists(), "a kept copy was written although the run was refused")
        # A restart: the diagram is an earlier result of this manifest, and changes after that was established.
        edit_drawio.apply_edits = real
        diagram.write_bytes(self.text.encode("utf-8"))
        self.assertEqual("PASS", self.run_edits(manifest, self.LABEL)["result"])
        earlier = diagram.read_bytes()
        later = earlier.replace(b'value="Notes"', b'value="FOREIGN"')
        self.assertNotEqual(earlier, later)

        def interfere_later(before: bytes, edits: list) -> bytes:
            diagram.write_bytes(later)
            return real(before, edits)

        edit_drawio.apply_edits = interfere_later
        with self.assertRaises(edit_drawio.NotApplied) as caught:
            self.run_edits(manifest, {**self.LABEL, "value": "Another label"})
        self.assertIn("changed while the edits were being prepared", str(caught.exception))
        self.assertEqual(later, diagram.read_bytes(), "someone's change was discarded")
        self.assertEqual(self.text.encode("utf-8"), (self.tmp / "keep.drawio").read_bytes())

    def test_an_edit_in_place_keeps_a_copy_of_the_original(self):
        diagram = self.tmp / "diagram.drawio"
        shutil.copy(self.original, diagram)
        self.target = diagram
        fields = {"target_diagram": {"path": "diagram.drawio"}, "source_diagram": {
            "path": "diagram.drawio", "sha256": diff_drawio.digest_of_file(diagram), "original": {"kept_copy": "diagram.orig.drawio"}}}
        manifest = self.manifest(**fields, **mods("p1", app=["label"]))
        stray = self.run_edits(manifest, {**self.LABEL, "cell": "old"})
        self.assertEqual("FAIL", stray["result"])
        self.assertEqual(self.text, diagram.read_text(encoding="utf-8"))
        self.assertFalse((self.tmp / "diagram.orig.drawio").exists())
        report = self.run_edits(manifest, self.LABEL)
        self.assertEqual("PASS", report["result"], edit_drawio.render(report))
        self.assertEqual(self.text, (self.tmp / "diagram.orig.drawio").read_text(encoding="utf-8"))
        self.assertIn('value="Web"', diagram.read_text(encoding="utf-8"))
        again = self.run_edits(manifest, {**self.LABEL, "value": "Corrected"})  # from the kept copy, not from "Web"
        self.assertEqual("PASS", again["result"], edit_drawio.render(again))
        self.assertEqual(self.text.replace('value="Amazon EC2 app"', 'value="Corrected"'), diagram.read_text(encoding="utf-8"))
        stray = self.run_edits(manifest, {**self.LABEL, "cell": "old"})
        self.assertEqual("FAIL", stray["result"])
        self.assertIn('value="Corrected"', diagram.read_text(encoding="utf-8"))
        diagram.write_bytes(diagram.read_bytes().replace(b'value="Corrected"', b'value="Corrected" style="rounded=1;"'))
        with self.assertRaises(edit_drawio.NotApplied) as caught:  # someone else's change is never overwritten
            self.run_edits(manifest, self.LABEL)
        self.assertIn("changed outside this manifest", str(caught.exception))
        self.assertIn('style="rounded=1;"', diagram.read_text(encoding="utf-8"))
        fields["source_diagram"]["original"] = {"git_revision": "0123abc"}
        with self.assertRaises(edit_drawio.NotApplied):
            self.run_edits(self.manifest(**fields, **mods("p1", app=["label"])), self.LABEL)

    def test_command_line_exit_codes(self):
        manifest = self.manifest(**mods("p1", app=["label"]))
        edits = self.tmp / "edits.json"

        def run(*edit: dict, flags: tuple[str, ...] = ()) -> subprocess.CompletedProcess:
            edits.write_text(json.dumps(list(edit)), encoding="utf-8")
            return subprocess.run([sys.executable, "-B", str(EDITOR), "--manifest", str(manifest), "--edits", str(edits), *flags],
                                  capture_output=True, text=True, timeout=120)

        dry = run(self.LABEL, flags=("--dry-run",))
        self.assertEqual(0, dry.returncode, dry.stdout + dry.stderr)
        self.assertIn("result: DRY_RUN", dry.stdout)
        self.assertFalse(self.target.exists())
        done = run(self.LABEL)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertIn("result: PASS", done.stdout)
        failed = run({**self.LABEL, "cell": "old"}, flags=("--json",))
        self.assertEqual(1, failed.returncode, failed.stdout + failed.stderr)
        self.assertEqual("FAIL", json.loads(failed.stdout)["result"])
        refused = run({**self.LABEL, "cell": "ghost"})
        self.assertEqual(2, refused.returncode)
        self.assertIn("result: EDIT_NOT_APPLIED", refused.stdout)


class LocalizedRepair(Case):
    def test_a_duplicate_id_gets_a_new_id_and_nothing_else_changes(self):
        twin = ('<mxCell id="app" value="Twin" style="text;html=1;" vertex="1" parent="1">\n'
                '          <mxGeometry x="600" y="40" width="80" height="20" as="geometry" />\n        </mxCell>\n        ')
        self.text = SAMPLE.replace('<mxCell id="e1" ', twin + '<mxCell id="e1" ', 1)
        self.write(self.text)
        manifest = self.manifest("REPAIR", authorized_structural_repairs=[
            {"class": "duplicate_id", "page": "p1", "cell": "app", "occurrence": 2, "new_id": "twin"}])
        result = self.passed(manifest, {"op": "set_id", "page": "p1", "cell": "app", "occurrence": 2, "new_id": "twin"})
        self.assertEqual(self.text.replace('<mxCell id="app" value="Twin"', '<mxCell id="twin" value="Twin"'), result)

    def test_missing_root_cells_are_restored(self):
        self.text = SAMPLE.replace('        <mxCell id="1" parent="0" />\n        <mxCell id="vpc"', '        <mxCell id="vpc"')
        self.write(self.text)
        manifest = self.manifest("REPAIR", pages=("p2",), authorized_structural_repairs=[
            {"class": "missing_root_cells", "page": "p2"}])
        self.assertEqual(SAMPLE, self.passed(manifest, {"op": "add_root_cells", "page": "p2"}))

    def test_a_dangling_parent_is_reattached(self):
        self.text = SAMPLE.replace('vertex="1" parent="notes"', 'vertex="1" parent="gone"')
        self.write(self.text)
        manifest = self.manifest("REPAIR", authorized_structural_repairs=[
            {"class": "dangling_parent", "page": "p1", "cell": "note1"}], **mods("p1", note1=["parent"]))
        self.assertEqual(SAMPLE, self.passed(manifest, {"op": "set_parent", "page": "p1", "cell": "note1", "parent": "notes"}))

    def test_a_compressed_page_is_stored_inline_with_the_same_cells(self):
        start = SAMPLE.index("<mxGraphModel", SAMPLE.index('<diagram id="p2"'))
        end = SAMPLE.index("</mxGraphModel>", start) + len("</mxGraphModel>")
        deflater = zlib.compressobj(9, zlib.DEFLATED, -15)
        packed = base64.b64encode(deflater.compress(quote(SAMPLE[start:end], safe="~()*!.'").encode()) + deflater.flush()).decode()
        self.text = SAMPLE[:start] + packed + SAMPLE[end:]
        self.write(self.text)
        manifest = self.manifest("REPAIR", pages=("p2",), authorized_structural_repairs=[{"class": "compressed_page", "page": "p2"}])
        self.assertEqual(SAMPLE, self.passed(manifest, {"op": "decode_page", "page": "p2"}))

    def test_a_file_that_does_not_parse_is_not_touched(self):
        self.write(SAMPLE.replace("</mxfile>", ""))
        manifest = self.manifest("REPAIR", authorized_structural_repairs=[{"class": "unparseable_xml"}])
        self.assertIn("not well formed", self.refused(manifest, {"op": "set_label", "page": "p1", "cell": "app", "value": "x"}))


class SkeletonRegression(unittest.TestCase):
    """The committed AWS and Azure skeletons, copied and edited through the command line."""

    def check(self, skeleton: Path) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="edit-skeleton-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        original = tmp / "original.drawio"
        shutil.copy(skeleton, original)
        inventory = diff_drawio.run_inventory(original)
        page = inventory["pages"][0]
        vertex = next(c for c in page["cells"] if c["kind"] == "vertex" and c["label"])
        edge = next(c for c in page["cells"] if c["kind"] == "edge")
        body = {"schema_version": "1.0", "operation": "UPDATE",
                "source_diagram": {"path": "original.drawio", "sha256": inventory["sha256"]},
                "target_diagram": {"path": "updated.drawio"}, "target_pages": [{"id": page["id"], "name": page["name"]}],
                "target_cell_ids": refs(page["id"], vertex["id"], edge["id"]), "authorized_additions": [],
                "authorized_modifications": [{"page": page["id"], "cell": vertex["id"], "properties": ["label"]},
                                             {"page": page["id"], "cell": edge["id"], "properties": ["waypoints"]}],
                "authorized_deletions": [], "permitted_dependent_changes": [], "approval_status": "APPROVED",
                "approval_reference": "test", "approved_by": "repository owner", "approved_at": "2026-12-08T10:00:00Z"}
        body["manifest_sha256"] = diff_drawio.digest_of_manifest(body)
        (tmp / "manifest.json").write_text(json.dumps(body), encoding="utf-8")
        (tmp / "edits.json").write_text(json.dumps({"edits": [
            {"op": "set_label", "page": page["id"], "cell": vertex["id"], "value": "Renamed by the regression test"},
            {"op": "set_waypoints", "page": page["id"], "cell": edge["id"], "points": [[10, 20], [10, 40]]}]}), encoding="utf-8")
        done = subprocess.run([sys.executable, "-B", str(EDITOR), "--manifest", str(tmp / "manifest.json"), "--edits",
                               str(tmp / "edits.json")], capture_output=True, text=True, timeout=120)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertEqual(skeleton.read_bytes(), original.read_bytes())
        old = original.read_text(encoding="utf-8").splitlines()
        new = (tmp / "updated.drawio").read_text(encoding="utf-8").splitlines()
        self.assertGreater(len(old), 40)
        self.assertLessEqual(len([line for line in old if line not in new]), 8, "a two-cell edit rewrote more than those cells")

    def test_aws_skeleton(self):
        self.check(AWS_SKELETON)

    def test_azure_skeleton(self):
        self.check(AZURE_SKELETON)


if __name__ == "__main__":
    unittest.main()
