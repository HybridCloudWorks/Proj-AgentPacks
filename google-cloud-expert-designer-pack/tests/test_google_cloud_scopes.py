"""How Google Cloud scopes nest in the diagrams this pack ships. Offline: standard library only, no draw.io, network or
Google Cloud access.

The pack's own checker (check_drawio.py) proves structure and icon currency; it does not know that a VPC network is
global or that a subnet is regional. These tests do: they read the containment of every boundary frame in the skeleton
template and in the fixtures, and hold it to items 10 and 11 of google-cloud-xml-checklist.md:

* resource hierarchy: organization > folder > project, as real containers, and no project frame inside another;
* a VPC network is global: its frame's parent is a project frame and it has no region frame among its ancestors;
* a subnet is regional: its frame's parent is a region frame of its VPC network and it has no zone frame among its
  ancestors; every zone frame has a region frame among its ancestors;
* Shared VPC: the host project's frame holds the VPC network, a service project's resources are not descendants of the
  host project's frame, the project frames are siblings, and a labelled edge joins each service-project resource to an
  attachment in the host project's subnet.

A frame is recognised by its label (`Organization:`, `Folder:`, `Project:`, `VPC network:`, `Region:`, `Subnet:`, `Zone`)
on a vertex that is not a library shape. Each rule is then shown to fail on a copy of a pack diagram, changed in memory,
that breaks it: a VPC network drawn inside a region, a subnet drawn inside a zone, and so on. No pack file is modified.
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
CHECKER = SKILLS / "diagram-validation-and-evidence" / "scripts" / "check_drawio.py"
VISUAL = SKILLS / "drawio-visual-quality-and-preservation" / "scripts" / "check_visual.py"
CATALOG = json.loads((CHECKER.parent / "icon_catalog.json").read_text(encoding="utf-8"))
SKELETON = ROOT / "templates" / "google-cloud-diagram-skeleton.drawio"
MINIMAL = ROOT / "tests" / "fixtures" / "minimal.drawio"
HIERARCHY = ROOT / "tests" / "fixtures" / "resource-hierarchy.drawio"
SHARED_VPC = ROOT / "tests" / "fixtures" / "shared-vpc.drawio"
DRAWIO = sorted(p for p in ROOT.rglob("*.drawio") if "dist" not in p.relative_to(ROOT).parts)

PREFIXES = {"Organization": "organization", "Folder": "folder", "Project": "project", "VPC network": "vpc", "Region": "region",
            "Subnet": "subnet", "Zone": "zone"}
FRAME_LABEL = re.compile(r"^(Organization|Folder|Project|VPC network|Region|Subnet|Zone)\b")
# Which frame may be the parent of which. "page" is a layer: the frame is drawn at page level.
ALLOWED_PARENT = {
    "organization": {"page"},
    "folder": {"organization", "folder"},
    "project": {"organization", "folder", "page"},
    "vpc": {"project"},
    "region": {"vpc", "project"},
    "subnet": {"region"},
    "zone": {"subnet", "region"},
}


def style_of(cell: ET.Element) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in (cell.get("style") or "").split(";"):
        if part:
            key, _, value = part.partition("=")
            out[key] = value
    return out


def text_of(label: str | None) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label or "")).strip()


def load(path: Path) -> dict[str, ET.Element]:
    """The cells of a one-page diagram by ID. A cell wrapped in an object takes the wrapper's ID and label."""
    diagrams = list(ET.parse(path).getroot().iter("diagram"))
    assert len(diagrams) == 1, f"{path.name}: {len(diagrams)} pages"
    cells: dict[str, ET.Element] = {}
    for child in diagrams[0].find("mxGraphModel").find("root"):
        cell = child if child.tag == "mxCell" else child.find("mxCell")
        if child is not cell:
            cell.set("id", child.get("id") or "")
            cell.set("value", child.get("label") or "")
        cells[cell.get("id")] = cell
    return cells


def changed(path: Path, **parents: str) -> dict[str, ET.Element]:
    """A copy of the diagram, in memory, with these cells moved to these parents."""
    cells = load(path)
    for cell, parent in parents.items():
        assert cell in cells and parent in cells, (cell, parent)
        cells[cell].set("parent", parent)
    return cells


def kind(cell: ET.Element) -> str | None:
    """The scope a frame's label names, or None for a cell that is not a boundary frame."""
    if cell.get("vertex") != "1" or "shape" in style_of(cell):
        return None
    match = FRAME_LABEL.match(text_of(cell.get("value")))
    return PREFIXES[match.group(1)] if match else None


def ancestors(cells: dict[str, ET.Element], cell: str) -> list[str]:
    """The IDs of the cell's containers, nearest first, without the layer and the root."""
    chain, cursor = [], cells[cell].get("parent")
    while cursor in cells and cursor not in chain and cells[cursor].get("vertex") == "1":
        chain.append(cursor)
        cursor = cells[cursor].get("parent")
    return chain


