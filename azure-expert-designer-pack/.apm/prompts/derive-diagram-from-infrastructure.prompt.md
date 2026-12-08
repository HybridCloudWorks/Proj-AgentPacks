---
description: "Derive an Azure diagram from Bicep, ARM, Terraform, Azure Developer CLI or Kubernetes source"
agent: azure-expert-designer
---

# Derive an Azure diagram from infrastructure source

## Inputs

- The repository or folders that hold Bicep, ARM, Terraform, Azure Developer CLI, Kubernetes manifests or CI/CD definitions, and the commit or branch to represent.
- The environment to show, and the parameter or variable files that define it.
- Diagram purpose, audience, fidelity and output location.

Do not run commands that need Azure credentials, a remote state backend or network access to registries (for example `az`, `azd`, or `terraform init` with a backend) unless the user approves that specific use.

This prompt is a CREATE: it draws a diagram where none exists. When a diagram of the system already exists, bringing it up to date with the source is an UPDATE: use the `update-azure-diagram` prompt, so that its IDs, layout and notes survive. Replacing it with a newly derived one is a REBUILD and needs the user's explicit authorization for that diagram.

## Workflow

1. Record a brief: purpose, audience, scope, source of truth (paths and commit), fidelity, output format, and that the task is reconstruction.
2. Apply `azure-architecture-design` in source-derived mode. Inventory files before drawing. Parse declared resources, modules, variables, outputs, dependencies, names, regions, providers and network references. For Bicep and ARM use resource IDs and `dependsOn`; for Terraform use resource addresses, references, modules, providers and backend context; treat Kubernetes objects as workload evidence, not a complete Azure network model.
3. Preserve unknown values, such as a region or address space supplied only by an unset variable, and label them as unknown on the diagram. Flag every relationship that needs deployment or portal evidence. A resource existing in code does not prove its runtime traffic, DNS, identity or data relationship is configured correctly.
4. Apply `drawio-core-generation` and its upstream routing reference: use an importer or a controlled extraction only when its input is actually available, then author or normalize native XML with icons from draw.io's current Azure library, boundaries nested by its workflow step 4, and precise network flows.
5. Choose the layout mode first with `drawio-visual-quality-and-preservation`: run `scripts/check_visual.py --select-mode` with the audience and any mode the user asked for (COMPACT, STANDARD or DETAILED; STANDARD by default), and record it as `layoutMode` on the title or legend cell. Apply `azure-icons-and-visual-language`, `drawio-layout-and-composition` with that mode's Azure values, `drawio-xml-authoring` for the file structure and stable IDs, and `azure-xml-authoring` for the Azure XML invariants. Write a protocol or a port on an edge only where the source, such as a listener, a security rule or a connection string's scheme, states it; otherwise the label says what is known. Derive stable cell IDs from resource addresses or names so a later update can find each cell and the change diffs cleanly.
6. Apply `azure-architecture-patterns` when the source implements a recognizable pattern, such as hub-spoke private networking or AKS, so the pattern is drawn honestly.
7. Apply `diagram-validation-and-evidence`: trace every component and relationship back to a file and resource, and run its checker with `--strict` after the write. Run `scripts/check_visual.py <file> --mode <mode>` from `drawio-visual-quality-and-preservation` and correct what it reports before the render; in DETAILED mode with eight or more flows, produce the communication matrix with `--matrix`. Apply `drawio-render-export-and-review` when Draw.io Desktop is detected, including the Microsoft Store build that `drawio-render-export-and-review` lists; export with `-k`, never with `--layout` or `--normalize`, and with `--embed-svg-images` for SVG, and confirm that every Azure icon drew. Then run `diagram-validation-and-evidence` again after the last edit.

Write a new file. Never write over an existing diagram from this prompt.

## Expected output

- A new uncompressed `.drawio` file whose cells trace to source resources.
- A source inventory: files read, resources and modules found, references used, unknown values, and sources not read (such as remote state).
- An evidence matrix labeling each component and relationship `observed`, `inferred` or `designed`, with the relationships that still need deployment evidence.
- A completion report that follows the `azure-expert-designer-contract` instruction. Source code is intent, so live state stays `not-verified` unless an approved live check was run.
