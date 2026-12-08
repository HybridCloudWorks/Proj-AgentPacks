"""Tests for check_visual.py, the read-only static visual-quality checker of each pack's own
drawio-visual-quality-and-preservation skill.

Each test builds a small diagram in a temporary folder and checks which findings it raises, which layout mode is
selected and what the communication matrix says. No committed diagram is edited: the AWS and Azure skeletons are
copied first.

Run from the repository root: python -B -m unittest tooling.tests.test_check_visual -v
"""
from __future__ import annotations

import base64
import importlib.util
import json
import shutil
import os
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import quoteattr

REPO = Path(__file__).resolve().parents[2]
# Each pack owns its copy of the diagram skills; there is no central copy. The suite runs against one pack's copy,
# named by DIAGRAM_SKILLS_PACK. test_tooling.py reruns it for every pack whose copy differs from the default.
PACK = os.environ.get("DIAGRAM_SKILLS_PACK", "aws-expert-designer-pack")
SKILLS = REPO / PACK / ".apm" / "skills"


def _skill(name: str) -> Path:
    """This pack's folder for a diagram skill: the usual name, or the one renamed folder that ends with it."""
    renamed = sorted(path for path in SKILLS.glob(f"*-{name}") if path.is_dir())
    return renamed[0] if len(renamed) == 1 and not (SKILLS / name).is_dir() else SKILLS / name


SCRIPT = _skill("drawio-visual-quality-and-preservation") / "scripts" / "check_visual.py"
CHECKER_DIR = _skill("diagram-validation-and-evidence") / "scripts"
_spec = importlib.util.spec_from_file_location("check_visual", SCRIPT)
check_visual = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_visual)
_diff_spec = importlib.util.spec_from_file_location("diff_drawio_for_visual_tests", CHECKER_DIR / "diff_drawio.py")
diff_drawio = importlib.util.module_from_spec(_diff_spec)
_diff_spec.loader.exec_module(diff_drawio)

CHECKER = check_visual.load_checker(check_visual.DEFAULT_CHECKER)
INDEX, INDEX_NOTE = check_visual.load_index(CHECKER, check_visual.DEFAULT_CHECKER)

AWS_SKELETON = REPO / "aws-expert-designer-pack" / "templates" / "aws-diagram-skeleton.drawio"
AZURE_SKELETON = REPO / "azure-expert-designer-pack" / "templates" / "azure-diagram-skeleton.drawio"
S3 = ("sketch=0;outlineConnect=0;fontColor=#232F3E;fillColor=#7AA116;strokeColor=#ffffff;dashed=0;"
      "verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;aspect=fixed;"
      "shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.s3;")
EC2 = ("sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor=#ED7100;strokeColor=none;dashed=0;"
       "verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;aspect=fixed;pointerEvents=1;"
       "shape=mxgraph.aws4.instance2;")
AZURE_SUBSCRIPTION = "image;aspect=fixed;html=1;align=center;image=img/lib/azure2/general/Subscriptions.svg;"
GCP = "sketch=0;html=1;aspect=fixed;fillColor=#4285F4;strokeColor=none;shape=mxgraph.gcp3.cloud_run;"
BOX = "rounded=0;html=1;whiteSpace=wrap;"
CONTAINER = "rounded=0;html=1;container=1;collapsible=0;"
EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;"


def vertex(cell_id: str, x: float, y: float, width: float, height: float, style: str = BOX, value: str = "",
           parent: str = "1", extra: str = "") -> str:
    return (f'<mxCell id="{cell_id}" value={quoteattr(value)} style="{style}" vertex="1" parent="{parent}"{extra}>'
            f'<mxGeometry x="{x}" y="{y}" width="{width}" height="{height}" as="geometry" /></mxCell>')


def edge(cell_id: str, source: str | None, target: str | None, value: str = "", style: str = EDGE,
         points: tuple = (), parent: str = "1") -> str:
    ends = (f' source="{source}"' if source else "") + (f' target="{target}"' if target else "")
    array = ('<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}" />' for x, y in points) + "</Array>"
             if points else "")
    return (f'<mxCell id="{cell_id}" value={quoteattr(value)} style="{style}" edge="1" parent="{parent}"{ends}>'
            f'<mxGeometry relative="1" as="geometry">{array}</mxGeometry></mxCell>')


def edge_label(cell_id: str, parent: str, value: str, style: str = "edgeLabel;html=1;align=center;") -> str:
    return (f'<mxCell id="{cell_id}" value={quoteattr(value)} style="{style}" vertex="1" connectable="0" '
            f'parent="{parent}"><mxGeometry x="-0.2" relative="1" as="geometry" /></mxCell>')


def model(*cells: str) -> str:
    return ('<mxGraphModel dx="800" dy="600" grid="1" gridSize="10"><root><mxCell id="0" /><mxCell id="1" parent="0" />'
            + "".join(cells) + "</root></mxGraphModel>")


def page(*cells: str, page_id: str | None = "p1", name: str = "Page-1") -> str:
    identifier = f' id="{page_id}"' if page_id else ""
    return f'<diagram{identifier} name="{name}">{model(*cells)}</diagram>'


def mxfile(*pages: str) -> str:
    return '<mxfile host="drawio" compressed="false">' + "".join(pages) + "</mxfile>"


