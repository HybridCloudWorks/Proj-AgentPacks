# Worked example: order portal from written requirements

Synthetic scenario. The organization `acme.example`, the project `acme-orders-prod`, names, paths, ranges and counts are fictional. Workflow prompt: `design-google-cloud-diagram`. The command output shown is illustrative, except the mode selection, which is what this pack's `check_visual.py` prints for that audience.

## Request and framing

The user supplies `requirements/order-portal.md` with six statements and asks for a diagram for next week's security design review. The design in it was approved by the team's architect; the diagram is to show it, not to change it.

- R1: Customers place orders through a web front end over HTTPS.
- R2: The application runs on Cloud Run, with no servers to patch.
- R3: Order data includes personal data and stays in europe-west1.
- R4: Orders are stored in Cloud SQL, reached by private IP only.
- R5: The database survives the loss of one zone.
- R6: The payment provider allowlists our outbound IP addresses.

Framing under `drawio-core-generation`:

- Operation: CREATE. No diagram exists at the output path.
- Purpose: a security design review.
- Audience: architects and security reviewers.
- Fidelity: logical, with the resource hierarchy and network boundaries, but not every firewall rule.
- Output: a new file, `architecture/order-portal.drawio`, plus a companion report.
- Generation path: native XML, because the diagram needs draw.io's Google Cloud library icons with their full style, real organization, project, VPC network, region and subnet containment, and a precisely routed egress edge.

## Questions asked

`google-cloud-architecture-design` in interactive design mode asks only questions that change the diagram or its scope.

1. "Is this one project, or a Shared VPC with a host project and service projects?" Answer: one project, `acme-orders-prod`, in the folder `Production` of the organization `acme.example`. The project owns its own VPC network, `orders-vpc`.
2. "How does Cloud Run reach the database and the payment provider?" Answer: through Direct VPC egress into the subnet `orders-egress` of `orders-vpc`; outbound traffic to the internet leaves through Cloud NAT with reserved addresses.

The agent did not choose a compute or a database product: R2 and R4 name them. It asked nothing about the database engine or the number of reserved addresses, because neither changes the drawing; both are recorded as not stated.

## Diagram model

| Element | Placement | Label | Basis |
|---|---|---|---|
| Organization `acme.example`, folder `Production`, project `acme-orders-prod` | nested frames, real containers | observed | answer 1 |
| VPC network `orders-vpc` (global) | frame in the project, never in a region | observed | answer 1 |
| Region europe-west1, inside the VPC network | region frame in `orders-vpc` | observed | R3 |
| Subnet `orders-egress` (regional) | subnet frame in that region frame; its range is not stated, so the label carries none | observed | answer 2 |
| Direct VPC egress attachment | labelled neutral shape in the subnet, the endpoint for edges that enter the subnet | designed | answer 2; edges end on shapes, never on a boundary |
| Cloud NAT and its Cloud Router, two icons | region frame in the VPC network, outside the subnet: both are regional | Cloud NAT observed (answer 2); the Cloud Router inferred, because Cloud NAT belongs to one | answer 2 |
| Global external Application Load Balancer | project frame, outside the VPC network and every region | designed | R1 needs an HTTPS front end; the user's notes name none |
| Cloud Run service `orders-api` | location-only region frame "Region: europe-west1 (location only; outside the VPC network)" in the project | observed | R2, R3 |
| Cloud SQL instance, primary and standby in two zones of europe-west1 | the same location-only region frame, labelled "Google-managed network" | observed (R4, R5); the two-zone form of high availability is inferred from R5 | R4, R5 |
| Secret Manager, Cloud Logging | project, drawn over a decorative auxiliary frame | designed | optional layer the user accepted |
| Customers, payment provider | neutral shapes outside the organization frame | observed | R1, R6 |

| Relationship | Kind | Label |
|---|---|---|
| Customers → load balancer, "HTTPS" | synchronous request | observed (R1 states the protocol) |
| Load balancer → Cloud Run, "to the Cloud Run backend" | synchronous request | designed |
| Cloud Run → Direct VPC egress attachment, "Direct VPC egress" | network attachment | observed (answer 2) |
| Attachment → Cloud SQL, "private services access" | synchronous request | inferred: R4 says private IP only, and the user did not name the mechanism |
| Attachment → Cloud NAT, "egress, same region" | egress | observed (answer 2) |
| Cloud NAT → payment provider, "egress to the internet: payment API, reserved source addresses" | egress, cost-bearing | observed (R6, answer 2) |
| Cloud Run → Secret Manager, "reads database credentials" | synchronous request | designed |

