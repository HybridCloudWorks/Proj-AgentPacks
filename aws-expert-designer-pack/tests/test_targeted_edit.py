"""Regression tests for targeted editing and visual quality in this pack. Offline: standard library only, no draw.io,
network or AWS access.

They run the scripts this pack installs, from its own .apm/skills folders: the targeted editor of drawio-xml-authoring
(edit_drawio.py), the semantic diff and the checker of diagram-validation-and-evidence (diff_drawio.py, check_drawio.py)
and the visual checker of drawio-visual-quality-and-preservation (check_visual.py). Every test works on a temporary copy
of the pack's skeleton or fixture, written as bytes so that line endings stay as they are; no diagram of the pack is
modified. The cells are AWS cells: account, Region, VPC, Availability Zone and subnet frames, aws4 icons and their edges.

What is covered: a targeted label and geometry update that changes only the named lines; connectors that survive a moved
node byte for byte; pages and layers that an edit does not name; a localized REFLOW; an icon correction with a current
aws4 library style; layout mode selection; a regeneration and an unapproved manifest, both refused; an edit outside the
manifest, withdrawn; and a communication matrix that says "not stated" instead of inventing a protocol or a port.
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
SKILLS = ROOT / ".apm" / "skills"
DIFF = SKILLS / "diagram-validation-and-evidence" / "scripts" / "diff_drawio.py"
CHECK = SKILLS / "diagram-validation-and-evidence" / "scripts" / "check_drawio.py"
EDITOR = SKILLS / "drawio-xml-authoring" / "scripts" / "edit_drawio.py"
VISUAL = SKILLS / "drawio-visual-quality-and-preservation" / "scripts" / "check_visual.py"
SKELETON_PATH = sorted((ROOT / "templates").glob("*skeleton*.drawio"))[0]
FIXTURE_PATH = ROOT / "tests" / "fixtures" / "minimal.drawio"
SKELETON = SKELETON_PATH.read_bytes()
FIXTURE = FIXTURE_PATH.read_bytes()
SKELETON_PAGE = "aws-skeleton"
FIXTURE_PAGE = "aws-minimal"
# draw.io's AWS18 "product" icon for Lambda: the aws4 namespace, and a legacy icon all the same.
LEGACY_LAMBDA = (b"sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;strokeColor=#ffffff;fillColor=#232F3E;dashed=0;"
                 b"verticalLabelPosition=middle;verticalAlign=bottom;align=center;html=1;whiteSpace=wrap;fontSize=10;fontStyle=1;"
                 b"spacing=3;shape=mxgraph.aws4.productIcon;prIcon=mxgraph.aws4.lambda;")


def run(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(script), *args], capture_output=True, text=True, cwd=cwd, timeout=120)


def lines_of(data: bytes) -> list[bytes]:
    return data.split(b"\n")


def line_of(data: bytes, cell: str) -> int:
    """Index of the one line that opens the cell with this ID."""
    hits = [n for n, line in enumerate(lines_of(data)) if f'<mxCell id="{cell}"'.encode() in line]
    assert len(hits) == 1, f"{cell}: {len(hits)} opening lines"
    return hits[0]


def changed_lines(before: bytes, after: bytes) -> list[int]:
    """Indices of the lines that differ. The two files must have the same number of lines."""
    old, new = lines_of(before), lines_of(after)
    assert len(old) == len(new), f"{len(old)} lines became {len(new)}"
    return [n for n, (a, b) in enumerate(zip(old, new)) if a != b]


def block_of(data: bytes, cell: str) -> bytes:
    """The bytes of one cell, from its start tag to its end tag."""
    match = re.search(rb'<mxCell id="' + re.escape(cell.encode()) + rb'"[^>]*?(?:/>|>.*?</mxCell>)', data, re.S)
    assert match, f"{cell} not found"
    return match.group(0)


def cells_of(data: bytes, page: str) -> dict[str, ET.Element]:
    root = ET.fromstring(data)
    diagram = next(d for d in root.iter("diagram") if d.get("id") == page)
    return {c.get("id"): c for c in diagram.iter("mxCell")}


def edges_of(data: bytes, page: str) -> list[str]:
    return [cell_id for cell_id, cell in cells_of(data, page).items() if cell.get("edge") == "1"]


def geometry_of(cell: ET.Element) -> dict[str, str]:
    return dict(cell.find("mxGeometry").attrib)


def two_pages() -> bytes:
    """The skeleton with the fixture's page appended as a second page."""
    page = re.search(rb"[ \t]*<diagram\b.*?</diagram>\r?\n", FIXTURE, re.S).group(0)
    head, closing, tail = SKELETON.rpartition(b"</mxfile>")
    return head + page + closing + tail


