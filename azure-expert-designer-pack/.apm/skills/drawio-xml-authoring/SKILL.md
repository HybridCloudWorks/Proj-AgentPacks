---
name: drawio-xml-authoring
description: Author and repair reviewable uncompressed Draw.io XML with safe IDs, explicit containment, Azure2 image paths, valid edges, and no hidden structural defects.
---

# Draw.io XML Authoring

Use this Skill for direct `.drawio` XML generation, repair, normalization, or code review.

## Minimum structure

Use `mxfile` → `diagram` → `mxGraphModel` → `root`. Each page's root must contain cells `id="0"` and `id="1"`; IDs must be unique within a page, and every page of a multi-page file repeats `0` and `1`. Every vertex has a unique ID, a parent, geometry, and a style. Every edge has a unique ID, valid `source` and `target`, a parent, and geometry. Escape XML labels and attribute values.

Use readable IDs based on stable semantic names, not random values that change on every run. Keep source and target relationships explicit. Put edge labels in child cells of the edge when the renderer requires it.

## Azure-specific XML invariants

- Use only current `img/lib/azure2/<category>/<File_Name>.svg` paths from the `diagram-validation-and-evidence` catalog, in the palette's full style as that Skill's `scripts/check_drawio.py --find "<product>"` prints it: `image;aspect=fixed;html=1;align=center;fontSize=12;image=img/lib/azure2/<category>/<File_Name>.svg;`. The palette's `points=[...]` are optional: they are connection points and do not change how the icon draws. `azure2` is draw.io's ID for its current Azure library.
- Never use the legacy families: the old Azure stencils `mxgraph.azure.*`, and the Cloud & Enterprise stencils `mxgraph.mscae.*` and images `img/lib/mscae/`. The only exception is a user's explicit request to match an existing diagram; then use the legacy set consistently and record the deviation. When no current icon exists, use Microsoft's current icon download or a labelled neutral shape and record it.
- Use `fontFamily=Helvetica` consistently unless the user explicitly chooses a supplied style preset. Do not add `whiteSpace=wrap` to an icon style.
- Parent children under real boundaries (`container=1`). A decorative frame (`container=0`) never has child cells. When ownership and network disagree, follow the network: see `azure-icons-and-visual-language` and `drawio-core-generation` workflow step 4.
- Use orthogonal edges with waypoints when a direct line would cross a boundary, label, or unrelated service. Give every edge a label, and position it off frame borders as `drawio-layout-and-composition` describes.
- Keep XML uncompressed and free of illegal comments, duplicate IDs, dangling parents, missing sources, missing targets, and invalid geometry.

Read [references/xml-checklist.md](references/xml-checklist.md) before making a low-level repair, and run `diagram-validation-and-evidence`'s `scripts/check_drawio.py --strict` after every write of a new diagram. For an edit of an existing diagram, the section below applies instead.

## Editing an existing diagram

In an UPDATE, REPAIR or REFLOW, as `drawio-core-generation` defines them, write the smallest XML change that the approved change manifest allows.

- Change a cell in place. Do not delete and recreate it, and do not rename its ID.
- Leave the rest of the file byte for byte where the tool allows: no reformatting, reordering, re-encoding or renumbering of cells the manifest does not name.
- A new cell gets a new readable ID that its page does not use, a parent that exists, and a place in the file after its parent.
- A removed cell takes its own label cells with it; every edge that pointed at it is named in the manifest as deleted or re-pointed.
- The invariants above apply to the cells the edit adds or changes. A cell that already breaks one and is not in the manifest is reported, not fixed.
- Keep the original file. `diff_drawio.py` in `diagram-validation-and-evidence` compares it with the result and fails on any change the manifest does not cover.
