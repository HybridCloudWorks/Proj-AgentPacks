"""Guards for targeted editing, layout modes and visual corrections in this pack. Offline: standard library only, no
draw.io, network or Azure access.

The tests run this pack's own copies of three shared scripts, as a user of the installed pack would:

- drawio-xml-authoring/scripts/edit_drawio.py, the targeted editor;
- diagram-validation-and-evidence/scripts/diff_drawio.py, the semantic diff the editor runs;
- drawio-visual-quality-and-preservation/scripts/check_visual.py, the layout modes, visual check and matrix.

Every test works on a temporary copy of templates/azure-diagram-skeleton.drawio. The copy, never the template, is
extended with what the skeleton does not have: a legacy Azure icon, an edge with waypoints, an extra layer, and a second
page that holds a stretched Azure icon. Files are written as bytes, so the line endings of the checkout are kept.

What is proved, with Azure cells: an edit changes only the lines of the cells it names; connectors, pages and layers
keep their bytes; a REFLOW stays geometry-only; an icon is corrected in place; the layout mode is chosen in the
documented order; a regenerated file and an unapproved or strayed edit are refused; the communication matrix says
`not stated` instead of inventing a protocol or a port. The routing tests check that the agent, the prompts and the
layout skill send work to those scripts.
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
EDITOR = SKILLS / "drawio-xml-authoring" / "scripts" / "edit_drawio.py"
DIFF = SKILLS / "diagram-validation-and-evidence" / "scripts" / "diff_drawio.py"
CHECKER = SKILLS / "diagram-validation-and-evidence" / "scripts" / "check_drawio.py"
VISUAL = SKILLS / "drawio-visual-quality-and-preservation" / "scripts" / "check_visual.py"
SKELETON = ROOT / "templates" / "azure-diagram-skeleton.drawio"
FIXTURE = ROOT / "tests" / "fixtures" / "minimal.drawio"
RUNTIME, NETWORK = "azure-skeleton-runtime", "azure-skeleton-network"
PALETTE_PREFIX = "image;aspect=fixed;html=1;align=center;fontSize=12;image=img/lib/azure2/"
LEGACY_STYLE = ("verticalLabelPosition=bottom;html=1;verticalAlign=top;align=center;strokeColor=none;fillColor=#00BEF2;"
                "shape=mxgraph.azure.azure_website;fontFamily=Helvetica;")
EDGE_STYLE = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;fontSize=11;fontFamily=Helvetica;endArrow=block;endFill=1;"
# Added to the copy's first page: a legacy icon, an edge with waypoints from it, and a layer with one note.
RUNTIME_EXTRA = (
    f'        <mxCell id="app_legacy" value="Web app (legacy icon)" style="{LEGACY_STYLE}" vertex="1" parent="1">',
    '          <mxGeometry x="40" y="700" width="48" height="48" as="geometry" />',
    '        </mxCell>',
    f'        <mxCell id="edge_legacy_dns" value="Name resolution" style="{EDGE_STYLE}" edge="1" parent="1" source="app_legacy" '
    'target="dns_zone">',
    '          <mxGeometry relative="1" as="geometry">',
    '            <Array as="points">',
    '              <mxPoint x="64" y="680" />',
    '              <mxPoint x="140" y="680" />',
    '            </Array>',
    '          </mxGeometry>',
    '        </mxCell>',
    '        <mxCell id="layer_review" value="Review notes" parent="0" />',
    '        <mxCell id="note_review" value="Reviewed by the platform team" style="text;html=1;fontSize=11;fontFamily=Helvetica;" '
    'vertex="1" parent="layer_review">',
    '          <mxGeometry x="40" y="800" width="240" height="20" as="geometry" />',
    '        </mxCell>',
)
# Added to the copy as a second page. The firewall icon is 48 by 48, stretched: the palette's proportions are 71 by 60.
NETWORK_PAGE = (
    f'  <diagram id="{NETWORK}" name="Network view">',
    '    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" page="1" pageWidth="1169" pageHeight="827">',
    '      <root>',
    '        <mxCell id="0" />',
    '        <mxCell id="1" parent="0" />',
    f'        <mxCell id="net_firewall" value="Azure Firewall" style="{PALETTE_PREFIX}networking/Firewalls.svg;fontFamily=Helvetica;" '
    'vertex="1" parent="1">',
    '          <mxGeometry x="120" y="120" width="48" height="48" as="geometry" />',
    '        </mxCell>',
    f'        <mxCell id="net_gateway" value="VPN gateway" style="{PALETTE_PREFIX}networking/Virtual_Network_Gateways.svg;'
    'fontFamily=Helvetica;" vertex="1" parent="1">',
    '          <mxGeometry x="340" y="120" width="36.17" height="48" as="geometry" />',
    '        </mxCell>',
    f'        <mxCell id="edge_gateway_firewall" value="Forwarded traffic" style="{EDGE_STYLE}" edge="1" parent="1" '
    'source="net_gateway" target="net_firewall">',
    '          <mxGeometry relative="1" as="geometry" />',
    '        </mxCell>',
    '      </root>',
    '    </mxGraphModel>',
    '  </diagram>',
)
MODE_NOTE = ('<object id="layout_mode_note" label="Layout mode: DETAILED" layoutMode="DETAILED">'
             '<mxCell style="text;html=1;fontSize=11;fontFamily=Helvetica;" vertex="1" parent="1">'
             '<mxGeometry x="40" y="70" width="240" height="20" as="geometry" /></mxCell></object>')


def run(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(script), *args], capture_output=True, text=True, cwd=cwd, timeout=120)


def working_copy(skeleton: bytes) -> bytes:
    """The skeleton's bytes with the extra cells and the second page inserted, in the skeleton's own line ending."""
    newline = b"\r\n" if b"\r\n" in skeleton else b"\n"
    extra = b"".join(row.encode("utf-8") + newline for row in RUNTIME_EXTRA)
    page = b"".join(row.encode("utf-8") + newline for row in NETWORK_PAGE)
    root_end = skeleton.rindex(b"      </root>")
    data = skeleton[:root_end] + extra + skeleton[root_end:]
    file_end = data.rindex(b"</mxfile>")
    return data[:file_end] + page + data[file_end:]


def rows(data: bytes) -> list[bytes]:
    return data.splitlines(keepends=True)


def element_rows(data: bytes, cell: str) -> range:
    """The line numbers of the element that carries this cell id: an mxCell, or the object that wraps one."""
    lines = rows(data)
    marker = f' id="{cell}"'.encode("utf-8")
    start = next(i for i, row in enumerate(lines) if marker in row and row.lstrip().startswith((b"<mxCell", b"<object")))
    if lines[start].rstrip().endswith(b"/>"):
        return range(start, start + 1)
    closing = b"</" + lines[start].lstrip()[1:].split()[0] + b">"
    end = next(i for i in range(start, len(lines)) if lines[i].strip() == closing)
    return range(start, end + 1)


def element_bytes(data: bytes, cell: str) -> bytes:
    lines = rows(data)
    return b"".join(lines[i] for i in element_rows(data, cell))


def page_bytes(data: bytes, page: str) -> bytes:
    start = data.index(f'<diagram id="{page}"'.encode("utf-8"))
    return data[start:data.index(b"</diagram>", start)]


def changed_rows(original: bytes, updated: bytes) -> list[int]:
    """Line numbers that differ. Only for edits that add and remove no line."""
    before, after = rows(original), rows(updated)
    if len(before) != len(after):
        raise AssertionError(f"the edit changed the number of lines: {len(before)} became {len(after)}")
    return [i for i, (a, b) in enumerate(zip(before, after)) if a != b]


def cells(data: bytes, page: str) -> dict[str, ET.Element]:
    """{id: mxCell} for one page; a wrapped cell is listed under its wrapper's id."""
    diagram = next(d for d in ET.fromstring(data.decode("utf-8")).iter("diagram") if d.get("id") == page)
    found: dict[str, ET.Element] = {}
    for element in diagram.find("mxGraphModel").find("root"):
        cell = element if element.tag == "mxCell" else element.find("mxCell")
        if cell is not None:
            found[element.get("id")] = cell
    return found