def with_layer() -> bytes:
    """The fixture with a second layer that holds one note."""
    first = re.search(rb'([ \t]*)<mxCell id="1" parent="0" />(\r?\n)', FIXTURE)
    indent, eol = first.group(1), first.group(2)
    layer = indent + b'<mxCell id="layer_notes" value="Review notes" parent="0" />' + eol
    note = (indent + b'<mxCell id="note_owner" value="Owner: platform team" style="text;html=1;fontFamily=Helvetica;fontSize=10;" '
            b'vertex="1" parent="layer_notes">' + eol
            + indent + b'  <mxGeometry x="40" y="320" width="200" height="20" as="geometry" />' + eol
            + indent + b"</mxCell>" + eol)
    data = FIXTURE[:first.end()] + layer + FIXTURE[first.end():]
    end = re.search(rb"[ \t]*</root>", data).start()
    return data[:end] + note + data[end:]


def with_recorded_mode(mode: str) -> bytes:
    """The fixture with a title that records its layout mode, as the visual-quality skill describes."""
    indent, eol = re.search(rb'([ \t]*)<mxCell id="1" parent="0" />(\r?\n)', FIXTURE).groups()
    title = (indent + f'<object id="title" label="Example workload" layoutMode="{mode}">'.encode() + eol
             + indent + b'  <mxCell style="text;html=1;fontFamily=Helvetica;fontSize=18;" vertex="1" parent="1">' + eol
             + indent + b'    <mxGeometry x="40" y="10" width="400" height="30" as="geometry" />' + eol
             + indent + b"  </mxCell>" + eol + indent + b"</object>" + eol)
    end = re.search(rb"[ \t]*</root>", FIXTURE).start()
    return FIXTURE[:end] + title + FIXTURE[end:]


def regenerate(data: bytes) -> bytes:
    """What a regeneration does: the whole file written again from a model of it, with generated cell IDs."""
    root = ET.fromstring(data)
    for diagram in root.iter("diagram"):
        cells = [c for c in diagram.iter("mxCell") if c.get("id") not in ("0", "1")]
        renamed = {c.get("id"): f"cell-{n}" for n, c in enumerate(cells, start=2)}
        for cell in cells:
            cell.set("id", renamed[cell.get("id")])
            for reference in ("parent", "source", "target"):
                if cell.get(reference) in renamed:
                    cell.set(reference, renamed[cell.get(reference)])
    return ET.tostring(root, encoding="utf-8")


class Workspace(unittest.TestCase):
    """A scratch folder with a copy of a pack diagram, the manifest an agent would draft, and the scripts' results."""

    source = SKELETON
    page = SKELETON_PAGE

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.original = self.dir / "original.drawio"
        self.target = self.dir / "updated.drawio"
        self.put(self.source)

    def put(self, data: bytes, name: str = "original.drawio") -> Path:
        path = self.dir / name
        path.write_bytes(data)
        return path

    def manifest(self, operation: str = "UPDATE", approve: bool = True, page: str | None = None, source: str = "original.drawio",
                 target: str = "updated.drawio", kept_copy: str | None = None, **cells: list[str]) -> None:
        """A change manifest that authorizes the named properties of the named cells, approved unless told otherwise."""
        page = page or self.page
        inventory = run(DIFF, "--inventory", source, cwd=self.dir)
        self.assertEqual(inventory.returncode, 0, inventory.stdout + inventory.stderr)
        diagram = {"path": source, "sha256": re.search(r"^sha256: ([0-9a-f]{64})$", inventory.stdout, re.M).group(1)}
        if kept_copy:
            diagram["original"] = {"kept_copy": kept_copy}
        body = {
            "schema_version": "1.0", "operation": operation, "source_diagram": diagram, "target_diagram": {"path": target},
            "target_pages": [{"id": page}], "target_cell_ids": [{"page": page, "cell": cell} for cell in cells],
            "authorized_additions": [], "authorized_deletions": [],
            "authorized_modifications": [{"page": page, "cell": cell, "properties": properties} for cell, properties in cells.items()],
            "permitted_dependent_changes": [], "approval_status": "PROPOSED",
            "approval_reference": "to be approved in the test conversation, 2026-12-08",
        }
        path = self.dir / "manifest.json"
        path.write_text(json.dumps(body, indent=2), encoding="utf-8")
        if approve:
            digest = run(DIFF, "--digest", "manifest.json", cwd=self.dir)
            self.assertEqual(digest.returncode, 0, digest.stdout + digest.stderr)
            body.update(approval_status="APPROVED", approved_by="diagram owner", approved_at="2026-12-08T10:00:00Z",
                        manifest_sha256=digest.stdout.split()[-1])
            path.write_text(json.dumps(body, indent=2), encoding="utf-8")

    def edit(self, *edits: dict, dry_run: bool = False) -> tuple[int, dict]:
        """Run the pack's editor on the manifest with these edits. Returns its exit status and its JSON report."""
        (self.dir / "edits.json").write_text(json.dumps({"edits": list(edits)}, indent=2), encoding="utf-8")
        args = ["--manifest", "manifest.json", "--edits", "edits.json", "--json"] + (["--dry-run"] if dry_run else [])
        result = run(EDITOR, *args, cwd=self.dir)
        try:
            return result.returncode, json.loads(result.stdout)
        except json.JSONDecodeError:
            self.fail(f"the editor did not print a JSON report (exit {result.returncode}): {result.stdout}{result.stderr}")

    def passed(self, *edits: dict) -> bytes:
        status, report = self.edit(*edits)
        self.assertEqual((0, "PASS"), (status, report["result"]), json.dumps(report, indent=2)[:4000])
        self.assertEqual(self.source, self.original.read_bytes(), "the editor changed the original")
        return self.target.read_bytes()

    def compare(self, original: str = "original.drawio", updated: str = "updated.drawio") -> subprocess.CompletedProcess:
        return run(DIFF, original, updated, "--manifest", "manifest.json", cwd=self.dir)

    def visual(self, *args: str) -> tuple[int, dict]:
        result = run(VISUAL, *args, "--json", cwd=self.dir)
        return result.returncode, json.loads(result.stdout)

    def op(self, name: str, cell: str, page: str | None = None, **fields) -> dict:
        return {"op": name, "page": page or self.page, "cell": cell, **fields}