def icons(count: int, style: str = S3, prefix: str = "i") -> list[str]:
    """Icons 48 px square, on the grid, 100 px apart, ten to a row."""
    return [vertex(f"{prefix}{n}", 100 * (n % 10), 100 * (n // 10), 48, 48, style, f"Service {n}") for n in range(count)]


def nested(depth: int) -> list[str]:
    """Containers nested `depth` deep, each inside the one before."""
    return [vertex(f"c{n}", 20, 20, 1000 - 60 * n, 800 - 60 * n, CONTAINER, f"Boundary {n}",
                   parent="1" if n == 0 else f"c{n - 1}") for n in range(depth)]


class Case(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="check-visual-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def write(self, text: str, name: str = "diagram.drawio") -> Path:
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path

    def diagram(self, *cells: str, name: str = "diagram.drawio") -> Path:
        return self.write(mxfile(page(*cells)), name)

    def check(self, path: Path, mode: str | None = "STANDARD", **options) -> dict:
        return check_visual.run_check(path, CHECKER, INDEX, mode, **options)

    def found(self, path: Path, rule: str, mode: str | None = "STANDARD") -> list[tuple]:
        return [(f["severity"], f["cell"]) for f in self.check(path, mode)["findings"] if f["rule"] == rule]

    def cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True,
                              encoding="utf-8", timeout=120, check=False)


class IconRules(Case):
    def test_catalog_is_available(self) -> None:
        self.assertEqual("", INDEX_NOTE)

    def test_stretched_aws_service_icon_is_an_error(self) -> None:
        path = self.diagram(vertex("s3", 100, 100, 48, 60, S3, "Amazon S3"))
        self.assertEqual([("error", "s3")], self.found(path, "V-ICON-ASPECT"))

    def test_square_icon_and_one_pixel_difference_pass(self) -> None:
        path = self.diagram(vertex("a", 100, 100, 48, 48, S3, "Amazon S3"), vertex("b", 300, 100, 48, 49, S3, "Amazon S3"),
                            vertex("c", 500, 100, 48, 48, EC2, "Amazon EC2"))
        self.assertEqual([], self.found(path, "V-ICON-ASPECT"))

    def test_azure_icon_in_its_palette_proportions_passes(self) -> None:
        # Subscriptions.svg is 44x71 in draw.io's palette: 14.87x24 keeps those proportions and is not stretched.
        path = self.diagram(vertex("sub", 100, 100, 14.87, 24, AZURE_SUBSCRIPTION, "Subscription"))
        self.assertEqual([], self.found(path, "V-ICON-ASPECT"))

    def test_azure_icon_out_of_its_palette_proportions_is_an_error(self) -> None:
        path = self.diagram(vertex("sub", 100, 100, 48, 24, AZURE_SUBSCRIPTION, "Subscription"))
        self.assertEqual([("error", "sub")], self.found(path, "V-ICON-ASPECT"))

    def test_stencil_stretched_against_the_palette_is_an_error(self) -> None:
        path = self.diagram(vertex("ec2", 100, 100, 48, 80, EC2, "Amazon EC2"))
        self.assertEqual([("error", "ec2")], self.found(path, "V-ICON-ASPECT"))

    def test_without_aspect_fixed_or_for_a_plain_shape_nothing_is_claimed(self) -> None:
        path = self.diagram(vertex("ec2", 100, 100, 48, 80, EC2.replace("aspect=fixed;", ""), "Amazon EC2"),
                            vertex("box", 300, 100, 10, 50, BOX + "aspect=fixed;", "Note"),
                            vertex("gcp", 500, 100, 48, 80, GCP, "Cloud Run"))  # not in the catalog: size unknown
        self.assertEqual([], self.found(path, "V-ICON-ASPECT"))

    def test_icon_not_at_the_most_common_size_is_a_warning(self) -> None:
        path = self.diagram(vertex("a", 100, 100, 48, 48, S3, "A"), vertex("b", 300, 100, 48, 48, S3, "B"),
                            vertex("c", 500, 100, 64, 64, S3, "C"))
        self.assertEqual([("warning", "c")], self.found(path, "V-ICON-SIZE"))

    def test_one_size_or_a_tie_gives_no_size_finding(self) -> None:
        same = self.diagram(vertex("a", 100, 100, 48, 48, S3, "A"), vertex("b", 300, 100, 48, 48, EC2, "B"))
        tie = self.diagram(vertex("a", 100, 100, 48, 48, S3, "A"), vertex("b", 300, 100, 64, 64, S3, "B"), name="tie.drawio")
        self.assertEqual([], self.found(same, "V-ICON-SIZE"))
        self.assertEqual([], self.found(tie, "V-ICON-SIZE"))

    def test_boundary_title_icons_are_not_compared_with_service_icons(self) -> None:
        title = AZURE_SUBSCRIPTION + "labelPosition=right;"
        cells = [vertex(f"box{n}", 400 * n, 0, 300, 300, CONTAINER) for n in range(3)]
        cells += [vertex(f"title{n}", 10, 10, 14.87, 24, title, f"Subscription {n}", parent=f"box{n}") for n in range(3)]
        cells += [vertex("svc", 100, 100, 29.75, 48, AZURE_SUBSCRIPTION, "Service", parent="box0")]
        self.assertEqual([], self.found(self.diagram(*cells), "V-ICON-SIZE"))

    def test_icons_closer_than_the_minimum_gap_are_a_warning(self) -> None:
        path = self.diagram(vertex("a", 100, 100, 48, 48, S3, "A"), vertex("b", 158, 100, 48, 48, S3, "B"),
                            vertex("c", 100, 160, 48, 48, S3, "C"))
        self.assertEqual([("warning", "b"), ("warning", "c")], self.found(path, "V-GAP"))

    def test_gap_of_twenty_diagonal_neighbours_and_plain_shapes_pass(self) -> None:
        path = self.diagram(vertex("a", 100, 100, 48, 48, S3, "A"), vertex("b", 168, 100, 48, 48, S3, "B"),
                            vertex("c", 150, 150, 48, 48, S3, "C"),  # diagonal from a: side by side on neither axis
                            vertex("n1", 500, 100, 40, 40, BOX, "N1"), vertex("n2", 545, 100, 40, 40, BOX, "N2"))
        self.assertEqual([("warning", "c")], self.found(path, "V-GAP"))  # c is 2 px below b's column, 2 px under it

    def test_icons_in_different_containers_are_not_gap_checked(self) -> None:
        path = self.diagram(vertex("box1", 0, 0, 100, 100, CONTAINER, "One"), vertex("box2", 100, 0, 100, 100, CONTAINER, "Two"),
                            vertex("a", 50, 20, 48, 48, S3, "A", parent="box1"), vertex("b", 0, 20, 48, 48, S3, "B", parent="box2"))
        self.assertEqual([], self.found(path, "V-GAP"))


class GeometryRules(Case):
    def test_overlapping_siblings_are_an_error(self) -> None:
        path = self.diagram(vertex("a", 100, 100, 80, 40, value="A"), vertex("b", 150, 120, 80, 40, value="B"))
        self.assertEqual([("error", "b")], self.found(path, "V-OVERLAP"))

    def test_touching_and_one_pixel_overlap_pass(self) -> None:
        path = self.diagram(vertex("a", 100, 100, 80, 40, value="A"), vertex("b", 180, 100, 80, 40, value="B"),
                            vertex("c", 100, 139, 80, 40, value="C"))
        self.assertEqual([], self.found(path, "V-OVERLAP"))

    def test_frame_or_tile_behind_a_shape_and_a_text_on_its_background_pass(self) -> None:
        path = self.diagram(vertex("frame", 100, 100, 400, 200, BOX + "container=0;dashed=1;", "Decorative frame"),
                            vertex("icon", 150, 150, 48, 48, S3, "Amazon S3"),
                            vertex("tile", 600, 100, 100, 100, BOX), vertex("text", 610, 110, 60, 20, "text;html=1;", "Note"))
        self.assertEqual([], self.found(path, "V-OVERLAP"))

    def test_containers_and_cells_of_different_parents_are_not_compared(self) -> None:
        path = self.diagram(vertex("box", 100, 100, 300, 200, CONTAINER, "Subnet"),
                            vertex("child", 20, 40, 80, 40, value="Inside", parent="box"),
                            vertex("beside", 90, 90, 60, 60, value="Beside"),      # overlaps the container: not this rule
                            vertex("other", 110, 130, 80, 40, value="Other"))      # same place as child, other parent
        self.assertEqual([("error", "other")], self.found(path, "V-OVERLAP"))  # beside and other overlap each other
        self.assertNotIn("child", [cell for _, cell in self.found(path, "V-OVERLAP")])

    def test_child_beyond_its_container_is_an_error(self) -> None:
        path = self.diagram(vertex("box", 100, 100, 300, 200, CONTAINER, "Subnet"),
                            vertex("right", 280, 40, 80, 40, value="Right", parent="box"),
                            vertex("above", 20, -10, 80, 40, value="Above", parent="box"),
                            vertex("inside", 20, 100, 80, 40, value="Inside", parent="box"),
                            vertex("edge_of_it", 219, 159, 82, 42, value="One pixel over", parent="box"))
        self.assertEqual([("error", "right"), ("error", "above")], self.found(path, "V-OUTSIDE"))

    def test_outside_is_measured_through_the_parent_chain(self) -> None:
        path = self.diagram(vertex("outer", 100, 100, 600, 400, CONTAINER, "VPC"),
                            vertex("inner", 50, 50, 200, 200, CONTAINER, "Subnet", parent="outer"),
                            vertex("leaf", 150, 150, 100, 40, value="Leaf", parent="inner"))
        report = self.check(path)
        self.assertEqual([("error", "leaf")], self.found(path, "V-OUTSIDE"))
        self.assertIn("right by 50 px", next(f["message"] for f in report["findings"] if f["rule"] == "V-OUTSIDE"))

    def test_shape_on_a_layer_is_never_outside(self) -> None:
        path = self.diagram(vertex("far", -500, -500, 80, 40, value="Far away"))
        self.assertEqual([], self.found(path, "V-OUTSIDE"))

    def test_off_grid_position_is_one_warning_per_cell(self) -> None:
        path = self.diagram(vertex("a", 15, 20, 80, 40, value="A"), vertex("b", 33, 47, 80, 40, value="B"),
                            vertex("c", 20, 300, 85, 43, value="C"), vertex("d", 200.005, 400, 80, 40, value="D"),
                            vertex("centred", 15, 21, 50, 38, value="E"))  # centre at 40, 40
        self.assertEqual([("warning", "a"), ("warning", "b")], self.found(path, "V-GRID"))

    def test_relative_geometry_and_edge_labels_are_skipped(self) -> None:
        path = self.diagram(vertex("a", 0, 0, 80, 40, value="A"), vertex("b", 300, 0, 80, 40, value="B"),
                            edge("e", "a", "b"), edge_label("e_label", "e", "HTTPS"),
                            '<mxCell id="rel" value="R" style="rounded=0;" vertex="1" parent="a">'
                            '<mxGeometry x="0.5" y="1.3" width="20" height="20" relative="1" as="geometry" /></mxCell>')
        report = self.check(path)
        self.assertEqual([], [f for f in report["findings"] if f["rule"] in ("V-GRID", "V-OUTSIDE", "V-OVERLAP")])

    def test_parent_loop_and_bad_numbers_do_not_crash(self) -> None:
        path = self.diagram('<mxCell id="x" value="X" style="rounded=0;" vertex="1" parent="y">'
                            '<mxGeometry x="10" y="10" width="50" height="50" as="geometry" /></mxCell>',
                            '<mxCell id="y" value="Y" style="rounded=0;" vertex="1" parent="x">'
                            '<mxGeometry x="10" y="10" width="50" height="50" as="geometry" /></mxCell>',
                            '<mxCell id="z" value="Z" style="rounded=0;" vertex="1" parent="1">'
                            '<mxGeometry x="abc" y="nan" width="inf" height="-5" as="geometry" /></mxCell>',
                            '<mxCell id="w" value="W" style="rounded=0;" vertex="1" parent="1" />')
        self.assertEqual("PASS", self.check(path)["result"])


class TextAndLineRules(Case):
    def test_font_below_eight_is_an_error_and_below_ten_a_warning(self) -> None:
        path = self.diagram(vertex("tiny", 0, 0, 80, 40, BOX + "fontSize=7;", "Tiny"),
                            vertex("small", 0, 100, 80, 40, BOX + "fontSize=9;", "Small"),
                            vertex("ok", 0, 200, 80, 40, BOX + "fontSize=10;", "Fine"),
                            vertex("unlabelled", 0, 300, 80, 40, BOX + "fontSize=6;"),
                            vertex("default", 0, 400, 80, 40, BOX, "Default size"),
                            edge("e", "tiny", "small", "HTTPS", EDGE + "fontSize=7.5;"),
                            edge_label("e_label", "e", "443", "edgeLabel;html=1;fontSize=9;"))
        self.assertEqual([("error", "tiny"), ("error", "e"), ("warning", "small"), ("warning", "e_label")],
                         self.found(path, "V-FONT"))

    def test_compact_asks_for_twelve(self) -> None:
        path = self.diagram(vertex("a", 0, 0, 80, 40, BOX + "fontSize=11;", "Eleven"),
                            vertex("b", 0, 100, 80, 40, BOX + "fontSize=12;", "Twelve"),
                            vertex("c", 0, 200, 80, 40, BOX + "fontSize=9;", "Nine"),
                            vertex("d", 0, 300, 80, 40, BOX + "fontSize=11;"))
        self.assertEqual([("warning", "a")], self.found(path, "V-MODE-FONT", "COMPACT"))
        self.assertEqual([("warning", "c")], self.found(path, "V-FONT", "COMPACT"))  # reported once, by V-FONT
        self.assertEqual([], self.found(path, "V-MODE-FONT", "STANDARD"))
        self.assertEqual([], self.found(path, "V-MODE-FONT", "DETAILED"))

    def test_two_edge_appearances_need_a_legend(self) -> None:
        cells = [vertex("a", 0, 0, 80, 40, value="A"), vertex("b", 300, 0, 80, 40, value="B"),
                 edge("solid", "a", "b", "sync"), edge("dashed", "b", "a", "async", EDGE + "dashed=1;")]
        self.assertEqual([("warning", None)], self.found(self.diagram(*cells), "V-LEGEND"))
        legend = vertex("key", 0, 300, 200, 80, "text;html=1;", "<b>Legend</b><br>Dashed: asynchronous")
        self.assertEqual([], self.found(self.diagram(*cells, legend, name="legend.drawio"), "V-LEGEND"))

    def test_one_appearance_with_defaults_normalised_needs_no_legend(self) -> None:
        path = self.diagram(vertex("a", 0, 0, 80, 40, value="A"), vertex("b", 300, 0, 80, 40, value="B"),
                            edge("e1", "a", "b", "one", EDGE + "strokeColor=#323130;"),
                            edge("e2", "b", "a", "two", EDGE + "strokeColor=#323130;dashed=0;dashPattern=8 4;"))
        self.assertEqual([], self.found(path, "V-LEGEND"))

    def test_colour_and_dash_pattern_are_appearances(self) -> None:
        path = self.diagram(vertex("a", 0, 0, 80, 40, value="A"), vertex("b", 300, 0, 80, 40, value="B"),
                            edge("e1", "a", "b", "one", EDGE + "dashed=1;dashPattern=1 3;"),
                            edge("e2", "b", "a", "two", EDGE + "dashed=1;dashPattern=8 4;"))
        self.assertEqual([("warning", None)], self.found(path, "V-LEGEND"))

    def through(self, *extra: str, points: tuple = ((20, 130), (420, 130)), source: str | None = "a",
                target: str | None = "b") -> list[tuple]:
        path = self.diagram(vertex("a", 0, 0, 40, 40, value="A"), vertex("b", 400, 0, 40, 40, value="B"),
                            vertex("c", 200, 100, 60, 60, value="In the way"), *extra,
                            edge("e", source, target, "flow", points=points))
        return self.found(path, "V-EDGE-THROUGH")

    def test_waypoint_run_through_a_shape_is_a_warning(self) -> None:
        self.assertEqual([("warning", "e")], self.through())
        self.assertEqual([("warning", "e")], self.through(points=((230, 50), (230, 300))))  # a vertical run

    def test_runs_around_a_shape_diagonals_and_single_waypoints_pass(self) -> None:
        self.assertEqual([], self.through(points=((20, 200), (420, 200))))
        self.assertEqual([], self.through(points=((20, 160), (420, 160))))   # along the shape's edge
        self.assertEqual([], self.through(points=((150, 80), (300, 180))))   # diagonal: not computed
        self.assertEqual([], self.through(points=((230, 130),)))             # one waypoint: no known run
        self.assertEqual([], self.through(points=()))

    def test_unattached_edges_are_not_route_checked(self) -> None:
        self.assertEqual([], self.through(target=None))

    def test_frames_behind_shapes_containers_and_the_ends_own_boundaries_are_not_obstacles(self) -> None:
        frame = vertex("frame", 180, 80, 300, 100, BOX + "container=0;dashed=1;", "Decorative frame")
        self.assertEqual([("warning", "e")], self.through(frame))  # the frame is crossed by design; c still counts
        path = self.diagram(vertex("box", 100, 100, 300, 100, CONTAINER, "Subnet"),
                            vertex("a", 20, 30, 40, 40, value="A", parent="box"), vertex("b", 600, 130, 40, 40, value="B"),
                            edge("e", "a", "b", "flow", points=((200, 150), (500, 150))))
        self.assertEqual([], self.found(path, "V-EDGE-THROUGH"))

    def test_waypoints_of_an_edge_inside_a_container_are_relative_to_it(self) -> None:
        path = self.diagram(vertex("box", 1000, 1000, 600, 300, CONTAINER, "Subnet"),
                            vertex("a", 0, 0, 40, 40, value="A", parent="box"),
                            vertex("b", 400, 0, 40, 40, value="B", parent="box"),
                            vertex("c", 200, 100, 60, 60, value="In the way", parent="box"),
                            edge("e", "a", "b", "flow", points=((20, 130), (420, 130)), parent="box"))
        self.assertEqual([("warning", "e")], self.found(path, "V-EDGE-THROUGH"))


class ModeRules(Case):
    def density(self, count: int, mode: str) -> list[tuple]:
        return self.found(self.diagram(*icons(count), name=f"density-{count}.drawio"), "V-DENSITY", mode)

    def test_budgets(self) -> None:
        self.assertEqual({"COMPACT": 12, "STANDARD": 25, "DETAILED": 40}, check_visual.DENSITY_BUDGET)
        for mode, budget in check_visual.DENSITY_BUDGET.items():
            with self.subTest(mode=mode):
                self.assertEqual([], self.density(budget, mode))
                self.assertEqual([("warning", None)], self.density(budget + 1, mode))

    def test_density_message_never_says_to_shrink(self) -> None:
        report = self.check(self.diagram(*icons(13)), "COMPACT")
        message = next(f["message"] for f in report["findings"] if f["rule"] == "V-DENSITY")
        self.assertIn("Split the view", message)
        self.assertIn("do not shrink icons or text", message)

    def test_boundaries_are_not_counted_as_icons(self) -> None:
        group = ("container=1;collapsible=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;"
                 "fillColor=none;")
        path = self.diagram(vertex("vpc", 0, 0, 2000, 2000, group, "VPC"), *icons(3))
        self.assertEqual({"key": "p1", "name": "Page-1", "icons": 3, "containers": 1, "edges": 0}, self.check(path)["pages"][0])

    def flows(self) -> Path:
        return self.diagram(vertex("a", 0, 0, 80, 40, value="A"), vertex("b", 300, 0, 80, 40, value="B"),
                            edge("bare", "a", "b"), edge("labelled", "a", "b", "HTTPS"),
                            edge("child", "b", "a"), edge_label("child_label", "child", "TCP 5432"),
                            edge("loose", "a", None))

    def test_detailed_asks_for_a_label_on_every_attached_edge(self) -> None:
        report = self.check(self.flows(), "DETAILED")
        found = [f for f in report["findings"] if f["rule"] == "V-FLOW-LABEL"]
        self.assertEqual(["bare"], [f["cell"] for f in found])
        self.assertIn("record the flow as unresolved, do not invent them", found[0]["message"])

    def test_standard_and_compact_do_not_ask_for_flow_labels(self) -> None:
        self.assertEqual([], self.found(self.flows(), "V-FLOW-LABEL", "STANDARD"))
        self.assertEqual([], self.found(self.flows(), "V-FLOW-LABEL", "COMPACT"))

    def edges(self, count: int, *extra: str, name: str = "Page-1") -> Path:
        cells = [vertex("a", 0, 0, 80, 40, value="A"), vertex("b", 300, 0, 80, 40, value="B")]
        cells += [edge(f"e{n}", "a", "b", "HTTPS/443") for n in range(count)]
        return self.write(mxfile(page(*cells, *extra, name=name)), f"edges-{count}-{len(extra)}-{len(name)}.drawio")

    def test_detailed_with_eight_edges_needs_a_communication_matrix(self) -> None:
        self.assertEqual([("warning", None)], self.found(self.edges(8), "V-MATRIX", "DETAILED"))
        self.assertEqual([], self.found(self.edges(7), "V-MATRIX", "DETAILED"))
        self.assertEqual([], self.found(self.edges(8), "V-MATRIX", "STANDARD"))
        self.assertEqual([], self.found(self.edges(8), "V-MATRIX", "COMPACT"))

    def test_a_page_name_or_a_label_naming_the_matrix_satisfies_it(self) -> None:
        self.assertEqual([], self.found(self.edges(8, name="Communication Matrix"), "V-MATRIX", "DETAILED"))
        note = vertex("note", 0, 300, 300, 40, "text;html=1;", "See the <b>communication matrix</b> in the report")
        self.assertEqual([], self.found(self.edges(8, note), "V-MATRIX", "DETAILED"))

    def test_unattached_edges_do_not_count_towards_the_matrix(self) -> None:
        loose = [edge(f"loose{n}", "a", None, "HTTPS") for n in range(5)]
        self.assertEqual([], self.found(self.edges(7, *loose), "V-MATRIX", "DETAILED"))


class ModeSelection(Case):
    def select(self, path: Path | None, requested: str | None = None, audience: str | None = None) -> dict:
        document = check_visual.read_document(path, CHECKER, INDEX) if path else None
        return check_visual.select_mode(document, requested, audience)

    def recorded(self, value: str, *cells: str) -> Path:
        wrapper = (f'<object id="meta" label="Notes" layoutMode="{value}"><mxCell style="text;html=1;" vertex="1" '
                   'parent="1"><mxGeometry x="0" y="900" width="100" height="20" as="geometry" /></mxCell></object>')
        return self.diagram(wrapper, *cells, name=f"recorded-{value}.drawio")

    def test_thresholds_are_named_constants(self) -> None:
        self.assertEqual((25, 6, 4, 0.5, 10, 2),
                         (check_visual.DETAILED_ICONS_ABOVE, check_visual.DETAILED_MIN_DEPTH, check_visual.DETAILED_MIN_EDGES,
                          check_visual.DETAILED_MIN_PROTOCOL_SHARE, check_visual.COMPACT_MAX_ICONS,
                          check_visual.COMPACT_MAX_DEPTH))
        self.assertEqual(("COMPACT", "STANDARD", "DETAILED"), check_visual.MODES)

    def test_default_for_a_new_diagram(self) -> None:
        chosen = self.select(None)
        self.assertEqual(("STANDARD", "default", False), (chosen["mode"], chosen["source"], chosen["changes_mode"]))

    def test_audience_keywords(self) -> None:
        cases = {"Executive briefing": "COMPACT", "the board": "COMPACT", "stakeholder update": "COMPACT",
                 "high-level overview": "COMPACT", "one-page summary": "COMPACT", "network team": "DETAILED",
                 "Security Engineer review": "DETAILED", "implementation guide": "DETAILED", "L3 design": "DETAILED",
                 "l4 flows": "DETAILED", "runbook": "DETAILED", "operations": "DETAILED", "detailed design": "DETAILED",
                 "developers": "STANDARD", "boardroom display": "STANDARD", "": "STANDARD"}
        for audience, mode in cases.items():
            with self.subTest(audience=audience):
                chosen = self.select(None, audience=audience)
                self.assertEqual(mode, chosen["mode"])
                self.assertEqual("audience" if audience else "default", chosen["source"])

    def test_requested_outranks_everything(self) -> None:
        path = self.recorded("DETAILED", *icons(3))
        chosen = self.select(path, requested="compact", audience="network team")
        self.assertEqual(("COMPACT", "requested"), (chosen["mode"], chosen["source"]))
        self.assertTrue(chosen["changes_mode"])
        self.assertIn("the user must have asked for", chosen["reason"])
        self.assertEqual("COMPACT", self.select(None, requested="COMPACT", audience="network team")["mode"])

    def test_requested_equal_to_the_existing_mode_changes_nothing(self) -> None:
        chosen = self.select(self.recorded("DETAILED", *icons(3)), requested="DETAILED")
        self.assertFalse(chosen["changes_mode"])
        self.assertFalse(self.select(None, requested="DETAILED")["changes_mode"])  # a new diagram has no mode to change

    def test_requested_differing_from_the_inferred_mode_is_flagged(self) -> None:
        chosen = self.select(self.diagram(*icons(3)), requested="DETAILED")
        self.assertEqual(("DETAILED", "requested", "COMPACT", True),
                         (chosen["mode"], chosen["source"], chosen["inferred_mode"], chosen["changes_mode"]))

    def test_invalid_request_is_refused(self) -> None:
        with self.assertRaises(check_visual.NotRun):
            self.select(None, requested="HUGE")

    def test_recorded_outranks_inferred_and_audience(self) -> None:
        path = self.recorded("detailed", *icons(3))  # the content alone would be COMPACT
        chosen = self.select(path, audience="executive")
        self.assertEqual(("DETAILED", "recorded", "COMPACT"), (chosen["mode"], chosen["source"], chosen["inferred_mode"]))
        self.assertFalse(chosen["changes_mode"])

    def test_first_recorded_mode_in_document_order_wins(self) -> None:
        second = '<UserObject id="meta2" label="More" layoutMode="COMPACT"><mxCell vertex="1" parent="1" /></UserObject>'
        chosen = self.select(self.recorded("DETAILED", second))
        self.assertEqual(("DETAILED", "recorded"), (chosen["mode"], chosen["source"]))

    def test_invalid_recorded_value_is_reported_and_ignored(self) -> None:
        valid = '<UserObject id="meta2" label="More" layoutMode="Standard"><mxCell vertex="1" parent="1" /></UserObject>'
        chosen = self.select(self.recorded("HUGE", valid, *icons(3)))
        self.assertEqual(("STANDARD", "recorded"), (chosen["mode"], chosen["source"]))
        self.assertEqual(1, len(chosen["invalid_recorded"]))
        self.assertIn("HUGE", chosen["invalid_recorded"][0])
        only_invalid = self.select(self.recorded("HUGE", *icons(3)))
        self.assertEqual(("COMPACT", "inferred"), (only_invalid["mode"], only_invalid["source"]))
        report = self.check(self.recorded("HUGE", *icons(3)), None)
        self.assertTrue(any("HUGE" in note for note in report["notes"]))

    def test_layout_mode_on_a_plain_cell_is_not_a_record(self) -> None:
        path = self.diagram('<mxCell id="x" value="X" layoutMode="DETAILED" style="rounded=0;" vertex="1" parent="1">'
                            '<mxGeometry x="0" y="0" width="80" height="40" as="geometry" /></mxCell>')
        self.assertEqual("inferred", self.select(path)["source"])

    def test_inferred_outranks_audience_so_an_existing_diagram_keeps_its_mode(self) -> None:
        chosen = self.select(self.diagram(*icons(3)), audience="network security engineer runbook")
        self.assertEqual(("COMPACT", "inferred"), (chosen["mode"], chosen["source"]))

    def test_a_file_with_no_content_is_a_new_diagram(self) -> None:
        self.assertEqual(("DETAILED", "audience"),
                         tuple(self.select(self.diagram(), audience="runbook")[k] for k in ("mode", "source")))
        self.assertEqual("default", self.select(self.diagram())["source"])

    def infer(self, *cells: str) -> str:
        self.count = getattr(self, "count", 0) + 1
        return self.select(self.diagram(*cells, name=f"infer-{self.count}.drawio"))["mode"]

    def test_inference_thresholds(self) -> None:
        ends = [vertex("a", 0, 900, 80, 40, value="A"), vertex("b", 300, 900, 80, 40, value="B")]
        self.assertEqual("COMPACT", self.infer(*icons(10), *nested(2)))
        self.assertEqual("STANDARD", self.infer(*icons(11)))
        self.assertEqual("STANDARD", self.infer(*icons(3), *nested(3)))
        self.assertEqual("STANDARD", self.infer(*icons(25)))
        self.assertEqual("DETAILED", self.infer(*icons(26)))
        self.assertEqual("STANDARD", self.infer(*icons(3), *nested(5)))
        self.assertEqual("DETAILED", self.infer(*icons(3), *nested(6)))
        half = [edge(f"e{n}", "a", "b", "HTTPS" if n < 2 else "reads") for n in range(4)]
        self.assertEqual("DETAILED", self.infer(*ends, *half))
        self.assertEqual("STANDARD", self.infer(*ends, *half[:3]))                       # three edges: too few
        self.assertEqual("STANDARD", self.infer(*ends, *half, edge("e9", "a", "b", "x")))  # two of five: under half
        self.assertEqual("COMPACT", self.infer(*ends, *[edge(f"e{n}", "a", "b", "reads") for n in range(6)]))

    def test_inference_reads_the_densest_page(self) -> None:
        path = self.write(mxfile(page(*icons(2), page_id="small", name="Small"),
                                 page(*icons(26), page_id="big", name="Big")))
        document = check_visual.read_document(path, CHECKER, INDEX)
        inferred = check_visual.infer_mode(document)
        self.assertEqual(("DETAILED", "big", 26), (inferred["mode"], inferred["page"], inferred["icons"]))

    def test_check_without_a_mode_says_how_it_was_chosen(self) -> None:
        report = self.check(self.diagram(*icons(3)), None)
        self.assertEqual(("COMPACT", "inferred"), (report["mode"], report["mode_source"]))
        text = check_visual.render_check(report)
        self.assertIn("mode: COMPACT (inferred:", text)
        recorded = self.check(self.recorded("DETAILED", *icons(3)), None)
        self.assertEqual(("DETAILED", "recorded"), (recorded["mode"], recorded["mode_source"]))
        requested = self.check(self.recorded("DETAILED", *icons(3)), "STANDARD")
        self.assertEqual(("STANDARD", "requested", True),
                         (requested["mode"], requested["mode_source"], requested["changes_mode"]))


class Matrix(Case):
    def rows(self, *cells: str, page_key: str | None = None) -> dict:
        report = check_visual.run_matrix(self.diagram(*cells), CHECKER, INDEX, page_key)
        return {row["edge"]: row for row in report["rows"]}

    def ends(self) -> list[str]:
        return [vertex("web", 0, 0, 48, 48, EC2, "Web tier"), vertex("db", 300, 0, 48, 48, S3, "Amazon RDS for PostgreSQL"),
                vertex("anon", 600, 0, 80, 40)]

    def test_protocol_and_port_come_only_from_the_label(self) -> None:
        rows = self.rows(*self.ends(), edge("stated", "web", "db", "TCP/5432 (TLS)"), edge("silent", "web", "db"),
                         edge("prose", "web", "db", "reads orders"))
        self.assertEqual(("TCP, TLS", "5432"), (rows["stated"]["protocol"], rows["stated"]["port"]))
        for name in ("silent", "prose"):  # a PostgreSQL target does not make the flow SQL or 5432
            self.assertEqual(("not stated", "not stated"), (rows[name]["protocol"], rows[name]["port"]))
        self.assertEqual(("Web tier", "Amazon RDS for PostgreSQL"), (rows["stated"]["source"], rows["stated"]["destination"]))

    def test_tokens_and_ports(self) -> None:
        cases = {"HTTPS": (["HTTPS"], []), "https:443": (["HTTPS"], ["443"]), "HTTPS/443": (["HTTPS"], ["443"]),
                 "gRPC over mTLS": (["gRPC", "mTLS"], []), "tcp 1433": (["TCP"], ["1433"]), "53/udp": (["UDP"], ["53"]),
                 "DNS port 53": (["DNS"], ["53"]), "port: 8080": ([], ["8080"]), "10.0.0.5:8443": ([], ["8443"]),
                 "ldaps 636/tcp": (["LDAPS", "TCP"], ["636"]), "IPSEC + bgp": (["IPsec", "BGP"], []),
                 "kafka :9092, :9093": (["Kafka"], ["9092", "9093"]), "amqp": (["AMQP"], []),
                 "SSH, RDP, SQL, MQTT, NFS, SMB, LDAP, ICMP, QUIC, HTTP":
                     (["SSH", "RDP", "SQL", "MQTT", "NFS", "SMB", "LDAP", "ICMP", "QUIC", "HTTP"], []),
                 "route 0.0.0.0/0 to 10.0.0.0/16": ([], []), "HTTP/2": (["HTTP"], []), "HTTP/1.1": (["HTTP"], []),
                 "TLS 1.3": (["TLS"], []), "port 0": ([], []), ":70000": ([], []), ":123456": ([], []),
                 "https://example.test": (["HTTPS"], []), "detcp": ([], []), "5 items": ([], []),
                 "to the internet": ([], []), "[protocol] to private IP": ([], [])}
        for label, expected in cases.items():
            with self.subTest(label=label):
                self.assertEqual(expected, tuple(check_visual.flow_of(label)))

    def test_a_number_that_is_not_a_port_is_never_reported_as_one(self) -> None:
        for label in ("Timeout: 30s", "Latency: 200 ms", "RPO: 15 min", "Weight: 100%", "Step 2: 3 retries",
                      "Sync at 12:30 daily", "Date: 2026", "IPv6 fe80::1", "subnet /24", "10.0.0.0 /16", "50% / 50%",
                      "ExpressRoute 10 Gbps / 2 circuits", "Ratio 1:1", "Timeout:30", "v2: 8 nodes", "TCP 80 ms"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])
        for label in ("HTTP / 2", "QUIC/1", "HTTP 2", "TLS 1", "SMB 3", "NFS 4"):  # versions
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])
        rows = self.rows(*self.ends(), edge("slow", "web", "db", "Timeout: 30s"))
        self.assertEqual(("not stated", "not stated"), (rows["slow"]["protocol"], rows["slow"]["port"]))

    def test_a_port_the_label_states_is_read(self) -> None:
        cases = {"HTTPS 443": (["HTTPS"], ["443"]), "SQL 1433": (["SQL"], ["1433"]), "RDP 3389": (["RDP"], ["3389"]),
                 "Kafka (9092)": (["Kafka"], ["9092"]), "SMTP 25": (["SMTP"], ["25"]), "FTP 21": (["FTP"], ["21"]),
                 "WSS 443": (["WSS"], ["443"]), "port 80-443": ([], ["80-443"]), "TCP 80, 443": (["TCP"], ["80", "443"]),
                 "tcp/80,443": (["TCP"], ["80", "443"]), "ports 8000-8100, 9000": ([], ["8000-8100", "9000"]),
                 "db.internal:5432": ([], ["5432"]), "https://api:8443/v1": (["HTTPS"], ["8443"]),
                 "[fe80::1]:8080": ([], ["8080"]), "localhost:3000": ([], ["3000"]), "TCP 443-80": (["TCP"], []),
                 "TCP 80, 70000": (["TCP"], [])}
        for label, expected in cases.items():
            with self.subTest(label=label):
                self.assertEqual(expected, tuple(check_visual.flow_of(label)))

    def test_direction(self) -> None:
        plain = "rounded=0;html=1;"
        rows = self.rows(*self.ends(), edge("forward", "web", "db", style=plain + "endArrow=block;"),
                         edge("default", "web", "db", style=plain),  # draw.io draws an arrow at the end by default
                         edge("back", "web", "db", style=plain + "startArrow=classic;endArrow=none;"),
                         edge("both", "web", "db", style=plain + "startArrow=block;endArrow=block;"),
                         edge("line", "web", "db", style=plain + "endArrow=none;startArrow=none;"))
        self.assertEqual({"forward": "->", "default": "->", "back": "<-", "both": "<->", "line": "--"},
                         {name: row["direction"] for name, row in rows.items()})

    def test_label_child_cells_are_part_of_the_label(self) -> None:
        rows = self.rows(*self.ends(), edge("e", "web", "db", "replication"), edge_label("l1", "e", "TCP"),
                         edge_label("l2", "e", "<b>5432</b>&nbsp;/tcp"),
                         '<mxCell id="other" value="UDP 53" vertex="1" parent="e"><mxGeometry relative="1" as="geometry" />'
                         '</mxCell>')  # no connectable="0": not a label cell
        self.assertEqual("replication TCP 5432 /tcp", rows["e"]["label"])
        self.assertEqual(("TCP", "5432"), (rows["e"]["protocol"], rows["e"]["port"]))

    def test_unattached_and_unlabelled_ends(self) -> None:
        rows = self.rows(*self.ends(), edge("loose", "web", None, "HTTPS"), edge("ghost", "missing", "db"),
                         edge("anonymous", "web", "anon"))
        self.assertEqual(("Web tier", "(unattached)"), (rows["loose"]["source"], rows["loose"]["destination"]))
        self.assertEqual("(unattached)", rows["ghost"]["source"])
        self.assertEqual("anon", rows["anonymous"]["destination"])  # the cell id when there is no label

    def test_markdown_table(self) -> None:
        path = self.diagram(*self.ends(), edge("e", "web", "db", "HTTPS | 443<br>sync"))
        text = check_visual.render_matrix(check_visual.run_matrix(path, CHECKER, INDEX))
        self.assertIn("| Page | Edge | Source | Destination | Direction | Label | Protocol | Port |", text)
        self.assertIn("| p1 | e | Web tier | Amazon RDS for PostgreSQL | -> | HTTPS \\| 443 sync | HTTPS | not stated |", text)
        self.assertIn("render: not inspected (static check only)", text)

    def test_page_filter(self) -> None:
        path = self.write(mxfile(page(*self.ends(), edge("e1", "web", "db", "HTTPS"), page_id="one", name="One"),
                                 page(*self.ends(), edge("e2", "web", "db", "SSH"), page_id="two", name="Two")))
        both = check_visual.run_matrix(path, CHECKER, INDEX)
        self.assertEqual([("one", "e1"), ("two", "e2")], [(r["page"], r["edge"]) for r in both["rows"]])
        only = check_visual.run_matrix(path, CHECKER, INDEX, "two")
        self.assertEqual([("two", "e2")], [(r["page"], r["edge"]) for r in only["rows"]])
        with self.assertRaises(check_visual.NotRun):
            check_visual.run_matrix(path, CHECKER, INDEX, "three")