No edge but the first carries a protocol, and none carries a port: the requirements state neither. The `google-cloud-architecture-patterns` checks applied: the VPC network frame sits in the project and holds the region frame; Cloud Router and Cloud NAT sit in the region frame, not in the subnet; the load balancer is global and sits at project level; Cloud Run is regional and sits outside the VPC network; Cloud SQL is not drawn in the customer's subnet.

## Visual and layout decisions

- `drawio-visual-quality-and-preservation`: the layout mode is chosen before drawing.

```text
> python scripts/check_visual.py --select-mode --audience "architects and security reviewers"
file: none (new diagram)
mode: STANDARD
source: audience
reason: the audience description names no keyword for COMPACT or DETAILED
recorded_mode: none
inferred_mode: none
changes_mode: false
```

  The mode is recorded on the title cell as `layoutMode="STANDARD"`.
- `google-cloud-icons-and-visual-language`: every icon style was copied whole from draw.io's current Google Cloud library, as `check_drawio.py --find "<product or category>"` prints it, `fillColor` included. Only the typography was changed to the house style. Cloud Run and Cloud SQL have core product icons. Cloud Load Balancing, Cloud NAT and Cloud Router have none, so each draws the Networking category icon and its label names the product; Secret Manager draws Security Identity and Cloud Logging draws Observability. `--find "Cloud NAT"` matches nothing, because the product has no icon of its own: the category comes from the provider reference, and `--find "Google Cloud Networking"` prints the style. Customers, the payment provider and the attachment point are not Google Cloud products, so they get labelled neutral shapes.
- Icons keep the palette's proportions with the longer side 48 px: 48x47.75 for Cloud Run, 48x47.58 for Cloud SQL, 48x48 for Networking and Observability, 43.08x48 for Security Identity.
- Boundaries are the house styles of the visual rules reference, nested organization > folder > project and, inside the project, VPC network > region > subnet. No zone frame is drawn: the diagram shows no zonal resource, and the database's two zones are named in its label.
- The legend says that the boundary colours are house choices, not Google shapes, and explains the grey category icons. Step badges 1 to 4 mark the request path. Secret Manager and Cloud Logging are parented to the project and drawn over a dashed auxiliary frame without step numbers. The frame is decorative: `container=0` and no children.
- `google-cloud-layout-and-composition`: request flow runs left to right. The load balancer sits in the project frame on the side the traffic arrives from, the VPC network frame is in the middle, and the location-only region frame is beside it, aligned with the network's region frame of the same region. Spacing is 180 px by 120 px. Customers sit below the title block at y = 160.

## XML excerpt

Applying `drawio-xml-authoring` for the file structure and `google-cloud-xml-authoring` for the Google Cloud invariants. IDs are semantic and stable, and geometry is abbreviated. Each icon style is the library's palette style with only `fontFamily` and `fontSize` changed.

