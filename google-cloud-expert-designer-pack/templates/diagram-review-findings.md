# Diagram review findings

The record of a read-only review of an existing Google Cloud diagram. A review changes no files. Corrections become recommendations for a follow-up workflow (repair, update, reflow or export), and each one that changes the source needs its own approved change manifest.

## Review scope

- Diagram: path, pages, and whether the payload is compressed:
- Compared against: requirements, Terraform, other infrastructure code or application code, with paths:
- Purpose, audience and consumption size:
- Checks run:
  - Structural: `check_drawio.py` mode (strict or default, and why), exit code, icon counts per provider and status, catalog draw.io version; `diff_drawio.py --inventory`; and anything checked by reading the XML
  - Semantic: sources compared
  - Static visual: `check_visual.py`, the layout mode and whether it was recorded or inferred, and `--matrix` if a communication matrix was requested
  - Visual: renderer and version, render location (outside the source folder), size reviewed; or "not run" and the reason

## Impact scale

- **misleading**: the diagram states or implies something the evidence contradicts or does not support. Examples: a VPC network frame inside a region frame, a subnet frame inside a zone frame, a service project's resource inside the host project's frame, a managed service drawn inside a customer subnet it has no address in, false containment, a decorative frame that implies network isolation, hidden replication, a hidden egress or cross-region path.
- **ambiguous**: a reader cannot tell what is meant. Examples: an edge that ends on a boundary, a missing arrowhead, an unlabelled path across a boundary, a category icon whose label does not name the product.
- **structural**: a file defect that breaks opening, editing, diffing or rendering. Examples: a dangling reference, a duplicate ID, a compressed payload, a legacy or invented shape, a hand-typed or recoloured library style.
- **cosmetic**: a breach of convention or a readability issue only, such as font, spacing, icon proportions or label size.

## Findings

| ID | Page / cell ID | Finding | Evidence | Impact | Recommended correction | Blocks the stated purpose? |
|---|---|---|---|---|---|---|
|  |  |  | file:line, cell style, checker rule, or render observation, with its evidence label |  |  | yes / no |

## Not reviewed

- Areas, pages or claims outside this review, and why.

## Recommended follow-up

| Finding IDs | Workflow | Approval needed |
|---|---|---|
|  | repair / update / reflow / export | an approved change manifest, and whether the result is a new file or the existing file with a kept copy; an output folder for an export |