class Baseline(Case):
    OLD_DEFECT = vertex("old", 0, 0, 80, 40, BOX + "fontSize=7;", "Old defect")

    def test_existing_defect_does_not_fail(self) -> None:
        original = self.diagram(self.OLD_DEFECT, name="original.drawio")
        updated = self.diagram(self.OLD_DEFECT, vertex("new", 200, 0, 80, 40, value="Added"), name="updated.drawio")
        self.assertEqual("FAIL", self.check(updated)["result"])
        report = self.check(updated, baseline=original)
        self.assertEqual("PASS", report["result"])
        self.assertEqual([("V-FONT", "old")], [(f["rule"], f["cell"]) for f in report["baseline"]["existing"]])
        self.assertEqual([], report["baseline"]["introduced"])
        text = check_visual.render_check(report)
        for line in ("introduced: 0", "existing: 1", "resolved: 0", "result: PASS"):
            self.assertIn(line, text)

    def test_introduced_defect_fails_and_resolved_is_listed(self) -> None:
        original = self.diagram(self.OLD_DEFECT, vertex("fixed", 15, 200, 80, 40, value="Off grid"), name="original.drawio")
        updated = self.diagram(self.OLD_DEFECT, vertex("fixed", 20, 200, 80, 40, value="Off grid"),
                               vertex("new", 200, 0, 80, 40, BOX + "fontSize=6;", "New defect"), name="updated.drawio")
        report = self.check(updated, baseline=original)
        self.assertEqual("FAIL", report["result"])
        self.assertEqual([("V-FONT", "new")], [(f["rule"], f["cell"]) for f in report["baseline"]["introduced"]])
        self.assertEqual([("V-GRID", "fixed")], [(f["rule"], f["cell"]) for f in report["baseline"]["resolved"]])
        self.assertEqual([("V-FONT", "old")], [(f["rule"], f["cell"]) for f in report["baseline"]["existing"]])

    def test_introduced_warning_fails_only_when_strict(self) -> None:
        original = self.diagram(self.OLD_DEFECT, name="original.drawio")
        updated = self.diagram(self.OLD_DEFECT, vertex("new", 205, 0, 80, 40, value="Off grid"), name="updated.drawio")
        self.assertEqual("PASS", self.check(updated, baseline=original)["result"])
        self.assertEqual("FAIL", self.check(updated, baseline=original, strict=True)["result"])
        self.assertEqual("PASS", self.check(original, baseline=updated, strict=True)["result"])  # existing never fails

    def test_an_edit_is_judged_by_the_mode_of_the_original(self) -> None:
        original = self.diagram(*icons(10), name="original.drawio")
        self.assertEqual("COMPACT", check_visual.select_mode(check_visual.read_document(original, CHECKER, INDEX))["mode"])
        for count in (13, 26):
            updated = self.diagram(*icons(count), name=f"updated-{count}.drawio")
            report = self.check(updated, mode=None, baseline=original)
            with self.subTest(icons=count):
                self.assertEqual(("COMPACT", "baseline", True), (report["mode"], report["mode_source"], report["changes_mode"]))
                self.assertIn("V-DENSITY", [f["rule"] for f in report["baseline"]["introduced"]])
                self.assertEqual("FAIL", self.check(updated, mode=None, baseline=original, strict=True)["result"])
        same = self.check(self.diagram(*icons(9), name="smaller.drawio"), mode=None, baseline=original)
        self.assertEqual(("COMPACT", False), (same["mode"], same["changes_mode"]))
        asked = self.check(self.diagram(*icons(13), name="asked.drawio"), mode="STANDARD", baseline=original)
        self.assertEqual(("STANDARD", "requested"), (asked["mode"], asked["mode_source"]))
        self.assertNotIn("V-DENSITY", [f["rule"] for f in asked["baseline"]["introduced"]])

    def test_relabelling_a_neighbour_does_not_make_an_old_overlap_new(self) -> None:
        def pair(name: str, file: str) -> Path:
            return self.diagram(vertex("a", 0, 0, 100, 60, value=name), vertex("b", 50, 30, 100, 60, value="B"), name=file)

        report = self.check(pair("New name", "updated.drawio"), baseline=pair("Old name", "original.drawio"))
        self.assertEqual([], report["baseline"]["introduced"])
        self.assertEqual([], report["baseline"]["resolved"])
        self.assertEqual(["V-OVERLAP"], [f["rule"] for f in report["baseline"]["existing"]])
        self.assertIn("New name", report["baseline"]["existing"][0]["message"])
        self.assertEqual("PASS", report["result"])

    def test_strict_without_a_baseline_fails_on_any_finding(self) -> None:
        path = self.diagram(vertex("a", 5, 0, 80, 40, value="Off grid"))
        self.assertEqual("PASS", self.check(path)["result"])
        self.assertEqual("FAIL", self.check(path, strict=True)["result"])

    def test_pages_that_share_a_name_are_not_mixed_up(self) -> None:
        clean = vertex("old", 0, 0, 80, 40, BOX, "Old defect")
        original = self.write(mxfile(page(self.OLD_DEFECT, page_id=None, name="Same"), page(clean, page_id=None, name="Same")),
                              "original.drawio")
        moved = self.write(mxfile(page(clean, page_id=None, name="Same"), page(self.OLD_DEFECT, page_id=None, name="Same")),
                           "updated.drawio")
        report = self.check(moved, baseline=original)
        self.assertEqual("FAIL", report["result"])
        self.assertEqual([("#2", "old")], [(f["page"], f["cell"]) for f in report["baseline"]["introduced"]])
        self.assertEqual([("#1", "old")], [(f["page"], f["cell"]) for f in report["baseline"]["resolved"]])
        same = self.write(original.read_text(encoding="utf-8"), "copy.drawio")
        unchanged = self.check(same, baseline=original)
        self.assertEqual(("PASS", [("#1", "old")]),
                         (unchanged["result"], [(f["page"], f["cell"]) for f in unchanged["baseline"]["existing"]]))

    def test_a_page_added_in_front_does_not_shift_an_unnamed_page_onto_its_neighbour(self) -> None:
        original = self.write(mxfile(page(self.OLD_DEFECT, page_id=None, name="Runtime")), "original.drawio")
        updated = self.write(mxfile(page(vertex("x", 0, 0, 80, 40, value="X"), page_id=None, name="Cover"),
                                    page(self.OLD_DEFECT, page_id=None, name="Runtime")), "updated.drawio")
        report = self.check(updated, baseline=original)
        self.assertEqual("PASS", report["result"])
        self.assertEqual([("#1", "old")], [(f["page"], f["cell"]) for f in report["baseline"]["existing"]])

    def test_findings_are_compared_as_multisets(self) -> None:
        one = {"severity": "error", "page": "p1", "cell": "a", "rule": "V-FONT", "message": "m"}
        split = check_visual.split_by_baseline([one], [dict(one), dict(one)])
        self.assertEqual(([1], [1], []), tuple([f["count"] for f in split[k]] for k in ("existing", "introduced", "resolved")))

    def test_unreadable_or_identical_baseline_is_not_run(self) -> None:
        path = self.diagram(self.OLD_DEFECT)
        for baseline in (self.tmp / "missing.drawio", self.write("<mxfile><diagram", "broken.drawio"), path):
            with self.subTest(baseline=baseline.name), self.assertRaises(check_visual.NotRun):
                self.check(path, baseline=baseline)


