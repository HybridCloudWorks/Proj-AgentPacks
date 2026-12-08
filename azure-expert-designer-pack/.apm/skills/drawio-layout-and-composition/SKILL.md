---
name: drawio-layout-and-composition
description: Compose Azure diagrams with deterministic spacing, hierarchy, orthogonal routing, readable labels, and clear flow direction across dense architecture views.
---

# Draw.io Layout and Composition

Use this Skill for diagram layout, reflow, edge routing, visual hierarchy, or readability review.

## Layout defaults

- Prefer left-to-right data flow; use top-to-bottom for governance, deployment, or control-plane flows.
- Leave approximately 180 px horizontally and 120 px vertically between 120 px service containers. For 13 or more services, use approximately 220 px horizontally and 160 px vertically.
- Keep 30 px inside real boundaries and align major coordinates to 10 px increments.
- Place global ingress outside regional frames and regional resources inside the appropriate region. Use 28 px numbered badges plus a right-side legend when seven or more primary services need explanation.
- Size icons by `azure-icons-and-visual-language`: 48 px on the longest side with `aspect=fixed`, 24 px for scope icons in frame corners. Do not add `whiteSpace=wrap` to an icon style; break a long label with `<br>`.

## Layout modes

`drawio-visual-quality-and-preservation` defines the COMPACT, STANDARD and DETAILED layout modes and chooses one (`scripts/check_visual.py --select-mode`); its `references/layout-modes.md` holds the limits every provider stays inside. These are the Azure values for each mode. Every rule in this Skill applies in every mode; a mode only sets how much one page shows and how it is annotated.

| | COMPACT | STANDARD | DETAILED |
|---|---|---|---|
| Azure icons on a page | up to 12 | up to 25 | up to 40 |
| Icon size | 48 px on the longest side, 24 px for scope icons | the same | the same |
| Slot spacing | about 220 px horizontally and 160 px vertically | the layout defaults above: about 180 px and 120 px, or 220 px and 160 px for 13 or more services | about 220 px horizontally and 160 px vertically always, because every flow carries a label |
| Smallest font | 12 | 10 | 10 |
| Edge labels | kept short; protocol or transport detail only where the meaning is not obvious | the main flows say what crosses them | every flow says what crosses it |
| Legend | when two or more line styles are used, and for numbered badges | the same | always |
| Communication matrix | no | on request | required from eight flows, named in the diagram and delivered beside it |

- The icon size is identical in every mode. A page over its mode's icon budget is split into views or moved to the next mode with the user's agreement; icons and fonts are never scaled down to fit.
- The 30 px inside real boundaries, the 10 px grid and the edge rules below hold in every mode. Two icons are never closer than 20 px.
- Write a protocol or a port on an edge only when the requirement, the infrastructure code or the user states it. Otherwise the label says what is known, for example "Private Link" or "replication", and the communication matrix says `not stated`.
- Record the mode of a new diagram as `layoutMode` on the `object` that wraps its title or legend cell, as `drawio-visual-quality-and-preservation` describes. An existing diagram keeps its mode: these values are for a new diagram and for the cells a reflow names.

## Edges

Use orthogonal edges with clear entry and exit points. Route around boundaries and containers with waypoints; keep roughly 20 px of straight clearance from unrelated shapes. Avoid crossings, overlapping labels, parallel ambiguity, and arrows that enter a service from the wrong side. Use distinct styles for synchronous calls, asynchronous messages, replication, and control-plane relationships.

Label every edge with what crosses it (protocol, transport or relationship). draw.io places an edge label at the midpoint of the whole edge, measured along every bend, not at the midpoint of its longest segment, and the midpoint of an edge that crosses nested frames often falls on a frame border. Move the label along the edge with the geometry's relative `x` (from `-1` at the source to `1` at the target), and off the line with an `<mxPoint as="offset">` child, so that it sits clear of every frame border, icon and other label. Give edge labels `labelBackgroundColor=#FFFFFF` and check their position in the render.

## Review loop

Start with the smallest useful diagram. After the first render of a new diagram, fix clipping, collisions, false containment, inconsistent icon scale, excessive whitespace, crossed edges, weak contrast, ambiguous direction, and edge labels that sit on a frame border. Do not solve a crowded diagram by shrinking everything until labels are unreadable; split views or add a detail diagram when needed.

## Editing an existing diagram

In an UPDATE or REFLOW, as `drawio-core-generation` defines them, layout work is bounded by the approved change manifest.

- Place a new cell in free space inside its real boundary, on the existing grid and spacing of that diagram, even where they differ from the defaults above.
- Name every geometry change before it is made. A container that must grow to hold an addition, an edge that must be rerouted because one of its ends moved, and a label that follows its edge are dependent changes: the manifest lists the classes it permits.
- Do not move, resize or reroute anything else. Existing waypoints are kept unless the manifest names that edge.
- The defaults above are for new diagrams and for the cells a reflow names. They are not a reason to re-space a diagram that was not asked to change.
- Never run an automatic layout over an existing diagram.
- `diff_drawio.py` in `diagram-validation-and-evidence` compares the result with the original and fails on any change the manifest does not cover.
