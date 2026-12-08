# Design Decisions

This pack is new at version 1.0.0 (2026-12-08). It has no earlier releases, so this log records the decisions it starts with, not a history of changes. Its structure was adapted from this repository's AWS and Azure Expert Designer packs; where a decision below was first made for those packs, it is restated here for this one and nothing of their release history is carried over.

## Draw.io is the primary product

The pack is optimized for editable `.drawio` XML, not a generic architecture-writing Agent. Mermaid and other importers may accelerate standard diagrams, but Google Cloud icons with their full library style, nested boundaries, edge routing, and reviewable layout require native Draw.io XML or a controlled normalization step.

## The designer draws; it does not choose the architecture

Service selection, sizing, security design and cost belong to the architect or to the user's approved design. Where a diagram needs a design decision that nobody has made, the agent records it as an unresolved question and draws only what is settled. A pattern is a starting shape, not evidence: a component is drawn because the requirement or the source has it, never because the pattern usually does.

## Independent of the Google Cloud Architect pack

This pack and the Google Cloud Architect pack (`google-cloud-architect-pack`) are separate products. The designer has its own agent, contract instruction, skills and prompts, and names nothing of the architect pack in its installed content, so it works when installed alone. The two can be installed together: they share the five Draw.io foundation skills as identical copies, and no other name.

## Thin router plus focused Skills

The Agent contains only shared scope, evidence, safety, and routing. Generic Draw.io generation is separate from Google Cloud semantics so a diagram task does not load every Google Cloud pattern and icon rule. Each Google Cloud skill owns one thing: the model and its scope facts, patterns, icons and boundary styles, layout values, and the XML invariants.

## The shared foundation ships as complete copies

The pack consumes five shared, provider-neutral skills: `drawio-core-generation`, `drawio-xml-authoring`, `drawio-visual-quality-and-preservation`, `diagram-validation-and-evidence` and `drawio-render-export-and-review`. Each is a complete copy, synchronized from `shared-primitives/` at development time with `tooling/sync_shared.py` and recorded in `shared-primitives/consumers.json` and `shared-primitives/foundation.json` (foundation 1.3.0). Nothing is fetched or resolved at runtime: an installed pack has no dependency on the repository, on another pack or on the network. The copies are never edited in this pack; a change is made to the canonical copy and synchronized into every pack that ships it.

The mechanics below come from those skills, and this pack states them without changing them:

- **Seven operations.** Every task is a CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT or REBUILD. A task on an existing diagram is an UPDATE unless the user names another operation. A REBUILD is never inferred and needs the user's explicit authorization for that diagram.
- **Manifest before edit.** UPDATE, REPAIR and REFLOW need a JSON change manifest that the user approved before the first write. Everything the manifest does not name stays as it is: cell IDs, labels, styles, geometry, parents, connector endpoints and waypoints, pages and layers.
- **Semantic diff.** `diff_drawio.py` compares the original with the result; every difference is AUTHORIZED, DEPENDENT or UNEXPECTED, and one UNEXPECTED change fails. Findings the original already had are the baseline: they are reported and do not fail. The script proves that a result stays inside its manifest; it cannot prove who approved the manifest.
- **Targeted editor.** `edit_drawio.py` applies one edit per property of one cell to the original's bytes, runs the semantic diff itself and withdraws a result that fails it. Exit 0 is written and verified, 1 is failed and withdrawn, 2 is `EDIT_NOT_APPLIED`.
- **Layout modes.** COMPACT, STANDARD and DETAILED; STANDARD is the default for a new diagram, and an existing diagram keeps its mode. `google-cloud-layout-and-composition` gives each mode its Google Cloud values and never changes the icon size.
- **Visual corrections are targeted edits.** `check_visual.py` reads a diagram and reports; each finding is corrected on the cells it names, never by regenerating the file or running an automatic layout.
- **Communication matrix.** `check_visual.py --matrix` reads only edge labels and prints `not stated` for a protocol or a port the label does not carry.

## The gcp3 catalog is the approved icon mapping

Google publishes its icons at https://cloud.google.com/icons, and that page is the authority for which icons are current. A diagram cannot be checked against a web page, so the pack needs one mechanical mapping from a product to a draw.io style. That mapping is the icon catalog and preferences shipped in `diagram-validation-and-evidence`, built from draw.io's own palettes (draw.io 32.8.2, built 2026-12-08): the "Google Cloud Platform" current library, `gcp3`, with shapes `mxgraph.gcp3.<name>`.

- The agent copies every icon style whole from the catalog, as `check_drawio.py --find "<product or category>"` prints it, and confirms every name with `check_drawio.py --strict`. A style is never retyped from memory, and a shape name is never invented.
- The current set is small: 19 core product icons, which keep `fillColor=#4285f4`, and 26 category icons, which keep `fillColor=#9aa0a6`. Without its `fillColor` an icon draws incompletely, so the colour is part of the icon and is never changed.
- A product without a core icon uses the icon of its category, and the label carries the product name. Several products share one icon, so a category icon whose label does not name the product is a defect.
- Gemini has no official icon. It is drawn as a labelled neutral shape, and the choice is recorded. No nearby icon is borrowed for it.
- `mxgraph.gcp2.*`, `mxgraph.gcp.*` and the embedded "GCP Icons" images are legacy. They fail the strict check for new work and are left alone in an existing diagram unless the change manifest names them.