class Documents(Case):
    def compressed(self, *cells: str) -> str:
        deflater = zlib.compressobj(9, zlib.DEFLATED, -15)
        data = deflater.compress(quote(model(*cells), safe="~()*!.'").encode("utf-8")) + deflater.flush()
        return f'<mxfile><diagram id="zip" name="Compressed">{base64.b64encode(data).decode("ascii")}</diagram></mxfile>'

    def test_compressed_page_is_decoded_and_checked(self) -> None:
        path = self.write(self.compressed(vertex("tiny", 0, 0, 80, 40, BOX + "fontSize=7;", "Tiny")))
        report = self.check(path)
        self.assertEqual("FAIL", report["result"])
        self.assertEqual([("zip", "tiny", "V-FONT")], [(f["page"], f["cell"], f["rule"]) for f in report["findings"]])
        self.assertTrue(any("compressed" in note for note in report["notes"]))

    def test_unreadable_compressed_page_is_not_run(self) -> None:
        path = self.write('<mxfile><diagram id="zip" name="Broken">bm90IGRlZmxhdGU=</diagram></mxfile>')
        with self.assertRaises(check_visual.NotRun) as caught:
            self.check(path)
        self.assertIn("page 'zip'", caught.exception.reasons[0])

    def test_files_that_cannot_be_read_or_parsed_are_not_run(self) -> None:
        cases = {"malformed": "<mxfile><diagram><mxGraphModel><root></mxfile>",
                 "doctype": '<!DOCTYPE mxfile [<!ENTITY a "aaaa">]>' + mxfile(page()),
                 "entity": mxfile(page()).replace("<mxfile", "<!ENTITY x 'y'><mxfile"),
                 "other root": "<svg></svg>", "empty": "", "no pages": "<mxfile></mxfile>",
                 "no root": '<mxfile><diagram id="p"><mxGraphModel /></diagram></mxfile>'}
        for name, text in cases.items():
            with self.subTest(case=name), self.assertRaises(check_visual.NotRun):
                self.check(self.write(text, f"{name.replace(' ', '-')}.drawio"))
        with self.assertRaises(check_visual.NotRun):
            self.check(self.tmp / "missing.drawio")
        binary = self.tmp / "binary.drawio"
        binary.write_bytes(b"\xff\xfe\x00\x01")
        with self.assertRaises(check_visual.NotRun):
            self.check(binary)
        with self.assertRaises(check_visual.NotRun):
            self.check(self.tmp)

    def test_bare_model_is_checked(self) -> None:
        path = self.write(model(vertex("tiny", 0, 0, 80, 40, BOX + "fontSize=7;", "Tiny")))
        self.assertEqual([("#1", "tiny")], [(f["page"], f["cell"]) for f in self.check(path)["findings"]])

    def test_page_keys_match_diff_drawio(self) -> None:
        text = mxfile(page(page_id="a", name="One"), page(page_id="dup", name="Two"), page(page_id="dup", name="Three"),
                      page(page_id=None, name="Four"), page(page_id="#9", name="Five"))
        path = self.write(text)
        ours = [p["key"] for p in check_visual.read_document(path, CHECKER, INDEX)["pages"]]
        self.assertEqual(list(diff_drawio.read_document(path)["pages"]), ours)
        self.assertEqual(["a", "#2", "#3", "#4", "#5"], ours)

    def test_wrapped_cells_and_duplicate_ids_are_read(self) -> None:
        wrapped = ('<object id="db" label="Database" owner="data"><mxCell style="rounded=0;fontSize=7;" vertex="1" parent="1">'
                   '<mxGeometry x="0" y="0" width="80" height="40" as="geometry" /></mxCell></object>')
        path = self.diagram(wrapped, vertex("twin", 200, 0, 80, 40, value="First"),
                            vertex("twin", 205, 0, 80, 40, BOX + "fontSize=6;", "Second"))
        self.assertEqual([("V-FONT", "db")], [(f["rule"], f["cell"]) for f in self.check(path)["findings"]])

    def test_output_fields(self) -> None:
        report = self.check(self.diagram(*icons(2), vertex("box", 0, 500, 200, 100, CONTAINER, "Box"),
                                         edge("e", "i0", "i1", "HTTPS")))
        self.assertEqual({"key": "p1", "name": "Page-1", "icons": 2, "containers": 1, "edges": 1}, report["pages"][0])
        self.assertEqual("not inspected (static check only)", report["render"])
        for field in ("file", "mode", "mode_source", "mode_reason", "findings", "counts", "result"):
            self.assertIn(field, report)
        text = check_visual.render_check(report)
        for line in ("mode: STANDARD (requested:", "page p1 'Page-1': icons 2, containers 1, edges 1",
                     "render: not inspected (static check only)", "result: PASS"):
            self.assertIn(line, text)
        json.dumps(report)

    def test_missing_catalog_falls_back_and_says_so(self) -> None:
        copy = self.tmp / "checker" / "check_drawio.py"
        copy.parent.mkdir()
        shutil.copy(CHECKER_DIR / "check_drawio.py", copy)
        checker = check_visual.load_checker(copy)
        index, note = check_visual.load_index(checker, copy)
        self.assertIn("icon catalog", note)
        path = self.diagram(vertex("s3", 100, 100, 48, 60, S3, "Amazon S3"), vertex("ec2", 300, 100, 48, 80, EC2, "EC2"))
        report = check_visual.run_check(path, checker, index, "STANDARD", note=note)
        self.assertEqual([("V-ICON-ASPECT", "s3")], [(f["rule"], f["cell"]) for f in report["findings"] if f["severity"] == "error"])
        self.assertEqual(2, report["pages"][0]["icons"])
        self.assertIn(note, report["notes"])
        self.assertEqual(["check_drawio.py"], sorted(p.name for p in copy.parent.iterdir()))  # no __pycache__ left

    def test_checker_that_cannot_be_loaded_is_not_run(self) -> None:
        broken = self.write("def broken(:\n", "broken.py")
        other = self.write("VALUE = 1\n", "other.py")
        for path in (self.tmp / "absent.py", broken, other, self.tmp):
            with self.subTest(checker=path.name), self.assertRaises(check_visual.NotRun):
                check_visual.load_checker(path)


