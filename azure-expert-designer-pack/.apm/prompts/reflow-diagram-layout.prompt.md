---
description: "Reflow a crowded or hard-to-read Azure Draw.io diagram without changing what it means"
agent: azure-expert-designer
---

# Reflow a diagram layout

## Inputs

- The `.drawio` file and the readability problems the user has seen.
- How the diagram is consumed: slide, wiki page width or print size.
- Whether overwriting the file is authorized, or the path for a reflowed copy.

Ask before writing over the existing file. Without that approval, write a reflowed copy under a new name.

This is a REFLOW: geometry, waypoints and drawing order change, and nothing else. It follows "Changing an existing diagram" in `drawio-core-generation`. Run `scripts/diff_drawio.py --inventory` from `diagram-validation-and-evidence` first, name the cells that will move in a change manifest, and get the user's approval of it before the first write. A reflow is local by default: only the crowded area's cells are named. Reflowing a whole page is allowed when the user asks for it and the manifest names that page's cells. Never run an automatic layout over the file, and never rebuild it or regenerate any part of it. A page that cannot be made readable by moving the named cells is reported; replacing the diagram is a REBUILD that needs the user's explicit authorization. A new label, style, parent, cell or page is an UPDATE: use the `update-azure-diagram` prompt.

## Workflow

1. Record the file path, a content hash, the number of primary services and the consumption size.
2. Apply `drawio-visual-quality-and-preservation`: `scripts/check_visual.py --select-mode <file>` reports the diagram's layout mode, and the diagram keeps it; reflowing to another mode is done only when the user asked for that mode. Run `scripts/check_visual.py <file>` to list the visual findings in the area to reflow. Apply `drawio-layout-and-composition` with that mode's Azure values. Prefer left-to-right data flow and top-to-bottom governance, deployment or control-plane flow. Use about 180 px horizontal and 120 px vertical gaps between 120 px service containers, or about 220 px and 160 px for 13 or more services. Keep 30 px inside real boundaries, align to 10 px, and keep global ingress outside regional frames. Numbered badges, a legend and any other new cell are not part of a reflow: propose them as a follow-up UPDATE.
3. Route edges orthogonally with waypoints and about 20 px of clearance from unrelated shapes. Remove crossings and overlapping labels by moving cells and waypoints. Edge labels, edge styles and the connection points set in a style stay as they are. Report an edge that needs one of them changed, and propose it as a follow-up UPDATE.
4. Do not shrink text until it is unreadable. Propose splitting into views or adding a detail page instead; a new page is an UPDATE that needs its own approved manifest.
5. Keep semantics fixed: the same cells, parents and edges. Moving a cell into or out of a container changes its meaning, so a reflow never does it; report false containment, and correct it as an UPDATE with evidence.
6. Apply `azure-icons-and-visual-language` for consistent icon scale, and `drawio-xml-authoring` so cell IDs stay stable and the diff shows geometry and waypoint changes only, on the cells the manifest names: make each move with its editor, `scripts/edit_drawio.py` (`set_geometry`, `set_waypoints`, `move_cell`), after `--dry-run` has shown the text that will change. Apply `drawio-core-generation` to confirm the output contract.
7. Run `scripts/diff_drawio.py <original> <reflowed> --manifest <manifest>` after the write. A changed parent, label, style or endpoint is UNEXPECTED and is restored from the original. Run `scripts/check_visual.py <reflowed> --baseline <original>` from `drawio-visual-quality-and-preservation`: the reflow must not introduce a visual finding. Then apply `diagram-validation-and-evidence`, including its checker; findings the original already had are the baseline, reported and left. When Draw.io Desktop is detected, including the Microsoft Store build that `drawio-render-export-and-review` lists, apply that skill, export with `-k`, never with `--layout` or `--normalize`, and with `--embed-svg-images` for SVG, and repeat the review loop until the render is clean at the consumption size, with every edge label clear of frame borders. Run `diagram-validation-and-evidence` again after the last edit.

## Expected output

- A reflowed uncompressed `.drawio` file at the approved path.
- The approved change manifest and the semantic diff result.
- A list of layout changes, and any containment defects found and left for an UPDATE.
- A completion report that follows the `azure-expert-designer-contract` instruction.