def frames(cells: dict[str, ET.Element], wanted: str) -> list[str]:
    return [cid for cid, cell in cells.items() if kind(cell) == wanted]


def resources(cells: dict[str, ET.Element]) -> list[str]:
    """Every vertex that is not a boundary frame and sits inside one: icons and neutral shapes."""
    return [cid for cid, cell in cells.items() if cell.get("vertex") == "1" and kind(cell) is None and ancestors(cells, cid)]


def scope_findings(cells: dict[str, ET.Element]) -> list[tuple[str, str]]:
    """(rule, cell) for every boundary frame that breaks the way Google Cloud scopes nest. Empty for a correct diagram."""
    found: list[tuple[str, str]] = []
    kinds = {cid: kind(cell) for cid, cell in cells.items()}
    for cid, cell in cells.items():
        this = kinds[cid]
        if this is None:
            continue
        if style_of(cell).get("container") != "1":
            found.append(("frame-is-not-a-container", cid))
        chain = ancestors(cells, cid)
        above = [kinds[a] for a in chain]
        parent = above[0] if above else "page"
        if chain and kinds[chain[0]] is None:
            parent = "not-a-boundary"
        if parent not in ALLOWED_PARENT[this]:
            found.append((f"{this}-parent-is-{parent}", cid))
        if this in above:
            found.append((f"{this}-inside-{this}", cid))
        if this == "vpc" and "region" in above:
            found.append(("vpc-network-inside-region", cid))
        if this == "vpc" and "zone" in above:
            found.append(("vpc-network-inside-zone", cid))
        if this == "subnet" and "zone" in above:
            found.append(("subnet-inside-zone", cid))
        if this == "subnet" and "vpc" not in above:
            found.append(("subnet-outside-vpc-network", cid))
        if this == "zone" and "region" not in above:
            found.append(("zone-without-region", cid))
        if this in ("vpc", "region", "subnet", "zone") and "project" not in above:
            found.append((f"{this}-outside-project", cid))
        if this in ("organization", "folder", "project") and {"vpc", "region", "subnet", "zone"} & set(above):
            found.append((f"{this}-inside-network-scope", cid))
    return found


def role(cells: dict[str, ET.Element], project: str) -> str | None:
    label = text_of(cells[project].get("value"))
    return "host" if "(host project)" in label else "service" if "(service project)" in label else None


def shared_vpc_findings(cells: dict[str, ET.Element]) -> list[tuple[str, str]]:
    """(rule, cell) for every way a Shared VPC diagram mixes network ownership and resource ownership."""
    found: list[tuple[str, str]] = []
    kinds = {cid: kind(cell) for cid, cell in cells.items()}
    hosts = [p for p in frames(cells, "project") if role(cells, p) == "host"]
    services = [p for p in frames(cells, "project") if role(cells, p) == "service"]
    if len(hosts) != 1:
        return [("not-exactly-one-host-project", ",".join(hosts))]
    host = hosts[0]
    if not services:
        found.append(("no-service-project", host))
    if not [v for v in frames(cells, "vpc") if cells[v].get("parent") == host]:
        found.append(("host-project-without-the-network", host))
    for project in services:
        inside = [cid for cid in cells if project in ancestors(cells, cid)]
        for cid in inside:
            if kinds[cid] in ("vpc", "subnet"):
                found.append(("network-drawn-in-service-project", cid))
        if not [cid for cid in inside if cid in resources(cells)]:
            found.append(("service-project-without-resources", project))
        if cells[project].get("parent") != cells[host].get("parent"):
            found.append(("project-frames-are-not-siblings", project))
    host_subnets = [s for s in frames(cells, "subnet") if host in ancestors(cells, s)]
    attached = set()
    for cid, cell in cells.items():
        if cell.get("edge") != "1":
            continue
        source, target = cell.get("source"), cell.get("target")
        if kinds.get(source) or kinds.get(target):
            found.append(("edge-attached-to-a-boundary", cid))
            continue
        owners = {end: next((p for p in ancestors(cells, end) if kinds[p] == "project"), None) for end in (source, target)}
        if {role(cells, owner) for owner in owners.values() if owner} != {"host", "service"}:
            continue
        service_end, host_end = (source, target) if role(cells, owners[source]) == "service" else (target, source)
        if not set(ancestors(cells, host_end)) & set(host_subnets):
            found.append(("attachment-is-not-in-the-host-subnet", cid))
        if not text_of(cell.get("value")):
            found.append(("attachment-edge-without-label", cid))
        attached.add(owners[service_end])
    for project in services:
        if project not in attached:
            found.append(("service-project-not-attached-to-the-host-subnet", project))
    return found


