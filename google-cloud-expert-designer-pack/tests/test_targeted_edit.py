"""Regression tests for targeted editing and visual quality in this pack. Offline: standard library only, no draw.io,
network or Google Cloud access.

They run the scripts this pack installs, from its own .apm/skills folders: the targeted editor of drawio-xml-authoring
(edit_drawio.py), the semantic diff and the checker of diagram-validation-and-evidence (diff_drawio.py, check_drawio.py)
and the visual checker of drawio-visual-quality-and-preservation (check_visual.py). Every test works on a temporary copy
of the pack's skeleton or of a fixture, written as bytes so that line endings stay as they are; no diagram of the pack is
modified. The cells are Google Cloud cells: organization, project, VPC network, region, subnet and zone frames, gcp3 icons
and their edges.

What is covered: a targeted label and geometry update that changes only the named lines; an authorized addition (a Cloud
Run service in the location-only region frame) that leaves every other cell, edge and byte as it was; connectors that
survive a moved node byte for byte; pages and layers that an edit does not name; a localized REFLOW; an icon correction
with a current gcp3 library style; layout mode selection; a regeneration and an unapproved manifest, both refused; an edit
outside the manifest, withdrawn; scripts that never write their inputs; and a communication matrix that says "not stated"
instead of inventing a protocol or a port.
"""
from __future__ import annotations

import hashlib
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
SHARED_VPC_PATH = ROOT / "tests" / "fixtures" / "shared-vpc.drawio"
STATED_PROTOCOL_PATH = ROOT / "tests" / "fixtures" / "stated-protocol.drawio"
SKELETON = SKELETON_PATH.read_bytes()
FIXTURE = FIXTURE_PATH.read_bytes()
SHARED_VPC = SHARED_VPC_PATH.read_bytes()
SKELETON_PAGE = "google-cloud-skeleton"
FIXTURE_PAGE = "google-cloud-minimal"
SHARED_VPC_PAGE = "google-cloud-shared-vpc"
PACK_DIAGRAMS = sorted(p for p in ROOT.rglob("*.drawio") if "dist" not in p.relative_to(ROOT).parts)
# A pre-2025 product icon of draw.io's "Google Cloud Platform" library (gcp2): legacy for new work.
LEGACY_RUN = (b"sketch=0;html=1;fillColor=#5184F3;strokeColor=none;verticalAlign=top;labelPosition=center;verticalLabelPosition=bottom;"
              b"align=center;spacingTop=-6;fontSize=11;fontStyle=1;fontColor=#999999;shape=mxgraph.gcp2.hexIcon;prIcon=cloud_run")
# The house style of a Cloud Run service icon: the gcp3 palette style with the house typography.
RUN_STYLE = ("sketch=0;html=1;verticalAlign=top;labelPosition=center;verticalLabelPosition=bottom;align=center;fontSize=10;fontStyle=0;"
             "fontColor=#000000;aspect=fixed;pointerEvents=1;shape=mxgraph.gcp3.cloudrun;fillColor=#4285f4;fontFamily=Helvetica;")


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


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def full_geometry(cell: ET.Element) -> list[dict[str, str]]:
    """Every attribute of the cell's geometry and of the points inside it, in document order."""
    geometry = cell.find("mxGeometry")
    return [] if geometry is None else [dict(element.attrib) for element in geometry.iter()]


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
                 target: str = "updated.drawio", kept_copy: str | None = None, additions: tuple[dict, ...] = (),
                 dependent: tuple[str, ...] = (), also_targets: tuple[str, ...] = (), **cells: list[str]) -> None:
        """A change manifest that authorizes the named properties of the named cells, approved unless told otherwise.

        additions are authorized additions (id, parent, kind); dependent are the permitted dependent classes; also_targets are
        cells inside the bounds of the change that have no authorized modification of their own."""
        page = page or self.page
        inventory = run(DIFF, "--inventory", source, cwd=self.dir)
        self.assertEqual(inventory.returncode, 0, inventory.stdout + inventory.stderr)
        diagram = {"path": source, "sha256": re.search(r"^sha256: ([0-9a-f]{64})$", inventory.stdout, re.M).group(1)}
        if kept_copy:
            diagram["original"] = {"kept_copy": kept_copy}
        body = {
            "schema_version": "1.0", "operation": operation, "source_diagram": diagram, "target_diagram": {"path": target},
            "target_pages": [{"id": page}],
            "target_cell_ids": [{"page": page, "cell": cell} for cell in (*cells, *also_targets)],
            "authorized_additions": [{"page": page, "purpose": "added by the test", **addition} for addition in additions],
            "authorized_deletions": [],
            "authorized_modifications": [{"page": page, "cell": cell, "properties": properties} for cell, properties in cells.items()],
            "permitted_dependent_changes": list(dependent), "approval_status": "PROPOSED",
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
                     DIFF.parents[1] / "references" / "change-manifest.md", CHECK.parent / "icon_catalog.json",
                     VISUAL.parents[1] / "references" / "layout-modes.md", VISUAL.parents[1] / "references" / "visual-corrections.md",
                     VISUAL.parents[1] / "references" / "communication-matrix.md"):
            self.assertTrue(path.is_file(), f"{path.relative_to(ROOT).as_posix()} is not in this pack")

    def test_the_scripts_under_test_are_this_packs_own_copies(self):
        for path in (EDITOR, DIFF, CHECK, VISUAL):
            self.assertEqual(ROOT / ".apm" / "skills", path.parents[2], path)
            self.assertEqual("google-cloud-expert-designer-pack", ROOT.name)

    def test_pack_diagrams_are_what_the_tests_read(self):
        for data, page in ((SKELETON, SKELETON_PAGE), (FIXTURE, FIXTURE_PAGE), (SHARED_VPC, SHARED_VPC_PAGE)):
            self.assertIn(f'<diagram id="{page}"'.encode(), data)
            self.assertIn(b"shape=mxgraph.gcp3.", data)
            self.assertNotIn(b"mxgraph.aws4.", data)
            self.assertNotIn(b"img/lib/azure2/", data)