class Skeletons(Case):
    def test_skeletons_have_no_error_findings_in_standard_mode(self) -> None:
        for skeleton in (AWS_SKELETON, AZURE_SKELETON):
            with self.subTest(skeleton=skeleton.name):
                copy = self.tmp / skeleton.name
                shutil.copy(skeleton, copy)
                report = self.check(copy, "STANDARD")
                errors = [f for f in report["findings"] if f["severity"] == "error"]
                self.assertEqual([], errors, check_visual.render_check(report))
                self.assertEqual("PASS", report["result"])
                self.assertGreater(report["pages"][0]["icons"], 0)
                self.assertGreater(report["pages"][0]["containers"], 0)

    def test_skeleton_matrix_states_only_what_the_labels_say(self) -> None:
        copy = self.tmp / AWS_SKELETON.name
        shutil.copy(AWS_SKELETON, copy)
        rows = {r["edge"]: r for r in check_visual.run_matrix(copy, CHECKER, INDEX)["rows"]}
        self.assertEqual(8, len(rows))
        self.assertEqual(("Internet users", "Internet gateway", "->", "HTTPS", "not stated"),
                         tuple(rows["edge_users_igw"][k] for k in ("source", "destination", "direction", "protocol", "port")))
        self.assertEqual("not stated", rows["edge_s3_endpoint_s3"]["protocol"])


