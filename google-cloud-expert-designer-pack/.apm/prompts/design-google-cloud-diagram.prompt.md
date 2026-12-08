---
description: "Design a Google Cloud architecture diagram in Draw.io from written requirements"
agent: google-cloud-expert-designer
---

# Design a Google Cloud architecture diagram from requirements

## Inputs

The user's requirements or design notes; the diagram's purpose, audience and output location; and any stated constraints on the organization, folders and projects, regions, availability, data sensitivity, traffic, connectivity, identity and scale. Take from the text whatever it already settles. Ask only the questions that change the diagram or its visual scope; record everything else as an assumption and continue.

This prompt is a CREATE. If the output path already holds a diagram, or the request is to change one, use the `update-google-cloud-diagram` prompt instead.

## Workflow

1. Apply `drawio-core-generation` to fix purpose, audience, scope, fidelity, output path and generation path. Native XML is the default when Google Cloud icons, custom boundaries or precise edge routing matter.
2. Apply `google-cloud-architecture-design` in interactive design mode. Build the model: organization, folders and projects; VPC networks, regions, subnets and zones, and Shared VPC host and service projects where used; ingress, egress and private connectivity; compute, data, messaging, identity, secrets and observability. Mark every relationship observed (stated by the user), inferred or designed. Offer a minimal diagram with optional security, reliability, observability and governance layers rather than drawing every possible product. Do not choose the architecture for the user: an undecided design question is recorded as unresolved.
3. Apply `google-cloud-architecture-patterns` when the design follows a recognizable pattern, and record where it deviates.
4. Apply `google-cloud-icons-and-visual-language` for icons, product labels and boundaries, with every icon style copied whole from draw.io's current Google Cloud library, a product name in the label of every category icon, and every icon parented to its real boundary. AWS and Azure components take their own provider's current icons under `drawio-core-generation`; only custom applications, teams and third-party systems get labelled neutral shapes. Record any approximate mapping.
5. Apply `drawio-visual-quality-and-preservation` to choose the layout mode before drawing: COMPACT, STANDARD or DETAILED, with `check_visual.py --select-mode --audience "<audience>"`, and `--requested <MODE>` when the user named one. Then apply `google-cloud-layout-and-composition` with that mode's Google Cloud values for flow direction, spacing, hierarchy, numbered steps and the legend, and to keep cross-region, cross-project, hybrid and egress paths visible. Write a protocol or a port on an edge only when the requirements state it, and do not invent a configuration value to fill a DETAILED diagram.
6. Apply `drawio-xml-authoring` for the file structure and stable semantic IDs, and `google-cloud-xml-authoring` for the Google Cloud invariants, to write uncompressed XML with the mode recorded as `layoutMode` and real containment: organization > folder > project, and VPC network > region > subnet > zone, with the global VPC network never inside a region and a regional subnet never inside a zone.
7. After every write, run the `diagram-validation-and-evidence` structural checks, including `check_drawio.py --strict`, and `check_visual.py` from `drawio-visual-quality-and-preservation` for the chosen mode, and fix every error before going on.
8. Apply `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build. Then complete `diagram-validation-and-evidence`, so that its visual checks rest on that render.

## Expected output

A new `.drawio` file at the agreed path; a companion report with the model, evidence labels, design decisions, legend notes and unresolved questions; and a completion report. Do not write over an existing diagram: changing one is an UPDATE under an approved change manifest, and replacing one is a REBUILD that needs explicit authorization.

Follow the `google-cloud-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
