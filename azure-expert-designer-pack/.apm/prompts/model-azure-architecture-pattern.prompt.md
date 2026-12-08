---
description: "Model a recognizable Azure architecture pattern in Draw.io without misleading flows"
agent: azure-expert-designer
---

# Model an Azure architecture pattern

## Inputs

- The pattern requested or implied: serverless web, VNet with private endpoints, AKS, data and analytics, CI/CD, landing zone and governance, hybrid connectivity, or multi-region.
- The services the user has chosen, and the requirements that drive the pattern, such as availability target, failover expectations, regions and connectivity.
- Any source evidence, existing diagram and the output location.

This prompt is a CREATE. If the output path already holds a diagram, or the request is to change one, use the `update-azure-diagram` prompt instead. An existing diagram given as input is read, never written.

## Workflow

1. Record a brief: purpose, audience, scope, source of truth, fidelity, output format and task type.
2. Apply `azure-architecture-patterns`. Run the pattern check that matches the request: show only what is configured or designed; distinguish private endpoints from service endpoints and inbound routes; separate the AKS control plane, node pools, ingress and workload identity; keep CI/CD out of the runtime path; draw governance as its own layer; and for hybrid or multi-region designs label routing, failover authority, replication direction and whether each tier is active/active or active/passive.
3. Apply `azure-architecture-design` to place subscriptions, resource groups, regions, zones, VNets and subnets as distinct concepts and to label each relationship `observed`, `inferred` or `designed`.
4. When the requested pattern and the chosen services disagree, for example an active/active request with a data tier that has a single writable primary, draw what the services actually do and record the conflict as a design decision or an open question. Do not silently substitute a different service.
5. Choose the layout mode first with `drawio-visual-quality-and-preservation`: run `scripts/check_visual.py --select-mode` with the audience and any mode the user asked for (COMPACT, STANDARD or DETAILED; STANDARD by default), and record it as `layoutMode` on the title or legend cell. Apply `drawio-layout-and-composition` with that mode's Azure values: left-to-right data flow, top-to-bottom for governance, deployment or control-plane flows, global ingress outside regional frames, distinct edge styles for synchronous calls, asynchronous messages, replication and control-plane relationships, and a separate view when one page would be crowded.
6. Apply `drawio-core-generation` workflow steps 2 to 4 for the generation path, current icons and boundary nesting: one VNet per region, joined by a labelled peering edge; no subnet inside a zone frame; zone-redundant resources labelled with their zones. Then apply `azure-icons-and-visual-language` for icon style and labels, `drawio-xml-authoring` for XML structure and stable IDs, and `azure-xml-authoring` for the Azure XML invariants. Write a protocol or a port on an edge only where the requirement, the source or the user states it; otherwise the label says what is known.
7. Apply `diagram-validation-and-evidence` after every write, including its checker with `--strict`, then `scripts/check_visual.py <file> --mode <mode>` from `drawio-visual-quality-and-preservation`, with the communication matrix from `--matrix` in DETAILED mode with eight or more flows, and `drawio-render-export-and-review` when Draw.io Desktop is detected, including the Microsoft Store build that `drawio-render-export-and-review` lists; export with `-k`, never with `--layout` or `--normalize`, and with `--embed-svg-images` for SVG, and confirm that every Azure icon drew. Run `diagram-validation-and-evidence` again after the last edit.

Write a new file. Never write over an existing diagram from this prompt.

## Expected output

- A new uncompressed `.drawio` file with labeled routing, replication direction, failover authority and active/active or active/passive semantics, plus a legend.
- A companion report listing the pattern applied, deviations from it, design decisions, assumptions and open questions.
- A completion report that follows the `azure-expert-designer-contract` instruction.
