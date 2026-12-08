"""Guards for the draw.io files and the icon guidance this pack ships. Offline: standard library only, no draw.io,
network or Google Cloud access.

Every .drawio file in the pack (the skeleton template and the test fixtures) must pass the pack's own checker in strict
mode, draw its boundaries as real containers in the house boundary styles of google-cloud-visual-rules.md, parent every
cell to a real boundary and never to a decorative frame, label every edge, attach edges to icons and never to boundaries,
and draw every Google Cloud icon with a current gcp3 name, the catalog's fillColor, the whole palette style and the
palette's proportions at the house size of 48 px on the longer side. A category icon's label names the product.

The catalog is the one installed with this pack (diagram-validation-and-evidence/scripts/icon_catalog.json), read
directly, so these tests do not depend on the checker agreeing with itself. The guards are then shown to fail: a legacy
gcp2 or gcp shape, an invented gcp3 name, a recoloured icon and an icon without its fillColor are each refused by
check_drawio.py --strict on a temporary copy, and a stretched icon by the proportion check of this module.
How the scopes nest (organization, folder, project, VPC network, region, subnet, zone) is in test_google_cloud_scopes.py.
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
SCRIPTS = SKILLS / "diagram-validation-and-evidence" / "scripts"
CHECKER = SCRIPTS / "check_drawio.py"
CATALOG = json.loads((SCRIPTS / "icon_catalog.json").read_text(encoding="utf-8"))
RULES = SKILLS / "google-cloud-icons-and-visual-language" / "references" / "google-cloud-visual-rules.md"
SKELETON = ROOT / "templates" / "google-cloud-diagram-skeleton.drawio"
FIXTURES = ROOT / "tests" / "fixtures"
DRAWIO = sorted(p for p in ROOT.rglob("*.drawio") if "dist" not in p.relative_to(ROOT).parts)

HOUSE_SIZE = 48.0
FILL = {"core": "#4285f4", "category": "#9aa0a6"}
# The only keys in which a pack icon may differ from the palette style: the house typography.
HOUSE_TYPOGRAPHY = {"fontFamily", "fontSize", "fontStyle"}
# google-cloud-visual-rules.md, "House boundary styles": stroke, fill, dashed and label size of each boundary.
BOUNDARIES = {
    "organization": {"strokeColor": "#5F6368", "fillColor": "none", "dashed": "0", "fontSize": "14"},
    "folder": {"strokeColor": "#5F6368", "fillColor": "none", "dashed": "1", "fontSize": "14"},
    "project": {"strokeColor": "#1A73E8", "fillColor": "none", "dashed": "0", "fontSize": "14"},
    "vpc": {"strokeColor": "#188038", "fillColor": "none", "dashed": "0", "fontSize": "14"},
    "region": {"strokeColor": "#5F6368", "fillColor": "#F8F9FA", "dashed": "1", "fontSize": "12"},
    "subnet": {"strokeColor": "#188038", "fillColor": "#E6F4EA", "dashed": "0", "fontSize": "12"},
    "zone": {"strokeColor": "#9AA0A6", "fillColor": "#FFFFFF", "dashed": "1", "fontSize": "12"},
}
PREFIXES = {"Organization": "organization", "Folder": "folder", "Project": "project", "VPC network": "vpc", "Region": "region",
            "Subnet": "subnet", "Zone": "zone"}
FRAME_LABEL = re.compile(r"^(Organization|Folder|Project|VPC network|Region|Subnet|Zone)\b")
CONTAINER_KEYS = {"rounded": "0", "container": "1", "collapsible": "0", "recursiveResize": "0", "verticalAlign": "top", "align": "left",
                  "fontFamily": "Helvetica", "fontStyle": "1"}


def style_of(cell: ET.Element) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in (cell.get("style") or "").split(";"):
        if part:
            key, _, value = part.partition("=")
            out[key] = value
    return out


def text_of(label: str | None) -> str:
    """A label as a reader sees it: markup removed, spaces collapsed."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label or "")).strip()


def cells_in(model: ET.Element) -> dict[str, ET.Element]:
    """The cells of one page by ID. A cell wrapped in an object takes the wrapper's ID and label."""
    cells: dict[str, ET.Element] = {}
    root = model.find("root")
    for child in list(root) if root is not None else []:
        cell = child if child.tag == "mxCell" else child.find("mxCell")
        if cell is None:
            continue
        if child is not cell:
            cell.set("id", child.get("id") or "")
            cell.set("value", child.get("label") or "")
        cells[cell.get("id")] = cell
    return cells


