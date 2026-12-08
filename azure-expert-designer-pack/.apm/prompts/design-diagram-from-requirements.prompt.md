---
description: "Design an editable Azure architecture diagram in Draw.io from written requirements"
agent: azure-expert-designer
---

# Design an Azure diagram from requirements

## Inputs

- The written requirements, user stories or architecture notes, and any decisions already made.
- Diagram purpose, audience, expected fidelity, output format and output location.
- Any infrastructure code, existing diagram or repository the user points to. Source evidence takes precedence over prose.

Ask only when a missing input would materially change the architecture or the visual scope; otherwise record an assumption and proceed. Do not invent credentials, subscription names, regions or organizational policy.

This prompt is a CREATE. If the output path already holds a diagram, or the request is to change one, use the `update-azure-diagram` prompt instead. An existing diagram given as input is read, never written.

## Workflow

1. Record a brief: purpose, audience, scope, source of truth, fidelity, output format, and that the task is design.
2. Apply `azure-architecture-design` in interactive design mode. Ask only questions that change the result: business flow, data sensitivity, availability target, regions, connectivity, identity, scale and required output. Offer a minimal architecture with optional security, reliability, observability and governance layers. Mark each relationship `designed` unless the user supplied evidence for it.
3. Apply `azure-architecture-patterns` when the requirements describe a recognizable pattern, and record where the design deviates from it.
4. Apply `drawio-core-generation` workflow steps 2 to 4: choose the generation path (native XML when Azure icons, custom boundaries or precise edge routing matter), take every icon from draw.io's current Azure library, and nest boundaries by its Azure scope rules. A VNet lives in one region. Subnets span every zone of their region, so a subnet never sits inside a zone frame, and zone-redundant resources carry their zones in their labels. PaaS reached through a private endpoint stays outside the VNet with only the endpoint NIC in the subnet. App Service with regional VNet integration stays outside the VNet, with an outbound edge into its delegated subnet. When a resource's resource group differs from its VNet's, parent it to the network boundary it is deployed into and show its resource group in its label or a decorative `container=0` frame.
5. Apply `azure-icons-and-visual-language` for the palette icon style, the 48 px icon size, product labels, scope icons and boundary styles. Use a neutral labeled shape when the exact icon or service name is uncertain, and record the limitation.
6. Choose the layout mode first with `drawio-visual-quality-and-preservation`: run `scripts/check_visual.py --select-mode` with the audience and any mode the user asked for (COMPACT, STANDARD or DETAILED; STANDARD by default), and record it as `layoutMode` on the title or legend cell. Apply `drawio-layout-and-composition` with that mode's Azure values for spacing, hierarchy, orthogonal edges, edge-label placement and the legend, `drawio-xml-authoring` for the file structure, stable IDs, explicit parents and valid, labelled edges, and `azure-xml-authoring` for the Azure XML invariants. Write a protocol or a port on an edge only where the requirement or the user states it; otherwise the label says what is known.
7. Apply `diagram-validation-and-evidence` after every write, including its checker with `--strict` and the scope rules in its `references/provider-checks.md`. Run `scripts/check_visual.py <file> --mode <mode>` from `drawio-visual-quality-and-preservation` and correct what it reports before the render; in DETAILED mode with eight or more flows, produce the communication matrix with `--matrix`. If Draw.io Desktop is detected, including the Microsoft Store build that `drawio-render-export-and-review` lists, apply `drawio-render-export-and-review`, export with `-k`, never with `--layout` or `--normalize`, and with `--embed-svg-images` for SVG, confirm that every Azure icon drew, and fix what the first render shows; otherwise state that rendering was not run.
8. After the last edit, run `diagram-validation-and-evidence` again, so the final checker result and the visual review describe the file you deliver.

Write a new file. Never write over an existing diagram from this prompt.

## Expected output

- A new uncompressed `.drawio` file at the agreed path.
- A companion report: the brief, component and relationship evidence labeled `observed`, `inferred` or `designed`, design decisions, assumptions, legend notes and open questions.
- A completion report that follows the `azure-expert-designer-contract` instruction. Structural and visual checks are reported separately, and live Azure state is `not-verified` because a design has not been deployed.
