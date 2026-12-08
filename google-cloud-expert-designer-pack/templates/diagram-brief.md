# Diagram brief

Fill this in before drawing. It records what the Google Cloud Expert Designer agent settles first: operation, purpose, audience, scope, source of truth, expected fidelity, layout mode and output format. It also records the answers to the few questions that change the architecture or the visual scope. A question nobody answered becomes a recorded assumption, never a silent default.

## Task

- Operation: CREATE / UPDATE / REPAIR / REFLOW / REVIEW / EXPORT / REBUILD
- Task type: design from requirements / reconstruction from source / pattern model / update / review / repair / layout reflow / export
- Requested by and date:
- Existing diagram affected (path), and whether a change manifest for it is approved:

## Purpose and audience

- Decision or conversation the diagram supports:
- Audience, and how familiar they are with Google Cloud:
- Consumption size: slide / document page / screen / print

## Scope

- Organization, folders and projects shown:
- Shared VPC host and service projects, if any:
- Regions and zones:
- Environments:
- Layers requested: core flow / security / reliability / observability / governance
- Explicitly out of scope:

## Source of truth

| Source | Path or reference | Format | Standing |
|---|---|---|---|
|  |  | Terraform / other infrastructure code / application code / requirement text / existing diagram | authoritative / reference / unknown |

Steps that would need Google Cloud credentials, such as a Terraform plan against remote state, a `gcloud` command or a Cloud Asset Inventory export, and their approval state:

## Fidelity and output

- Fidelity: conceptual / logical / network-level / source-exact
- Layout mode: COMPACT / STANDARD / DETAILED, and whether the user chose it or `check_visual.py --select-mode` did
- Output `.drawio` path:
- Exports, only if required: format, pages, scale, background, output folder
- Generation path: native XML / Mermaid, then normalize / structured data with autolayout, then normalize / importer, then normalize
- Draw.io Desktop path and version (installer, per-user install, PATH or Microsoft Store build), or "not available" with the locations checked:

## Questions that change the design

Ask only what changes the architecture or the visual scope: workload flow, project and region model, data sensitivity, availability target, traffic pattern, connectivity, identity, scale and required output.

| Question | Answer | Assumption recorded if unanswered |
|---|---|---|
|  |  |  |

## Approvals

| Action | Needed for this task? | Granted by, and scope |
|---|---|---|
| Change an existing diagram (an approved change manifest) |  |  |
| Rebuild or delete an existing diagram |  |  |
| Overwrite a source file |  |  |
| Use live Google Cloud, `gcloud` or Terraform state reads that require credentials |  |  |
| Publish externally |  |  |