def edge_ids(data: bytes) -> list[str]:
    return [cid for page in (RUNTIME, NETWORK) for cid, cell in cells(data, page).items() if cell.get("edge") == "1"]


def palette_style(path: str) -> str:
    """The current palette style for an azure2 path, from this pack's own catalog."""
    proc = run(CHECKER, "--find", path, "--json")
    entries = [e for e in json.loads(proc.stdout or "[]")
               if e.get("library") == "azure2" and e.get("name") == path and e.get("status") == "current"]
    if not entries:
        raise AssertionError(f"{path} is not a current palette entry: {proc.stdout}{proc.stderr}")
    return entries[0]["style"]


class Workspace(unittest.TestCase):
    """A scratch folder with original.drawio, the extended copy of the skeleton. The pack's own files stay as they are."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        pristine = {path: path.read_bytes() for path in (SKELETON, FIXTURE)}
        self.addCleanup(lambda: [self.assertEqual(data, path.read_bytes(), f"{path.name} was modified")
                                 for path, data in pristine.items()])
        self.original = working_copy(pristine[SKELETON])
        (self.dir / "original.drawio").write_bytes(self.original)
        inventory = run(DIFF, "--inventory", "original.drawio", cwd=self.dir)
        self.assertEqual(0, inventory.returncode, inventory.stdout + inventory.stderr)
        self.sha = re.search(r"^sha256: ([0-9a-f]{64})$", inventory.stdout, re.M).group(1)

    def manifest(self, modifications: dict[tuple[str, str], list[str]] | None = None, *, operation: str = "UPDATE",
                 approve: bool = True, pages: tuple[str, ...] = (RUNTIME,), additions: tuple[dict, ...] = (),
                 dependent: tuple[str, ...] = (), in_place: bool = False) -> None:
        """Write manifest.json. `modifications` maps (page, cell) to the properties that may change."""
        modifications = modifications or {}
        source: dict = {"path": "original.drawio", "sha256": self.sha}
        if in_place:
            source["original"] = {"kept_copy": "original.kept.drawio"}
        body = {
            "schema_version": "1.0", "operation": operation, "source_diagram": source,
            "target_diagram": {"path": "original.drawio" if in_place else "updated.drawio"},
            "target_pages": [{"id": page} for page in pages],
            "target_cell_ids": [{"page": page, "cell": cell} for page, cell in modifications],
            "authorized_additions": list(additions), "authorized_deletions": [],
            "authorized_modifications": [{"page": page, "cell": cell, "properties": properties}
                                         for (page, cell), properties in modifications.items()],
            "permitted_dependent_changes": list(dependent), "approval_status": "PROPOSED",
            "approval_reference": "approved in the test conversation, 2026-12-08",
        }
        path = self.dir / "manifest.json"
        path.write_bytes(json.dumps(body, indent=2).encode("utf-8"))
        if approve:
            digest = run(DIFF, "--digest", "manifest.json", cwd=self.dir)
            self.assertEqual(0, digest.returncode, digest.stdout + digest.stderr)
            body.update(approval_status="APPROVED", approved_by="repository owner", approved_at="2026-12-08T10:00:00Z",
                        manifest_sha256=digest.stdout.split()[-1])
            path.write_bytes(json.dumps(body, indent=2).encode("utf-8"))

    def edit(self, *edits: dict, flags: tuple[str, ...] = ()) -> subprocess.CompletedProcess:
        (self.dir / "edits.json").write_bytes(json.dumps({"edits": list(edits)}, indent=2).encode("utf-8"))
        return run(EDITOR, "--manifest", "manifest.json", "--edits", "edits.json", *flags, cwd=self.dir)

    def applied(self, *edits: dict) -> bytes:
        """Run the editor, require exit 0 and a passed semantic diff, and return the bytes it wrote."""
        result = self.edit(*edits)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: PASS", result.stdout)
        self.assertNotIn("UNEXPECTED", result.stdout)
        return (self.dir / "updated.drawio").read_bytes()

    def assert_not_written(self) -> None:
        self.assertFalse((self.dir / "updated.drawio").exists(), "a target was written")
        self.assertEqual(self.original, (self.dir / "original.drawio").read_bytes(), "the original was changed")

    def visual(self, *args: str) -> subprocess.CompletedProcess:
        return run(VISUAL, *args, cwd=self.dir)

    def select(self, *args: str) -> dict:
        result = self.visual("--select-mode", *args, "--json")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return json.loads(result.stdout)


class ScriptsShip(unittest.TestCase):
    def test_the_pack_carries_the_scripts_and_references_the_tests_use(self):
        for path in (EDITOR, DIFF, CHECKER, VISUAL,
                     SKILLS / "drawio-xml-authoring" / "references" / "edit-operations.md",
                     SKILLS / "drawio-visual-quality-and-preservation" / "references" / "layout-modes.md",
                     SKILLS / "azure-xml-authoring" / "references" / "azure-xml-checklist.md"):
            self.assertTrue(path.is_file(), path.relative_to(ROOT).as_posix())


class TargetedUpdate(Workspace):
    def test_label_and_geometry_change_only_the_named_lines(self):
        self.manifest({(RUNTIME, "pe_target"): ["label", "geometry"]})
        updated = self.applied(
            {"op": "set_label", "page": RUNTIME, "cell": "pe_target", "value": "Private endpoint: sql-orders"},
            {"op": "set_geometry", "page": RUNTIME, "cell": "pe_target", "x": 110, "y": 190})
        span = element_rows(self.original, "pe_target")
        self.assertEqual([span[0], span[1]], changed_rows(self.original, updated), "only the cell's tag and its geometry")
        cell = cells(updated, RUNTIME)["pe_target"]
        before = cells(self.original, RUNTIME)["pe_target"]
        self.assertEqual("Private endpoint: sql-orders", cell.get("value"))
        self.assertEqual({"x": "110", "y": "190", "width": "48", "height": "45.66", "as": "geometry"},
                         dict(cell.find("mxGeometry").attrib))
        self.assertEqual((before.get("style"), before.get("parent")), (cell.get("style"), cell.get("parent")))

    def test_dry_run_shows_the_change_and_writes_nothing(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]}, approve=False)
        result = self.edit({"op": "set_label", "page": RUNTIME, "cell": "pe_target", "value": "Private endpoint: sql-orders"},
                           flags=("--dry-run",))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Private endpoint: sql-orders", result.stdout)
        self.assertIn("DRY_RUN", result.stdout)
        self.assert_not_written()


class ConnectorPreservation(Workspace):
    def test_moving_nodes_leaves_every_edge_byte_identical(self):
        """pe_target carries two edges without waypoints; app_legacy carries one with two waypoints."""
        self.manifest({(RUNTIME, "pe_target"): ["geometry"], (RUNTIME, "app_legacy"): ["geometry"]})
        updated = self.applied(
            {"op": "set_geometry", "page": RUNTIME, "cell": "pe_target", "x": 60, "y": 240},
            {"op": "set_geometry", "page": RUNTIME, "cell": "app_legacy", "x": 80, "y": 760})
        edges = edge_ids(self.original)
        self.assertEqual(7, len(edges), edges)
        self.assertEqual(edges, edge_ids(updated))
        for edge in edges:
            with self.subTest(edge=edge):
                self.assertEqual(element_bytes(self.original, edge), element_bytes(updated, edge))
        before, after = cells(self.original, RUNTIME), cells(updated, RUNTIME)
        for edge in ("edge_workload_pe", "edge_pe_paas", "edge_legacy_dns"):
            with self.subTest(edge=edge):
                self.assertEqual((before[edge].get("source"), before[edge].get("target")),
                                 (after[edge].get("source"), after[edge].get("target")))
                self.assertEqual([p.attrib for p in before[edge].iter("mxPoint")], [p.attrib for p in after[edge].iter("mxPoint")])
        self.assertEqual([{"x": "64", "y": "680"}, {"x": "140", "y": "680"}],
                         [p.attrib for p in after["edge_legacy_dns"].iter("mxPoint")])
        self.assertEqual([element_rows(self.original, "pe_target")[1], element_rows(self.original, "app_legacy")[1]],
                         changed_rows(self.original, updated), "only the two geometry lines")


class PageAndLayerPreservation(Workspace):
    def test_editing_the_second_page_leaves_the_first_byte_identical(self):
        self.manifest({(NETWORK, "net_gateway"): ["label"]}, pages=(NETWORK,))
        updated = self.applied({"op": "set_label", "page": NETWORK, "cell": "net_gateway", "value": "VPN gateway (active-active)"})
        self.assertEqual(page_bytes(self.original, RUNTIME), page_bytes(updated, RUNTIME))
        self.assertEqual([element_rows(self.original, "net_gateway")[0]], changed_rows(self.original, updated))

    def test_editing_the_first_page_leaves_the_second_and_the_layer_byte_identical(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]})
        updated = self.applied({"op": "set_label", "page": RUNTIME, "cell": "pe_target", "value": "Private endpoint: sql-orders"})
        self.assertEqual(page_bytes(self.original, NETWORK), page_bytes(updated, NETWORK))
        for cell in ("layer_review", "note_review", "1", "0"):
            with self.subTest(cell=cell):
                self.assertEqual(element_bytes(self.original, cell), element_bytes(updated, cell))

    def test_editing_a_cell_on_the_extra_layer_keeps_the_layer_and_everything_else(self):
        self.manifest({(RUNTIME, "note_review"): ["label"]})
        updated = self.applied({"op": "set_label", "page": RUNTIME, "cell": "note_review", "value": "Reviewed 2026-12-08"})
        self.assertEqual([element_rows(self.original, "note_review")[0]], changed_rows(self.original, updated))
        after = cells(updated, RUNTIME)
        self.assertEqual("layer_review", after["note_review"].get("parent"))
        self.assertEqual(("0", "Review notes"), (after["layer_review"].get("parent"), after["layer_review"].get("value")))
        self.assertEqual(list(cells(self.original, RUNTIME)), list(after), "cell order, and so the layer order, is kept")

    def test_an_edit_on_a_page_the_manifest_does_not_name_is_withdrawn(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]})
        result = self.edit({"op": "set_label", "page": NETWORK, "cell": "net_gateway", "value": "VPN gateway (active-active)"})
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertRegex(result.stdout, rf"UNEXPECTED\s+\[{NETWORK}\] net_gateway: label changed")
        self.assert_not_written()


class LocalReflow(Workspace):
    def test_reflow_changes_geometry_and_waypoints_of_the_named_cells_only(self):
        self.manifest({(RUNTIME, "svc_workload"): ["geometry"], (RUNTIME, "app_legacy"): ["geometry"],
                       (RUNTIME, "edge_legacy_dns"): ["waypoints"]}, operation="REFLOW")
        updated = self.applied(
            {"op": "set_geometry", "page": RUNTIME, "cell": "svc_workload", "y": 220},
            {"op": "set_geometry", "page": RUNTIME, "cell": "app_legacy", "x": 40, "y": 720},
            {"op": "set_waypoints", "page": RUNTIME, "cell": "edge_legacy_dns", "points": [[64, 700], [140, 700]]})
        edge = element_rows(self.original, "edge_legacy_dns")
        allowed = {element_rows(self.original, "svc_workload")[1], element_rows(self.original, "app_legacy")[1], *edge[1:-1]}
        changed = changed_rows(self.original, updated)
        self.assertTrue(changed and set(changed) <= allowed, f"lines {changed} changed; only {sorted(allowed)} may")
        before, after = cells(self.original, RUNTIME), cells(updated, RUNTIME)
        self.assertEqual(list(before), list(after))
        for cid, cell in before.items():
            with self.subTest(cell=cid):
                self.assertEqual([cell.get(k) for k in ("value", "style", "parent", "source", "target")],
                                 [after[cid].get(k) for k in ("value", "style", "parent", "source", "target")])
        self.assertEqual([{"x": "64", "y": "700"}, {"x": "140", "y": "700"}],
                         [p.attrib for p in after["edge_legacy_dns"].iter("mxPoint")])
        self.assertEqual(page_bytes(self.original, NETWORK), page_bytes(updated, NETWORK))

    def test_reflow_manifest_that_authorizes_a_label_is_refused(self):
        self.manifest({(RUNTIME, "svc_workload"): ["geometry", "label"]}, operation="REFLOW")
        result = self.edit({"op": "set_geometry", "page": RUNTIME, "cell": "svc_workload", "y": 220})
        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("EDIT_NOT_APPLIED", result.stdout + result.stderr)
        self.assertIn("REFLOW cannot change label", result.stdout + result.stderr)
        self.assert_not_written()

    def test_reflow_that_also_changes_a_label_fails_and_is_withdrawn(self):
        self.manifest({(RUNTIME, "svc_workload"): ["geometry"]}, operation="REFLOW")
        result = self.edit({"op": "set_geometry", "page": RUNTIME, "cell": "svc_workload", "y": 220},
                           {"op": "set_label", "page": RUNTIME, "cell": "svc_workload", "value": "Orders API"})
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertRegex(result.stdout, rf"UNEXPECTED\s+\[{RUNTIME}\] svc_workload: label changed")
        self.assert_not_written()


class IconCorrection(Workspace):
    def test_legacy_icon_is_replaced_in_place_by_the_current_palette_style(self):
        style = palette_style("app_services/App_Services.svg") + "fontFamily=Helvetica;"
        self.assertTrue(style.startswith(PALETTE_PREFIX + "app_services/App_Services.svg;"), style)
        self.assertEqual(1, run(CHECKER, "--strict", "original.drawio", cwd=self.dir).returncode, "the copy starts with a legacy icon")
        self.manifest({(RUNTIME, "app_legacy"): ["style"]})
        updated = self.applied({"op": "set_style", "page": RUNTIME, "cell": "app_legacy", "style": style})
        self.assertEqual([element_rows(self.original, "app_legacy")[0]], changed_rows(self.original, updated), "one line: the cell's tag")
        before, after = cells(self.original, RUNTIME)["app_legacy"], cells(updated, RUNTIME)["app_legacy"]
        self.assertEqual(style, after.get("style"))
        self.assertNotIn("mxgraph.azure", after.get("style"))
        self.assertEqual((before.get("value"), before.get("parent")), (after.get("value"), after.get("parent")))
        self.assertEqual(before.find("mxGeometry").attrib, after.find("mxGeometry").attrib)
        self.assertEqual(element_bytes(self.original, "edge_legacy_dns"), element_bytes(updated, "edge_legacy_dns"))
        self.assertEqual(edge_ids(self.original), edge_ids(updated))
        # The correction removed the one error the checker had, and introduced no visual finding.
        strict = run(CHECKER, "--strict", "updated.drawio", cwd=self.dir)
        self.assertEqual(0, strict.returncode, strict.stdout + strict.stderr)
        visual = self.visual("updated.drawio", "--baseline", "original.drawio", "--json")
        self.assertEqual(0, visual.returncode, visual.stdout + visual.stderr)

    def test_stretched_icon_is_corrected_by_geometry_alone(self):
        def aspect_findings(name: str) -> list[str]:
            report = json.loads(self.visual(name, "--json").stdout)
            return [json.dumps(f) for f in report["findings"] if "V-ICON-ASPECT" in json.dumps(f)]

        stretched = aspect_findings("original.drawio")
        self.assertEqual(1, len(stretched), stretched)
        self.assertIn("net_firewall", stretched[0])
        self.manifest({(NETWORK, "net_firewall"): ["geometry"]}, pages=(NETWORK,))
        # 48 wide in the palette's 71 by 60 proportions is 40.56 high; y moves by half the difference to keep the centre.
        updated = self.applied({"op": "set_geometry", "page": NETWORK, "cell": "net_firewall", "y": 123.72, "height": 40.56})
        self.assertEqual([element_rows(self.original, "net_firewall")[1]], changed_rows(self.original, updated))
        before, after = cells(self.original, NETWORK)["net_firewall"], cells(updated, NETWORK)["net_firewall"]
        self.assertEqual((before.get("style"), before.get("value")), (after.get("style"), after.get("value")))
        self.assertEqual(element_bytes(self.original, "edge_gateway_firewall"), element_bytes(updated, "edge_gateway_firewall"))
        self.assertEqual([], aspect_findings("updated.drawio"))


class LayoutModeSelection(Workspace):
    def test_requested_mode_wins_for_a_new_diagram(self):
        chosen = self.select("--requested", "COMPACT", "--audience", "network engineers")
        self.assertEqual(("COMPACT", "requested", False), (chosen["mode"], chosen["source"], chosen["changes_mode"]))

    def test_audience_decides_for_a_new_diagram(self):
        self.assertEqual(("COMPACT", "audience"), tuple(self.select("--audience", "executive overview")[k] for k in ("mode", "source")))
        self.assertEqual(("DETAILED", "audience"), tuple(self.select("--audience", "network security engineer")[k]
                                                         for k in ("mode", "source")))

    def test_default_is_standard(self):
        chosen = self.select()
        self.assertEqual(("STANDARD", "default", False), (chosen["mode"], chosen["source"], chosen["changes_mode"]))

    def test_existing_diagram_keeps_the_mode_its_content_shows(self):
        chosen = self.select("original.drawio", "--audience", "executive overview")
        self.assertEqual(("STANDARD", "inferred", False), (chosen["mode"], chosen["source"], chosen["changes_mode"]))

    def test_another_mode_for_an_existing_diagram_is_flagged_as_a_change(self):
        chosen = self.select("original.drawio", "--requested", "DETAILED")
        self.assertEqual(("DETAILED", "requested", "STANDARD", True),
                         (chosen["mode"], chosen["source"], chosen["inferred_mode"], chosen["changes_mode"]))
        self.assertFalse(self.select("original.drawio", "--requested", "STANDARD")["changes_mode"])

    def test_recorded_mode_is_an_authorized_addition_and_then_outranks_the_content(self):
        addition = {"id": "layout_mode_note", "page": RUNTIME, "parent": "1", "kind": "vertex",
                    "purpose": "Record the layout mode the user chose"}
        self.manifest(additions=(addition,))
        updated = self.applied({"op": "add_cell", "page": RUNTIME, "xml": MODE_NOTE})
        self.assertTrue(updated.startswith(self.original[:self.original.index(b"      </root>")]), "everything before the addition is kept")
        recorded = self.select("updated.drawio", "--audience", "executive overview")
        self.assertEqual(("DETAILED", "recorded", "DETAILED", False),
                         (recorded["mode"], recorded["source"], recorded["recorded_mode"], recorded["changes_mode"]))
        self.assertTrue(self.select("updated.drawio", "--requested", "COMPACT")["changes_mode"])

    def test_mode_budgets_are_twelve_twenty_five_and_forty(self):
        """The copy's first page holds eight Azure icons; the Azure layout skill states the same budgets."""
        text = (SKILLS / "drawio-layout-and-composition" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("| Azure icons on a page | up to 12 | up to 25 | up to 40 |", text)
        for mode in ("COMPACT", "STANDARD", "DETAILED"):
            with self.subTest(mode=mode):
                report = self.visual("original.drawio", "--mode", mode, "--json").stdout
                self.assertNotIn("V-DENSITY", report)


class UnauthorizedRegeneration(Workspace):
    def regenerated(self) -> bytes:
        """What a generator does with a model of the diagram: the same drawing written again under generated cell IDs."""
        root = ET.fromstring(self.original.decode("utf-8"))
        for diagram in root.iter("diagram"):
            elements = [e for e in diagram.iter() if e.tag in ("mxCell", "object")]
            renamed = {e.get("id"): f"cell-{n}" for n, e in enumerate(elements) if e.get("id") not in (None, "0", "1")}
            for element in elements:
                for key in ("id", "parent", "source", "target"):
                    if element.get(key) in renamed:
                        element.set(key, renamed[element.get(key)])
        return ET.tostring(root, encoding="utf-8", xml_declaration=True)

    def test_regenerated_file_fails_the_semantic_diff_under_an_update_manifest(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]})
        (self.dir / "updated.drawio").write_bytes(self.regenerated())
        result = run(DIFF, "original.drawio", "updated.drawio", "--manifest", "manifest.json", cwd=self.dir)
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: FAIL", result.stdout)
        self.assertGreater(result.stdout.count("UNEXPECTED"), 10, "a regeneration touches most cells, none of them authorized")

    def test_editor_refuses_an_unapproved_manifest_and_leaves_the_file_untouched(self):
        for in_place in (False, True):
            with self.subTest(in_place=in_place):
                self.manifest({(RUNTIME, "pe_target"): ["label"]}, approve=False, in_place=in_place)
                result = self.edit({"op": "set_label", "page": RUNTIME, "cell": "pe_target", "value": "Private endpoint: sql-orders"})
                self.assertEqual(2, result.returncode, result.stdout + result.stderr)
                self.assertIn("EDIT_NOT_APPLIED", result.stdout + result.stderr)
                self.assertIn("PROPOSED", result.stdout + result.stderr)
                self.assert_not_written()
                self.assertFalse((self.dir / "original.kept.drawio").exists())

    def test_editor_refuses_a_rebuild_manifest(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]}, operation="REBUILD", approve=False)
        result = self.edit({"op": "set_label", "page": RUNTIME, "cell": "pe_target", "value": "Private endpoint: sql-orders"})
        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("EDIT_NOT_APPLIED", result.stdout + result.stderr)
        self.assert_not_written()

    def test_editor_refuses_a_manifest_written_for_another_version_of_the_file(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]})
        changed = self.original.replace(b"Reviewed by the platform team", b"Reviewed by somebody else")
        (self.dir / "original.drawio").write_bytes(changed)
        result = self.edit({"op": "set_label", "page": RUNTIME, "cell": "pe_target", "value": "Private endpoint: sql-orders"})
        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("EDIT_NOT_APPLIED", result.stdout + result.stderr)
        self.assertFalse((self.dir / "updated.drawio").exists())
        self.assertEqual(changed, (self.dir / "original.drawio").read_bytes())