class SecondReview(Case):
    """Labels an independent review showed were misread."""

    def test_a_time_a_ratio_a_status_code_and_a_version_are_not_ports(self) -> None:
        for label in ("SFTP 02:00 nightly", "FTP 23:00 batch", "TCP 1:1 NAT", "Ratio 1.5:1", "sync at 12.30:15", "v1.2:3",
                      "HTTP 200", "HTTP 404", "HTTPS 503", "BGP 65001", "ICMP 8", "TCP 3-way handshake", "SSH 2", "MQTT 5",
                      "Kerberos 5", "LDAP 3", "NTP 4"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])

    def test_a_port_written_last_in_its_phrase_is_read(self) -> None:
        for label, port in (("MS SQL, TCP 1433", "1433"), ("Kibana: HTTPS 443", "443"), ("tbl sync, TCP 443", "443"),
                            ("HTTPS 443", "443"), ("MQTT 8883", "8883"), ("SSH 22", "22"), ("TCP 443 https", "443"),
                            ("db.internal:5432", "5432"), ("10.0.0.5:443", "443"), ("api-1.prod:8080", "8080"),
                            ("TCP/5432 (TLS)", "5432"), ("via the gateway, HTTPS 443", "443"), ("HTTPS 443, to the API", "443"),
                            ("Kafka (9092)", "9092"), ("HTTPS 443.", "443"), ("ldaps 636/tcp", "636")):
            with self.subTest(label=label):
                self.assertEqual([port], check_visual.flow_of(label)[1])

    def test_a_number_followed_by_a_word_it_may_count_is_not_stated(self) -> None:
        # Stricter than the first version of this rule, which read these as ports: no list of nouns can tell a port
        # followed by a remark from a number that counts the next word, so the checker says "not stated".
        for label in ("TCP 1433 MS SQL", "HTTPS 443 Kibana", "TCP 443 tbl sync", "TCP 3306 MB4"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])

    def test_a_real_unit_still_hides_the_number(self) -> None:
        for label in ("TCP 30 ms", "HTTPS 5 GB", "TCP 10 Mbps", "HTTPS 30s", "TCP 5 min"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])

    def test_an_empty_value_for_an_option_of_another_action_is_refused(self) -> None:
        clean = str(self.diagram(vertex("a", 0, 0, 80, 40, value="A"), name="clean.drawio"))
        for args in ((clean, "--audience", ""), (clean, "--page", ""), ("--matrix", clean, "--mode", "")):
            with self.subTest(args=args):
                self.assertEqual(2, self.cli(*args).returncode)


