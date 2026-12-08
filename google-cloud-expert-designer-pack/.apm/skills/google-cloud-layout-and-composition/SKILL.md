---
name: google-cloud-layout-and-composition
description: Compose Google Cloud diagrams with deterministic spacing, resource and network hierarchy, orthogonal routing, readable labels, and visible cross-region, cross-project and egress flows, in COMPACT, STANDARD or DETAILED mode.
---

# Google Cloud Layout and Composition

Use this Skill for diagram layout, reflow, edge routing, visual hierarchy, or readability review of a Google Cloud diagram.

## Layout defaults

- Prefer left-to-right request and data flow; use top-to-bottom for the resource hierarchy, governance, deployment, or control-plane flows.
- Give each product a 120 px slot: its icon, 48 px on the longer side, with its label below. Leave approximately 180 px horizontally and 120 px vertically between slots. For 13 or more products, use approximately 220 px horizontally and 160 px vertically. Category icons need the room: their labels carry the product name and are longer than a core product's.
- Keep external actors below the title block, usually at y >= 140. Align major coordinates to 10 px increments.
- Make the two hierarchies legible. Ownership nests organization > folder > project. Inside a project the network nests VPC network > region > subnet > zone. Do not nest by product category, and never let a layout convenience change which frame a resource sits in.
- Leave 40 px between a frame's top edge and its first child, so the frame's label stays clear, and at least 20 px on the other sides.
- A VPC network frame is wide: lay its region frames side by side inside it. A global resource such as a global external Application Load Balancer sits in the project frame beside the VPC network, on the side the traffic arrives from.
- Put location-only region frames (Cloud Run, Cloud Storage, Cloud SQL) beside the VPC network frame, aligned with the region frame of the same region where that helps the reader, and labelled as outside the network.
- With Shared VPC, place the host project and the service projects side by side, never one inside the other, so the edges from service-project resources to host-project subnets cross one project boundary each.
- Use 28x28 numbered badges near primary flow sources and a right-side legend for seven or more primary products or multiple branches. Cross-cutting services do not need step numbers unless they are part of the requested flow.

## Layout modes

`drawio-visual-quality-and-preservation` defines the COMPACT, STANDARD and DETAILED layout modes, chooses one before a new diagram is drawn (`check_visual.py --select-mode`) and checks the result against it. These are the Google Cloud values for each mode. A mode changes how much a page shows and how it is annotated. It never changes the icon size: icons are 48 px on the longer side in every mode.

| | COMPACT | STANDARD | DETAILED |
|---|---|---|---|
| Typical reader | executives, a slide or a summary | architects and engineers; the default | implementers, reviewers and operators |
| Google Cloud icons on a page | up to 12 | up to 25 | up to 40 |
| Icon size | 48 px on the longer side | the same | the same |
| Between slots | about 220 px horizontally and 160 px vertically | the layout defaults above: about 180 px by 120 px, and 220 px by 160 px from 13 products | 220 px horizontally and 160 px vertically always, because every flow carries a label |
| Fonts | 12 or larger, product and edge labels included | the house sizes, none below 10 | the house sizes, none below 10 |
| Hierarchy shown | project, and VPC network and region where the flow needs them | organization or folder when in scope, project, VPC network, region, subnet; zones where zonal resources are shown | every level the source states, including folders, zones, and host and service projects |
| Edge labels | only where the meaning is not obvious | as "Edges and cost visibility" below says | every flow |
| Legend | as the layout defaults say, and whenever two or more line styles are used | the same | always |
| Communication matrix | no | on request | from eight flows |

- STANDARD is the default for a new diagram. A mode the user names comes first, then the audience.
- The layout defaults, the edge rules and the review loop of this Skill apply in every mode. In every mode a cross-region, cross-project, hybrid or egress path keeps its label, and a VPC network is never drawn inside a region to save space.
- A mode adds or removes annotation, never facts. DETAILED shows a range, a machine type, a port or a tier only when the requirement, the infrastructure code or the user states it. Never invent a configuration value to fill a detailed diagram.
- Write a protocol or a port on an edge only when the requirement, the infrastructure code or the user states it. Otherwise the label says what is known, and the communication matrix says `not stated`. Never infer a port from the products at either end.
- A page over its mode's budget is split into views or moved to the next mode with the user's agreement. Do not shrink icons or fonts to fit, and never place two icons closer than 20 px.
- An existing diagram keeps its mode. These values are for a new diagram and for the cells a reflow names; changing an existing diagram's mode is a REFLOW or a REBUILD the user asked for.

## Edges and cost visibility

Use orthogonal edges with clear entry and exit points. Route around boundaries and containers with waypoints; keep roughly 20 px of straight clearance from unrelated shapes and from labels below icons. Avoid crossings, overlapping labels, parallel ambiguity, and arrows that enter a product from the wrong side. Label synchronous calls, asynchronous messages, replication, control-plane, cross-region, cross-project, hybrid, and internet egress relationships distinctly when they affect interpretation. Egress through Cloud NAT, traffic between regions and traffic over Cloud Interconnect or Cloud VPN are cost-bearing: keep them visible.

## Review loop

Start with the smallest useful diagram. After the first render of a new diagram, fix clipping, collisions, false containment, inconsistent icon scale, excessive whitespace, crossed edges, weak contrast, and ambiguous direction. Do not solve a crowded diagram by shrinking everything until labels are unreadable; split views or add a detail diagram when needed.

## Editing an existing diagram

In an UPDATE or REFLOW, as `drawio-core-generation` defines them, layout work is bounded by the approved change manifest.

- Place a new cell in free space inside its real boundary, on the existing grid and spacing of that diagram, even where they differ from the defaults above.
- Name every geometry change before it is made. A container that must grow to hold an addition, an edge that must be rerouted because one of its ends moved, and a label that follows its edge are dependent changes: the manifest lists the classes it permits.
- Do not move, resize or reroute anything else. Existing waypoints are kept unless the manifest names that edge.
- The defaults above are for new diagrams and for the cells a reflow names. They are not a reason to re-space a diagram that was not asked to change.
- Never run an automatic layout over an existing diagram.
- `diff_drawio.py` in `diagram-validation-and-evidence` compares the result with the original and fails on any change the manifest does not cover.