class ResourceHierarchy(unittest.TestCase):
    """Organization > folder > project."""

    def test_skeleton_nests_the_project_in_the_organization(self):
        cells = load(SKELETON)
        self.assertEqual(["org_main"], frames(cells, "organization"))
        self.assertEqual(["project_workload"], frames(cells, "project"))
        self.assertEqual("1", cells["org_main"].get("parent"), "the organization is not at page level")
        self.assertEqual("org_main", cells["project_workload"].get("parent"))
        self.assertEqual([], frames(cells, "folder"), "the skeleton has no folder; the fixture below covers one")

    def test_fixture_nests_organization_folder_project_in_that_order(self):
        cells = load(HIERARCHY)
        self.assertEqual((["org_example"], ["folder_workloads"], ["project_app", "project_data"]),
                         (frames(cells, "organization"), frames(cells, "folder"), frames(cells, "project")))
        self.assertEqual("1", cells["org_example"].get("parent"))
        self.assertEqual("org_example", cells["folder_workloads"].get("parent"))
        for project in ("project_app", "project_data"):
            self.assertEqual(["folder_workloads", "org_example"], ancestors(cells, project), project)

    def test_hierarchy_frames_are_real_containers(self):
        for path in DRAWIO:
            cells = load(path)
            for cid in cells:
                if kind(cells[cid]) in ("organization", "folder", "project"):
                    with self.subTest(file=path.name, cell=cid):
                        style = style_of(cells[cid])
                        self.assertEqual(("1", "0", "0"), (style.get("container"), style.get("collapsible"), style.get("recursiveResize")))
                        self.assertTrue([c for c in cells.values() if c.get("parent") == cid], "a hierarchy frame with nothing in it")

    def test_a_project_has_one_parent_and_no_project_is_inside_another(self):
        for path in DRAWIO:
            cells = load(path)
            for project in frames(cells, "project"):
                with self.subTest(file=path.name, cell=project):
                    above = [kind(cells[a]) for a in ancestors(cells, project)]
                    self.assertNotIn("project", above, "a project frame inside another project frame")
                    self.assertIn(above[:1], ([], ["organization"], ["folder"]))
                    self.assertLessEqual(set(above), {"organization", "folder"}, "a project frame inside a network or location frame")

    def test_every_resource_is_owned_by_exactly_one_project(self):
        for path in DRAWIO:
            cells = load(path)
            for cid in resources(cells):
                with self.subTest(file=path.name, cell=cid):
                    owners = [a for a in ancestors(cells, cid) if kind(cells[a]) == "project"]
                    self.assertEqual(1, len(owners), f"{cid} is in {owners}")

    def test_no_pack_diagram_breaks_a_scope_rule(self):
        for path in DRAWIO:
            with self.subTest(file=path.name):
                self.assertEqual([], scope_findings(load(path)))

    def test_a_project_drawn_inside_another_project_is_detected(self):
        cells = changed(HIERARCHY, project_data="project_app")
        self.assertIn(("project-inside-project", "project_data"), scope_findings(cells))
        self.assertIn(("project-parent-is-project", "project_data"), scope_findings(cells))

    def test_a_folder_drawn_inside_a_project_and_an_organization_drawn_inside_a_folder_are_detected(self):
        cells = changed(HIERARCHY, project_app="org_example", folder_workloads="project_app")
        self.assertIn(("folder-parent-is-project", "folder_workloads"), scope_findings(cells))
        cells = load(HIERARCHY)
        cells["folder_workloads"].set("parent", "1")
        cells["org_example"].set("parent", "folder_workloads")
        self.assertIn(("organization-parent-is-folder", "org_example"), scope_findings(cells))

    def test_a_project_drawn_inside_a_region_is_detected(self):
        cells = changed(HIERARCHY, project_data="region_eu")
        self.assertIn(("project-inside-network-scope", "project_data"), scope_findings(cells))

    def test_a_frame_that_is_not_a_container_is_detected(self):
        cells = load(HIERARCHY)
        cells["folder_workloads"].set("style", cells["folder_workloads"].get("style").replace("container=1;", "container=0;"))
        self.assertIn(("frame-is-not-a-container", "folder_workloads"), scope_findings(cells))