class PackShipsTheTools(unittest.TestCase):
    def test_scripts_and_references_are_installed_with_the_pack(self):
        for path in (EDITOR, DIFF, CHECK, VISUAL, EDITOR.parents[1] / "references" / "edit-operations.md",
                     VISUAL.parents[1] / "references" / "layout-modes.md", VISUAL.parents[1] / "references" / "visual-corrections.md",
                     VISUAL.parents[1] / "references" / "communication-matrix.md"):
            self.assertTrue(path.is_file(), f"{path.relative_to(ROOT).as_posix()} is not in this pack")

    def test_pack_diagrams_are_what_the_tests_read(self):
        for data, page in ((SKELETON, SKELETON_PAGE), (FIXTURE, FIXTURE_PAGE)):
            self.assertIn(f'<diagram id="{page}"'.encode(), data)
            self.assertIn(b"shape=mxgraph.aws4.", data)


class TargetedUpdate(Workspace):
    def test_label_and_geometry_update_changes_only_the_named_lines(self):
        self.manifest(app_a=["label", "geometry"])
        result = self.passed(self.op("set_label", "app_a", value="Orders API instance a"),
                             self.op("set_geometry", "app_a", x=96, y=90))
        cell = line_of(SKELETON, "app_a")
        self.assertEqual([cell, cell + 1], changed_lines(SKELETON, result))
        old, new = lines_of(SKELETON), lines_of(result)
        self.assertEqual(old[cell].replace(b'value="Amazon EC2 instance a"', b'value="Orders API instance a"'), new[cell])
        self.assertEqual(old[cell + 1].replace(b'x="126" y="80"', b'x="96" y="90"'), new[cell + 1])
        self.assertEqual({"x": "96", "y": "90", "width": "48", "height": "48", "as": "geometry"},
                         geometry_of(cells_of(result, self.page)["app_a"]))

    def test_dry_run_shows_the_change_and_writes_nothing(self):
        self.manifest(approve=False, app_a=["label"])
        status, report = self.edit(self.op("set_label", "app_a", value="Orders API instance a"), dry_run=True)
        self.assertEqual((0, "DRY_RUN"), (status, report["result"]))
        self.assertTrue(any("Orders API instance a" in line for line in report["text_diff"]))
        self.assertFalse(self.target.exists())
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_pack_diagrams_are_untouched(self):
        self.manifest(app_a=["label"])
        self.passed(self.op("set_label", "app_a", value="Orders API instance a"))
        self.assertEqual(SKELETON, SKELETON_PATH.read_bytes())
        self.assertEqual(FIXTURE, FIXTURE_PATH.read_bytes())


class ConnectorPreservation(Workspace):
    def test_moving_a_node_leaves_every_edge_byte_identical(self):
        """nat_b has an edge with waypoints and exit points to the internet gateway, and one from its instance."""
        self.manifest(nat_b=["geometry"])
        result = self.passed(self.op("set_geometry", "nat_b", x=66, y=100))
        edges = edges_of(SKELETON, self.page)
        self.assertEqual(8, len(edges))
        self.assertEqual(edges, edges_of(result, self.page))
        for edge in edges:
            self.assertEqual(block_of(SKELETON, edge), block_of(result, edge), f"{edge} changed")
        before, after = cells_of(SKELETON, self.page), cells_of(result, self.page)
        for edge in ("edge_nat_b_igw", "edge_app_b_nat_b"):
            self.assertEqual((before[edge].get("source"), before[edge].get("target")), (after[edge].get("source"), after[edge].get("target")))
            self.assertEqual([p.attrib for p in before[edge].iter("mxPoint")], [p.attrib for p in after[edge].iter("mxPoint")])
        self.assertEqual([{"x": "318", "y": "694"}, {"x": "318", "y": "431"}], [p.attrib for p in after["edge_nat_b_igw"].iter("mxPoint")])
        self.assertEqual([line_of(SKELETON, "nat_b") + 1], changed_lines(SKELETON, result))

    def test_an_edge_the_manifest_does_not_name_cannot_be_rerouted(self):
        self.manifest(nat_b=["geometry"])
        status, report = self.edit(self.op("set_geometry", "nat_b", x=66, y=100),
                                   self.op("set_waypoints", "edge_nat_b_igw", points=[[300, 700], [300, 440]]))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[aws-skeleton\] edge_nat_b_igw")
        self.assertFalse(self.target.exists())