def pages(path: Path):
    for diagram in ET.parse(path).getroot().iter("diagram"):
        model = diagram.find("mxGraphModel")
        if model is not None:
            yield diagram.get("id"), cells_in(model)


def frame_kind(cell: ET.Element) -> str | None:
    """The scope a frame's label names, or None for a cell that is not a labelled boundary."""
    if cell.get("vertex") != "1" or "shape" in style_of(cell):
        return None
    match = FRAME_LABEL.match(text_of(cell.get("value")))
    return PREFIXES[match.group(1)] if match else None


def style_kind(cell: ET.Element) -> str | None:
    """The scope a cell's style draws, or None when the style is not one of the house boundary styles."""
    style = style_of(cell)
    if style.get("container") != "1":
        return None
    for kind, expected in BOUNDARIES.items():
        if all(style.get(key) == value for key, value in expected.items() if key != "fontSize"):
            return kind
    return None


def gcp_name(cell: ET.Element) -> str | None:
    """The name of a Google Cloud library shape of any generation, for example 'mxgraph.gcp3.cloudrun', or None."""
    style = style_of(cell)
    shape = style.get("shape", "")
    if shape.startswith("mxgraph.gcp"):
        return shape
    image = style.get("image", "")
    return image if "/gcp" in image or "google" in image.lower() else None


def palette(name: str) -> dict | None:
    """The catalog entry of a gcp3 name: kind, status, title, palette size and whole palette style."""
    for entry in CATALOG["gcp3"]["entries"]:
        if entry[0] == name:
            keys = style_of(ET.Element("mxCell", style=CATALOG["prefixes"][entry[7]] + entry[8]))
            return {"kind": entry[1], "status": entry[2], "title": entry[3], "width": entry[5], "height": entry[6], "style": keys}
    return None


def icon_findings(cell: ET.Element) -> list[str]:
    """What is wrong with one Google Cloud icon cell, as short rule names. An empty list is a correct icon."""
    name = gcp_name(cell)
    if name is None:
        return []
    if not name.startswith("mxgraph.gcp3."):
        return ["legacy-library"]
    entry = palette(name.removeprefix("mxgraph.gcp3."))
    if entry is None:
        return ["unknown-name"]
    found = []
    if entry["status"] != "current":
        found.append("not-current")
    style = style_of(cell)
    if style.get("fillColor") != FILL[entry["kind"]] or style.get("fillColor") != entry["style"].get("fillColor"):
        found.append("fill-colour")
    differing = {key for key, value in entry["style"].items() if style.get(key) != value}
    if differing - HOUSE_TYPOGRAPHY - {"fillColor"} or set(style) - set(entry["style"]) - HOUSE_TYPOGRAPHY:
        found.append("palette-style")
    geometry = cell.find("mxGeometry")
    width, height = float(geometry.get("width")), float(geometry.get("height"))
    if abs(width / height - entry["width"] / entry["height"]) > 0.002:
        found.append("proportions")
    if abs(max(width, height) - HOUSE_SIZE) > 0.01:
        found.append("house-size")
    label = text_of(cell.get("value"))
    if not label:
        found.append("no-label")
    elif entry["kind"] == "category" and re.sub(r"\W+", "", label).lower() == re.sub(r"\W+", "", entry["title"]).lower():
        found.append("category-label-names-no-product")
    return found


def strict(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(CHECKER), "--strict", str(path)], capture_output=True, text=True, timeout=120)