The draw.io library is maintained by the draw.io project. It is a copy of Google's icons, not a Google-maintained library, and the pack says so wherever it names it.

## The community icon library is recorded, not vendored

The community repository https://github.com/VeslavG/google-cloud-new-icons-2025 packages Google's 2025 icons as a draw.io library. It was inspected on 2026-12-08 as a cross-check that the set is 19 core and 26 category icons. It is not an official source and is not maintained by Google, and it carried no licence file when it was inspected. So none of its images or files are copied into this pack, the pack does not depend on it, and `compatibility/vendor-sources.yml` records it as `official: false` and `vendored: false`. The mapping the pack relies on is the catalog above, which comes from draw.io's own source.

## Icons keep the palette's proportions

The `gcp3` icons are not all square. The house size is the palette size scaled until the longer side is 48 px, for example 48x47.75 for Cloud Run and 34.95x48 for the Compute category. Forcing every icon to 48x48 would stretch most category icons, and a stretched icon is a distorted icon, and the pack's static visual check reports it. The style carries `aspect=fixed`, and the geometry must agree with it. The size is the same in every layout mode: a page over its mode's budget is split or moved to the next mode with the user's agreement, never scaled down.

## House boundary styles

The `gcp3` library has no boundary shapes, so there is no library style to copy for an organization, a folder, a project, a VPC network, a region, a subnet or a zone. Every boundary is a plain rectangle and a real container (`container=1;collapsible=0;recursiveResize=0`) in the house styles that the visual rules reference of `google-cloud-icons-and-visual-language` lists, and the skeleton template carries all of them. The colours are house choices, not Google boundary shapes, and a legend says so when the audience may read them as official. A frame used decoratively sets `container=0` explicitly and has no children. An existing diagram that uses other boundary styles keeps them.

## Google Cloud scope is drawn as it is

The nesting rules are the ones Google Cloud's own scoping gives, and they differ from the other providers', which is why they are stated in the agent, the contract instruction, three skills and the XML checklist:

- Ownership nests organization > folder > project. A project is an ownership, billing and IAM scope, not a network boundary, and no project frame sits inside another.
- A VPC network is a global resource of one project. Its frame sits in the project and is never drawn inside a region; it holds a region frame for every region the diagram shows.
- A subnet is regional. Its frame sits in a region frame of its VPC network and is never drawn inside a zone.
- A zone belongs to one region and holds zonal resources only. A regional resource, such as Cloud NAT or Cloud Router, is parented to the region frame; a global resource, such as a global external Application Load Balancer, is parented to the project, outside every region frame.
- A regional resource outside the VPC network sits in a location-only region frame parented to the project. Cloud SQL reached through private services access runs in a Google-managed network and is drawn there, not in the customer's subnet.

A layout convenience never changes which frame a resource sits in. A defect of this kind in an existing diagram is reported and corrected as an UPDATE with evidence; a REPAIR or a REFLOW does not change a parent to fix it.

## Shared VPC keeps two kinds of ownership apart

With Shared VPC the host project owns the VPC network, its subnets, routes and firewall rules, and each service project owns its own instances, clusters and services. The diagram keeps both facts: the network is drawn once, in the host project's frame; each service project's resources are drawn in that service project's frame; and a labelled edge joins each resource to the host project's subnet. Host and service projects are placed side by side, never one inside the other, and no second copy of the network is drawn in a service project. Drawing a service project's resources inside the host project's subnet frame would be simpler and would misstate who owns them.

## Source-derived diagrams have precedence

When Terraform, Kubernetes manifests, deployment configuration, or application code is available, the diagram starts from extracted evidence. Missing relationships are labeled as assumptions or design proposals rather than silently invented. A declared resource does not prove runtime traffic, DNS, IAM authorization, routing or data flow. Steps that need Google Cloud credentials, such as a Terraform plan against remote state, a `gcloud` command or a Cloud Asset Inventory export, wait for the user's approval.

## Cost-bearing edges are first-class

Cross-region, cross-project, internet, hybrid, and egress paths should be visible when relevant, including egress through Cloud NAT and traffic over Cloud Interconnect or Cloud VPN. The diagram does not calculate a bill, but it makes cost-sensitive design choices reviewable.

## Protocols and ports are never invented

A protocol, a port, an encryption setting or a direction is written on an edge only when the requirement, the infrastructure code or the user states it. Otherwise the label says what is known and the communication matrix says `not stated`. A port is never inferred from the products at either end, and a DETAILED diagram is not filled with configuration values nobody stated.

## Static and visual evidence are separate