```xml
<mxCell id="project_orders" value="Project: acme-orders-prod" style="rounded=0;whiteSpace=wrap;html=1;container=1;collapsible=0;recursiveResize=0;fillColor=none;strokeColor=#1A73E8;dashed=0;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontColor=#1A73E8;fontFamily=Helvetica;fontSize=14;fontStyle=1;" vertex="1" parent="folder_production">
  <mxGeometry x="20" y="40" width="1100" height="760" as="geometry" />
</mxCell>
<mxCell id="vpc_orders" value="VPC network: orders-vpc (global)" style="rounded=0;whiteSpace=wrap;html=1;container=1;collapsible=0;recursiveResize=0;fillColor=none;strokeColor=#188038;dashed=0;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontColor=#188038;fontFamily=Helvetica;fontSize=14;fontStyle=1;" vertex="1" parent="project_orders">
  <mxGeometry x="220" y="50" width="460" height="420" as="geometry" />
</mxCell>
<mxCell id="region_net_euw1" value="Region: europe-west1" style="rounded=0;whiteSpace=wrap;html=1;container=1;collapsible=0;recursiveResize=0;fillColor=#F8F9FA;strokeColor=#5F6368;dashed=1;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontColor=#3C4043;fontFamily=Helvetica;fontSize=12;fontStyle=1;" vertex="1" parent="vpc_orders">
  <mxGeometry x="20" y="40" width="420" height="360" as="geometry" />
</mxCell>
<mxCell id="subnet_egress" value="Subnet: orders-egress (regional)" style="rounded=0;whiteSpace=wrap;html=1;container=1;collapsible=0;recursiveResize=0;fillColor=#E6F4EA;strokeColor=#188038;dashed=0;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontColor=#137333;fontFamily=Helvetica;fontSize=12;fontStyle=1;" vertex="1" parent="region_net_euw1">
  <mxGeometry x="20" y="40" width="200" height="300" as="geometry" />
</mxCell>
<mxCell id="nat_euw1" value="Cloud NAT&lt;br&gt;(regional, on a Cloud Router)" style="sketch=0;html=1;verticalAlign=top;labelPosition=center;verticalLabelPosition=bottom;align=center;fontSize=10;fontStyle=0;fontColor=#000000;aspect=fixed;pointerEvents=1;shape=mxgraph.gcp3.networking;fillColor=#9aa0a6;fontFamily=Helvetica;" vertex="1" parent="region_net_euw1">
  <mxGeometry x="300" y="160" width="48" height="48" as="geometry" />
</mxCell>
<mxCell id="run_orders_api" value="Cloud Run service&lt;br&gt;orders-api" style="sketch=0;html=1;verticalAlign=top;labelPosition=center;verticalLabelPosition=bottom;align=center;fontSize=10;fontStyle=0;fontColor=#000000;aspect=fixed;pointerEvents=1;shape=mxgraph.gcp3.cloudrun;fillColor=#4285f4;fontFamily=Helvetica;" vertex="1" parent="region_loc_euw1">
  <mxGeometry x="60" y="80" width="48" height="47.75" as="geometry" />
</mxCell>
<mxCell id="edge_attach_nat" value="egress, same region" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;fontFamily=Helvetica;fontSize=11;labelBackgroundColor=default;endArrow=block;endFill=1;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;" edge="1" parent="1" source="attach_egress" target="nat_euw1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

The VPC network frame is parented to the project, the region frame to the VPC network and the subnet to the region frame. Cloud NAT is parented to the region frame, beside the subnet and not inside it. The Cloud Run icon is parented to `region_loc_euw1`, the location-only region frame whose parent is the project. The edge ends on the attachment shape and the Cloud NAT icon, not on a frame.

## Validation

`diagram-validation-and-evidence`, structural checks, run after every write:

```text
> python scripts/check_drawio.py --strict architecture/order-portal.drawio
file: architecture/order-portal.drawio
pages: 1 (Overview)
cells: 26 vertices, 7 edges
catalog: draw.io 32.8.2, built 2026-12-08
icons Google Cloud: current 7
errors: 0
warnings: 0
result: PASS
```

- Exit code 0. The checker parsed the file, found root cells `0` and `1`, unique IDs, resolvable parents and edge endpoints and no compression, and matched all seven Google Cloud icons against the catalog's current list, each with its palette `fillColor`.
- Read from the XML: all seven edges end on icons or neutral shapes; no VPC network frame has a region frame among its ancestors; the subnet's parent is a region frame; nothing is parented to the `container=0` auxiliary frame; every category icon's label names its product; Helvetica is used throughout.
- `check_visual.py architecture/order-portal.drawio` ran in STANDARD mode and reported no finding. It judges stored geometry and styles, not a render.
- The checker cannot judge whether each icon is the right product or category. That was compared by hand with the model table and the provider reference.

Semantic check: every element traces to R1–R6, to one of the two answers, or to a recorded decision.

Visual check under `drawio-render-export-and-review`:

- Draw.io Desktop was not at `C:\Program Files\draw.io\draw.io.exe` or on PATH. `Get-AppxPackage *draw.io*` reported the Microsoft Store build, and its `app\draw.io.exe` printed its version with `--version`, which was recorded.
- `draw.io.exe -x -k -f png -o %TEMP%\order-portal-review\order-portal.png architecture\order-portal.drawio` wrote a review PNG outside the repository. It was inspected at 100% and at 1280 px width. Every icon drew completely, with its blue or grey parts.
- Two defects were found. The Cloud SQL label ran into the frame's lower edge. The egress label overlapped the VPC network frame's border.
- Fixes: the label was split over two lines with `<br>` and the frame was made 20 px taller, and a waypoint moved the egress label 30 px clear of the border. Both checkers ran again and passed.
- The first review PNG was deleted, because `-k` refuses to overwrite it, and the diagram was re-rendered. No defects remained, and `diagram-validation-and-evidence` was completed on that render.

## Completion report

Pack: google-cloud-expert-designer.

Outcome: diagram delivered as a new file.

### scope_and_inputs

- Operation: CREATE, design from requirements. A new diagram; no existing file was changed.
- Purpose and audience: security design review; architects and security reviewers.
- Inputs: `requirements/order-portal.md` (R1–R6) and the user's two answers — observed.

### source_facts

- Cloud Run for the application, Cloud SQL by private IP only (R2, R4) — observed.
- Order data stays in europe-west1 (R3) — observed.
- The database survives the loss of one zone (R5) — observed.
- One project, `acme-orders-prod`, in folder `Production` of `acme.example`, owning the VPC network `orders-vpc` (answer 1) — observed.
- Direct VPC egress into subnet `orders-egress`; Cloud NAT with reserved addresses (answer 2) — observed.
- Scope facts relied on, from this pack's contract and skills: a VPC network is a global resource of one project and a subnet is regional; Cloud NAT and Cloud Router are regional; a global external Application Load Balancer belongs to the project and no region; Cloud SQL reached by private IP runs in a Google-managed network — observed in the pack's references, not re-checked against current documentation.

### assumptions_and_design_decisions

- A global external Application Load Balancer in front of Cloud Run — designed; the requirements name no front end, and the review should confirm it.
- The database is reached through private services access — inferred from R4.
- A Cloud Router drawn beside Cloud NAT in the region frame — inferred.
- High availability drawn as a primary and a standby in two zones of europe-west1, named in the label — inferred from R5.
- An attachment shape in the subnet stands for Direct VPC egress, so that edges end on a shape — designed.
- Secret Manager and Cloud Logging shown as an auxiliary layer — designed.
- No protocol but HTTPS on the first edge, and no port anywhere: none is stated — observed.

### output_files

- `architecture/order-portal.drawio`: new, uncompressed, one page, `layoutMode="STANDARD"`.
- `architecture/order-portal.md`: new companion report holding the model tables above.
- `%TEMP%\order-portal-review\order-portal.png`: scratch render, not a deliverable.

### structural_checks

- `check_drawio.py --strict`: exit 0; 7 Google Cloud icons current, none legacy or unknown; catalog draw.io 32.8.2 — structurally-validated.
- `check_visual.py` in STANDARD mode: no finding — structurally-validated. It is a static check and does not replace the render.
- Edges ending on icons or neutral shapes, the organization > folder > project and VPC network > region > subnet nesting, no children under the decorative frame, product names on category icons, and Helvetica, checked by reading the XML — structurally-validated.
- Each icon is the right product or category for its component, compared by hand with the model — observed.
- Icon styles come from the catalog built from draw.io's library; they were not compared with the current downloads on Google's icon page — not-verified.

### visual_checks

- Draw.io Desktop (Microsoft Store build) render at scale 1, inspected at 100% and at 1280 px. Every icon drew completely. Two defects were fixed and the re-render was clean — visually-validated.

### live_or_external_checks

- No Google Cloud project, `gcloud` command or API was used. Product behaviour, availability in europe-west1 and pricing were not checked against current documentation — not-verified.

### unresolved_risks

- The load balancer is a design choice the requirements do not state. If the front end is something else, the ingress path changes — designed.
- The database engine, the subnet's range and the number of reserved NAT addresses are not stated and are not drawn — not-verified.
- How long a failover to the standby takes, and how connections are handled during a zone loss, are neither shown nor tested. R5 is satisfied by design, not proven resilient — not-verified.
- Egress through Cloud NAT is a cost-bearing path. The diagram shows it; it does not estimate it — observed.

### next_safe_action

- Send the file and the companion report to the security review. If the review changes the front end or the private connectivity, the change is an UPDATE of this diagram under an approved change manifest.