class DrawioAssetTests(unittest.TestCase):
    def test_pack_ships_the_skeleton_and_the_fixtures(self):
        self.assertEqual(["google-cloud-diagram-skeleton.drawio", "minimal.drawio", "resource-hierarchy.drawio", "shared-vpc.drawio", "stated-protocol.drawio"],
                         sorted(path.name for path in DRAWIO))
        self.assertTrue(SKELETON.is_file())

    def test_strict_checker_passes(self):
        self.assertTrue(CHECKER.is_file(), CHECKER)
        for path in DRAWIO:
            with self.subTest(file=path.name):
                proc = strict(path)
                self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
                self.assertIn("result: PASS", proc.stdout)
                self.assertRegex(proc.stdout, r"icons Google Cloud: current \d+\n")
                self.assertNotRegex(proc.stdout, r"icons (AWS|Azure)")

    def test_files_are_uncompressed_single_documents_with_semantic_ids(self):
        for path in DRAWIO:
            root = ET.parse(path).getroot()
            with self.subTest(file=path.name):
                self.assertEqual(("mxfile", "false"), (root.tag, root.get("compressed")))
                for diagram in root.iter("diagram"):
                    self.assertIsNotNone(diagram.find("mxGraphModel"), "the page is stored compressed")
                for _, cells in pages(path):
                    self.assertEqual(("0", "1"), tuple(list(cells)[:2]))
                    generated = [cid for cid in cells if cid not in ("0", "1") and not re.fullmatch(r"[a-z][a-z0-9_]*", cid)]
                    self.assertEqual([], generated, "cell IDs are not readable semantic names")

    def test_boundaries_use_the_house_styles(self):
        """A labelled boundary carries the style of its scope, and a cell in a boundary style carries that scope's label."""
        seen = set()
        for path in DRAWIO:
            for page, cells in pages(path):
                for cid, cell in cells.items():
                    labelled, drawn = frame_kind(cell), style_kind(cell)
                    if labelled is None and drawn is None:
                        continue
                    with self.subTest(file=path.name, page=page, cell=cid):
                        self.assertEqual(labelled, drawn, f"label says {labelled}, style draws {drawn}: {cell.get('value')!r}")
                        style = style_of(cell)
                        for key, value in {**CONTAINER_KEYS, **BOUNDARIES[labelled]}.items():
                            self.assertEqual(value, style.get(key), f"{key} of the {labelled} frame")
                        seen.add(labelled)
        self.assertEqual(set(BOUNDARIES), seen, "the pack's diagrams do not show every boundary once")

    def test_boundary_labels_name_the_scope_as_the_visual_rules_write_it(self):
        """google-cloud-visual-rules.md gives each boundary the label `<Scope>: <name>`, for example `Zone: <name>`."""
        for path in DRAWIO:
            for page, cells in pages(path):
                for cid, cell in cells.items():
                    kind = frame_kind(cell) or style_kind(cell)
                    if kind is None:
                        continue
                    prefix = next(text for text, value in PREFIXES.items() if value == kind)
                    with self.subTest(file=path.name, page=page, cell=cid):
                        self.assertRegex(text_of(cell.get("value")), rf"^{prefix}: \S", f"a {kind} frame is labelled `{prefix}: <name>`")

    def test_skeleton_shows_every_boundary_it_documents_and_one_decorative_frame(self):
        (_, cells), = pages(SKELETON)
        kinds = {cid: frame_kind(cell) for cid, cell in cells.items() if frame_kind(cell)}
        self.assertEqual({"org_main": "organization", "project_workload": "project", "vpc_main": "vpc", "region_primary": "region",
                          "subnet_app": "subnet", "zone_a": "zone", "zone_b": "zone", "region_managed": "region"}, kinds)
        decorative = [cid for cid, cell in cells.items() if style_of(cell).get("container") == "0"]
        self.assertEqual(["aux_services"], decorative)

    def test_every_parent_is_a_layer_or_a_real_boundary(self):
        for path in DRAWIO:
            for page, cells in pages(path):
                for cid, cell in cells.items():
                    parent = cell.get("parent")
                    if parent is None:
                        continue
                    with self.subTest(file=path.name, page=page, cell=cid):
                        self.assertIn(parent, cells, f"{cid} has a parent that does not exist")
                        if cells[parent].get("vertex") != "1":
                            continue
                        self.assertEqual("1", style_of(cells[parent]).get("container"), f"{cid} is parented to {parent}, which is no container")
                        self.assertIsNotNone(frame_kind(cells[parent]), f"{cid} is parented to {parent}, which is not a Google Cloud boundary")

    def test_decorative_frames_say_so_and_hold_nothing(self):
        for path in DRAWIO:
            for page, cells in pages(path):
                parents = {cell.get("parent") for cell in cells.values()}
                for cid, cell in cells.items():
                    style = style_of(cell)
                    if cell.get("vertex") != "1" or "shape" in style or style.get("container") == "1" or not style.get("dashed") == "1":
                        continue
                    with self.subTest(file=path.name, page=page, cell=cid):
                        self.assertEqual("0", style.get("container"), "a decorative frame sets container=0 explicitly")
                        self.assertNotIn(cid, parents, "a decorative frame has children")

    def test_every_edge_is_labelled_and_joins_two_shapes_that_are_not_boundaries(self):
        for path in DRAWIO:
            for page, cells in pages(path):
                for cid, cell in cells.items():
                    if cell.get("edge") != "1":
                        continue
                    with self.subTest(file=path.name, page=page, cell=cid):
                        self.assertTrue(text_of(cell.get("value")), f"edge {cid} has no label")
                        for end in ("source", "target"):
                            self.assertIn(cell.get(end), cells, f"edge {cid} has no {end}")
                            other = cells[cell.get(end)]
                            self.assertIsNone(frame_kind(other), f"edge {cid} is attached to the boundary {cell.get(end)}")
                            self.assertNotEqual("1", style_of(other).get("container"), f"edge {cid} is attached to a container")
                        self.assertEqual("orthogonalEdgeStyle", style_of(cell).get("edgeStyle"))

    def test_twin_edges_carry_the_same_label(self):
        (_, cells), = pages(SKELETON)
        for first, second in (("edge_lb_vm_a", "edge_lb_vm_b"), ("edge_vm_a_nat", "edge_vm_b_nat"), ("edge_vm_a_sql", "edge_vm_b_sql")):
            self.assertEqual(cells[first].get("value"), cells[second].get("value"), (first, second))

    def test_text_is_helvetica_at_the_house_sizes(self):
        for path in DRAWIO:
            for page, cells in pages(path):
                for cid, cell in cells.items():
                    style = style_of(cell)
                    if not text_of(cell.get("value")) or not (cell.get("vertex") == "1" or cell.get("edge") == "1"):
                        continue
                    with self.subTest(file=path.name, page=page, cell=cid):
                        self.assertEqual("Helvetica", style.get("fontFamily"))
                        if cell.get("edge") == "1":
                            self.assertEqual("11", style.get("fontSize"))
                        elif gcp_name(cell):
                            self.assertEqual("10", style.get("fontSize"))