class GlobalVpcNetwork(unittest.TestCase):
    """A VPC network is global: in its project, never inside a region."""

    def test_the_parent_of_every_vpc_network_frame_is_a_project_frame(self):
        seen = 0
        for path in DRAWIO:
            cells = load(path)
            for vpc in frames(cells, "vpc"):
                seen += 1
                with self.subTest(file=path.name, cell=vpc):
                    self.assertEqual("project", kind(cells[cells[vpc].get("parent")]))
                    self.assertIn("(global)", text_of(cells[vpc].get("value")))
        self.assertEqual(3, seen, "skeleton, hierarchy fixture and Shared VPC fixture each draw one VPC network")

    def test_no_vpc_network_frame_has_a_region_or_a_zone_among_its_ancestors(self):
        for path in DRAWIO:
            cells = load(path)
            for vpc in frames(cells, "vpc"):
                with self.subTest(file=path.name, cell=vpc):
                    above = {kind(cells[a]) for a in ancestors(cells, vpc)}
                    self.assertEqual(set(), above & {"region", "zone", "subnet", "vpc"})

    def test_one_vpc_network_frame_holds_a_region_frame_for_each_region(self):
        cells = load(HIERARCHY)
        self.assertEqual(["vpc_app"], frames(cells, "vpc"))
        self.assertEqual(["region_eu", "region_us"], [r for r in frames(cells, "region") if cells[r].get("parent") == "vpc_app"])
        self.assertEqual(["project_app"], ancestors(cells, "vpc_app")[:1])

    def test_skeleton_keeps_global_and_managed_resources_out_of_the_vpc_network(self):
        cells = load(SKELETON)
        self.assertEqual("project_workload", cells["vpc_main"].get("parent"))
        self.assertEqual("project_workload", cells["lb_external"].get("parent"), "the global load balancer is not at project level")
        self.assertEqual(["region_managed", "project_workload", "org_main"], ancestors(cells, "sql_main"))
        self.assertNotIn("vpc_main", ancestors(cells, "sql_main"), "Cloud SQL is drawn inside the customer's VPC network")
        self.assertIn("outside the VPC network", text_of(cells["region_managed"].get("value")))
        for cid in ("svc_logging", "svc_secrets"):
            self.assertEqual("project_workload", cells[cid].get("parent"), "a cross-cutting service is parented to a decorative frame")

    def test_location_only_region_frames_say_so(self):
        for path in DRAWIO:
            cells = load(path)
            for region in frames(cells, "region"):
                with self.subTest(file=path.name, cell=region):
                    label = text_of(cells[region].get("value"))
                    if kind(cells[cells[region].get("parent")]) == "project":
                        self.assertIn("location only", label, "a region frame outside a VPC network is not labelled as one")
                        self.assertEqual([], [s for s in frames(cells, "subnet") if region in ancestors(cells, s)])
                    else:
                        self.assertNotIn("location only", label)

    def test_a_vpc_network_drawn_inside_a_region_is_detected(self):
        """The defect the pack exists to prevent, on a copy of the skeleton: the VPC network moved into a region frame."""
        cells = changed(SKELETON, vpc_main="region_managed")
        found = scope_findings(cells)
        self.assertIn(("vpc-network-inside-region", "vpc_main"), found)
        self.assertIn(("vpc-parent-is-region", "vpc_main"), found)
        self.assertEqual(["region_managed", "project_workload", "org_main"], ancestors(cells, "vpc_main"))

    def test_a_vpc_network_drawn_inside_a_zone_is_detected(self):
        cells = changed(HIERARCHY, vpc_app="region_data")
        cells["region_data"].set("value", "Zone: example-eu-b")
        self.assertIn(("vpc-network-inside-zone", "vpc_app"), scope_findings(cells))

    def test_a_vpc_network_drawn_at_page_level_or_in_a_folder_is_detected(self):
        self.assertIn(("vpc-parent-is-folder", "vpc_app"), scope_findings(changed(HIERARCHY, vpc_app="folder_workloads")))
        cells = load(HIERARCHY)
        cells["vpc_app"].set("parent", "1")
        self.assertIn(("vpc-outside-project", "vpc_app"), scope_findings(cells))

    def test_the_checker_reads_the_label_not_the_cell_id(self):
        cells = changed(SKELETON, vpc_main="region_managed")
        renamed = {("network" if cid == "vpc_main" else cid): cell for cid, cell in cells.items()}
        self.assertIn(("vpc-network-inside-region", "network"), scope_findings(renamed))


