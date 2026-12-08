---
description: "Model a recognizable Google Cloud architecture pattern honestly in Draw.io"
agent: google-cloud-expert-designer
---

# Model a Google Cloud architecture pattern

## Inputs

The pattern in question: VPC or Shared VPC networking, serverless, GKE, event-driven, data and analytics, hybrid connectivity, CI/CD, multi-region, or security and governance layers. Also the user's actual requirements or source evidence, and the routing, failover, replication and consistency expectations that apply. When the user names only a pattern, the result is a designed reference, and the report says so.

This prompt is a CREATE. If the output path already holds a diagram, or the request is to change one, use the `update-google-cloud-diagram` prompt instead. An existing diagram given as input is read, never written.

## Workflow

1. Apply `google-cloud-architecture-patterns` and run its checks for the named pattern. For example, a VPC network is global and a subnet regional; a Shared VPC network belongs to the host project while a service project owns its own resources; Cloud NAT is regional; a synchronous request is not an asynchronous delivery; a pipeline is not a runtime dependency; a global load balancer does not replicate or move database traffic.
2. Apply `google-cloud-architecture-design` to separate what the user's evidence shows from what the pattern adds. Mark every relationship observed, inferred or designed.
3. Apply `drawio-visual-quality-and-preservation` to choose the layout mode (COMPACT, STANDARD or DETAILED) with `check_visual.py --select-mode`, from the mode the user asked for or the audience. Apply `google-cloud-layout-and-composition` with that mode's Google Cloud values so that routing, failover authority, replication direction, active/active versus active/passive, and cross-region, cross-project, hybrid and egress edges are visible and labeled distinctly. A pattern does not imply a protocol or a port: write one only when the user or the source states it.
4. Apply `google-cloud-icons-and-visual-language`, then `drawio-core-generation`, `drawio-xml-authoring` for the file structure and `google-cloud-xml-authoring` for the Google Cloud invariants to write the file, with the mode recorded as `layoutMode`, with every icon style copied whole from draw.io's current Google Cloud library and boundaries nested organization > folder > project and VPC network > region > subnet > zone. Show governance and security services as a separate layer only when the user asks for them.
5. After every write, run the `diagram-validation-and-evidence` structural checks, including `check_drawio.py --strict`, and `check_visual.py` from `drawio-visual-quality-and-preservation` for the chosen mode.
6. Apply `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build, then complete `diagram-validation-and-evidence` with its visual checks on that render.

## Expected output

A `.drawio` pattern diagram with a legend; a list of deviations from the reference pattern; the unresolved assumptions, such as who decides failover, which way data replicates and which consistency model applies; and a completion report. Do not imply that Cloud Load Balancing, Cloud DNS, Cloud CDN or any other global service replicates or moves data.

Follow the `google-cloud-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