class OfficialIcons(unittest.TestCase):
    def icons(self):
        for path in DRAWIO:
            for page, cells in pages(path):
                for cid, cell in cells.items():
                    if gcp_name(cell):
                        yield path, page, cid, cell

    def test_catalog_is_the_current_google_cloud_set(self):
        entries = CATALOG["gcp3"]["entries"]
        kinds = [entry[1] for entry in entries]
        self.assertEqual((19, 26), (kinds.count("core"), kinds.count("category")), "19 core product and 26 category icons")
        self.assertEqual({"current"}, {entry[2] for entry in entries})
        for entry in entries:
            self.assertIn(f"shape=mxgraph.gcp3.{entry[0]};fillColor={FILL[entry[1]]}", entry[8], entry[0])

    def test_pack_diagrams_draw_google_cloud_icons(self):
        counts: dict[str, int] = {}
        for path, _, _, _ in self.icons():
            counts[path.name] = counts.get(path.name, 0) + 1
        self.assertEqual({"google-cloud-diagram-skeleton.drawio": 7, "minimal.drawio": 2, "resource-hierarchy.drawio": 5, "shared-vpc.drawio": 2,
                          "stated-protocol.drawio": 1},
                         counts)

    def test_every_icon_is_a_current_gcp3_name_from_the_catalog(self):
        for path, page, cid, cell in self.icons():
            with self.subTest(file=path.name, page=page, cell=cid):
                name = gcp_name(cell)
                self.assertRegex(name, r"^mxgraph\.gcp3\.[a-z0-9_]+$", "not a shape of the current library")
                entry = palette(name.removeprefix("mxgraph.gcp3."))
                self.assertIsNotNone(entry, f"{name} is not in the pack's catalog")
                self.assertEqual("current", entry["status"])

    def test_every_icon_carries_the_catalog_fill_colour_and_the_whole_palette_style(self):
        for path, page, cid, cell in self.icons():
            with self.subTest(file=path.name, page=page, cell=cid):
                entry, style = palette(gcp_name(cell).removeprefix("mxgraph.gcp3.")), style_of(cell)
                self.assertEqual(FILL[entry["kind"]], style.get("fillColor"), "fillColor is not the catalog's")
                for key, value in entry["style"].items():
                    if key not in HOUSE_TYPOGRAPHY:
                        self.assertEqual(value, style.get(key), f"{key} differs from the palette style")
                self.assertEqual(set(), set(style) - set(entry["style"]) - HOUSE_TYPOGRAPHY, "keys the palette style does not have")
                self.assertEqual(("fixed", "bottom", "top"), (style.get("aspect"), style.get("verticalLabelPosition"), style.get("verticalAlign")))

    def test_every_icon_keeps_the_palette_proportions_with_the_longer_side_48(self):
        for path, page, cid, cell in self.icons():
            with self.subTest(file=path.name, page=page, cell=cid):
                entry = palette(gcp_name(cell).removeprefix("mxgraph.gcp3."))
                geometry = cell.find("mxGeometry")
                width, height = float(geometry.get("width")), float(geometry.get("height"))
                self.assertAlmostEqual(HOUSE_SIZE, max(width, height), delta=0.01, msg="the longer side is not 48 px")
                self.assertAlmostEqual(entry["width"] / entry["height"], width / height, delta=0.002,
                                       msg=f"{width}x{height} is not in the proportions of the palette's {entry['width']}x{entry['height']}")
                scale = HOUSE_SIZE / max(entry["width"], entry["height"])
                self.assertAlmostEqual(round(entry["width"] * scale, 2), width, delta=0.01)
                self.assertAlmostEqual(round(entry["height"] * scale, 2), height, delta=0.01)

    def test_non_square_icons_are_not_forced_square(self):
        sizes = {cid: (cell.find("mxGeometry").get("width"), cell.find("mxGeometry").get("height")) for _, _, cid, cell in self.icons()}
        self.assertEqual(("43.08", "48"), sizes["svc_secrets"])
        self.assertEqual(("43.56", "48"), sizes["gke_cluster"])
        self.assertEqual(("48", "47.75"), sizes["run_service"])
        self.assertEqual(("47.91", "48"), sizes["bucket_data"])

    def test_every_category_icon_names_its_product_in_the_label(self):
        categories = 0
        for path, page, cid, cell in self.icons():
            entry = palette(gcp_name(cell).removeprefix("mxgraph.gcp3."))
            label = text_of(cell.get("value"))
            with self.subTest(file=path.name, page=page, cell=cid):
                self.assertTrue(label, "an icon without a label")
                if entry["kind"] != "category":
                    continue
                categories += 1
                self.assertNotEqual(re.sub(r"\W+", "", entry["title"]).lower(), re.sub(r"\W+", "", label).lower(),
                                    "the label is only the category's name")
                self.assertRegex(label, r"^(Cloud [A-Z]\w+|Secret Manager|Pub/Sub)", "the label does not start with a product name")
        self.assertGreaterEqual(categories, 6, "the pack's diagrams no longer show category icons")

    def test_category_icons_of_the_skeleton_are_the_documented_categories(self):
        (_, cells), = pages(SKELETON)
        shapes = {cid: gcp_name(cell).removeprefix("mxgraph.gcp3.") for cid, cell in cells.items() if gcp_name(cell)}
        self.assertEqual({"lb_external": "networking", "nat_region": "networking", "svc_logging": "observability",
                          "svc_secrets": "securityidentity", "vm_a": "computeengine", "vm_b": "computeengine", "sql_main": "cloudsql"}, shapes)

    def test_no_diagram_uses_a_legacy_google_cloud_library(self):
        for path in DRAWIO:
            data = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                self.assertNotRegex(data, r"mxgraph\.gcp2\.|mxgraph\.gcp\.|img/lib/google|data:image")
                self.assertEqual([], [cid for _, cells in pages(path) for cid, cell in cells.items() if icon_findings(cell)])