class RegionalSubnetsAndZones(unittest.TestCase):
    """A subnet is regional: in a region frame of its VPC network, never inside a zone. A zone belongs to a region."""

    def test_the_parent_of_every_subnet_frame_is_a_region_frame_of_a_vpc_network(self):
        seen = 0
        for path in DRAWIO:
            cells = load(path)
            for subnet in frames(cells, "subnet"):
                seen += 1
                with self.subTest(file=path.name, cell=subnet):
                    chain = ancestors(cells, subnet)
                    self.assertEqual(["region", "vpc", "project"], [kind(cells[a]) for a in chain[:3]])
                    self.assertIn("(regional", text_of(cells[subnet].get("value")))
        self.assertEqual(4, seen)

    def test_no_subnet_frame_has_a_zone_among_its_ancestors(self):
        for path in DRAWIO:
            cells = load(path)
            for subnet in frames(cells, "subnet"):
                with self.subTest(file=path.name, cell=subnet):
                    self.assertNotIn("zone", [kind(cells[a]) for a in ancestors(cells, subnet)])

    def test_every_zone_frame_has_a_region_among_its_ancestors(self):
        seen = 0
        for path in DRAWIO:
            cells = load(path)
            for zone in frames(cells, "zone"):
                seen += 1
                with self.subTest(file=path.name, cell=zone):
                    above = [kind(cells[a]) for a in ancestors(cells, zone)]
                    self.assertIn("region", above)
                    self.assertIn(above[0], ("subnet", "region"))
                    self.assertEqual(1, above.count("region"), "a zone belongs to one region")
        self.assertEqual(4, seen)

    def test_a_subnet_spans_the_zones_of_its_region(self):
        cells = load(SKELETON)
        self.assertEqual(["zone_a", "zone_b"], [z for z in frames(cells, "zone") if cells[z].get("parent") == "subnet_app"])
        self.assertEqual(("zone_a", "zone_b"), (cells["vm_a"].get("parent"), cells["vm_b"].get("parent")))

    def test_zone_frames_hold_zonal_resources_only(self):
        for path in DRAWIO:
            cells = load(path)
            for cid, cell in cells.items():
                parent = cells.get(cell.get("parent") or "")
                if parent is None or kind(parent) != "zone":
                    continue
                with self.subTest(file=path.name, cell=cid):
                    self.assertEqual("mxgraph.gcp3.computeengine", style_of(cell).get("shape"), "only Compute Engine instances are zonal here")

    def test_regional_resources_sit_in_a_region_frame_and_in_no_zone(self):
        """Cloud NAT, Cloud Run, Cloud SQL, a regional GKE cluster and a regional bucket."""
        regional = {SKELETON: ("nat_region", "sql_main"), MINIMAL: ("bucket", "run"), HIERARCHY: ("nat_eu", "nat_us", "bucket_data"),
                    SHARED_VPC: ("gke_cluster", "run_service")}
        for path, names in regional.items():
            cells = load(path)
            for cid in names:
                with self.subTest(file=path.name, cell=cid):
                    self.assertEqual("region", kind(cells[cells[cid].get("parent")]))
        cells = load(SKELETON)
        self.assertEqual("region_primary", cells["nat_region"].get("parent"), "Cloud NAT belongs to the region, not to the subnet")

    def test_each_region_of_the_two_region_network_has_its_own_subnet_and_zone(self):
        cells = load(HIERARCHY)
        for region, subnet, zone, vm in (("region_eu", "subnet_eu", "zone_eu_b", "vm_eu"), ("region_us", "subnet_us", "zone_us_a", "vm_us")):
            self.assertEqual([zone, subnet, region, "vpc_app", "project_app", "folder_workloads", "org_example"], ancestors(cells, vm))

    def test_a_subnet_drawn_inside_a_zone_is_detected(self):
        cells = changed(SKELETON, zone_a="region_primary", subnet_app="zone_a")
        found = scope_findings(cells)
        self.assertIn(("subnet-inside-zone", "subnet_app"), found)
        self.assertIn(("subnet-parent-is-zone", "subnet_app"), found)

    def test_a_subnet_drawn_directly_in_the_vpc_network_is_detected(self):
        self.assertIn(("subnet-parent-is-vpc", "subnet_app"), scope_findings(changed(SKELETON, subnet_app="vpc_main")))

    def test_a_subnet_drawn_in_a_location_only_region_is_detected(self):
        found = scope_findings(changed(SKELETON, subnet_app="region_managed"))
        self.assertEqual([("subnet-outside-vpc-network", "subnet_app")], found)

    def test_a_subnet_drawn_inside_another_subnet_is_detected(self):
        self.assertIn(("subnet-inside-subnet", "subnet_us"), scope_findings(changed(HIERARCHY, subnet_us="subnet_eu")))

    def test_a_zone_outside_any_region_is_detected(self):
        found = scope_findings(changed(SKELETON, zone_a="project_workload"))
        self.assertIn(("zone-without-region", "zone_a"), found)
        self.assertIn(("zone-parent-is-project", "zone_a"), found)
        self.assertIn(("zone-without-region", "zone_b"), scope_findings(changed(SKELETON, zone_b="vpc_main")))

    def test_a_region_drawn_inside_a_region_or_a_subnet_is_detected(self):
        self.assertIn(("region-inside-region", "region_us"), scope_findings(changed(HIERARCHY, region_us="region_eu")))
        self.assertIn(("region-parent-is-subnet", "region_data"), scope_findings(changed(HIERARCHY, region_data="subnet_eu")))

    def test_the_correct_diagrams_have_none_of_these_findings(self):
        for path in (SKELETON, HIERARCHY, SHARED_VPC, MINIMAL):
            self.assertEqual([], scope_findings(load(path)), path.name)