class TargetedUpdate(Workspace):
    def test_label_and_geometry_update_changes_only_the_named_lines(self):
        self.manifest(vm_a=["label", "geometry"])
        result = self.passed(self.op("set_label", "vm_a", value="Orders API instance a"),
                             self.op("set_geometry", "vm_a", x=100, y=70))
        cell = line_of(SKELETON, "vm_a")
        self.assertEqual([cell, cell + 1], changed_lines(SKELETON, result))
        old, new = lines_of(SKELETON), lines_of(result)
        self.assertEqual(old[cell].replace(b'value="Compute Engine instance a"', b'value="Orders API instance a"'), new[cell])
        self.assertEqual(old[cell + 1].replace(b'x="110" y="60"', b'x="100" y="70"'), new[cell + 1])
        self.assertEqual({"x": "100", "y": "70", "width": "48", "height": "48", "as": "geometry"},
                         geometry_of(cells_of(result, self.page)["vm_a"]))

    def test_the_title_is_relabelled_without_losing_its_recorded_layout_mode(self):
        """The title is an object wrapper: its label changes, its layoutMode and its cell do not."""
        self.manifest(title=["label"])
        result = self.passed(self.op("set_label", "title", value="Orders platform: Google Cloud architecture"))
        line = [n for n, text in enumerate(lines_of(SKELETON)) if b'<object id="title"' in text]
        self.assertEqual(line, changed_lines(SKELETON, result))
        self.assertIn(b'<object id="title" label="Orders platform: Google Cloud architecture" layoutMode="STANDARD">', result)
        status, report = self.visual("--select-mode", "updated.drawio")
        self.assertEqual((0, "STANDARD", "recorded"), (status, report["mode"], report["source"]))

    def test_dry_run_shows_the_change_and_writes_nothing(self):
        self.manifest(approve=False, vm_a=["label"])
        status, report = self.edit(self.op("set_label", "vm_a", value="Orders API instance a"), dry_run=True)
        self.assertEqual((0, "DRY_RUN"), (status, report["result"]))
        self.assertTrue(any("Orders API instance a" in line for line in report["text_diff"]))
        self.assertFalse(self.target.exists())
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_pack_diagrams_are_untouched(self):
        self.manifest(vm_a=["label"])
        self.passed(self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual(SKELETON, SKELETON_PATH.read_bytes())
        self.assertEqual(FIXTURE, FIXTURE_PATH.read_bytes())
        self.assertEqual(SHARED_VPC, SHARED_VPC_PATH.read_bytes())


class AuthorizedAddition(Workspace):
    """An approved UPDATE that adds a Cloud Run service to the location-only region frame and relabels one instance."""

    ADDITION = {"id": "run_orders", "parent": "region_managed", "kind": "vertex"}
    XML = (f'<mxCell id="run_orders" value="Cloud Run service: orders" style="{RUN_STYLE}" vertex="1" parent="region_managed">\n'
           '  <mxGeometry x="110" y="100" width="48" height="47.75" as="geometry" />\n</mxCell>')

    def add(self) -> dict:
        return {"op": "add_cell", "page": self.page, "xml": self.XML, "after": "sql_main"}

    def updated(self) -> bytes:
        self.manifest(additions=(self.ADDITION,), vm_a=["label"])
        return self.passed(self.add(), self.op("set_label", "vm_a", value="Orders API instance a"))

    def test_every_other_cell_keeps_its_id_label_style_geometry_and_parent(self):
        result = self.updated()
        before, after = cells_of(SKELETON, self.page), cells_of(result, self.page)
        self.assertEqual([*before][: [*before].index("sql_main") + 1] + ["run_orders"] + [*before][[*before].index("sql_main") + 1:],
                         [*after], "cells other than the addition appeared, disappeared or changed their order")
        for cell_id, cell in before.items():
            expected = dict(cell.attrib)
            if cell_id == "vm_a":
                expected["value"] = "Orders API instance a"
            self.assertEqual(expected, dict(after[cell_id].attrib), f"{cell_id}: an id, label, style or parent changed")
            self.assertEqual(full_geometry(cell), full_geometry(after[cell_id]), f"{cell_id}: geometry changed")
        self.assertEqual(SKELETON.count(b'<object id="title" label="Workload name: Google Cloud architecture" layoutMode="STANDARD">'),
                         result.count(b'<object id="title" label="Workload name: Google Cloud architecture" layoutMode="STANDARD">'))

    def test_every_edge_keeps_its_endpoints_and_waypoints_byte_for_byte(self):
        result = self.updated()
        edges = edges_of(SKELETON, self.page)
        self.assertEqual(7, len(edges))
        self.assertEqual(edges, edges_of(result, self.page))
        before, after = cells_of(SKELETON, self.page), cells_of(result, self.page)
        for edge in edges:
            self.assertEqual(block_of(SKELETON, edge), block_of(result, edge), f"{edge} changed")
            self.assertEqual((before[edge].get("source"), before[edge].get("target")), (after[edge].get("source"), after[edge].get("target")))
            self.assertEqual([p.attrib for p in before[edge].iter("mxPoint")], [p.attrib for p in after[edge].iter("mxPoint")])

    def test_bytes_outside_the_two_edited_cells_are_unchanged(self):
        result = self.updated()
        added = re.search(rb'[ \t]*<mxCell id="run_orders".*?</mxCell>\r?\n', result, re.S)
        self.assertIsNotNone(added, "the added cell is not on lines of its own")
        without = result[:added.start()] + result[added.end():]
        self.assertEqual(SKELETON.replace(b'value="Compute Engine instance a"', b'value="Orders API instance a"'), without)
        self.assertEqual([line_of(SKELETON, "vm_a")], changed_lines(SKELETON, without))
        eol = b"\r\n" if b"\r\n" in SKELETON else b"\n"
        self.assertEqual(eol, added.group(0)[-len(eol):], "the added lines do not use the file's own line ending")
        self.assertEqual(result.count(b"\n"), result.count(eol), "line endings are mixed after the edit")

    def test_the_added_icon_is_a_current_core_icon_in_the_location_only_region(self):
        result = self.updated()
        after = cells_of(result, self.page)
        added = after["run_orders"]
        self.assertEqual(("Cloud Run service: orders", "region_managed", "1"), (added.get("value"), added.get("parent"), added.get("vertex")))
        self.assertEqual(RUN_STYLE, added.get("style"))
        self.assertEqual({"x": "110", "y": "100", "width": "48", "height": "47.75", "as": "geometry"}, geometry_of(added))
        self.assertEqual("project_workload", after["region_managed"].get("parent"), "the region frame is no longer outside the VPC network")
        strict = run(CHECK, "--strict", "updated.drawio", cwd=self.dir)
        self.assertEqual(0, strict.returncode, strict.stdout + strict.stderr)
        self.assertIn("icons Google Cloud: current 8", strict.stdout)
        status, report = self.visual("updated.drawio", "--baseline", "original.drawio")
        self.assertEqual((0, "PASS", []), (status, report["result"], report["baseline"]["introduced"]))
        self.assertEqual("STANDARD", report["mode"], "the diagram did not keep its layout mode")

    def test_the_semantic_diff_calls_both_changes_authorized(self):
        self.updated()
        result = self.compare()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: PASS", result.stdout)
        self.assertRegex(result.stdout, r"AUTHORIZED\s+\[google-cloud-skeleton\] run_orders")
        self.assertRegex(result.stdout, r"AUTHORIZED\s+\[google-cloud-skeleton\] vm_a: label changed")
        self.assertNotIn("UNEXPECTED", result.stdout)
        self.assertNotIn("DEPENDENT", result.stdout)

    def test_an_addition_the_manifest_does_not_name_is_withdrawn(self):
        self.manifest(vm_a=["label"])
        status, report = self.edit(self.add(), self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual((1, "FAIL", False), (status, report["result"], report["written"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[google-cloud-skeleton\] run_orders")
        self.assertFalse(self.target.exists())
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_an_authorized_addition_that_was_not_made_fails(self):
        self.manifest(additions=(self.ADDITION,), vm_a=["label"])
        status, report = self.edit(self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertFalse(self.target.exists())


class SemanticDiffClasses(Workspace):
    """diff_drawio.py on changes made by hand: AUTHORIZED, DEPENDENT and UNEXPECTED."""

    ADDITION = AuthorizedAddition.ADDITION
    GROWN = (b'<mxGeometry x="790" y="50" width="270" height="560" as="geometry" />', b'<mxGeometry x="790" y="50" width="270" height="600" as="geometry" />')

    def by_hand(self, grow: bool = False, stray: bool = False) -> None:
        """The skeleton with the Cloud Run service added by hand; optionally its region frame grown, optionally a stray label."""
        anchor = re.search(rb'([ \t]*)<mxCell id="aux_services"', SKELETON)
        indent = anchor.group(1)
        eol = b"\r\n" if b"\r\n" in SKELETON else b"\n"
        cell = eol.join(indent + line.encode() for line in AuthorizedAddition.XML.split("\n")) + eol
        data = SKELETON[:anchor.start()] + cell + SKELETON[anchor.start():]
        if grow:
            self.assertEqual(1, data.count(self.GROWN[0]))
            data = data.replace(*self.GROWN)
        if stray:
            data = data.replace(b'value="Secret Manager"', b'value="Secret Manager: api keys"')
        self.put(data, "updated.drawio")

    def test_an_authorized_addition_made_by_hand_passes(self):
        self.manifest(additions=(self.ADDITION,))
        self.by_hand()
        result = self.compare()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: PASS", result.stdout)
        self.assertRegex(result.stdout, r"AUTHORIZED\s+\[google-cloud-skeleton\] run_orders")
        self.assertNotIn("UNEXPECTED", result.stdout)

    def test_a_frame_that_grows_for_the_addition_is_dependent_when_the_manifest_permits_it(self):
        self.manifest(additions=(self.ADDITION,), dependent=("container_resize",), also_targets=("region_managed",))
        self.by_hand(grow=True)
        result = self.compare()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: PASS", result.stdout)
        self.assertRegex(result.stdout, r"DEPENDENT\s+\[google-cloud-skeleton\] region_managed")
        self.assertRegex(result.stdout, r"AUTHORIZED\s+\[google-cloud-skeleton\] run_orders")
        self.assertNotIn("UNEXPECTED", result.stdout)

    def test_the_same_growth_is_unexpected_when_the_manifest_does_not_permit_it(self):
        self.manifest(additions=(self.ADDITION,))
        self.by_hand(grow=True)
        result = self.compare()
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: FAIL", result.stdout)
        self.assertRegex(result.stdout, r"UNEXPECTED\s+\[google-cloud-skeleton\] region_managed")

    def test_a_change_made_by_hand_outside_the_manifest_fails_as_unexpected(self):
        self.manifest(additions=(self.ADDITION,))
        self.by_hand(stray=True)
        result = self.compare()
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: FAIL", result.stdout)
        self.assertRegex(result.stdout, r"UNEXPECTED\s+\[google-cloud-skeleton\] svc_secrets: label changed")
        self.assertRegex(result.stdout, r"AUTHORIZED\s+\[google-cloud-skeleton\] run_orders")

    def test_moving_the_vpc_network_into_a_region_by_hand_is_unexpected(self):
        """A parent is a property of its own: a label authorization does not cover a change of containment."""
        self.manifest(vpc_main=["label"])
        self.assertEqual(1, SKELETON.count(b'vertex="1" parent="vpc_main"'))
        data = re.sub(rb'(<mxCell id="vpc_main"[^>]*?parent=")project_workload(")', rb"\1region_managed\2", SKELETON)
        self.assertNotEqual(SKELETON, data)
        self.put(data, "updated.drawio")
        result = self.compare()
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"UNEXPECTED\s+\[google-cloud-skeleton\] vpc_main: parent changed")


class ConnectorPreservation(Workspace):
    def test_moving_a_node_leaves_every_edge_byte_identical(self):
        """nat_region is the target of two edges with waypoints and entry points, one from each instance."""
        self.manifest(nat_region=["geometry"])
        result = self.passed(self.op("set_geometry", "nat_region", x=430, y=250))
        edges = edges_of(SKELETON, self.page)
        self.assertEqual(7, len(edges))
        self.assertEqual(edges, edges_of(result, self.page))
        for edge in edges:
            self.assertEqual(block_of(SKELETON, edge), block_of(result, edge), f"{edge} changed")
        before, after = cells_of(SKELETON, self.page), cells_of(result, self.page)
        for edge in ("edge_vm_a_nat", "edge_vm_b_nat"):
            self.assertEqual((before[edge].get("source"), before[edge].get("target")), (after[edge].get("source"), after[edge].get("target")))
            self.assertEqual("nat_region", after[edge].get("target"))
            self.assertEqual([p.attrib for p in before[edge].iter("mxPoint")], [p.attrib for p in after[edge].iter("mxPoint")])
        self.assertEqual([{"x": "720", "y": "602"}, {"x": "720", "y": "524"}], [p.attrib for p in after["edge_vm_b_nat"].iter("mxPoint")])
        self.assertEqual([line_of(SKELETON, "nat_region") + 1], changed_lines(SKELETON, result))

    def test_an_edge_the_manifest_does_not_name_cannot_be_rerouted(self):
        self.manifest(nat_region=["geometry"])
        status, report = self.edit(self.op("set_geometry", "nat_region", x=430, y=250),
                                   self.op("set_waypoints", "edge_vm_b_nat", points=[[730, 602], [730, 534]]))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[google-cloud-skeleton\] edge_vm_b_nat")
        self.assertFalse(self.target.exists())

    def test_an_edge_cannot_be_re_pointed_without_authority_over_its_target(self):
        self.manifest(edge_vm_a_sql=["label"])
        status, report = self.edit(self.op("set_endpoints", "edge_vm_a_sql", target="nat_region"))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[google-cloud-skeleton\] edge_vm_a_sql")
        self.assertFalse(self.target.exists())


class PagesAndLayers(Workspace):
    def test_an_edit_on_one_page_leaves_the_other_page_byte_identical(self):
        self.source = two_pages()
        self.put(self.source)
        self.manifest(page=FIXTURE_PAGE, run=["label"])
        result = self.passed(self.op("set_label", "run", page=FIXTURE_PAGE, value="Cloud Run service: thumbnailer"))
        split = self.source.index(f'<diagram id="{FIXTURE_PAGE}"'.encode())
        self.assertEqual(self.source[:split], result[:split], "the page the edit did not name changed")
        self.assertEqual([line_of(self.source, "run")], changed_lines(self.source, result))
        diagrams = list(ET.fromstring(result).iter("diagram"))
        self.assertEqual([(SKELETON_PAGE, "Overview"), (FIXTURE_PAGE, "Page-1")], [(d.get("id"), d.get("name")) for d in diagrams])
        self.assertEqual("Cloud Run service: thumbnailer", cells_of(result, FIXTURE_PAGE)["run"].get("value"))

    def test_an_edit_on_the_first_page_leaves_the_second_page_byte_identical(self):
        self.source = two_pages()
        self.put(self.source)
        self.manifest(sql_main=["geometry"])
        result = self.passed(self.op("set_geometry", "sql_main", y=280))
        split = self.source.index(f'<diagram id="{FIXTURE_PAGE}"'.encode())
        self.assertEqual(self.source[split:], result[len(result) - (len(self.source) - split):], "the second page changed")
        self.assertEqual([line_of(self.source, "sql_main") + 1], changed_lines(self.source, result))

    def test_an_edit_that_strays_onto_another_page_is_withdrawn(self):
        self.source = two_pages()
        self.put(self.source)
        self.manifest(page=FIXTURE_PAGE, run=["label"])
        status, report = self.edit(self.op("set_label", "run", page=FIXTURE_PAGE, value="Cloud Run service: thumbnailer"),
                                   self.op("set_label", "vm_a", page=SKELETON_PAGE, value="Changed"))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertIn("UNEXPECTED", report["semantic_diff"])
        self.assertFalse(self.target.exists())

    def test_an_edit_leaves_an_extra_layer_byte_identical(self):
        self.source, self.page = with_layer(), FIXTURE_PAGE
        self.put(self.source)
        self.manifest(bucket=["label"])
        result = self.passed(self.op("set_label", "bucket", value="Cloud Storage bucket: uploads"))
        self.assertEqual([line_of(self.source, "bucket")], changed_lines(self.source, result))
        for cell in ("layer_notes", "note_owner"):
            self.assertEqual(block_of(self.source, cell), block_of(result, cell))
        after = cells_of(result, self.page)
        self.assertEqual(("0", "layer_notes"), (after["layer_notes"].get("parent"), after["note_owner"].get("parent")))
        self.assertEqual("region", after["bucket"].get("parent"))
        self.assertEqual([c for c in cells_of(self.source, self.page)], [c for c in after], "a cell or a layer moved")

    def test_a_cell_cannot_be_moved_to_another_layer_under_a_label_authorization(self):
        self.source, self.page = with_layer(), FIXTURE_PAGE
        self.put(self.source)
        self.manifest(note_owner=["label"])
        status, report = self.edit(self.op("set_parent", "note_owner", parent="1"))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[google-cloud-minimal\] note_owner: parent changed")
        self.assertFalse(self.target.exists())


class LocalizedReflow(Workspace):
    def test_a_reflow_changes_the_geometry_of_the_named_cells_only(self):
        self.manifest("REFLOW", vm_a=["geometry"], vm_b=["geometry"], edge_vm_a_nat=["waypoints"])
        result = self.passed(self.op("set_geometry", "vm_a", x=100), self.op("set_geometry", "vm_b", x=100),
                             self.op("set_waypoints", "edge_vm_a_nat", points=[[804, 440]]))
        waypoint = line_of(SKELETON, "edge_vm_a_nat") + 3
        self.assertIn(b'<mxPoint x="804" y="436" />', lines_of(SKELETON)[waypoint])
        self.assertEqual([line_of(SKELETON, "vm_a") + 1, line_of(SKELETON, "vm_b") + 1, waypoint], changed_lines(SKELETON, result))
        before, after = cells_of(SKELETON, self.page), cells_of(result, self.page)
        self.assertEqual(list(before), list(after), "cells or their order changed")
        for cell_id, cell in before.items():
            self.assertEqual(cell.attrib, after[cell_id].attrib, f"{cell_id}: a label, style, parent or endpoint changed")
        self.assertEqual("100", geometry_of(after["vm_a"])["x"])
        self.assertEqual("60", geometry_of(after["vm_a"])["y"])
        self.assertEqual(("zone_a", "zone_b"), (after["vm_a"].get("parent"), after["vm_b"].get("parent")))

    def test_a_reflow_that_also_changes_a_label_is_withdrawn(self):
        self.manifest("REFLOW", vm_a=["geometry"])
        status, report = self.edit(self.op("set_geometry", "vm_a", x=100), self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[google-cloud-skeleton\] vm_a: label changed")
        self.assertFalse(self.target.exists())
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_a_reflow_manifest_cannot_authorize_a_label(self):
        self.manifest("REFLOW", vm_a=["geometry", "label"])
        status, report = self.edit(self.op("set_geometry", "vm_a", x=100), self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse(self.target.exists())
        preflight = run(DIFF, "--preflight", "original.drawio", "--manifest", "manifest.json", cwd=self.dir)
        self.assertEqual(2, preflight.returncode, preflight.stdout + preflight.stderr)

    def test_a_reflow_manifest_cannot_authorize_a_change_of_parent(self):
        """A reflow moves frames; it never corrects or changes containment, such as a subnet's region."""
        self.manifest("REFLOW", subnet_app=["geometry", "parent"])
        status, report = self.edit(self.op("set_parent", "subnet_app", parent="zone_a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse(self.target.exists())


class IconCorrection(Workspace):
    source = FIXTURE
    page = FIXTURE_PAGE

    def current_style(self, product: str, entry: str) -> str:
        """The whole palette style of a current icon, as this pack's check_drawio.py --find prints it."""
        found = run(CHECK, "--find", product, cwd=self.dir)
        self.assertEqual(found.returncode, 0, found.stdout + found.stderr)
        lines = found.stdout.splitlines()
        hits = [lines[n + 1].strip() for n, line in enumerate(lines) if line.startswith(f"- Google Cloud current {entry} [")]
        self.assertEqual(1, len(hits), found.stdout)
        return hits[0]

    def test_a_legacy_icon_is_replaced_by_the_current_library_style_in_place(self):
        current = self.current_style("Cloud Run", "core: Cloud Run")
        self.assertIn("shape=mxgraph.gcp3.cloudrun;fillColor=#4285f4", current)
        style = re.search(rb'id="run" value="Cloud Run service" style="([^"]*)"', FIXTURE).group(1)
        self.source = FIXTURE.replace(style, LEGACY_RUN)
        self.assertEqual(1, FIXTURE.count(style))
        self.put(self.source)
        legacy = run(CHECK, "--strict", "original.drawio", cwd=self.dir)
        self.assertEqual(1, legacy.returncode, legacy.stdout + legacy.stderr)
        self.assertIn("legacy", legacy.stdout)

        self.manifest(run=["style"])
        result = self.passed(self.op("set_style", "run", style=current))
        self.assertEqual([line_of(self.source, "run")], changed_lines(self.source, result))
        self.assertEqual(self.source.replace(LEGACY_RUN, current.encode()), result)
        before, after = cells_of(self.source, self.page), cells_of(result, self.page)
        self.assertEqual(current, after["run"].get("style"))
        for attribute in ("id", "value", "parent", "vertex"):
            self.assertEqual(before["run"].get(attribute), after["run"].get(attribute))
        self.assertEqual(geometry_of(before["run"]), geometry_of(after["run"]))
        self.assertEqual(block_of(self.source, "edge_bucket_run"), block_of(result, "edge_bucket_run"))
        self.assertEqual("run", after["edge_bucket_run"].get("target"))
        strict = run(CHECK, "--strict", "updated.drawio", cwd=self.dir)
        self.assertEqual(0, strict.returncode, strict.stdout + strict.stderr)

    def test_a_legacy_icon_the_manifest_does_not_name_is_left_alone(self):
        """The bucket is relabelled; the pre-2025 icon beside it is a baseline finding and stays byte for byte."""
        style = re.search(rb'id="run" value="Cloud Run service" style="([^"]*)"', FIXTURE).group(1)
        self.source = FIXTURE.replace(style, LEGACY_RUN)
        self.put(self.source)
        self.manifest(bucket=["label"])
        result = self.passed(self.op("set_label", "bucket", value="Cloud Storage bucket: uploads"))
        self.assertEqual([line_of(self.source, "bucket")], changed_lines(self.source, result))
        self.assertEqual(block_of(self.source, "run"), block_of(result, "run"))
        self.assertIn(LEGACY_RUN, result)

    def test_a_stretched_icon_is_corrected_by_its_geometry_alone(self):
        geometry = b'<mxGeometry x="310" y="80" width="48" height="47.75" as="geometry" />'
        self.assertEqual(1, FIXTURE.count(geometry))
        self.source = FIXTURE.replace(geometry, geometry.replace(b'height="47.75"', b'height="96"'))
        self.put(self.source)
        status, report = self.visual("original.drawio")
        self.assertEqual(1, status)
        self.assertIn(("run", "V-ICON-ASPECT", "error"), [(f["cell"], f["rule"], f["severity"]) for f in report["findings"]])

        self.manifest(run=["geometry"])
        result = self.passed(self.op("set_geometry", "run", height=47.75))
        self.assertEqual(FIXTURE, result, "the corrected copy is not the pack's fixture again, byte for byte")
        status, report = self.visual("updated.drawio", "--baseline", "original.drawio")
        self.assertEqual((0, "PASS"), (status, report["result"]))
        self.assertEqual([], report["baseline"]["introduced"])
        self.assertIn(("run", "V-ICON-ASPECT"), [(f["cell"], f["rule"]) for f in report["baseline"]["resolved"]])
        self.assertEqual("not inspected (static check only)", report["render"])


class VisualQuality(Workspace):
    """check_visual.py on the pack's diagrams, on a non-square gcp3 icon forced square, and against a baseline."""

    source = SHARED_VPC
    page = SHARED_VPC_PAGE
    GKE = b'<mxGeometry x="160" y="50" width="43.56" height="48" as="geometry" />'

    def stretched(self) -> bytes:
        """The Shared VPC fixture with its GKE icon, 43.56x48 in the palette's proportions, forced to 48x48."""
        self.assertEqual(1, SHARED_VPC.count(self.GKE))
        return SHARED_VPC.replace(self.GKE, self.GKE.replace(b'width="43.56"', b'width="48"'))

    def test_pack_diagrams_have_no_error(self):
        for path in PACK_DIAGRAMS:
            with self.subTest(file=path.name):
                self.put(path.read_bytes(), "diagram.drawio")
                status, report = self.visual("diagram.drawio")
                self.assertEqual((0, "PASS", 0), (status, report["result"], report["counts"]["errors"]), report["findings"])
                self.assertEqual("not inspected (static check only)", report["render"])

    def test_pack_diagrams_have_no_finding_at_all_in_their_recorded_mode_or_standard(self):
        """Warnings count too: a shipped diagram is the example an agent copies. Each file is judged in the mode it records.
        minimal.drawio records none on purpose (the mode-selection tests need a diagram without one) and is drawn at the
        STANDARD house sizes, so it is judged as STANDARD, the default mode of a new diagram. stated-protocol.drawio is
        built from it and is judged the same way."""
        for path in PACK_DIAGRAMS:
            with self.subTest(file=path.name):
                self.put(path.read_bytes(), "diagram.drawio")
                mode = ("--mode", "STANDARD") if path.name in ("minimal.drawio", "stated-protocol.drawio") else ()
                status, report = self.visual("diagram.drawio", "--strict", *mode)
                found = [f"{f['cell']}: {f['rule']}: {f['message']}" for f in report["findings"]]
                self.assertEqual([], found, f"{path.name} in {report['mode']} mode ({report['mode_source']})")
                self.assertEqual((0, "PASS", {"errors": 0, "warnings": 0}), (status, report["result"], report["counts"]))

    def test_a_non_square_icon_forced_to_48_by_48_is_reported(self):
        self.put(self.stretched())
        status, report = self.visual("original.drawio")
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertEqual([("gke_cluster", "V-ICON-ASPECT", "error")], [(f["cell"], f["rule"], f["severity"]) for f in report["findings"]])
        text = run(VISUAL, "original.drawio", cwd=self.dir).stdout
        self.assertIn("V-ICON-ASPECT", text)
        self.assertIn("gke_cluster", text)

    def test_the_category_icon_for_compute_is_not_square_either(self):
        """34.95x48 is the Compute category at the house size; 48x48 distorts it."""
        style = RUN_STYLE.replace("mxgraph.gcp3.cloudrun;fillColor=#4285f4", "mxgraph.gcp3.compute;fillColor=#9aa0a6").encode()
        data = SHARED_VPC.replace(b'value="GKE cluster (regional)" style="' + RUN_STYLE.replace("cloudrun", "gke").encode(),
                                  b'value="Batch job (regional)" style="' + style)
        self.assertNotEqual(SHARED_VPC, data)
        self.put(data.replace(self.GKE, self.GKE.replace(b'width="43.56"', b'width="34.95"')), "proportional.drawio")
        self.put(data.replace(self.GKE, self.GKE.replace(b'width="43.56"', b'width="48"')), "square.drawio")
        self.assertEqual((0, []), (lambda s, r: (s, r["findings"]))(*self.visual("proportional.drawio", "--strict")))
        status, report = self.visual("square.drawio")
        self.assertEqual(1, status)
        self.assertEqual([("gke_cluster", "V-ICON-ASPECT")], [(f["cell"], f["rule"]) for f in report["findings"]])

    def test_a_baseline_reports_only_what_the_edit_introduced(self):
        """The original already has the stretched GKE icon; the update adds a second stretched icon of its own."""
        self.put(self.stretched())
        run_geometry = b'<mxGeometry x="160" y="50" width="48" height="47.75" as="geometry" />'
        self.assertEqual(1, SHARED_VPC.count(run_geometry))
        self.put(self.stretched().replace(run_geometry, run_geometry.replace(b'height="47.75"', b'height="96"')), "updated.drawio")
        status, report = self.visual("updated.drawio", "--baseline", "original.drawio")
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertEqual([("run_service", "V-ICON-ASPECT")], [(f["cell"], f["rule"]) for f in report["baseline"]["introduced"]])
        self.assertEqual([("gke_cluster", "V-ICON-ASPECT")], [(f["cell"], f["rule"]) for f in report["baseline"]["existing"]])

    def test_an_edit_that_introduces_nothing_passes_against_a_baseline_that_has_a_finding(self):
        self.put(self.stretched())
        self.put(self.stretched().replace(b'value="Cloud Run service"', b'value="Cloud Run service: web"'), "updated.drawio")
        status, report = self.visual("updated.drawio", "--baseline", "original.drawio")
        self.assertEqual((0, "PASS", []), (status, report["result"], report["baseline"]["introduced"]))
        self.assertEqual([("gke_cluster", "V-ICON-ASPECT")], [(f["cell"], f["rule"]) for f in report["baseline"]["existing"]])
        status, _ = self.visual("updated.drawio")
        self.assertEqual(1, status, "without the baseline the same file fails on the finding it already had")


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
        self.assertEqual(("COMPACT", "requested", False), self.chosen("--requested", "COMPACT"))

    def test_the_skeleton_keeps_the_mode_it_records(self):
        """Six nested frames read as DETAILED; the skeleton records STANDARD on its title, and that is what counts."""
        report = self.select("original.drawio")
        self.assertEqual(("STANDARD", "recorded", False), (report["mode"], report["source"], report["changes_mode"]))
        self.assertEqual(("STANDARD", "DETAILED"), (report["recorded_mode"], report["inferred_mode"]))
        self.assertEqual(("STANDARD", "recorded", False), self.chosen("original.drawio", "--audience", "executive overview"))

    def test_an_existing_diagram_without_a_recorded_mode_keeps_the_mode_its_content_shows(self):
        self.put(FIXTURE, "small.drawio")
        self.assertEqual(("COMPACT", "inferred", False), self.chosen("small.drawio"))
        self.assertEqual(("COMPACT", "inferred", False), self.chosen("small.drawio", "--audience", "network and security engineers"))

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
        self.assertEqual((0, "PASS", "STANDARD", "recorded"), (status, report["result"], report["mode"], report["mode_source"]))
        self.assertEqual(0, report["counts"]["errors"])
        self.assertEqual("not inspected (static check only)", report["render"])

    def test_the_icon_budget_of_each_mode(self):
        text = run(VISUAL, "--help", cwd=self.dir).stdout
        self.assertIn("COMPACT 12, STANDARD 25, DETAILED 40", text)


class UnauthorizedRegeneration(Workspace):
    def test_a_regenerated_file_fails_the_semantic_diff_under_an_update_manifest(self):
        self.manifest(vm_a=["label"])
        relabelled = SKELETON.replace(b'value="Compute Engine instance a"', b'value="Orders API instance a"')
        self.put(regenerate(relabelled), "updated.drawio")
        result = self.compare()
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: FAIL", result.stdout)
        self.assertIn("UNEXPECTED", result.stdout)
        self.assertRegex(result.stdout, r"its id changed")

    def test_the_same_change_made_in_place_passes(self):
        """The contrast: the one authorized label, with every other byte kept."""
        self.manifest(vm_a=["label"])
        self.put(SKELETON.replace(b'value="Compute Engine instance a"', b'value="Orders API instance a"'), "updated.drawio")
        result = self.compare()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: PASS", result.stdout)

    def test_the_editor_refuses_an_unapproved_manifest(self):
        self.manifest(approve=False, vm_a=["label"])
        status, report = self.edit(self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertTrue(report["reasons"])
        self.assertFalse(self.target.exists())
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_an_unapproved_edit_in_place_leaves_the_file_untouched(self):
        self.put(SKELETON, "diagram.drawio")
        self.manifest(approve=False, source="diagram.drawio", target="diagram.drawio", kept_copy="diagram.original.drawio", vm_a=["label"])
        status, report = self.edit(self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertEqual(SKELETON, (self.dir / "diagram.drawio").read_bytes())
        self.assertFalse((self.dir / "diagram.original.drawio").exists())

    def test_a_rebuild_cannot_go_through_the_editor(self):
        self.manifest("REBUILD", approve=False, vm_a=["label"])
        status, report = self.edit(self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse(self.target.exists())

    def test_a_manifest_changed_after_approval_is_refused(self):
        self.manifest(vm_a=["label"])
        path = self.dir / "manifest.json"
        body = json.loads(path.read_text(encoding="utf-8"))
        body["target_cell_ids"].append({"page": self.page, "cell": "nat_region"})
        body["authorized_modifications"].append({"page": self.page, "cell": "nat_region", "properties": ["label"]})
        path.write_text(json.dumps(body, indent=2), encoding="utf-8")
        status, report = self.edit(self.op("set_label", "nat_region", value="Changed"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse(self.target.exists())

    def test_a_manifest_written_for_another_version_of_the_file_is_refused(self):
        self.manifest(vm_a=["label"])
        self.put(SKELETON.replace(b'value="Secret Manager"', b'value="Secret Manager: api keys"'))
        status, report = self.edit(self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual((2, "EDIT_NOT_APPLIED"), (status, report["result"]))
        self.assertFalse(self.target.exists())


class SemanticDiffFailure(Workspace):
    def stray(self) -> tuple[int, dict]:
        return self.edit(self.op("set_label", "vm_a", value="Orders API instance a"), self.op("set_label", "nat_region", value="NAT"))

    def test_an_edit_on_a_cell_the_manifest_does_not_name_exits_1_and_is_withdrawn(self):
        self.manifest(vm_a=["label"])
        status, report = self.stray()
        self.assertEqual((1, "FAIL", False), (status, report["result"], report["written"]))
        self.assertRegex(report["semantic_diff"], r"UNEXPECTED\s+\[google-cloud-skeleton\] nat_region: label changed")
        self.assertFalse(self.target.exists(), "a result that failed the semantic diff was left in place")
        self.assertEqual(SKELETON, self.original.read_bytes())

    def test_a_withdrawn_edit_puts_an_earlier_target_back(self):
        self.manifest(vm_a=["label"])
        earlier = self.passed(self.op("set_label", "vm_a", value="Orders API instance a"))
        status, _ = self.stray()
        self.assertEqual(1, status)
        self.assertEqual(earlier, self.target.read_bytes())

    def test_a_withdrawn_edit_in_place_leaves_the_file_unchanged(self):
        self.put(SKELETON, "diagram.drawio")
        self.manifest(source="diagram.drawio", target="diagram.drawio", kept_copy="diagram.original.drawio", vm_a=["label"])
        status, report = self.stray()
        self.assertEqual((1, "FAIL"), (status, report["result"]))
        self.assertEqual(SKELETON, (self.dir / "diagram.drawio").read_bytes())
        self.assertFalse((self.dir / "diagram.original.drawio").exists())

    def test_the_corrected_edit_then_passes_from_the_original(self):
        self.manifest(vm_a=["label"])
        self.assertEqual(1, self.stray()[0])
        result = self.passed(self.op("set_label", "vm_a", value="Orders API instance a"))
        self.assertEqual([line_of(SKELETON, "vm_a")], changed_lines(SKELETON, result))


class ScriptsDoNotModifyTheirInputs(Workspace):
    """The checker, the semantic diff and the visual checker only read: every input has the same digest afterwards."""

    def digests(self) -> dict[str, str]:
        return {path.name: sha256(path) for path in sorted(self.dir.iterdir()) if path.is_file()}

    def test_the_semantic_diff_leaves_original_result_and_manifest_as_they_were(self):
        self.manifest(vm_a=["label"])
        self.put(SKELETON.replace(b'value="Compute Engine instance a"', b'value="Orders API instance a"'), "updated.drawio")
        before = self.digests()
        self.assertEqual({"manifest.json", "original.drawio", "updated.drawio"}, set(before))
        for args, expected in ((("--inventory", "original.drawio"), 0), (("--digest", "manifest.json"), 0),
                               (("--preflight", "original.drawio", "--manifest", "manifest.json"), 0),
                               (("original.drawio", "updated.drawio", "--manifest", "manifest.json"), 0)):
            result = run(DIFF, *args, cwd=self.dir)
            self.assertEqual(expected, result.returncode, f"{args}: {result.stdout}{result.stderr}")
            self.assertEqual(before, self.digests(), f"diff_drawio.py {' '.join(args)} wrote or changed a file")

    def test_a_failing_comparison_leaves_its_inputs_as_they_were(self):
        self.manifest(vm_a=["label"])
        self.put(SKELETON.replace(b'value="Secret Manager"', b'value="Secret Manager: api keys"'), "updated.drawio")
        before = self.digests()
        self.assertEqual(1, self.compare().returncode)
        self.assertEqual(before, self.digests())

    def test_the_checker_and_the_visual_checker_leave_the_diagram_as_it_was(self):
        self.put(SHARED_VPC, "shared.drawio")
        before = self.digests()
        for script, args in ((CHECK, ("--strict", "original.drawio")), (CHECK, ("--json", "shared.drawio")), (CHECK, ("--find", "Cloud SQL")),
                             (VISUAL, ("original.drawio",)), (VISUAL, ("original.drawio", "--baseline", "shared.drawio")),
                             (VISUAL, ("--select-mode", "original.drawio")), (VISUAL, ("--matrix", "original.drawio"))):
            result = run(script, *args, cwd=self.dir)
            self.assertIn(result.returncode, (0, 1), f"{script.name} {args}: {result.stdout}{result.stderr}")
            self.assertEqual(before, self.digests(), f"{script.name} {' '.join(args)} wrote or changed a file")

    def test_the_pack_files_have_the_digest_they_had_when_this_module_was_loaded(self):
        self.manifest(vm_a=["label"])
        self.passed(self.op("set_label", "vm_a", value="Orders API instance a"))
        self.visual("--matrix", "original.drawio")
        for path, data in ((SKELETON_PATH, SKELETON), (FIXTURE_PATH, FIXTURE), (SHARED_VPC_PATH, SHARED_VPC)):
            self.assertEqual(hashlib.sha256(data).hexdigest(), sha256(path), path.name)


class CommunicationMatrix(Workspace):
    def rows(self, name: str) -> dict[str, dict]:
        status, report = self.visual("--matrix", name)
        self.assertEqual(0, status)
        self.assertEqual("not inspected (static check only)", report["render"])
        return {row["edge"]: row for row in report["rows"]}

    def test_every_edge_is_listed_and_no_edge_of_the_skeleton_has_a_protocol_or_a_port(self):
        """The skeleton has no source, so it states no protocol and no port: every row says "not stated"."""
        rows = self.rows("original.drawio")
        self.assertEqual(sorted(edges_of(SKELETON, self.page)), sorted(rows))
        self.assertEqual(7, len(rows))
        self.assertEqual(("requests", "not stated", "not stated"),
                         (rows["edge_users_lb"]["label"], rows["edge_users_lb"]["protocol"], rows["edge_users_lb"]["port"]))
        self.assertEqual([], [edge for edge, row in rows.items() if row["protocol"] != "not stated"])
        self.assertEqual([], [edge for edge, row in rows.items() if row["port"] != "not stated"])
        self.assertNotIn(b"HTTPS", SKELETON.split(b"<diagram", 1)[1], "the skeleton draws a protocol no source states")
        row = rows["edge_vm_a_nat"]
        self.assertEqual(("Compute Engine instance a", "Cloud NAT (regional, on a Cloud Router)", "->", "egress, same region"),
                         (row["source"], row["destination"], row["direction"], row["label"]))

    def test_a_protocol_and_a_port_are_reported_where_the_label_states_them(self):
        """stated-protocol.drawio stands for a source that states HTTPS on port 443, and its edge label says so."""
        self.put(STATED_PROTOCOL_PATH.read_bytes(), "stated.drawio")
        rows = self.rows("stated.drawio")
        self.assertEqual(["edge_client_run"], sorted(rows))
        row = rows["edge_client_run"]
        self.assertEqual(("Web clients (outside Google Cloud)", "Cloud Run service", "->", "HTTPS 443", "HTTPS", "443"),
                         (row["source"], row["destination"], row["direction"], row["label"], row["protocol"], row["port"]))

    def test_nothing_is_inferred_from_the_products_at_either_end(self):
        """Compute Engine to Cloud SQL: the label says private services access, and no engine port appears."""
        rows = self.rows("original.drawio")
        for edge in ("edge_vm_a_sql", "edge_vm_b_sql"):
            self.assertEqual(("Cloud SQL (Google-managed network)", "private services access", "not stated", "not stated"),
                             (rows[edge]["destination"], rows[edge]["label"], rows[edge]["protocol"], rows[edge]["port"]), edge)
        text = run(VISUAL, "--matrix", "original.drawio", cwd=self.dir).stdout
        self.assertIn("| google-cloud-skeleton | edge_vm_a_sql | Compute Engine instance a | Cloud SQL (Google-managed network) | -> | "
                      "private services access | not stated | not stated |", text)
        for port in ("HTTPS", "443", "3306", "5432", "1433", "TLS", "TCP"):
            self.assertNotIn(port, text, f"{port} is not written on any edge of the skeleton")
        self.assertIn("nothing is derived from the services at either end", text)

    def test_an_asynchronous_trigger_and_cross_project_attachments_have_no_protocol_or_port(self):
        self.put(FIXTURE, "small.drawio")
        row = self.rows("small.drawio")["edge_bucket_run"]
        self.assertEqual(("Cloud Storage bucket", "Cloud Run service", "Eventarc trigger on object finalize (async)"),
                         (row["source"], row["destination"], row["label"]))
        self.assertEqual(("not stated", "not stated"), (row["protocol"], row["port"]))
        self.put(SHARED_VPC, "shared.drawio")
        rows = self.rows("shared.drawio")
        self.assertEqual(["edge_gke_subnet", "edge_run_subnet"], sorted(rows))
        for row in rows.values():
            self.assertEqual(("not stated", "not stated"), (row["protocol"], row["port"]), row["edge"])
        self.assertEqual("Attachment: network interfaces of the GKE nodes", rows["edge_gke_subnet"]["destination"])

    def test_a_row_is_completed_by_correcting_the_label_under_the_manifest(self):
        self.manifest(edge_vm_a_sql=["label"])
        result = self.passed(self.op("set_label", "edge_vm_a_sql", value="private services access, TCP/5432"))
        self.assertEqual([line_of(SKELETON, "edge_vm_a_sql")], changed_lines(SKELETON, result))
        rows = self.rows("updated.drawio")
        self.assertEqual(("TCP", "5432"), (rows["edge_vm_a_sql"]["protocol"], rows["edge_vm_a_sql"]["port"]))
        self.assertEqual(("not stated", "not stated"), (rows["edge_vm_b_sql"]["protocol"], rows["edge_vm_b_sql"]["port"]))

    def test_the_matrix_does_not_write_the_diagram(self):
        before = sha256(self.original)
        self.rows("original.drawio")
        self.assertEqual(before, sha256(self.original))
        self.assertEqual(["original.drawio"], sorted(path.name for path in self.dir.iterdir()))


class Routing(unittest.TestCase):
    """The agent, the prompts and the pack's Google Cloud skills send the work to the two provider-neutral skills by name."""

    XML, VISUAL_SKILL, GOOGLE_XML = "drawio-xml-authoring", "drawio-visual-quality-and-preservation", "google-cloud-xml-authoring"
    CREATE = ("design-google-cloud-diagram", "derive-google-cloud-diagram-from-infrastructure", "model-google-cloud-architecture-pattern")

    def read(self, *parts: str) -> str:
        return ROOT.joinpath(*parts).read_text(encoding="utf-8")

    def prompt(self, name: str) -> str:
        return self.read(".apm", "prompts", f"{name}.prompt.md")

    def test_agent_routes_to_the_editor_and_the_visual_skill(self):
        for path in sorted((ROOT / ".apm" / "agents").glob("*.agent.md")):
            text = path.read_text(encoding="utf-8")
            for needle in (self.XML, self.GOOGLE_XML, "scripts/edit_drawio.py", self.VISUAL_SKILL, "--select-mode", "COMPACT",
                           "STANDARD", "DETAILED", "keeps its layout mode", "never a regeneration", "Never invent a protocol",
                           "`not stated`", "check_visual.py", "Icons keep their size in every mode", "never scaled down"):
                self.assertIn(needle, text, f"{path.name} does not say {needle!r}")

    def test_every_prompt_names_both_shared_skills_and_keeps_the_google_cloud_one(self):
        prompts = sorted((ROOT / ".apm" / "prompts").glob("*.prompt.md"))
        self.assertEqual(8, len(prompts))
        for path in prompts:
            text = path.read_text(encoding="utf-8")
            for skill in (self.XML, self.GOOGLE_XML, self.VISUAL_SKILL):
                self.assertIn(f"`{skill}`", text, f"{path.name} does not name {skill}")

    def test_create_prompts_choose_a_layout_mode_before_writing(self):
        for name in self.CREATE:
            text = self.prompt(name)
            self.assertIn("--select-mode", text, name)
            self.assertIn("layoutMode", text, name)
            self.assertLess(text.index("--select-mode"), text.index(f"`{self.GOOGLE_XML}`"), f"{name}: the mode is chosen after the XML")
        design = self.prompt("design-google-cloud-diagram")
        self.assertIn('--select-mode --audience "<audience>"', design)
        self.assertIn("`--requested <MODE>` when the user named one", design)

    def test_prompts_on_an_existing_diagram_use_the_editor_and_keep_the_mode(self):
        for name in ("update-google-cloud-diagram", "reflow-google-cloud-diagram-layout"):
            text = self.prompt(name)
            for needle in ("edit_drawio.py", "keeps its layout mode", "--baseline"):
                self.assertIn(needle, text, f"{name} does not say {needle!r}")
        update = self.prompt("update-google-cloud-diagram")
        for needle in ("--dry-run", "EDIT_NOT_APPLIED", "withdrawn", "set_style", "a different mode is not part of an UPDATE"):
            self.assertIn(needle, update)
        self.assertLess(update.index("--preflight"), update.index("edit_drawio.py"))
        repair = self.prompt("repair-google-cloud-drawio-xml")
        for needle in ("edit_drawio.py", "set_id", "add_root_cells", "decode_page", "keeps the diagram's layout mode"):
            self.assertIn(needle, repair)

    def test_review_and_export_only_read(self):
        review = self.prompt("review-google-cloud-diagram")
        for needle in ("check_visual.py", "--matrix", "`not stated`", "never inferred from the products at either end"):
            self.assertIn(needle, review)
        self.assertIn("never as a regeneration", self.prompt("export-google-cloud-diagram"))
        for name in ("review-google-cloud-diagram", "export-google-cloud-diagram"):
            self.assertNotIn("edit_drawio.py", self.prompt(name), f"{name} is read-only and must not run the editor")

    def test_layout_skill_gives_every_mode_its_google_cloud_values(self):
        text = self.read(".apm", "skills", "google-cloud-layout-and-composition", "SKILL.md")
        section = text[text.index("## Layout modes"):text.index("## Edges and cost visibility")]
        for needle in ("| | COMPACT | STANDARD | DETAILED |", "| Google Cloud icons on a page | up to 12 | up to 25 | up to 40 |",
                       "| Icon size | 48 px on the longer side | the same | the same |",
                       "It never changes the icon size: icons are 48 px on the longer side in every mode.",
                       "220 px horizontally and 160 px vertically", "12 or larger", "only where the meaning is not obvious",
                       "every flow", "always", "from eight flows", "`not stated`", self.VISUAL_SKILL,
                       "STANDARD is the default for a new diagram. A mode the user names comes first, then the audience.",
                       "Do not shrink icons or fonts to fit", "An existing diagram keeps its mode.",
                       "Never infer a port from the products at either end."):
            self.assertIn(needle, section, f"the layout modes section does not say {needle!r}")
        table = [line for line in section.splitlines() if line.startswith("|")]
        self.assertEqual(["", "---", "Typical reader", "Google Cloud icons on a page", "Icon size", "Between slots", "Fonts", "Hierarchy shown",
                          "Edge labels", "Legend", "Communication matrix"], [line.split("|")[1].strip() for line in table])
        for line in table:
            self.assertEqual(5, line.count("|"), "a row of the mode table does not have one cell for each of the three modes")
        for kept in ("Give each product a 120 px slot: its icon, 48 px on the longer side", "approximately 180 px horizontally and 120 px vertically",
                     "For 13 or more products, use approximately 220 px horizontally and 160 px vertically",
                     "Never run an automatic layout over an existing diagram."):
            self.assertIn(kept, text, "a layout rule is missing")

    def test_the_mode_table_agrees_with_the_visual_checker(self):
        """The budgets the layout skill states are the budgets check_visual.py enforces, and its reference says the same."""
        text = run(VISUAL, "--help", cwd=ROOT).stdout
        self.assertIn("COMPACT 12, STANDARD 25, DETAILED 40", text)
        modes = self.read(".apm", "skills", "drawio-visual-quality-and-preservation", "references", "layout-modes.md")
        for mode in ("COMPACT", "STANDARD", "DETAILED"):
            self.assertIn(mode, modes)

    def test_provider_skills_route_corrections_to_the_shared_skills(self):
        icons = self.read(".apm", "skills", "google-cloud-icons-and-visual-language", "SKILL.md")
        self.assertIn(self.VISUAL_SKILL, icons)
        self.assertIn(self.XML, icons)
        xml = self.read(".apm", "skills", self.GOOGLE_XML, "SKILL.md")
        self.assertIn(self.XML, xml)
        self.assertIn("scripts/edit_drawio.py", xml)
        self.assertIn("Pages and layers the manifest does not name are kept exactly, with their order, names and IDs.", xml)

    def test_inventories_list_both_shared_skills(self):
        """The inventories kept beside the tests and in compatibility/. README and docs are checked by the pack validator."""
        for parts in (("compatibility", "capability-map.yml"), ("tests", "capability-coverage.yml"), ("tests", "trigger-cases.yml"),
                      ("tests", "skill-coverage.yml")):
            text = self.read(*parts)
            for skill in (self.XML, self.GOOGLE_XML, self.VISUAL_SKILL):
                self.assertIn(skill, text, f"{'/'.join(parts)} does not list {skill}")

    def test_trigger_cases_cover_mode_icon_and_matrix(self):
        text = self.read("tests", "trigger-cases.yml")
        for case in ("choose-layout-mode", "default-layout-mode", "keep-layout-mode", "correct-icon-in-place", "communication-matrix"):
            self.assertIn(f"  - id: {case}\n", text.replace("\r\n", "\n"))


if __name__ == "__main__":
    unittest.main()