class UnrelatedNumbers(Case):
    """A number that is not written as a port is never reported as one."""

    def test_counts_measures_and_years_are_not_ports(self) -> None:
        for label in ("Kafka 3 brokers", "Kafka 1 broker", "TCP 3 retries", "SQL 2019", "SQL 2022 Always On", "UDP 1500 MTU",
                      "TCP 1460 MSS", "HTTPS 2 replicas", "AMQP 5 consumers", "gRPC 4 workers", "TCP 3 AZs", "HTTPS 200 RPS",
                      "Redis 6 nodes", "3 subnets", "version 12", "200 OK", "2 x NAT", "Tier 1", "10 GbE"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])

    def test_the_port_beside_a_count_is_still_read(self) -> None:
        for label, ports in (("3 replicas, HTTPS 443", ["443"]), ("3 brokers, Kafka 9092", ["9092"]), ("2 replicas; TCP 80", ["80"]),
                             ("TCP 443 https", ["443"]), ("SQL 1433", ["1433"]), ("2 replicas: TCP 5432", ["5432"]),
                             ("HTTPS 443 and gRPC 50051", ["443", "50051"]), ("TCP 80, 443", ["80", "443"]),
                             ("TCP 8000-8100", ["8000-8100"])):
            with self.subTest(label=label):
                self.assertEqual(ports, check_visual.flow_of(label)[1])

    def test_a_list_or_a_range_is_read_whole_or_not_at_all(self) -> None:
        # Never a part of what was written: "TCP 80, 2 replicas" used to give 80, and "HTTPS 10,000 users" gave 10.
        for label in ("TCP 8000-8100 connections", "TCP 80, 443 requests", "ports 80, 443 listeners", "HTTPS 10,000 users",
                      "TCP 2-4 replicas", "Kafka 3, 5 brokers", "TCP 1,500 MTU", "TCP 80, 2 replicas", "Kafka 9092, 3 brokers"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])

    def test_lists_of_versions_status_codes_and_separated_thousands_are_not_ports(self) -> None:
        # What the fourth independent reading found at the end of a label, where the phrase rule alone lets a number through.
        for label in ("HTTP 1, 2", "HTTP/2, 3", "SMB 2, 3", "NFS 3, 4", "SNMP 1, 2, 3", "MQTT 3, 5", "NFS 3-4", "SMB 2-3", "TLS 1-3",
                      "HTTP 200, 404", "HTTPS 200, 201", "HTTP 200-299", "HTTP 500-599", "HTTP 418", "HTTP 405", "HTTP 206",
                      "HTTP 422", "HTTP 501", "HTTP 100", "TCP 10,500", "Kafka 12,500", "Kafka 12,500.", "UDP 1,500",
                      "ports 10,500", "1,500/udp", "2-3/tcp", "TCP 3 ports", "Kafka 3 ports", "exposes TCP 2 ports",
                      "TCP 4 via ports", "TCP 3 and UDP 2 flows", "TCP 100 and UDP 200 Mbps", "1. TCP 2. UDP 3. DNS",
                      "1. TCP\n2. UDP\n3. DNS", "1. HTTPS 2. gRPC 3. Kafka", "a) TCP 1) UDP 2)", "TCP\n1", "TCP\r\n1"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])
        for label, ports in (("SQL 2019, 1433", ["1433"]), ("HTTPS 443", ["443"]), ("HTTP 80, 8080", ["80", "8080"]),
                             ("TCP 80,443", ["80", "443"]), ("TCP 80, 8080", ["80", "8080"]), ("(TCP 443)", ["443"]),
                             ("Kafka (9092)", ["9092"]), ("HTTPS 443 and gRPC 50051", ["443", "50051"]), ("TCP 443 https", ["443"]),
                             ("HTTPS 443\nTCP 5432", ["443", "5432"]), ("port 8080", ["8080"]), ("ports: 80, 443", ["80", "443"])):
            with self.subTest(label=label):
                self.assertEqual(ports, check_visual.flow_of(label)[1])

    def test_a_version_or_status_beside_a_port_is_dropped_and_the_port_kept(self) -> None:
        for label, ports in (("HTTP 2, 3, 80", ["80"]), ("SSH 2, 22", ["22"]), ("MQTT 5, 1883", ["1883"]), ("SMB 2-3, 445", ["445"]),
                             ("HTTPS 2, 443", ["443"]), ("HTTP 404, 80", ["80"]), ("HTTP 499", []), ("HTTP 520", []), ("HTTP 444", []),
                             ("HTTP 100-599", []), ("HTTPS 443", ["443"]), ("HTTP 8080", ["8080"]), ("HTTP 80", ["80"])):
            with self.subTest(label=label):
                self.assertEqual(ports, check_visual.flow_of(label)[1])

    def test_what_follows_the_next_protocol_or_the_word_port_must_end_its_phrase_too(self) -> None:
        for label in ("TCP 3 ports 80 open", "TCP 3 port 80 or 81", "TCP 2 on port 2 hosts", "TCP 7 ports 10,500 pkts",
                      "TCP 7 via port 5x", "TCP 3 and UDP 2 and DNS 4 flows", "TCP 3 TCP 4 TCP 5 flows", "TCP 3 and UDP 2 TCP flows",
                      "TCP 3 and UDP 2 via", "TCP 3 (TLS) sessions"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])

    def test_a_long_list_followed_by_a_word_is_read_in_linear_time(self) -> None:
        import time
        started = time.perf_counter()
        for label in ("TCP 1" + ", 2" * 200 + " x", "port 1" + ", 2" * 200 + " x",
                      "TCP " + ", ".join(str(8000 + n) for n in range(300)) + " open"):
            self.assertEqual([], check_visual.flow_of(label)[1])
        self.assertEqual(["1"], check_visual.flow_of("TCP 1," + " " * 100_000 + "x")[1])
        self.assertLess(time.perf_counter() - started, 5)

    def test_a_number_in_one_label_cell_is_not_joined_to_a_protocol_in_another(self) -> None:
        self.assertEqual((["TCP"], []), check_visual.flow_of(["TCP", "1"]))
        self.assertEqual((["HTTPS", "TCP"], ["443"]), check_visual.flow_of(["HTTPS 443", "TCP", "2"]))

    def test_the_word_port_before_a_long_run_of_spaces_is_read_in_linear_time(self) -> None:
        import time
        started = time.perf_counter()
        self.assertEqual([], check_visual.flow_of("port" + " " * 100_000 + "x")[1])
        self.assertEqual([], check_visual.flow_of("port" + " " * 50_000 + ":" + " " * 50_000 + "x")[1])
        self.assertLess(time.perf_counter() - started, 5)

    def test_only_a_number_that_ends_its_phrase_is_a_port(self) -> None:
        # What a third independent reading found: joining words, protocol names used as adjectives, other separators,
        # words in other scripts and punctuation in front of the counted word. Two of these were read as ports by
        # earlier versions of this rule ("TCP 5432 to 2 replicas", "HTTPS 443 (3 replicas)"); they are "not stated" now.
        for label in ("TCP 3 to 5 brokers", "TCP 2 in 3 zones", "HTTPS 6 in 8 zones", "TCP 3 and 5 nodes", "TCP 3 via 2 hops",
                      "TCP 10 to 20 connections", "TCP 1024 to 65535 clients", "TCP 1 to N", "TCP 3 in parallel", "TCP 5 on demand",
                      "TCP 3 tcp nodes", "TCP 5 http requests", "Kafka 3 kafka brokers", "TCP 3 (tls nodes)",
                      "TCP 8000\u20138100 connections", "TCP 8000 \u2013 8100", "TCP 2\u20134 replicas", "TCP 10 000 users",
                      "TCP 80 3 brokers", "TCP 3 (2 nodes)", "TCP 3/5 healthy", "TCP 3 & 5 brokers", "TCP 3 * 2 nodes",
                      "TCP 80; 443 requests", "TCP 80/443 requests", "kafka :9092, :9093 listeners",
                      "TCP 3 \u0443\u0437\u043b\u0430", "TCP 3 \u00e9tapes", "TCP 3 \u00d7 nodes", "TCP 3: brokers", "TCP 3 = brokers",
                      "TCP 3 - brokers", "TCP 3 [nodes]", "TCP 3 \"brokers\"", "TCP 3 #nodes", "TCP (3) nodes", "TCP 3\u200bbrokers",
                      "TCP 5432 to 2 replicas", "HTTPS 443 (3 replicas)", "HTTPS 443 via the gateway", "TCP 80 and 443"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])

    def test_counts_in_any_case_spelling_or_punctuation_are_not_ports(self) -> None:
        for label in ("Kafka 3 Brokers", "Kafka 3 BROKERS", "Kafka 12 Partitions", "TCP 2 Replicas", "TCP 3 Zones", "UDP 1500 mtu",
                      "TCP 1400 mss", "TCP 3 azs", "TCP 100 qps", "TCP 4 CPUs", "TCP 2 NICs", "TCP 2 VMs", "TCP 2 IPs",
                      "TCP 2 listener", "TCP 2 tunnel", "TCP 30 second timeout", "TCP 5 minute timeout", "UDP 1500 byte MTU",
                      "TCP 10 GbE", "DNS 300 TTL", "TCP 3 (nodes)", "TCP 3+ nodes", "Kafka 3 x brokers", "TCP 2 of 3",
                      "TCP 2 or 3 replicas", "TCP /24", "SQL 2019, 2022", "SQL 2019-2022", "SQL 1999", "SQL 2045"):
            with self.subTest(label=label):
                self.assertEqual([], check_visual.flow_of(label)[1])