class GuardsCanFail(unittest.TestCase):
    """The same checks on a damaged copy of the fixture: each defect is refused. No pack file is written."""

    CELL = re.compile(r'(<mxCell id="run" value=")([^"]*)(" style=")([^"]*)(")')

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.text = (FIXTURES / "minimal.drawio").read_bytes().decode("utf-8")
        self.style = self.CELL.search(self.text).group(4)

    def damaged(self, style: str | None = None, label: str | None = None, geometry: tuple[str, str] | None = None) -> Path:
        text = self.CELL.sub(lambda m: m.group(1) + (m.group(2) if label is None else label) + m.group(3)
                             + (m.group(4) if style is None else style) + m.group(5), self.text)
        if geometry:
            self.assertEqual(1, text.count(geometry[0]))
            text = text.replace(*geometry)
        self.assertNotEqual(self.text, text)
        path = self.dir / "damaged.drawio"
        path.write_bytes(text.encode("utf-8"))
        return path

    def run_cell(self, path: Path) -> ET.Element:
        (_, cells), = pages(path)
        return cells["run"]

    def refused(self, path: Path, word: str) -> str:
        proc = strict(path)
        self.assertEqual(1, proc.returncode, proc.stdout + proc.stderr)
        self.assertIn("result: FAIL", proc.stdout)
        self.assertIn(word, proc.stdout)
        self.assertIn("run", proc.stdout)
        return proc.stdout

    def test_the_undamaged_copy_passes(self):
        path = self.dir / "copy.drawio"
        path.write_bytes(self.text.encode("utf-8"))
        self.assertEqual(0, strict(path).returncode)
        self.assertEqual([], icon_findings(self.run_cell(path)))

    def test_a_pre_2025_gcp2_icon_fails(self):
        path = self.damaged(style="sketch=0;html=1;fillColor=#5184F3;strokeColor=none;verticalAlign=top;labelPosition=center;"
                                  "verticalLabelPosition=bottom;align=center;spacingTop=-6;fontSize=11;fontStyle=1;fontColor=#999999;"
                                  "shape=mxgraph.gcp2.hexIcon;prIcon=cloud_run")
        self.refused(path, "legacy")
        self.assertEqual(["legacy-library"], icon_findings(self.run_cell(path)))

    def test_a_gcp2_shape_with_the_current_colours_still_fails(self):
        path = self.damaged(style=self.style.replace("mxgraph.gcp3.cloudrun", "mxgraph.gcp2.cloud_run"))
        self.refused(path, "legacy")

    def test_the_oldest_gcp_shapes_fail(self):
        path = self.damaged(style=self.style.replace("mxgraph.gcp3.cloudrun", "mxgraph.gcp.compute.cloud_run"))
        self.refused(path, "legacy")
        self.assertEqual(["legacy-library"], icon_findings(self.run_cell(path)))

    def test_a_legacy_icon_is_only_a_warning_without_strict(self):
        """The default mode is for a diagram that must keep its legacy icon set: it reports, and does not fail."""
        path = self.damaged(style=self.style.replace("mxgraph.gcp3.cloudrun", "mxgraph.gcp2.cloud_run"))
        proc = subprocess.run([sys.executable, "-I", "-B", str(CHECKER), str(path)], capture_output=True, text=True, timeout=120)
        self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
        self.assertIn("legacy", proc.stdout)
        self.assertNotIn("warnings: 0", proc.stdout)

    def test_an_invented_gcp3_name_fails(self):
        path = self.damaged(style=self.style.replace("mxgraph.gcp3.cloudrun", "mxgraph.gcp3.notaproduct"))
        self.refused(path, "notaproduct")
        self.assertEqual(["unknown-name"], icon_findings(self.run_cell(path)))

    def test_a_recoloured_icon_fails(self):
        path = self.damaged(style=self.style.replace("fillColor=#4285f4", "fillColor=#EA4335"))
        self.refused(path, "fillColor")
        self.assertEqual(["fill-colour"], icon_findings(self.run_cell(path)))

    def test_a_core_icon_in_the_category_colour_fails(self):
        path = self.damaged(style=self.style.replace("fillColor=#4285f4", "fillColor=#9aa0a6"))
        self.refused(path, "fillColor")
        self.assertEqual(["fill-colour"], icon_findings(self.run_cell(path)))

    def test_an_icon_without_its_fill_colour_fails(self):
        path = self.damaged(style=self.style.replace("fillColor=#4285f4;", ""))
        self.refused(path, "fillColor")
        self.assertEqual(["fill-colour"], icon_findings(self.run_cell(path)))

    def test_this_modules_own_checks_see_a_stretched_or_rescaled_icon(self):
        original = ('width="48" height="47.75"',)
        for size, expected in (('width="48" height="48"', ["proportions"]), ('width="64" height="63.67"', ["house-size"]),
                               ('width="96" height="47.75"', ["proportions", "house-size"])):
            with self.subTest(size=size):
                self.assertEqual(expected, icon_findings(self.run_cell(self.damaged(geometry=(original[0], size)))))

    def test_this_modules_own_checks_see_a_category_icon_that_names_no_product(self):
        category = self.style.replace("mxgraph.gcp3.cloudrun;fillColor=#4285f4", "mxgraph.gcp3.networking;fillColor=#9aa0a6")
        square = ('width="48" height="47.75"', 'width="48" height="48"')
        self.assertEqual(["category-label-names-no-product"], icon_findings(self.run_cell(self.damaged(category, "Networking", square))))
        self.assertEqual(["no-label"], icon_findings(self.run_cell(self.damaged(category, "", square))))
        named = self.damaged(category, "Cloud DNS", square)
        self.assertEqual([], icon_findings(self.run_cell(named)))
        self.assertEqual(0, strict(named).returncode)

    def test_a_dangling_edge_and_a_duplicate_id_fail(self):
        for damaged in (self.text.replace('target="run"', 'target="missing"'), self.text.replace('id="bucket"', 'id="run"')):
            path = self.dir / "broken.drawio"
            path.write_bytes(damaged.encode("utf-8"))
            self.assertEqual(1, strict(path).returncode)

    def test_the_pack_fixture_was_not_written(self):
        self.damaged(style=self.style.replace("mxgraph.gcp3.cloudrun", "mxgraph.gcp3.notaproduct"))
        self.assertEqual(self.text, (FIXTURES / "minimal.drawio").read_bytes().decode("utf-8"))