class SemanticDiffFailure(Workspace):
    EDITS = ({"op": "set_label", "page": RUNTIME, "cell": "pe_target", "value": "Private endpoint: sql-orders"},
             {"op": "set_label", "page": RUNTIME, "cell": "paas_target", "value": "Azure SQL Database"})

    def test_edit_of_a_cell_the_manifest_does_not_name_exits_one_and_writes_no_target(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]})
        result = self.edit(*self.EDITS)
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertRegex(result.stdout, rf"UNEXPECTED\s+\[{RUNTIME}\] paas_target: label changed")
        self.assertIn("withdrawn", result.stdout)
        self.assert_not_written()

    def test_a_failed_edit_in_place_puts_the_file_back(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]}, in_place=True)
        result = self.edit(*self.EDITS)
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertIn("result: FAIL", result.stdout)
        self.assert_not_written()

    def test_the_corrected_edits_file_then_passes_from_the_original(self):
        self.manifest({(RUNTIME, "pe_target"): ["label"]})
        self.assertEqual(1, self.edit(*self.EDITS).returncode)
        updated = self.applied(self.EDITS[0])
        self.assertEqual([element_rows(self.original, "pe_target")[0]], changed_rows(self.original, updated))


class CommunicationMatrix(Workspace):
    def matrix(self, name: str) -> dict[str, dict]:
        result = self.visual("--matrix", name, "--json")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return {row["edge"]: row for row in json.loads(result.stdout)["rows"]}

    def test_protocol_and_port_are_not_stated_when_the_label_does_not_say(self):
        found = self.matrix("original.drawio")
        self.assertEqual(set(edge_ids(self.original)), set(found), "one row per edge, on both pages")
        # "Private Link" between a private endpoint and its PaaS target: nothing is inferred from the services.
        self.assertEqual(("Private Link", "not stated", "not stated"),
                         tuple(found["edge_pe_paas"][k] for k in ("label", "protocol", "port")))
        self.assertEqual(("not stated", "not stated"), tuple(found["edge_gateway_firewall"][k] for k in ("protocol", "port")))
        self.assertEqual(("HTTPS", "not stated"), tuple(found["edge_users_ingress"][k] for k in ("protocol", "port")))
        text = self.visual("--matrix", "original.drawio").stdout
        self.assertIn("nothing is derived from the services at either end", text)
        self.assertIn("render: not inspected", text)

    def test_a_row_is_completed_by_a_label_edit_when_a_source_states_the_port(self):
        self.manifest({(RUNTIME, "edge_pe_paas"): ["label"]})
        updated = self.applied({"op": "set_label", "page": RUNTIME, "cell": "edge_pe_paas", "value": "Private Link, TCP 1433"})
        self.assertEqual([element_rows(self.original, "edge_pe_paas")[0]], changed_rows(self.original, updated))
        found = self.matrix("updated.drawio")
        self.assertEqual(("TCP", "1433"), tuple(found["edge_pe_paas"][k] for k in ("protocol", "port")))
        self.assertEqual(("not stated", "not stated"), tuple(found["edge_dns_vnet_link"][k] for k in ("protocol", "port")))