class SharedVpc(unittest.TestCase):
    """The Shared VPC fixture: network ownership with the host project, resource ownership with the service projects."""

    def setUp(self):
        self.cells = load(SHARED_VPC)

    def test_one_host_project_and_two_service_projects(self):
        roles = {project: role(self.cells, project) for project in frames(self.cells, "project")}
        self.assertEqual({"project_host": "host", "project_service_a": "service", "project_service_b": "service"}, roles)

    def test_the_network_is_in_the_host_project(self):
        self.assertEqual(["vpc_shared"], frames(self.cells, "vpc"), "one network, and no second copy of it")
        self.assertEqual("project_host", self.cells["vpc_shared"].get("parent"))
        self.assertEqual(["region_host", "vpc_shared", "project_host"], ancestors(self.cells, "subnet_shared"))
        self.assertEqual(["subnet_shared"], frames(self.cells, "subnet"))

    def test_service_project_resources_are_not_descendants_of_the_host_project(self):
        for resource, project in (("gke_cluster", "project_service_a"), ("run_service", "project_service_b")):
            chain = ancestors(self.cells, resource)
            self.assertNotIn("project_host", chain, f"{resource} is drawn inside the host project")
            self.assertEqual(project, chain[-1], f"{resource} is not owned by its service project")
            self.assertEqual(["region", "project"], [kind(self.cells[a]) for a in chain])
            self.assertIn("location only", text_of(self.cells[chain[0]].get("value")))
        inside_host = [cid for cid in resources(self.cells) if "project_host" in ancestors(self.cells, cid)]
        self.assertEqual(["attach_gke", "attach_run"], inside_host, "the host project holds the network and the attachment points only")

    def test_service_projects_hold_no_network_of_their_own(self):
        for project in ("project_service_a", "project_service_b"):
            inside = [kind(self.cells[cid]) for cid in self.cells if project in ancestors(self.cells, cid)]
            self.assertEqual({"region", None}, set(inside), project)

    def test_the_project_frames_are_siblings(self):
        projects = frames(self.cells, "project")
        self.assertEqual({"1"}, {self.cells[p].get("parent") for p in projects})
        for project in projects:
            self.assertEqual([], ancestors(self.cells, project))
            self.assertEqual([], [other for other in projects if other in ancestors(self.cells, project)])

    def test_project_frames_do_not_overlap_on_the_page(self):
        boxes = {}
        for project in frames(self.cells, "project"):
            g = self.cells[project].find("mxGeometry")
            x, y, w, h = (float(g.get(k)) for k in ("x", "y", "width", "height"))
            boxes[project] = (x, y, x + w, y + h)
        names = sorted(boxes)
        for n, first in enumerate(names):
            for second in names[n + 1:]:
                a, b = boxes[first], boxes[second]
                self.assertTrue(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], f"{first} and {second} overlap")

    def test_labelled_edges_join_each_service_resource_to_an_attachment_in_the_host_subnet(self):
        edges = {cid: cell for cid, cell in self.cells.items() if cell.get("edge") == "1"}
        self.assertEqual({"edge_gke_subnet": ("gke_cluster", "attach_gke"), "edge_run_subnet": ("run_service", "attach_run")},
                         {cid: (cell.get("source"), cell.get("target")) for cid, cell in edges.items()})
        for cid, cell in edges.items():
            self.assertTrue(text_of(cell.get("value")), f"{cid} has no label")
            self.assertIn("cross-project", text_of(cell.get("value")), f"{cid} does not say that it crosses a project boundary")
            self.assertEqual("subnet_shared", self.cells[cell.get("target")].get("parent"))
            self.assertIsNone(kind(self.cells[cell.get("target")]), "the edge is attached to a boundary frame")
            self.assertNotIn("shape", style_of(self.cells[cell.get("target")]), "an attachment point is a neutral shape, not a product icon")

    def test_no_protocol_or_port_is_written(self):
        for cid, cell in self.cells.items():
            if cell.get("edge") == "1":
                self.assertNotRegex(text_of(cell.get("value")), r"(?i)\d|\b(https?|tcp|udp|tls|grpc|ssh)\b", cid)
        proc = subprocess.run([sys.executable, "-I", "-B", str(VISUAL), "--matrix", str(SHARED_VPC), "--json"], capture_output=True, text=True,
                              timeout=120)
        self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
        rows = json.loads(proc.stdout)["rows"]
        self.assertEqual([("edge_gke_subnet", "not stated", "not stated"), ("edge_run_subnet", "not stated", "not stated")],
                         sorted((row["edge"], row["protocol"], row["port"]) for row in rows))

    def test_the_fixture_passes_the_strict_checker_and_the_visual_checker(self):
        proc = subprocess.run([sys.executable, "-I", "-B", str(CHECKER), "--strict", str(SHARED_VPC)], capture_output=True, text=True, timeout=120)
        self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
        self.assertIn("icons Google Cloud: current 2", proc.stdout)
        self.assertIn("errors: 0\nwarnings: 0\nresult: PASS", proc.stdout.replace("\r\n", "\n"))
        proc = subprocess.run([sys.executable, "-I", "-B", str(VISUAL), str(SHARED_VPC), "--strict", "--json"], capture_output=True, text=True,
                              timeout=120)
        report = json.loads(proc.stdout)
        self.assertEqual((0, "PASS", [], "STANDARD", "recorded"),
                         (proc.returncode, report["result"], report["findings"], report["mode"], report["mode_source"]))

    def test_icon_styles_are_the_catalog_styles_at_the_house_size(self):
        """As check_drawio.py --find prints them: the palette style, fillColor included, with the house typography."""
        for cid, product, expected in (("gke_cluster", "GKE", ("43.56", "48")), ("run_service", "Cloud Run", ("48", "47.75"))):
            entry = next(e for e in CATALOG["gcp3"]["entries"] if e[3] == product)
            found = subprocess.run([sys.executable, "-I", "-B", str(CHECKER), "--find", product], capture_output=True, text=True, timeout=120)
            printed = next(line.strip() for line in found.stdout.splitlines() if f"shape=mxgraph.gcp3.{entry[0]};" in line)
            house = printed.replace("fontSize=11;", "fontSize=10;") + ";fontFamily=Helvetica;"
            self.assertEqual(house, self.cells[cid].get("style"), cid)
            geometry = self.cells[cid].find("mxGeometry")
            self.assertEqual(expected, (geometry.get("width"), geometry.get("height")))
            scale = 48 / max(entry[5], entry[6])
            self.assertEqual(expected, (f"{round(entry[5] * scale, 2):g}", f"{round(entry[6] * scale, 2):g}"))

    def test_boundary_styles_are_the_skeletons(self):
        skeleton = load(SKELETON)
        styles = {kind(cell): cell.get("style") for cell in skeleton.values() if kind(cell)}
        for cid, cell in self.cells.items():
            if kind(cell):
                self.assertEqual(styles[kind(cell)], cell.get("style"), cid)

    def test_the_fixture_has_no_shared_vpc_finding(self):
        self.assertEqual([], shared_vpc_findings(self.cells))
        self.assertEqual([], scope_findings(self.cells))

    def test_a_service_project_resource_drawn_in_the_host_subnet_is_detected(self):
        cells = changed(SHARED_VPC, gke_cluster="subnet_shared")
        found = shared_vpc_findings(cells)
        self.assertIn(("service-project-without-resources", "project_service_a"), found)
        self.assertIn(("service-project-not-attached-to-the-host-subnet", "project_service_a"), found)
        self.assertIn("project_host", ancestors(cells, "gke_cluster"))

    def test_a_service_project_drawn_inside_the_host_project_is_detected(self):
        cells = changed(SHARED_VPC, project_service_b="project_host")
        self.assertIn(("project-frames-are-not-siblings", "project_service_b"), shared_vpc_findings(cells))
        self.assertIn(("project-inside-project", "project_service_b"), scope_findings(cells))

    def test_the_network_drawn_in_a_service_project_is_detected(self):
        cells = changed(SHARED_VPC, vpc_shared="project_service_a")
        found = shared_vpc_findings(cells)
        self.assertIn(("host-project-without-the-network", "project_host"), found)
        self.assertIn(("network-drawn-in-service-project", "vpc_shared"), found)
        self.assertIn(("network-drawn-in-service-project", "subnet_shared"), found)

    def test_a_second_copy_of_the_subnet_in_a_service_project_is_detected(self):
        cells = load(SHARED_VPC)
        cells["region_service_b"].set("value", "Subnet: shared (regional)")
        self.assertIn(("network-drawn-in-service-project", "region_service_b"), shared_vpc_findings(cells))

    def test_an_attachment_outside_the_host_subnet_is_detected(self):
        cells = changed(SHARED_VPC, attach_run="region_host")
        self.assertIn(("attachment-is-not-in-the-host-subnet", "edge_run_subnet"), shared_vpc_findings(cells))

    def test_an_edge_attached_to_the_subnet_frame_itself_is_detected(self):
        cells = load(SHARED_VPC)
        cells["edge_gke_subnet"].set("target", "subnet_shared")
        found = shared_vpc_findings(cells)
        self.assertIn(("edge-attached-to-a-boundary", "edge_gke_subnet"), found)
        self.assertIn(("service-project-not-attached-to-the-host-subnet", "project_service_a"), found)

    def test_an_unlabelled_attachment_edge_and_a_missing_one_are_detected(self):
        cells = load(SHARED_VPC)
        cells["edge_run_subnet"].set("value", "")
        self.assertIn(("attachment-edge-without-label", "edge_run_subnet"), shared_vpc_findings(cells))
        cells = load(SHARED_VPC)
        del cells["edge_gke_subnet"]
        self.assertIn(("service-project-not-attached-to-the-host-subnet", "project_service_a"), shared_vpc_findings(cells))

    def test_two_host_projects_are_detected(self):
        cells = load(SHARED_VPC)
        cells["project_service_a"].set("value", "Project: gke-workloads (host project)")
        self.assertEqual([("not-exactly-one-host-project", "project_host,project_service_a")], shared_vpc_findings(cells))


