---
name: google-cloud-xml-authoring
description: Author and repair reviewable uncompressed Draw.io XML for Google Cloud diagrams with safe IDs, explicit Google Cloud containment, valid gcp3 icon names, valid edges, and no hidden structural defects.
---

# Google Cloud Draw.io XML Authoring

Use this Skill for direct `.drawio` XML generation, repair, normalization, or code review of a Google Cloud diagram. The structure of the file, stable cell IDs and the targeted editor belong to `drawio-xml-authoring`, which is installed with this pack; apply it first. This Skill adds the Google Cloud invariants for the cells that Skill writes.

## Minimum structure

Use `mxfile` → `diagram` → `mxGraphModel` → `root`. The root must contain cells `id="0"` and `id="1"`. Every vertex has a unique ID, a parent, geometry, and a style. Every edge has a unique ID, a parent, and valid `source` and `target` references. Escape XML labels and attribute values.

Use readable IDs based on stable semantic names, such as `project_workload`, `vpc_main`, `region_primary`, `subnet_app` and `sql_main`, not random values that change on every run. Keep source and target relationships explicit. Put edge labels in child cells of the edge when the renderer requires it.

## Google Cloud XML invariants

- Copy every Google Cloud icon style whole from draw.io's current Google Cloud library, as `drawio-core-generation` describes and as `check_drawio.py --find "<product or category>"` prints it: `shape=mxgraph.gcp3.<name>` with `fillColor=#4285f4` for a core product and `fillColor=#9aa0a6` for a category. Never write `mxgraph.gcp2.*` or `mxgraph.gcp.*` styles, or an embedded legacy console image, for new work, and never write a `mxgraph.gcp3` name the catalog does not list.
- An icon's geometry keeps the palette's width-to-height ratio, with the longer side 48 px. The style carries `aspect=fixed`; the geometry must agree with it.
- A category icon's `value` names the product.
- Boundaries are plain rectangles with `container=1;collapsible=0;recursiveResize=0`, in the house styles of `google-cloud-icons-and-visual-language`. Nest organization > folder > project, and inside a project VPC network > region > subnet > zone, as real containers.
- The parent of a VPC network frame is a project frame, never a region frame. The parent of a subnet frame is a region frame, never a zone frame. The parent of a zone frame is a subnet frame or a region frame. No project frame is the child of another project frame.
- Parent every resource to the boundary it really sits in: a zonal resource to its zone, a regional resource to its region, a global resource to its project. A regional resource outside the VPC network is parented to a location-only region frame whose parent is the project.
- With Shared VPC, a service project's resources are parented to frames of that service project, and an edge joins each to a resource in the host project's subnet or to a labelled attachment shape inside that subnet frame. They are never children of the host project's frames.
- A frame used decoratively sets `container=0` explicitly, and no cell may be parented to a `container=0` cell.
- Use `fontFamily=Helvetica` consistently unless the user explicitly chooses sketch mode. Typography and size are the only parts of a library style the pack changes.
- Edges connect to product icons or neutral shapes, never to boundaries. Use `exitX`, `exitY`, `entryX`, and `entryY` deliberately.
- Use orthogonal edges with waypoints when a direct line would cross a boundary label, an icon label, or an unrelated product. Do not hide cross-region, cross-project, hybrid, or egress edges.
- Record the layout mode on the title cell, as `drawio-visual-quality-and-preservation` describes: an `object` wrapper with `layoutMode="COMPACT"`, `"STANDARD"` or `"DETAILED"`.
- After every write of a new diagram, run `check_drawio.py --strict` from `diagram-validation-and-evidence`. For an edit of an existing diagram, the section below applies instead. Use the default mode only when the user asked to keep a legacy icon set to match an existing diagram, and report its warnings.

Read [references/google-cloud-xml-checklist.md](references/google-cloud-xml-checklist.md) before making a low-level repair.

## Editing an existing diagram

In an UPDATE, REPAIR or REFLOW, as `drawio-core-generation` defines them, write the smallest XML change that the approved change manifest allows. Make it with `drawio-xml-authoring`: its editor, `scripts/edit_drawio.py`, applies one targeted edit per property of one cell, leaves every other byte of the file as it was, and runs the semantic diff itself. This Skill adds what is specific to Google Cloud:

- The invariants above apply to the cells the edit adds or changes. A cell that already breaks one and is not in the manifest, such as a VPC network frame inside a region frame, is reported, not fixed.
- Correct an icon with one `set_style` edit that carries the whole library style, as `check_drawio.py --find "<product or category>"` prints it, `fillColor` included. The cell keeps its ID, label, position and edges. A legacy `gcp2` icon often has other proportions than its current replacement: when the manifest names it, a `set_geometry` edit gives the cell the palette ratio.
- Move a resource to another zone, subnet, region or project with `set_parent`, and give its new `x` and `y` in the same edit list. Never parent a cell to a `container=0` frame.
- A removed cell takes its own label cells with it; every edge that pointed at it is named in the manifest as deleted or re-pointed.
- Pages and layers the manifest does not name are kept exactly, with their order, names and IDs.
- Keep the original file. `diff_drawio.py` in `diagram-validation-and-evidence` compares it with the result and fails on any change the manifest does not cover.
