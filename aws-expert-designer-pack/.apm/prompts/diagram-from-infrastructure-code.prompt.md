---
description: "Derive an AWS architecture diagram from CloudFormation, CDK or Terraform source"
agent: aws-expert-designer
---

# Derive an AWS diagram from infrastructure code

## Inputs

The repository paths that hold the CloudFormation templates, CDK app or Terraform configuration; the stacks, modules, environments or workspaces in scope; any existing diagram of the same system; and the audience and output path. Read the source before asking anything, and ask only about scope the files cannot settle.

This prompt is a CREATE: it draws a diagram where none exists. When a diagram of the system already exists, bringing it up to date with the source is an UPDATE: use the `update-aws-diagram` prompt, so that its IDs, layout and notes survive. Replacing it with a newly derived one is a REBUILD and needs the user's explicit authorization for that diagram.

## Workflow

1. Apply `aws-architecture-design` in source-derived mode and inventory the files before drawing.
   - CloudFormation: resource types, `Ref`, `Fn::GetAtt`, `DependsOn`, parameters, mappings and nested stacks.
   - CDK: use synthesized output when it is available; otherwise read the constructs and label the logical-to-physical mapping as uncertain.
   - Terraform: AWS resources, modules, providers, references, outputs and backend context.
   Preserve unknown values such as parameters without defaults, variable-driven counts and lookups. Mark each relationship observed, inferred or designed. A declared resource does not prove runtime traffic, DNS, IAM authorization, routing or data flow.
2. Apply `drawio-core-generation` to choose the generation path: native XML for AWS4 icons and precise boundaries; an installed importer or a controlled extraction as a starting point; structured generation with autolayout for large graphs, followed by AWS normalization.
3. Apply `drawio-visual-quality-and-preservation` to choose the layout mode (COMPACT, STANDARD or DETAILED) with `check_visual.py --select-mode`, from the mode the user asked for or the audience, and record it as `layoutMode`. Apply `aws-icons-and-visual-language`, `aws-layout-and-composition` with that mode's AWS values, `drawio-xml-authoring` for the file structure and `aws-xml-authoring` for the AWS invariants. Copy every icon and group style whole from draw.io's AWS library, and nest account > Region > VPC > Availability Zone > subnet as the source places each resource. Derive cell IDs from logical IDs or resource addresses, normalized to safe characters, so a later update can find each cell and the change diffs cleanly. Write a protocol or a port on an edge only where the source states it, such as a listener or a security group rule; where it does not, the label says what is known and the communication matrix says `not stated`.
4. Apply `aws-architecture-patterns` when the source implements a recognizable pattern, and record where it deviates.
5. After every write, run the `diagram-validation-and-evidence` structural checks, including `check_drawio.py --strict`, and `check_visual.py` from `drawio-visual-quality-and-preservation` for the chosen mode. In DETAILED with eight or more flows, produce the communication matrix with `check_visual.py --matrix`.
6. Apply `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build.
7. Complete `diagram-validation-and-evidence` as a source-to-diagram audit, with its visual checks on the render: every component and edge traces to a file location or carries an explicit label.

Ask before any step that needs AWS credentials, such as a CDK context lookup that is not cached, a Terraform plan against remote state, or a live account snapshot. Write a new file. Never write over an existing diagram from this prompt.

## Expected output

A `.drawio` file; a companion report that maps each component and relationship to its source location and evidence label; the relationships that still need deployment, CloudTrail, AWS Config or runtime evidence; and a completion report.

Follow the `aws-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