class Routing(unittest.TestCase):
    """The agent, the prompts and the skills send the work to the scripts the tests above run."""

    def read(self, *parts: str) -> str:
        return ROOT.joinpath(*parts).read_text(encoding="utf-8")

    def prompt(self, name: str) -> str:
        return self.read(".apm", "prompts", name)

    def test_agent_selects_a_mode_keeps_it_and_corrects_in_place(self):
        text = self.read(".apm", "agents", "azure-expert-designer.agent.md")
        for needle in ("drawio-visual-quality-and-preservation", "--select-mode", "COMPACT", "STANDARD", "DETAILED",
                       "An existing diagram keeps its layout mode", "scripts/edit_drawio.py", "azure-xml-authoring",
                       "never a reason to regenerate", "Never invent a protocol, a port or a direction", "`not stated`"):
            self.assertIn(needle, text)

    def test_create_prompts_choose_the_mode_before_layout(self):
        for name in ("design-diagram-from-requirements.prompt.md", "derive-diagram-from-infrastructure.prompt.md",
                     "model-azure-architecture-pattern.prompt.md"):
            text = self.prompt(name)
            with self.subTest(prompt=name):
                self.assertIn("--select-mode", text)
                self.assertIn("azure-xml-authoring", text)
                self.assertLess(text.index("--select-mode"), text.index("with that mode's Azure values"))
                self.assertIn("scripts/check_visual.py <file> --mode <mode>", text)
                self.assertNotIn("edit_drawio.py", text, "a CREATE prompt never edits an existing diagram")

    def test_edit_prompts_name_the_editor_and_the_visual_baseline(self):
        for name in ("update-azure-diagram.prompt.md", "repair-azure-drawio-xml.prompt.md", "reflow-diagram-layout.prompt.md"):
            text = self.prompt(name)
            with self.subTest(prompt=name):
                self.assertIn("scripts/edit_drawio.py", text)
                self.assertIn("--dry-run", text)
                self.assertIn("--baseline <original>", text)
                self.assertIn("layout mode", text)
        self.assertIn("azure-xml-checklist.md", self.prompt("repair-azure-drawio-xml.prompt.md"))
        self.assertIn("`set_style`", self.prompt("update-azure-diagram.prompt.md"))

    def test_review_prompt_reads_the_mode_and_never_infers_a_port(self):
        text = self.prompt("review-azure-diagram.prompt.md")
        for needle in ("drawio-visual-quality-and-preservation", "--select-mode", "--matrix", "`not stated`",
                       "azure-xml-checklist.md", "xml-structure.md"):
            self.assertIn(needle, text)
        self.assertNotIn("edit_drawio.py", text, "a review never edits")

    def test_layout_skill_states_the_azure_values_for_each_mode(self):
        text = self.read(".apm", "skills", "drawio-layout-and-composition", "SKILL.md")
        self.assertIn("## Layout modes", text)
        section = text.split("## Layout modes", 1)[1].split("\n## ", 1)[0]
        for needle in ("| Azure icons on a page | up to 12 | up to 25 | up to 40 |",
                       "| Icon size | 48 px on the longest side, 24 px for scope icons | the same | the same |",
                       "about 220 px horizontally and 160 px vertically", "| Smallest font | 12 | 10 | 10 |",
                       "required from eight flows", "| always |", "`not stated`", "An existing diagram keeps its mode",
                       "never scaled down"):
            self.assertIn(needle, section)
        # The rules the skill had before the modes are still there.
        for kept in ("Leave approximately 180 px horizontally and 120 px vertically", "Keep 30 px inside real boundaries",
                     "Label every edge with what crosses it", "Never run an automatic layout over an existing diagram."):
            self.assertIn(kept, text)

    def test_azure_rules_are_cited_from_the_azure_xml_skill(self):
        stale = re.compile(r"drawio-xml-authoring[`'\"]?( XML checklist| checklist)|drawio-xml-authoring\W+references\W+xml-checklist")
        for path in sorted(ROOT.rglob("*")):
            rel = path.relative_to(ROOT)
            if (not path.is_file() or path.suffix not in (".md", ".yml", ".py") or "dist" in rel.parts
                    or path.name in ("DESIGN_DECISIONS.md", "test_targeted_edit.py")):
                continue  # the decision log may describe the layout it replaced
            with self.subTest(file=rel.as_posix()):
                self.assertIsNone(stale.search(path.read_text(encoding="utf-8", errors="replace")))

    def test_inventories_list_every_shipped_skill(self):
        shipped = sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md"))
        self.assertEqual(10, len(shipped), shipped)
        self.assertIn("ten focused Skills", self.read("README.md"))
        for rel in (("README.md",), ("docs", "PROMPT_INVENTORY.md"), ("tests", "capability-coverage.yml"),
                    ("compatibility", "capability-map.yml")):
            text = self.read(*rel)
            for skill in shipped:
                with self.subTest(file="/".join(rel), skill=skill):
                    self.assertIn(skill, text)

    def test_trigger_cases_cover_mode_icon_correction_and_matrix(self):
        text = self.read("tests", "trigger-cases.yml")
        for case in ("choose-layout-mode", "layout-mode-kept", "icon-corrected-in-place", "communication-matrix"):
            self.assertIn(f"- id: {case}\n", text.replace("\r\n", "\n"))


if __name__ == "__main__":
    unittest.main()