class PagesAndLayers(Workspace):
    def test_an_edit_on_one_page_leaves_the_other_page_byte_identical(self):
        self.source = two_pages()
        self.put(self.source)
        self.manifest(page=FIXTURE_PAGE, **{"lambda": ["label"]})
        result = self.passed(self.op("set_label", "lambda", page=FIXTURE_PAGE, value="AWS Lambda: thumbnailer"))
        split = self.source.index(f'<diagram id="{FIXTURE_PAGE}"'.encode())
        self.assertEqual(self.source[:split], result[:split], "the page the edit did not name changed")
        self.assertEqual([line_of(self.source, "lambda")], changed_lines(self.source, result))
        self.assertEqual(2, len(list(ET.fromstring(result).iter("diagram"))))
        self.assertEqual("AWS Lambda: thumbnailer", cells_of(result, FIXTURE_PAGE)["lambda"].get("value"))

    def test_an_edit_that_strays_onto_another_page_is_withdrawn(self):
        self.source = two_pages()
        self.put(self.source)
        self.manifest(page=FIXTURE_PAGE, **{"lambda": ["label"]})
        status, report = self.edit(self.op("set_label", "lambda", page=FIXTURE_PAGE, value="AWS Lambda: thumbnailer"),
                                   self.op("set_label", "app_a", page=SKELETON_PAGE, value="Changed"))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertIn("UNEXPECTED", report["semantic_diff"])
        self.assertFalse(self.target.exists())

    def test_an_edit_leaves_an_extra_layer_byte_identical(self):
        self.source, self.page = with_layer(), FIXTURE_PAGE
        self.put(self.source)
        self.manifest(s3=["label"])
        result = self.passed(self.op("set_label", "s3", value="Amazon S3: uploads"))
        self.assertEqual([line_of(self.source, "s3")], changed_lines(self.source, result))
        for cell in ("layer_notes", "note_owner"):
            self.assertEqual(block_of(self.source, cell), block_of(result, cell))
        after = cells_of(result, self.page)
        self.assertEqual(("0", "layer_notes"), (after["layer_notes"].get("parent"), after["note_owner"].get("parent")))
        self.assertEqual("region", after["s3"].get("parent"))


