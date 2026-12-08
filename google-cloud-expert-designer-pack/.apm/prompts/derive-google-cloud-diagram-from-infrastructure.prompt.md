---
description: "Derive a Google Cloud architecture diagram from Terraform, deployment configuration or other infrastructure source"
agent: google-cloud-expert-designer
---

# Derive a Google Cloud diagram from infrastructure code

## Inputs

The repository paths that hold the Terraform configuration, Kubernetes manifests, Cloud Run, Cloud Build or Cloud Deploy configuration; the modules, environments or workspaces in scope; any existing diagram of the same system; and the audience and output path. Read the source before asking anything, and ask only about scope the files cannot settle.

This prompt is a CREATE: it draws a diagram where none exists. When a diagram of the system already exists, bringing it up to date with the source is an UPDATE: use the `update-google-cloud-diagram` prompt, so that its IDs, layout and notes survive. Replacing it with a newly derived one is a REBUILD and needs the user's explicit authorization for that diagram.

## Workflow

1. Apply `google-cloud-architecture-design` in source-derived mode and inventory the files before drawing.
   - Terraform: `google_*` resources, modules, providers, references, outputs and backend context. Read each resource's `project`, `region`, `zone` or `location`, each subnetwork's `network` and `region`, the Shared VPC host and service project resources, and each project's folder or organization.
   - Kubernetes manifests: what they deploy and to which cluster; a Kubernetes object is not a Google Cloud resource.
   - Cloud Run, Cloud Build and Cloud Deploy configuration: the services, their regions and their targets.
   Preserve unknown values such as variables without defaults, variable-driven counts and data lookups. Mark each relationship observed, inferred or designed. A declared resource does not prove runtime traffic, DNS, IAM authorization, routing or data flow.
2. Apply `drawio-core-generation` to choose the generation path: native XML for Google Cloud icons and precise boundaries; an installed importer or a controlled extraction as a starting point; structured generation with autolayout for large graphs, followed by Google Cloud normalization.
3. Apply `drawio-visual-quality-and-preservation` to choose the layout mode (COMPACT, STANDARD or DETAILED) with `check_visual.py --select-mode`, from the mode the user asked for or the audience, and record it as `layoutMode`. Apply `google-cloud-icons-and-visual-language`, `google-cloud-layout-and-composition` with that mode's Google Cloud values, `drawio-xml-authoring` for the file structure and `google-cloud-xml-authoring` for the Google Cloud invariants. Copy every icon style whole from draw.io's current Google Cloud library, and nest organization > folder > project and VPC network > region > subnet > zone as the source places each resource: the VPC network frame in its project and never in a region, each subnet in its region and never in a zone. With Shared VPC, draw the network in the host project and each service project's resources in that service project. Derive cell IDs from resource addresses, normalized to safe characters, so a later update can find each cell and the change diffs cleanly. Write a protocol or a port on an edge only where the source states it, such as a forwarding rule or a firewall rule; where it does not, the label says what is known and the communication matrix says `not stated`.
4. Apply `google-cloud-architecture-patterns` when the source implements a recognizable pattern, and record where it deviates.
5. After every write, run the `diagram-validation-and-evidence` structural checks, including `check_drawio.py --strict`, and `check_visual.py` from `drawio-visual-quality-and-preservation` for the chosen mode. In DETAILED with eight or more flows, produce the communication matrix with `check_visual.py --matrix`.
6. Apply `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build.
7. Complete `diagram-validation-and-evidence` as a source-to-diagram audit, with its visual checks on the render: every component and edge traces to a file location or carries an explicit label.

Ask before any step that needs Google Cloud credentials, such as a Terraform plan against remote state, a `gcloud` command or a Cloud Asset Inventory export. Write a new file. Never write over an existing diagram from this prompt.

## Expected output

A `.drawio` file; a companion report that maps each component and relationship to its source location and evidence label; the relationships that still need deployment, Cloud Asset Inventory, audit-log or runtime evidence; and a completion report.

Follow the `google-cloud-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
