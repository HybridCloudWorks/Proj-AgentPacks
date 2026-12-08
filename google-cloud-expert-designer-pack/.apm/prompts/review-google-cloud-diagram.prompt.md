---
description: "Review an existing Google Cloud Draw.io diagram for structural, semantic and visual correctness"
agent: google-cloud-expert-designer
---

# Review a Google Cloud diagram

## Inputs

The `.drawio` file; its intended purpose, audience and consumption size; and, when available, the requirements or infrastructure code it should match. This is a REVIEW: it is read-only. A change the user asks for is a separate UPDATE, REPAIR or REFLOW with its own prompt and approved change manifest.

## Workflow

1. Apply `diagram-validation-and-evidence`, judging the file against the `drawio-core-generation` output contract.
   - Structural checks: run `check_drawio.py`, with `--strict` unless the user wants the diagram to keep a legacy icon set, and report every legacy or unknown icon as a finding: `mxgraph.gcp2.*`, `mxgraph.gcp.*`, embedded console images, and any `mxgraph.gcp3` name the catalog does not list. Also check root structure, unique IDs, parent, source and target references, geometry, compression, safe labels, font and container styles, and orphaned or hidden cells.
   - Semantic checks against the supplied requirements or source.
2. Apply `drawio-xml-authoring` and `google-cloud-xml-authoring`, with their structure and checklist references, for low-level defects. Apply `google-cloud-icons-and-visual-language` for legacy shapes, invented icon names, recoloured or stretched icons, a category icon whose label does not name the product, a borrowed icon for Gemini, and Google Cloud icons used for components that are not Google Cloud products.
3. Apply `google-cloud-architecture-patterns` and `google-cloud-architecture-design` to judge whether the scopes are drawn honestly: a VPC network frame inside a region frame, a subnet frame inside a zone frame, a zone outside any region, a regional or global resource placed in a zone, a project frame used as a network boundary, a Shared VPC network drawn in a service project or a service project's resources drawn in the host project, a managed service drawn inside the customer's subnet, and decorative groups that imply network isolation.
4. Apply `drawio-visual-quality-and-preservation`: run `check_visual.py <file>`, which reads and never writes, in the diagram's own layout mode, and report each finding by page, cell and rule: stretched icons, mixed icon sizes, overlaps, cells outside their container, small fonts, routes through unrelated shapes, a missing legend, and in DETAILED unlabelled flows. For a DETAILED diagram, or on request, add the communication matrix from `check_visual.py --matrix`; a protocol or port the label does not state stays `not stated` and is never inferred from the products at either end. Apply `google-cloud-layout-and-composition` for readability: clipping, collisions, crossed edges, ambiguous direction and hidden cost-bearing paths.
5. Apply `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build, and write review renders outside the source folder.
6. Complete `diagram-validation-and-evidence` with the visual checks, run only on an output that was actually opened or rendered.

A compressed diagram may be decoded in memory for inspection; do not rewrite the source.

## Expected output

Findings located by page and cell ID. Each finding gives the evidence, its impact on interpretation (misleading, ambiguous, structural or cosmetic), the recommended correction, and whether it blocks the diagram's stated purpose. Then the checks actually run and their limits, the follow-up workflow recommended for each correction (a visual correction is a targeted UPDATE or REFLOW of the cells named, never a redraw), and a completion report. Do not edit or overwrite the diagram from this prompt, and do not publish it without explicit approval.

Follow the `google-cloud-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