XML parsing, the icon catalog check (`check_drawio.py`), edge-reference checks, the semantic diff and the static visual check (`check_visual.py`, which judges stored geometry and styles) are structural evidence. Opening or rendering in Draw.io and inspecting the result is visual evidence. Neither proves a deployed or secure Google Cloud system.

## Prompt names carry the provider

Prompts install as slash commands into one shared folder, so two packs that ship a prompt under the same name with different content silently replace one another's command. All eight of this pack's prompt names carry `google-cloud` inside the name, never as a prefix: `design-google-cloud-diagram`, `derive-google-cloud-diagram-from-infrastructure`, `model-google-cloud-architecture-pattern`, `update-google-cloud-diagram`, `review-google-cloud-diagram`, `repair-google-cloud-drawio-xml`, `reflow-google-cloud-diagram-layout` and `export-google-cloud-diagram`. None of them equals a prompt of the AWS or Azure designer packs or of the Google Cloud Architect pack, whose diagram prompt is `create-google-cloud-architecture-diagram`. The five Google Cloud skills are named `google-cloud-*` for the same reason; only the five shared skills use shared names, and those copies are identical.

Evidence, 2026-12-08, local: `python tooling/check_collisions.py --strict` exited 0 and reported 0 collisions, and `python tooling/sync_shared.py --check` exited 0 with every shared copy identical, on the branch that holds this pack.

## Workflows and prompts

1. **Eight prompts, one per primary workflow.** Three are a CREATE (design, derive, pattern), and there is one each for UPDATE, REVIEW, REPAIR, REFLOW and EXPORT. No prompt adds a capability the skills do not describe, and none performs a REBUILD.
2. **One prompt covers every infrastructure source.** `google-cloud-architecture-design` treats source-derived mode as one workflow with per-format rules for Terraform, Kubernetes manifests and Cloud Run, Cloud Build or Cloud Deploy configuration, so the derive prompt follows it.
3. **Every prompt names `drawio-core-generation` and `diagram-validation-and-evidence`.** The agent says to always use both. Review and export apply the core skill's output contract as the standard they check against, not as a generator.
4. **Prompts reference only installed content:** skill names and the `google-cloud-expert-designer-contract` instruction. They do not reference `templates/`, `examples/` or `docs/`, because APM installs none of them.
5. **Approval rules live in the agent.** The contract instruction defines the completion report, the record of a change to an existing diagram and the Google Cloud scope facts. The approval rules (ask before deleting a diagram, overwriting source files, publishing externally, or using live `gcloud`, Cloud Asset Inventory or Terraform state reads that require credentials) live in the agent body, and the prompts restate them from there.

## Review and report vocabulary

6. **Review impact scale.** The pack defines no severity scale for findings. Reviews classify impact on interpretation as misleading, ambiguous, structural or cosmetic, plus a yes/no "blocks the stated purpose", as the review prompt states. This is a reporting format, not a new capability.
7. **No status vocabulary was invented.** The contract defines report sections and evidence labels but no status names, so the examples state each outcome in one plain sentence.
8. **Two label sets, kept apart.** Completion reports use only the contract's seven labels. Companion-report evidence matrices use `observed`, `inferred`, `designed` and `unresolved` for semantic evidence.

## Templates

9. **No handoff template.** The pack has one agent and no specialists. Continuity is carried by the companion report and the completion report's `next_safe_action`, so a handoff form would have invented a contract.
10. **The skeleton encodes the scope rules.** `templates/google-cloud-diagram-skeleton.drawio` draws an organization and one project, a global VPC network holding one region, one regional subnet and two zones, a global external Application Load Balancer at project level, a regional Cloud NAT gateway in the region frame, Cloud SQL in a location-only region frame, and a decorative auxiliary-services frame with `container=0`. It records `layoutMode="STANDARD"` on its title cell, and every edge carries a label without a port.

## Examples

11. **Examples are synthetic.** Organization, project, repository and resource names, ranges and counts are fictional. Product behaviours the examples rely on are the ones this pack's skills state; each example labels live and documentation checks as not-verified.
12. **One example follows a real run.** `examples/incremental-update-workflow.md` follows a run made on 2026-12-08 with this pack's own `diff_drawio.py`, `edit_drawio.py`, `check_drawio.py` and `check_visual.py` on a copy of the skeleton as it stood that day, with Python 3.14; its file digests are placeholders, because the skeleton changed afterwards. The other examples are narratives: the commands they show are the shared skills' real commands and options, and their output is illustrative.
13. **Draw.io Desktop paths are illustrative.** `drawio-render-export-and-review` requires detecting the executable and recording its version before use. No example's render was made for this pack.

## Not established

- How a model behaves when the agent and the prompts are invoked. Tests cover helper code, the pack's `.drawio` files and the routing text only.
- No render of the skeleton or the fixture is recorded in this log.
- The external pages in `SOURCE_TRACEABILITY.md` were not fetched again while this log was written; the dates given are those the pack's shared references record.
- Release: the pack is released by a tag named `google-cloud-expert-designer-v1.0.0`, which only the repository owner creates.
