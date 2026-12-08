---
description: "Model a recognizable AWS architecture pattern honestly in Draw.io"
agent: aws-expert-designer
---

# Model an AWS architecture pattern

## Inputs

The pattern in question: VPC networking, serverless, containers, event-driven, data and analytics, hybrid connectivity, CI/CD, multi-Region, or security and governance layers. Also the user's actual requirements or source evidence, and the routing, failover, replication and consistency expectations that apply. When the user names only a pattern, the result is a designed reference, and the report says so.

This prompt is a CREATE. If the output path already holds a diagram, or the request is to change one, use the `update-aws-diagram` prompt instead. An existing diagram given as input is read, never written.

## Workflow

1. Apply `aws-architecture-patterns` and run its checks for the named pattern. For example, a public subnet is a route-table property; synchronous invocation is not asynchronous delivery; a pipeline is not a runtime dependency; an edge service does not replicate or move database traffic.
2. Apply `aws-architecture-design` to separate what the user's evidence shows from what the pattern adds. Mark every relationship observed, inferred or designed.
3. Apply `drawio-visual-quality-and-preservation` to choose the layout mode (COMPACT, STANDARD or DETAILED) with `check_visual.py --select-mode`, from the mode the user asked for or the audience. Apply `aws-layout-and-composition` with that mode's AWS values so that routing, failover authority, replication direction, active/active versus active/passive, and cross-AZ, cross-Region, hybrid and egress edges are visible and labeled distinctly. A pattern does not imply a protocol or a port: write one only when the user or the source states it.
4. Apply `aws-icons-and-visual-language`, then `drawio-core-generation`, `drawio-xml-authoring` for the file structure and `aws-xml-authoring` for the AWS invariants to write the file, with the mode recorded as `layoutMode`, with every icon and group style copied whole from draw.io's AWS library and boundaries nested account > Region > VPC > Availability Zone > subnet. Show governance and security services as a separate layer only when the user asks for them.
5. After every write, run the `diagram-validation-and-evidence` structural checks, including `check_drawio.py --strict`, and `check_visual.py` from `drawio-visual-quality-and-preservation` for the chosen mode.
6. Apply `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build, then complete `diagram-validation-and-evidence` with its visual checks on that render.

## Expected output

A `.drawio` pattern diagram with a legend; a list of deviations from the reference pattern; the unresolved assumptions, such as who decides failover, which way data replicates and which consistency model applies; and a completion report. Do not imply that Route 53, Global Accelerator, CloudFront or any other edge service replicates or moves data.

Follow the `aws-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
