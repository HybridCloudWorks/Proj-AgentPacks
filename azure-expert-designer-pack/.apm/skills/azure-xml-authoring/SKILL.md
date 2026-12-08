---
name: azure-xml-authoring
description: "Apply the Azure rules to Draw.io XML that is written or edited by hand: current azure2 image paths in the palette's full style, no legacy Azure stencils, real containment that follows the network, labelled orthogonal edges. Use with drawio-xml-authoring when writing, editing, repairing or reviewing the XML of an Azure diagram."
---

# Azure Draw.io XML Authoring

Use this Skill for direct `.drawio` XML generation, repair, normalization, or code review of an Azure diagram. The structure of the file, stable cell IDs and the targeted editor belong to `drawio-xml-authoring`, which is installed with this pack; apply it first. This Skill adds the Azure invariants for the cells that Skill writes.

## Azure-specific XML invariants

- Use only current `img/lib/azure2/<category>/<File_Name>.svg` paths from the `diagram-validation-and-evidence` catalog, in the palette's full style as that Skill's `scripts/check_drawio.py --find "<product>"` prints it: `image;aspect=fixed;html=1;align=center;fontSize=12;image=img/lib/azure2/<category>/<File_Name>.svg;`. The palette's `points=[...]` are optional: they are connection points and do not change how the icon draws. `azure2` is draw.io's ID for its current Azure library.
- Never use the legacy families: the old Azure stencils `mxgraph.azure.*`, and the Cloud & Enterprise stencils `mxgraph.mscae.*` and images `img/lib/mscae/`. The only exception is a user's explicit request to match an existing diagram; then use the legacy set consistently and record the deviation. When no current icon exists, use Microsoft's current icon download or a labelled neutral shape and record it.
- Use `fontFamily=Helvetica` consistently unless the user explicitly chooses a supplied style preset. Do not add `whiteSpace=wrap` to an icon style.
- Parent children under real boundaries (`container=1`). A decorative frame (`container=0`) never has child cells. When ownership and network disagree, follow the network: see `azure-icons-and-visual-language` and `drawio-core-generation` workflow step 4.
- Use orthogonal edges with waypoints when a direct line would cross a boundary, label, or unrelated service. Give every edge a label, and position it off frame borders as `drawio-layout-and-composition` describes.
- Keep XML uncompressed and free of illegal comments, duplicate IDs, dangling parents, missing sources, missing targets, and invalid geometry.

Read [references/azure-xml-checklist.md](references/azure-xml-checklist.md) before making a low-level repair, and run `diagram-validation-and-evidence`'s `scripts/check_drawio.py --strict` after every write of a new diagram. For an edit of an existing diagram, the section below applies instead.

## Editing an existing diagram

In an UPDATE, REPAIR or REFLOW, as `drawio-core-generation` defines them, write the smallest XML change that the approved change manifest allows. Make it with `drawio-xml-authoring`: its editor, `scripts/edit_drawio.py`, applies one targeted edit per property of one cell, leaves every other byte of the file as it was, and runs the semantic diff itself. This Skill adds what is Azure-specific:

- The invariants above apply to the cells the edit adds or changes. A cell that already breaks one and is not in the manifest is reported, not fixed.
- Correct an icon with one `set_style` edit that carries the whole palette style, as `check_drawio.py --find "<product>"` prints it. The cell keeps its ID, label, geometry and edges.
- Move a resource to another subnet, VNet or resource group with `set_parent`, and give its new `x` and `y` in the same edit list. Never parent a cell to a `container=0` frame.
- A removed cell takes its own label cells with it; every edge that pointed at it is named in the manifest as deleted or re-pointed.
- Keep the original file. `diff_drawio.py` in `diagram-validation-and-evidence` compares it with the result and fails on any change the manifest does not cover.