class ScopeGuidance(unittest.TestCase):
    """The rules these tests encode are the ones the pack's own skills state."""

    def read(self, *parts: str) -> str:
        return SKILLS.joinpath(*parts).read_text(encoding="utf-8")

    def test_checklist_states_the_rules_the_checker_function_encodes(self):
        text = self.read("google-cloud-xml-authoring", "references", "google-cloud-xml-checklist.md")
        for needle in ("Organization, folder, project, VPC network, region, subnet and zone are real containers",
                       "No VPC network frame has a region frame among its ancestors", "No subnet frame has a zone frame among its ancestors",
                       "Every subnet frame's parent is a region frame", "every zone frame has a region frame among its ancestors",
                       "the VPC network frame is a child of the host project's frame",
                       "no service-project resource is a descendant of the host project's frame", "no project frame is inside another",
                       "No cell is parented to a `container=0` cell", "No edge states a protocol, a port or encryption that the source does not state"):
            self.assertIn(needle, text)

    def test_xml_skill_states_the_parent_of_each_frame(self):
        text = self.read("google-cloud-xml-authoring", "SKILL.md")
        for needle in ("The parent of a VPC network frame is a project frame, never a region frame",
                       "The parent of a subnet frame is a region frame, never a zone frame",
                       "The parent of a zone frame is a subnet frame or a region frame", "No project frame is the child of another project frame",
                       "They are never children of the host project's frames", "Nest organization > folder > project"):
            self.assertIn(needle, text)

    def test_allowed_parents_agree_with_the_parent_column_of_the_visual_rules(self):
        text = self.read("google-cloud-icons-and-visual-language", "references", "google-cloud-visual-rules.md")
        column = {line.split("|")[1].strip(): line.split("|")[6].strip() for line in text.splitlines()
                  if line.startswith("| ") and line.count("|") == 7 and not line.startswith("| Boundary")}
        self.assertEqual({"Organization": "the page", "Folder": "organization or folder",
                          "Project": "organization or folder, or the page when the hierarchy is out of scope", "VPC network": "its project",
                          "Region": "a VPC network, or a project for a location-only frame", "Subnet": "a region frame inside its VPC network",
                          "Zone": "a subnet for instances attached to it, or a region"}, column)
        self.assertEqual({"organization": {"page"}, "folder": {"organization", "folder"}, "project": {"organization", "folder", "page"},
                          "vpc": {"project"}, "region": {"vpc", "project"}, "subnet": {"region"}, "zone": {"subnet", "region"}}, ALLOWED_PARENT)

    def test_agent_design_and_pattern_skills_state_global_regional_and_shared_vpc_scope(self):
        agent = (ROOT / ".apm" / "agents" / "google-cloud-expert-designer.agent.md").read_text(encoding="utf-8")
        for needle in ("A VPC network is global: its frame sits in its project and is never drawn inside one region",
                       "A subnet is regional: its frame sits in a region frame of its VPC network and is never drawn inside a zone",
                       "A project is an ownership, billing and IAM scope, not a network", "With Shared VPC, the host project owns the network",
                       "such as a VPC network drawn inside a region, is reported, not fixed"):
            self.assertIn(needle, agent)
        design = self.read("google-cloud-architecture-design", "SKILL.md")
        for needle in ("A VPC network is a global resource of one project", "Never model it as a child of a region",
                       "A subnet is a regional resource of one VPC network", "Never model it as a child of a zone",
                       "network ownership with the host project, resource ownership with the service project"):
            self.assertIn(needle, design)
        patterns = self.read("google-cloud-architecture-patterns", "SKILL.md")
        for needle in ("Do not draw a service project's resources inside the host project's frame",
                       "do not draw a second copy of the network in the service project",
                       "Cloud Router and Cloud NAT are regional and sit in the region frame, not in a subnet or a zone"):
            self.assertIn(needle, patterns)

    def test_layout_never_trades_scope_for_space(self):
        text = self.read("google-cloud-layout-and-composition", "SKILL.md")
        for needle in ("never let a layout convenience change which frame a resource sits in",
                       "a VPC network is never drawn inside a region to save space",
                       "place the host project and the service projects side by side, never one inside the other"):
            self.assertIn(needle, text)

    def test_the_pack_files_were_not_written(self):
        with tempfile.TemporaryDirectory() as scratch:
            for path in DRAWIO:
                copy = Path(scratch) / path.name
                copy.write_bytes(path.read_bytes())
                changed(path, **({"vpc_main": "region_managed"} if path == SKELETON else {}))
                self.assertEqual(copy.read_bytes(), path.read_bytes(), path.name)


if __name__ == "__main__":
    unittest.main()