class LocalizedReflow(Workspace):
    def test_a_reflow_changes_the_geometry_of_the_named_cells_only(self):
        self.manifest("REFLOW", app_a=["geometry"], app_b=["geometry"], edge_app_b_s3_endpoint=["waypoints"])
        result = self.passed(self.op("set_geometry", "app_a", x=96), self.op("set_geometry", "app_b", x=96),
                             self.op("set_waypoints", "edge_app_b_s3_endpoint", points=[[1014, 694], [1014, 570]]))
        waypoint = line_of(SKELETON, "edge_app_b_s3_endpoint") + 4
        self.assertIn(b'<mxPoint x="1014" y="566" />', lines_of(SKELETON)[waypoint])
        self.assertEqual([line_of(SKELETON, "app_a") + 1, line_of(SKELETON, "app_b") + 1, waypoint], changed_lines(SKELETON, result))
        before, after = cells_of(SKELETON, self.page), cells_of(result, self.page)
        self.assertEqual(list(before), list(after), "cells or their order changed")
        for cell_id, cell in before.items():
            self.assertEqual(cell.attrib, after[cell_id].attrib, f"{cell_id}: a label, style, parent or endpoint changed")
        self.assertEqual("96", geometry_of(after["app_a"])["x"])
        self.assertEqual("80", geometry_of(after["app_a"])["y"])

    def test_a_reflow_that_also_changes_a_label_is_withdrawn(self):
        self.manifest("REFLOW", app_a=["geometry"])
        status, report = self.edit(self.op("set_geometry", "app_a", x=96), self.op("set_label", "app_a", value="Orders API instance a"))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[aws-skeleton\] app_a: label changed")
        self.assertFalse(self.target.exists())
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_a_reflow_manifest_cannot_authorize_a_label(self):
        self.manifest("REFLOW", app_a=["geometry", "label"])
        status, report = self.edit(self.op("set_geometry", "app_a", x=96), self.op("set_label", "app_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse(self.target.exists())
        preflight = run(DIFF, "--preflight", "original.drawio", "--manifest", "manifest.json", cwd=self.dir)
        self.assertEqual(2, preflight.returncode, preflight.stdout + preflight.stderr)


class IconCorrection(Workspace):
    source = FIXTURE
    page = FIXTURE_PAGE

    def current_style(self, product: str, entry: str) -> str:
        """The whole palette style of a current icon, as this pack's check_drawio.py --find prints it."""
        found = run(CHECK, "--find", product, cwd=self.dir)
        self.assertEqual(found.returncode, 0, found.stdout + found.stderr)
        lines = found.stdout.splitlines()
        hits = [lines[n + 1].strip() for n, line in enumerate(lines) if line.startswith(f"- AWS current {entry} [")]
        self.assertEqual(1, len(hits), found.stdout)
        return hits[0]

    def test_a_legacy_icon_is_replaced_by_the_current_library_style_in_place(self):
        current = self.current_style("Lambda", "service: Lambda")
        self.assertIn("shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.lambda;", current)
        style = re.search(rb'id="lambda" value="AWS Lambda" style="([^"]*)"', FIXTURE).group(1)
        self.source = FIXTURE.replace(style, LEGACY_LAMBDA)
        self.assertEqual(1, FIXTURE.count(style))
        self.put(self.source)
        legacy = run(CHECK, "--strict", "original.drawio", cwd=self.dir)
        self.assertEqual(1, legacy.returncode, legacy.stdout + legacy.stderr)
        self.assertIn("legacy", legacy.stdout)

        self.manifest(**{"lambda": ["style"]})
        result = self.passed(self.op("set_style", "lambda", style=current))
        self.assertEqual([line_of(self.source, "lambda")], changed_lines(self.source, result))
        self.assertEqual(self.source.replace(LEGACY_LAMBDA, current.encode()), result)
        before, after = cells_of(self.source, self.page), cells_of(result, self.page)
        self.assertEqual(current, after["lambda"].get("style"))
        for attribute in ("id", "value", "parent", "vertex"):
            self.assertEqual(before["lambda"].get(attribute), after["lambda"].get(attribute))
        self.assertEqual(geometry_of(before["lambda"]), geometry_of(after["lambda"]))
        self.assertEqual(block_of(self.source, "edge_s3_lambda"), block_of(result, "edge_s3_lambda"))
        self.assertEqual("lambda", after["edge_s3_lambda"].get("target"))
        strict = run(CHECK, "--strict", "updated.drawio", cwd=self.dir)
        self.assertEqual(0, strict.returncode, strict.stdout + strict.stderr)

    def test_a_stretched_icon_is_corrected_by_its_geometry_alone(self):
        geometry = b'<mxGeometry x="312" y="80" width="48" height="48" as="geometry" />'
        self.assertEqual(1, FIXTURE.count(geometry))
        self.source = FIXTURE.replace(geometry, geometry.replace(b'height="48"', b'height="96"'))
        self.put(self.source)
        status, report = self.visual("original.drawio")
        self.assertEqual(1, status)
        self.assertIn(("lambda", "V-ICON-ASPECT", "error"), [(f["cell"], f["rule"], f["severity"]) for f in report["findings"]])

        self.manifest(**{"lambda": ["geometry"]})
        result = self.passed(self.op("set_geometry", "lambda", height=48))
        self.assertEqual(FIXTURE, result, "the corrected copy is not the pack's fixture again, byte for byte")
        status, report = self.visual("updated.drawio", "--baseline", "original.drawio")
        self.assertEqual((0, "PASS"), (status, report["result"]))
        self.assertEqual([], report["baseline"]["introduced"])
        self.assertIn(("lambda", "V-ICON-ASPECT"), [(f["cell"], f["rule"]) for f in report["baseline"]["resolved"]])
        self.assertEqual("not inspected (static check only)", report["render"])


class LayoutModeSelection(Workspace):
    def select(self, *args: str) -> dict:
        status, report = self.visual("--select-mode", *args)
        self.assertEqual(0, status)
        return report

    def chosen(self, *args: str) -> tuple[str, str, bool]:
        report = self.select(*args)
        return report["mode"], report["source"], report["changes_mode"]

    def test_default_for_a_new_diagram_is_standard(self):
        self.assertEqual(("STANDARD", "default", False), self.chosen())

    def test_audience_chooses_the_mode_of_a_new_diagram(self):
        self.assertEqual(("COMPACT", "audience", False), self.chosen("--audience", "executive overview for the steering committee"))
        self.assertEqual(("DETAILED", "audience", False), self.chosen("--audience", "network and security engineers"))

    def test_a_requested_mode_outranks_the_audience(self):
        self.assertEqual(("DETAILED", "requested", False), self.chosen("--requested", "DETAILED", "--audience", "executive overview"))

    def test_an_existing_diagram_keeps_the_mode_its_content_shows(self):
        self.assertEqual(("STANDARD", "inferred", False), self.chosen("original.drawio"))
        self.put(FIXTURE, "small.drawio")
        self.assertEqual(("COMPACT", "inferred", False), self.chosen("small.drawio"))
        self.assertEqual(("STANDARD", "inferred", False), self.chosen("original.drawio", "--audience", "executive overview"))

    def test_a_recorded_mode_outranks_content_and_audience(self):
        self.put(with_recorded_mode("DETAILED"), "recorded.drawio")
        report = self.select("recorded.drawio", "--audience", "executive overview")
        self.assertEqual(("DETAILED", "recorded"), (report["mode"], report["source"]))
        self.assertEqual(("DETAILED", "COMPACT", False), (report["recorded_mode"], report["inferred_mode"], report["changes_mode"]))

    def test_another_mode_for_an_existing_diagram_is_flagged_as_a_change_of_mode(self):
        self.assertEqual(("DETAILED", "requested", True), self.chosen("original.drawio", "--requested", "DETAILED"))
        self.assertEqual(("STANDARD", "requested", False), self.chosen("original.drawio", "--requested", "STANDARD"))
        self.put(with_recorded_mode("COMPACT"), "recorded.drawio")
        self.assertEqual(("STANDARD", "requested", True), self.chosen("recorded.drawio", "--requested", "STANDARD"))
        text = run(VISUAL, "--select-mode", "original.drawio", "--requested", "DETAILED", cwd=self.dir).stdout
        self.assertIn("changes_mode: true", text)

    def test_the_check_reports_the_mode_and_that_no_render_was_inspected(self):
        status, report = self.visual("original.drawio")
        self.assertEqual((0, "PASS", "STANDARD", "inferred"), (status, report["result"], report["mode"], report["mode_source"]))
        self.assertEqual(0, report["counts"]["errors"])
        self.assertEqual("not inspected (static check only)", report["render"])


class UnauthorizedRegeneration(Workspace):
    def test_a_regenerated_file_fails_the_semantic_diff_under_an_update_manifest(self):
        self.manifest(app_a=["label"])
        relabelled = SKELETON.replace(b'value="Amazon EC2 instance a"', b'value="Orders API instance a"')
        self.put(regenerate(relabelled), "updated.drawio")
        result = self.compare()
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: FAIL", result.stdout)
        self.assertIn("UNEXPECTED", result.stdout)
        self.assertRegex(result.stdout, r"its id changed")

    def test_the_same_change_made_in_place_passes(self):
        """The contrast: the one authorized label, with every other byte kept."""
        self.manifest(app_a=["label"])
        self.put(SKELETON.replace(b'value="Amazon EC2 instance a"', b'value="Orders API instance a"'), "updated.drawio")
        result = self.compare()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: PASS", result.stdout)

    def test_the_editor_refuses_an_unapproved_manifest(self):
        self.manifest(approve=False, app_a=["label"])
        status, report = self.edit(self.op("set_label", "app_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertTrue(report["reasons"])
        self.assertFalse(self.target.exists())
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_an_unapproved_edit_in_place_leaves_the_file_untouched(self):
        self.put(SKELETON, "diagram.drawio")
        self.manifest(approve=False, source="diagram.drawio", target="diagram.drawio", kept_copy="diagram.original.drawio", app_a=["label"])
        status, report = self.edit(self.op("set_label", "app_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertEqual(SKELETON, (self.dir / "diagram.drawio").read_bytes())
        self.assertFalse((self.dir / "diagram.original.drawio").exists())

    def test_a_rebuild_cannot_go_through_the_editor(self):
        self.manifest("REBUILD", approve=False, app_a=["label"])
        status, report = self.edit(self.op("set_label", "app_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse(self.target.exists())

    def test_a_manifest_changed_after_approval_is_refused(self):
        self.manifest(app_a=["label"])
        path = self.dir / "manifest.json"
        body = json.loads(path.read_text(encoding="utf-8"))
        body["target_cell_ids"].append({"page": self.page, "cell": "nat_a"})
        body["authorized_modifications"].append({"page": self.page, "cell": "nat_a", "properties": ["label"]})
        path.write_text(json.dumps(body, indent=2), encoding="utf-8")
        status, report = self.edit(self.op("set_label", "nat_a", value="Changed"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse(self.target.exists())


class SemanticDiffFailure(Workspace):
    def stray(self) -> tuple[int, dict]:
        return self.edit(self.op("set_label", "app_a", value="Orders API instance a"), self.op("set_label", "nat_a", value="NAT"))

    def test_an_edit_on_a_cell_the_manifest_does_not_name_exits_1_and_is_withdrawn(self):
        self.manifest(app_a=["label"])
        status, report = self.stray()
        self.assertEqual((1, "FAIL", False), (status, report["result"], report["written"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[aws-skeleton\] nat_a: label changed")
        self.assertFalse(self.target.exists(), "a result that failed the semantic diff was left in place")
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_a_withdrawn_edit_puts_an_earlier_target_back(self):
        self.manifest(app_a=["label"])
        earlier = self.passed(self.op("set_label", "app_a", value="Orders API instance a"))
        status, _ = self.stray()
        self.assertEqual(1, status)
        self.assertEqual(earlier, self.target.read_bytes())

    def test_a_withdrawn_edit_in_place_leaves_the_file_unchanged(self):
        self.put(SKELETON, "diagram.drawio")
        self.manifest(source="diagram.drawio", target="diagram.drawio", kept_copy="diagram.original.drawio", app_a=["label"])
        status, report = self.stray()
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertEqual(SKELETON, (self.dir / "diagram.drawio").read_bytes())
        self.assertFalse((self.dir / "diagram.original.drawio").exists())

    def test_the_corrected_edit_then_passes_from_the_original(self):
        self.manifest(app_a=["label"])
        self.assertEqual(1, self.stray()[0])
        result = self.passed(self.op("set_label", "app_a", value="Orders API instance a"))
        self.assertEqual([line_of(SKELETON, "app_a")], changed_lines(SKELETON, result))


class CommunicationMatrix(Workspace):
    def rows(self, name: str) -> dict[str, dict]:
        status, report = self.visual("--matrix", name)
        self.assertEqual(0, status)
        self.assertEqual("not inspected (static check only)", report["render"])
        return {row["edge"]: row for row in report["rows"]}

    def test_a_label_without_protocol_or_port_reads_not_stated(self):
        rows = self.rows("original.drawio")
        self.assertEqual(sorted(edges_of(SKELETON, self.page)), sorted(rows))
        self.assertEqual(("HTTPS", "not stated"), (rows["edge_users_igw"]["protocol"], rows["edge_users_igw"]["port"]))
        for edge in ("edge_nat_a_igw", "edge_app_a_nat_a", "edge_app_a_s3_endpoint", "edge_s3_endpoint_s3"):
            self.assertEqual(("not stated", "not stated"), (rows[edge]["protocol"], rows[edge]["port"]), edge)
        row = rows["edge_app_a_nat_a"]
        self.assertEqual(("Amazon EC2 instance a", "NAT gateway a", "->", "egress, same AZ"),
                         (row["source"], row["destination"], row["direction"], row["label"]))

    def test_nothing_is_inferred_from_the_services_at_either_end(self):
        """Amazon S3 to AWS Lambda: the label says what the flow is, and neither HTTPS nor 443 appears."""
        self.put(FIXTURE, "small.drawio")
        row = self.rows("small.drawio")["edge_s3_lambda"]
        self.assertEqual(("Amazon S3", "AWS Lambda", "event notification (async)"), (row["source"], row["destination"], row["label"]))
        self.assertEqual(("not stated", "not stated"), (row["protocol"], row["port"]))
        text = run(VISUAL, "--matrix", "small.drawio", cwd=self.dir).stdout
        self.assertIn("| aws-minimal | edge_s3_lambda | Amazon S3 | AWS Lambda | -> | event notification (async) | not stated | not stated |",
                      text)
        self.assertNotIn("443", text)

    def test_a_row_is_completed_by_correcting_the_label_under_the_manifest(self):
        self.manifest(edge_app_a_nat_a=["label"])
        result = self.passed(self.op("set_label", "edge_app_a_nat_a", value="egress, same AZ, HTTPS/443"))
        self.assertEqual([line_of(SKELETON, "edge_app_a_nat_a")], changed_lines(SKELETON, result))
        rows = self.rows("updated.drawio")
        self.assertEqual(("HTTPS", "443"), (rows["edge_app_a_nat_a"]["protocol"], rows["edge_app_a_nat_a"]["port"]))
        self.assertEqual(("not stated", "not stated"), (rows["edge_app_b_nat_b"]["protocol"], rows["edge_app_b_nat_b"]["port"]))


class Routing(unittest.TestCase):
    """The agent, the prompts and the pack's AWS skills send the work to the two provider-neutral skills by name."""

    XML, VISUAL_SKILL = "drawio-xml-authoring", "drawio-visual-quality-and-preservation"

    def read(self, *parts: str) -> str:
        return ROOT.joinpath(*parts).read_text(encoding="utf-8")

    def prompt(self, name: str) -> str:
        return self.read(".apm", "prompts", f"{name}.prompt.md")

    def test_agent_routes_to_the_editor_and_the_visual_skill(self):
        for path in sorted((ROOT / ".apm" / "agents").glob("*.agent.md")):
            text = path.read_text(encoding="utf-8")
            for needle in (self.XML, "aws-xml-authoring", "scripts/edit_drawio.py", self.VISUAL_SKILL, "--select-mode", "COMPACT",
                           "STANDARD", "DETAILED", "keeps its layout mode", "never a regeneration", "Never invent a protocol",
                           "`not stated`", "check_visual.py"):
                self.assertIn(needle, text, f"{path.name} does not say {needle!r}")

    def test_every_prompt_names_both_shared_skills_and_keeps_the_aws_one(self):
        prompts = sorted((ROOT / ".apm" / "prompts").glob("*.prompt.md"))
        self.assertEqual(8, len(prompts))
        for path in prompts:
            text = path.read_text(encoding="utf-8")
            for skill in (self.XML, "aws-xml-authoring", self.VISUAL_SKILL):
                self.assertIn(f"`{skill}`", text, f"{path.name} does not name {skill}")

    def test_create_prompts_choose_a_layout_mode_before_writing(self):
        for name in ("design-aws-diagram", "diagram-from-infrastructure-code", "model-aws-architecture-pattern"):
            text = self.prompt(name)
            self.assertIn("--select-mode", text, name)
            self.assertIn("layoutMode", text, name)
            self.assertLess(text.index("--select-mode"), text.index("`aws-xml-authoring`"), f"{name}: the mode is chosen after the XML")

    def test_prompts_on_an_existing_diagram_use_the_editor_and_keep_the_mode(self):
        for name in ("update-aws-diagram", "reflow-aws-diagram-layout"):
            text = self.prompt(name)
            for needle in ("edit_drawio.py", "keeps its layout mode", "--baseline"):
                self.assertIn(needle, text, f"{name} does not say {needle!r}")
        update = self.prompt("update-aws-diagram")
        for needle in ("--dry-run", "EDIT_NOT_APPLIED", "withdrawn", "set_style"):
            self.assertIn(needle, update)
        self.assertLess(update.index("--preflight"), update.index("edit_drawio.py"))
        repair = self.prompt("repair-aws-drawio-xml")
        for needle in ("edit_drawio.py", "set_id", "add_root_cells", "decode_page"):
            self.assertIn(needle, repair)

    def test_review_and_export_only_read(self):
        review = self.prompt("review-aws-diagram")
        for needle in ("check_visual.py", "--matrix", "`not stated`", "never inferred"):
            self.assertIn(needle, review)
        self.assertIn("never as a regeneration", self.prompt("export-drawio-diagram"))
        for name in ("review-aws-diagram", "export-drawio-diagram"):
            self.assertNotIn("edit_drawio.py", self.prompt(name), f"{name} is read-only and must not run the editor")

    def test_layout_skill_gives_every_mode_its_aws_values(self):
        text = self.read(".apm", "skills", "aws-layout-and-composition", "SKILL.md")
        section = text[text.index("## Layout modes"):text.index("## Edges and cost visibility")]
        for needle in ("| AWS icons on a page | up to 12 | up to 25 | up to 40 |", "| Icon size | 48x48 | 48x48 | 48x48 |",
                       "220 px horizontally and 160 px vertically", "12 or larger", "only where the meaning is not obvious",
                       "every flow", "always", "from eight flows", "`not stated`", self.VISUAL_SKILL):
            self.assertIn(needle, section, f"the layout modes section does not say {needle!r}")
        for kept in ("Give each service a 120 px slot: a 48x48 icon", "approximately 180 px horizontally and 120 px vertically",
                     "For 13 or more services, use approximately 220 px horizontally and 160 px vertically",
                     "Never run an automatic layout over an existing diagram."):
            self.assertIn(kept, text, "an existing layout rule was removed")

    def test_provider_skills_route_corrections_to_the_shared_skills(self):
        icons = self.read(".apm", "skills", "aws-icons-and-visual-language", "SKILL.md")
        self.assertIn(self.VISUAL_SKILL, icons)
        self.assertIn(self.XML, icons)
        xml = self.read(".apm", "skills", "aws-xml-authoring", "SKILL.md")
        self.assertIn(self.XML, xml)
        self.assertIn("scripts/edit_drawio.py", xml)

    def test_inventories_list_both_shared_skills(self):
        for parts in (("docs", "PROMPT_INVENTORY.md"), ("README.md",), ("compatibility", "capability-map.yml"),
                      ("tests", "capability-coverage.yml"), ("tests", "trigger-cases.yml"), ("docs", "DESIGN_DECISIONS.md")):
            text = self.read(*parts)
            for skill in (self.XML, "aws-xml-authoring", self.VISUAL_SKILL):
                self.assertIn(skill, text, f"{'/'.join(parts)} does not list {skill}")

    def test_trigger_cases_cover_mode_icon_and_matrix(self):
        text = self.read("tests", "trigger-cases.yml")
        for case in ("choose-layout-mode", "keep-layout-mode", "correct-icon-in-place", "communication-matrix"):
            self.assertIn(f"  - id: {case}\n", text.replace("\r\n", "\n"))


if __name__ == "__main__":
    unittest.main()