class CommandLine(Case):
    def test_an_option_of_another_action_is_refused(self) -> None:
        clean = str(self.diagram(vertex("a", 0, 0, 80, 40, value="A"), name="clean.drawio"))
        for args in ((clean, "--requested", "COMPACT"), (clean, "--audience", "the board"), (clean, "--page", "p1"),
                     ("--select-mode", clean, "--mode", "DETAILED"), ("--select-mode", clean, "--strict"),
                     ("--matrix", clean, "--baseline", clean)):
            with self.subTest(args=args[1:]):
                done = self.cli(*args)
                self.assertEqual(2, done.returncode)
                self.assertIn("does not apply", done.stderr)

    def test_exit_codes(self) -> None:
        clean = self.diagram(vertex("a", 0, 0, 80, 40, value="A"), name="clean.drawio")
        warned = self.diagram(vertex("a", 5, 0, 80, 40, value="A"), name="warned.drawio")
        failing = self.diagram(vertex("a", 0, 0, 80, 40, BOX + "fontSize=7;", "A"), name="failing.drawio")
        broken = self.write("<mxfile><diagram", "broken.drawio")
        doctype = self.write('<!DOCTYPE mxfile [<!ENTITY a "aaaa">]>' + mxfile(page()), "doctype.drawio")
        cases = [((str(clean),), 0, "result: PASS"), ((str(warned),), 0, "result: PASS"),
                 ((str(warned), "--strict"), 1, "result: FAIL"), ((str(failing), "--mode", "standard"), 1, "result: FAIL"),
                 ((str(failing), "--baseline", str(failing.with_name("copy.drawio"))), 0, "result: PASS"),
                 ((str(warned), "--baseline", str(clean), "--strict"), 1, "result: FAIL"),
                 ((str(broken),), 2, "result: VISUAL_CHECK_NOT_RUN"), ((str(doctype),), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 ((str(self.tmp / "missing.drawio"),), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 ((str(clean), "--mode", "HUGE"), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 ((str(clean), "--checker", str(self.tmp / "no_checker.py")), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 ((str(clean), "--baseline", str(broken)), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 (("--select-mode",), 0, "mode: STANDARD"), (("--select-mode", "--audience", "board"), 0, "mode: COMPACT"),
                 (("--select-mode", str(clean), "--requested", "DETAILED"), 0, "changes_mode: true"),
                 (("--select-mode", "--requested", "HUGE"), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 (("--select-mode", str(clean), "--requested", "HUGE"), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 (("--select-mode", str(broken)), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 (("--matrix", str(clean)), 0, "| Page | Edge |"), (("--matrix", str(broken)), 2, "result: VISUAL_CHECK_NOT_RUN"),
                 (("--matrix", str(clean), "--page", "nope"), 2, "result: VISUAL_CHECK_NOT_RUN")]
        shutil.copy(failing, failing.with_name("copy.drawio"))
        for args, code, expected in cases:
            with self.subTest(args=[Path(a).name for a in args]):
                done = self.cli(*args)
                self.assertEqual(code, done.returncode, done.stdout + done.stderr)
                self.assertIn(expected, done.stdout)
                self.assertNotIn("Traceback", done.stdout + done.stderr)
                if code == 2:
                    self.assertIn("not run: ", done.stdout)

    def test_usage_errors_exit_two(self) -> None:
        for args in ((), ("--matrix",), ("--select-mode", "--matrix", "x.drawio")):
            with self.subTest(args=args):
                done = self.cli(*args)
                self.assertEqual(2, done.returncode)
                self.assertNotIn("Traceback", done.stderr)

    def test_json_output(self) -> None:
        failing = self.diagram(vertex("a", 0, 0, 80, 40, BOX + "fontSize=7;", "A"), edge("e", "a", "a", "HTTPS/443"))
        done = self.cli(str(failing), "--json", "--mode", "DETAILED")
        report = json.loads(done.stdout)
        self.assertEqual((1, "FAIL", "DETAILED", "requested", "not inspected (static check only)"),
                         (done.returncode, report["result"], report["mode"], report["mode_source"], report["render"]))
        self.assertEqual([{"severity": "error", "page": "p1", "cell": "a", "rule": "V-FONT"}],
                         [{k: f[k] for k in ("severity", "page", "cell", "rule")} for f in report["findings"]])
        based = json.loads(self.cli(str(failing), "--json", "--baseline", str(self.diagram(name="empty.drawio"))).stdout)
        self.assertEqual({"existing", "introduced", "resolved", "file"}, set(based["baseline"]))
        selection = json.loads(self.cli("--select-mode", str(failing), "--requested", "COMPACT", "--json").stdout)
        # One edge that states a protocol is neither COMPACT (a flow is stated) nor DETAILED (fewer than four edges).
        self.assertEqual(("COMPACT", "requested", "STANDARD", True),
                         (selection["mode"], selection["source"], selection["inferred_mode"], selection["changes_mode"]))
        matrix = json.loads(self.cli("--matrix", str(failing), "--json").stdout)
        self.assertEqual([("HTTPS", "443")], [(r["protocol"], r["port"]) for r in matrix["rows"]])
        not_run = self.cli(str(self.tmp / "missing.drawio"), "--json")
        self.assertEqual((2, "VISUAL_CHECK_NOT_RUN"), (not_run.returncode, json.loads(not_run.stdout)["result"]))

    def test_non_ascii_labels_do_not_break_the_output(self) -> None:
        path = self.diagram(vertex("a", 0, 0, 80, 40, value="Zone \u2460 \u6771\u4eac"), vertex("b", 300, 0, 80, 40, value="B"),
                            edge("e", "a", "b", "HTTPS \u2192 443"))
        for args in ((str(path),), ("--matrix", str(path))):
            done = self.cli(*args)
            self.assertEqual(0, done.returncode, done.stderr)
            self.assertNotIn("Traceback", done.stderr)

    def snapshot(self) -> dict:
        folders = (self.tmp, SCRIPT.parent, CHECKER_DIR)
        return {str(p): (p.read_bytes() if p.is_file() else None) for folder in folders for p in sorted(folder.rglob("*"))}

    def test_the_script_never_writes(self) -> None:
        original = self.diagram(vertex("a", 0, 0, 80, 40, BOX + "fontSize=7;", "A"), name="original.drawio")
        updated = self.diagram(vertex("a", 5, 0, 80, 40, value="A"), vertex("b", 300, 0, 80, 40, value="B"),
                               edge("e", "a", "b", "HTTPS/443"), name="updated.drawio")
        broken = self.write("<mxfile><diagram", "broken.drawio")
        aws = self.tmp / AWS_SKELETON.name
        shutil.copy(AWS_SKELETON, aws)
        before = self.snapshot()
        for args in ((str(updated),), (str(updated), "--baseline", str(original), "--strict", "--json"), (str(aws),),
                     (str(aws), "--mode", "DETAILED"), ("--select-mode", str(aws), "--requested", "COMPACT"),
                     ("--select-mode", "--audience", "executive"), ("--matrix", str(aws)), ("--matrix", str(updated), "--json"),
                     (str(broken),)):
            self.cli(*args)
        self.assertEqual(before, self.snapshot())


if __name__ == "__main__":
    unittest.main()