class IconGuidance(unittest.TestCase):
    """What the skills and prompts tell an agent about icons: the current library for new work, never the legacy ones."""

    LEGACY = re.compile(r"gcp2|mxgraph\.gcp\.|GCP Icons")
    # A sentence may name a legacy library only to forbid it, to call it legacy, or to say an existing diagram keeps it.
    ALLOWED = re.compile(r"(?i)legacy|pre-2025|never|do not|not |fail|keeps?\b|existing|finding|oldest|old ID")

    def guidance(self):
        for path in sorted((ROOT / ".apm").rglob("*.md")):
            yield path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8")

    def test_no_guidance_tells_an_agent_to_use_a_legacy_library_for_new_work(self):
        mentions = 0
        for name, text in self.guidance():
            for number, line in enumerate(text.splitlines(), start=1):
                if not self.LEGACY.search(line):
                    continue
                mentions += 1
                with self.subTest(file=name, line=number):
                    self.assertRegex(line, self.ALLOWED, f"names a legacy Google Cloud library without calling it legacy: {line!r}")
                    for sentence in re.split(r"(?<=[.:;])\s+", line):
                        self.assertNotRegex(sentence, r"(?i)^(?!.*\b(never|not|legacy)\b).*\b(use|prefer|choose|copy|take)\b.*(gcp2|mxgraph\.gcp\.)",
                                            "tells the reader to use a legacy Google Cloud library")
        self.assertGreater(mentions, 5, "the guidance no longer says anything about the legacy libraries")

    def test_icon_skill_gives_the_current_library_to_all_new_work(self):
        text = (SKILLS / "google-cloud-icons-and-visual-language" / "SKILL.md").read_text(encoding="utf-8")
        rows = {line.split("|")[2].strip(): line.split("|")[3].strip() for line in text.splitlines() if line.startswith("| ") and "mxgraph" in line}
        self.assertEqual("All new work", next(use for library, use in rows.items() if "mxgraph.gcp3.*" in library))
        for library, use in rows.items():
            if "gcp3" not in library:
                self.assertRegex(use, r"^Legacy", library)
        for needle in ("19 core product icons and 26 product category icons", "`fillColor=#4285f4` on a core product icon",
                       "`fillColor=#9aa0a6` on a category icon", "A category icon without a product name in its label is a defect",
                       "until the longer side is 48 px", "48x47.75 for Cloud Run and 34.95x48 for the Compute category",
                       "Do not force an icon to 48x48", "Gemini has no official icon", "check_drawio.py --strict"):
            self.assertIn(needle, text)

    def test_examples_of_sizes_in_the_icon_skill_agree_with_the_catalog(self):
        for name, expected in (("cloudrun", (48.0, 47.75)), ("compute", (34.95, 48.0))):
            entry = palette(name)
            scale = HOUSE_SIZE / max(entry["width"], entry["height"])
            self.assertEqual(expected, (round(entry["width"] * scale, 2), round(entry["height"] * scale, 2)), name)

    def test_core_products_the_icon_skill_lists_are_the_catalogs_core_icons(self):
        text = (SKILLS / "google-cloud-icons-and-visual-language" / "SKILL.md").read_text(encoding="utf-8")
        listed = re.search(r"Use the core product icon when the product has one: (.*?)\.\n", text).group(1)
        names = {name.strip() for name in listed.replace(" and ", ", ").split(",") if name.strip()}
        self.assertEqual({entry[3] for entry in CATALOG["gcp3"]["entries"] if entry[1] == "core"}, names)

    def test_xml_skill_and_checklist_forbid_legacy_and_unknown_names(self):
        skill = (SKILLS / "google-cloud-xml-authoring" / "SKILL.md").read_text(encoding="utf-8")
        for needle in ("Never write `mxgraph.gcp2.*` or `mxgraph.gcp.*` styles", "never write a `mxgraph.gcp3` name the catalog does not list",
                       "`fillColor=#4285f4` for a core product and `fillColor=#9aa0a6` for a category", "with the longer side 48 px",
                       "A category icon's `value` names the product"):
            self.assertIn(needle, skill)
        checklist = (SKILLS / "google-cloud-xml-authoring" / "references" / "google-cloud-xml-checklist.md").read_text(encoding="utf-8")
        for needle in ("with no legacy (`gcp2`, `gcp`, embedded console image) or unknown names", "Every category icon's label names its product",
                       "the geometry keeps the palette's proportions"):
            self.assertIn(needle, checklist)

    def test_agent_and_prompts_take_icons_from_the_current_library(self):
        agent = (ROOT / ".apm" / "agents" / "google-cloud-expert-designer.agent.md").read_text(encoding="utf-8")
        for needle in ("Copy every Google Cloud icon style whole from draw.io's current Google Cloud library", "`fillColor` included",
                       "the product's category icon, found by the category's name, with the product name in the label", "use pre-2025 icons for new work"):
            self.assertIn(needle, agent)
        self.assertRegex(agent, r"Do not invent shape names, recolour icons, use pre-2025 icons for new work")
        for name in ("design-google-cloud-diagram", "derive-google-cloud-diagram-from-infrastructure", "model-google-cloud-architecture-pattern"):
            text = (ROOT / ".apm" / "prompts" / f"{name}.prompt.md").read_text(encoding="utf-8")
            self.assertRegex(text, r"(?i)every icon style (copied )?whole from draw\.io's current Google Cloud library", name)

    def test_visual_rules_state_the_house_boundary_styles_the_tests_check(self):
        text = RULES.read_text(encoding="utf-8")
        rows = {line.split("|")[1].strip(): [cell.strip() for cell in line.split("|")[2:5]] for line in text.splitlines()
                if line.startswith("| ") and line.count("|") == 7 and not line.startswith("| Boundary") and not line.startswith("|---")}
        names = {"Organization": "organization", "Folder": "folder", "Project": "project", "VPC network": "vpc", "Region": "region",
                 "Subnet": "subnet", "Zone": "zone"}
        self.assertEqual(set(names), set(rows))
        for row, kind in names.items():
            stroke, fill, line = rows[row]
            expected = BOUNDARIES[kind]
            self.assertEqual((f"`{expected['strokeColor']}`", "solid" if expected["dashed"] == "0" else "dashed"), (stroke, line), row)
            self.assertEqual("none" if expected["fillColor"] == "none" else f"`{expected['fillColor']}`", fill, row)
        for needle in ("container=1;collapsible=0;recursiveResize=0", "`#4285f4` for a core product, `#9aa0a6` for a category",
                       "scaled so that the longer side is 48 px", "Never recolour an icon", "must set `container=0` explicitly and have no children"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
