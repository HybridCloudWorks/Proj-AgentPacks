---
description: "Reflow a Google Cloud diagram's layout, edge routing and readability"
agent: google-cloud-expert-designer
---

# Reflow a Google Cloud diagram layout

## Inputs

The `.drawio` file; the consumption size (slide, document page, screen or print); what must stay fixed, such as page count, cell IDs or positions that other documents reference; and the output path. Writing over the existing file needs explicit approval. Without it, write a new file.

This is a REFLOW: geometry, waypoints and drawing order change, and nothing else. It follows "Changing an existing diagram" in `drawio-core-generation`. Run `diff_drawio.py --inventory` from `diagram-validation-and-evidence` first, name the cells that will move in a change manifest, and get the user's approval of it before the first write. A reflow is local by default: only the crowded area's cells are named. Reflowing a whole page is allowed when the user asks for it and the manifest names that page's cells. Never run an automatic layout over the file, and never rebuild it: redrawing the file is a REBUILD, which needs the user's explicit authorization for that diagram and is never chosen to make a reflow easier, however crowded the diagram is. A new label, style, parent, cell or page is an UPDATE: use the `update-google-cloud-diagram` prompt.

## Workflow

1. The diagram keeps its layout mode: `check_visual.py --select-mode <file>` from `drawio-visual-quality-and-preservation` prints it, and `check_visual.py <file>` lists the visual findings to plan from. Moving the diagram to another mode is done only when the user asked for it. Apply `google-cloud-layout-and-composition` to the cells the manifest names. Set that mode's spacing for the product count, keep external actors below the title block and align to 10 px. Keep the organization > folder > project and VPC network > region > subnet > zone hierarchies legible by moving and resizing frames, never by changing a parent: a reflow does not correct a VPC network drawn inside a region or a subnet drawn inside a zone; it reports it. Numbered badges, a legend and any other new cell are not part of a reflow: propose them as a follow-up UPDATE.
2. Route orthogonal edges with waypoints and clearance from unrelated shapes. Edge labels, edge styles and the connection points set in a style stay as they are. Report a relationship that is unlabelled or ambiguous, and propose the change as a follow-up UPDATE.
3. Apply `drawio-xml-authoring` and its editor, `scripts/edit_drawio.py`, to change geometry and waypoints with `set_geometry`, `set_waypoints` and `move_cell`, one edit per cell, and `google-cloud-xml-authoring` for the Google Cloud invariants, while keeping every ID, label, style, parent and endpoint as it is, and keep the `drawio-core-generation` output contract: uncompressed, editable and diffable. Apply `google-cloud-icons-and-visual-language` for a consistent icon scale that keeps each icon's palette proportions.
4. The editor runs the semantic diff itself and withdraws a result that fails it (exit 1); after a change made by hand, run `diff_drawio.py <original> <reflowed> --manifest <manifest>` yourself. After every write, run the `diagram-validation-and-evidence` structural checks and `check_visual.py <reflowed> --baseline <original>`, which must show no introduced finding. The comparison must show geometry, waypoint and order changes only, on the cells the manifest names; a changed parent, label, style or endpoint is UNEXPECTED and is restored from the original. Findings the original already had are the baseline: report them and leave them.
5. Render before and after with `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build, and run the review loop. When a diagram is too crowded, propose splitting it into views or adding a detail page rather than shrinking text until it is unreadable. A new page is an UPDATE that needs its own approved manifest.
6. Complete `diagram-validation-and-evidence` after the final render, with its visual checks on that render.

## Expected output

The reflowed file; the approved change manifest and the semantic diff result; a short account of what moved and why; and a completion report.

Follow the `google-cloud-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
