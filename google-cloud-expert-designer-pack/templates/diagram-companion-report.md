# Companion report for a diagram

This report sits beside the `.drawio` file whenever a task involves design decisions or source inference. It carries what the drawing cannot: where each element came from, how strongly the evidence supports it, which choices were made and why, and what is still open. Keep it short. If a row explains nothing a reviewer would ask about, leave it out.

The evidence matrices use the four labels the diagram skills define for semantic evidence: `observed`, `inferred`, `designed` and `unresolved`. The completion report then uses the contract's labels for checks.

## Diagram

- File and pages:
- Layout mode: COMPACT / STANDARD / DETAILED
- Date and sources, with the commit if known:
- Purpose and audience, one line each:

## Evidence matrix: components

| Cell ID | Element | Placement (organization / folder / project / VPC network / region / subnet / zone) | Source location | Label |
|---|---|---|---|---|
|  |  |  | file:line, requirement ID, or the user's answer | observed / inferred / designed / unresolved |

## Evidence matrix: relationships

| Edge ID | From → To | Kind | Crosses | Source location | Label |
|---|---|---|---|---|---|
|  |  | synchronous request / asynchronous message / replication / control plane / hybrid / egress | zone / region / project / internet / none |  |  |

A declared resource does not prove runtime traffic, DNS, IAM authorization, routing or data flow. Label a relationship `observed` only for what the source states. A protocol or a port is written on an edge only when the source states it.

## Communication matrix

Only when requested. Produce it with `check_visual.py --matrix`; a protocol or port that no edge label states reads `not stated`.

## Design decisions

| Decision | Alternatives considered | Reason | Label |
|---|---|---|---|
|  |  |  | designed / inferred |

## Icon mappings

| Element | Library | Exact name, or neutral shape | Why approximate |
|---|---|---|---|
|  | Google Cloud current (`gcp3`): core product icon / category icon; AWS current (`aws4`) / Azure (`azure2`) / neutral |  |  |

Use Google Cloud icons only for Google Cloud products. A product without its own core icon draws its category icon, and its label names the product. AWS and Azure components use their own provider's current library, as `drawio-core-generation` describes. Custom applications, teams and third-party systems get labelled neutral shapes.

## Legend notes

Explain each non-obvious item: routing, replication direction, IAM, project boundaries and Shared VPC attachment, location-only region frames, the house boundary colours (they are not Google shapes), decorative frames (`container=0`, never parents), and cross-zone, cross-region, cross-project, hybrid and egress paths.

## Needs evidence beyond the source

| Relationship or claim | Evidence that would settle it |
|---|---|
|  | deployment output / Cloud Asset Inventory / Cloud Audit Logs / runtime telemetry / current Google Cloud documentation |

## Unresolved questions

- Question, who can answer it, and what changes in the diagram for each answer.
