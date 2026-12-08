# Worked example: active-active multi-region status API

Synthetic scenario. The project `acme-status-prod`, the domain and the names are fictional. Workflow prompt: `model-google-cloud-architecture-pattern`. The checks are described as the narrative ran them; their output is illustrative.

## Request

"Draw our active-active multi-region design for the shipment-status API, with clear routing, replication and transfer semantics." The team's design note supplies the requirements and names the products:

- S1: Serve each user from the nearest healthy region (us-east1 and europe-west1), over a public HTTPS API.
- S2: Either region accepts writes.
- S3: A region outage must not stop the service.
- S4: Nightly reports are archived in a bucket that keeps them in two regions.
- Products named in the note: a global external Application Load Balancer, a Cloud Run service in each region, one Spanner instance in a multi-region configuration, one dual-region Cloud Storage bucket, and a nightly Cloud Run job in us-east1 that writes the reports. One project, `acme-status-prod`.

No source code or infrastructure code exists yet. The agent did not choose the products: the note names them. Everything the note states is observed; everything the pattern adds is designed, and the report says that the result is a designed reference.

## Pattern checks

These come from `google-cloud-architecture-patterns` (load balancing, serverless, data, hybrid and multi-region) and `google-cloud-architecture-design`.

| Concern | How it is drawn | Label |
|---|---|---|
| Routing | One global external Application Load Balancer, a global resource at project level, outside both region frames, with an edge to each regional Cloud Run backend. Each edge is labelled "to the nearest healthy backend". | observed (the note names the product); the routing behaviour is designed |
| Failover authority | The load balancer's health checks. The legend says so, and says that failover time has not been stated or tested. | designed |
| Per-region path | Load balancer → Cloud Run service → Spanner. Cloud Run is regional and sits in a location-only region frame. The note configures no VPC egress, so no VPC network is drawn: drawing one would invent a network boundary. | observed |
| Write replication | One Spanner instance in a multi-region configuration is one resource: it is drawn once, at project level, outside both region frames, labelled "Spanner instance (multi-region configuration)". Replication happens inside the service and is described in a note on the icon, not drawn as an edge between two databases that do not exist. | observed (one instance); the note is designed |
| Where writes are processed | The design note does not name the instance configuration or its leader region. The edges from both Cloud Run services to Spanner are labelled "reads and writes; may be cross-region (leader region not stated)". | unresolved |
| Report archive | One dual-region bucket is one resource, drawn once at project level and labelled "Cloud Storage bucket reports (dual-region; regions not stated)". The nightly job is drawn only in us-east1, with an edge "nightly report, one writer". | observed |
| Global services | Nothing in the diagram implies that the load balancer replicates or moves data. No Cloud DNS or Cloud CDN is drawn, because the note names neither. | observed |

Deviation from the reference pattern: the API is active/active, but report production is active/passive. The bucket keeps existing reports in two regions, but the only writer runs in us-east1; if us-east1 is down, no new reports are produced. That is recorded as a deviation and not hidden by symmetry.

## Layout

`drawio-visual-quality-and-preservation`: `check_visual.py --select-mode --audience "platform architects"` chose STANDARD, and the mode is recorded as `layoutMode="STANDARD"`.

From `google-cloud-layout-and-composition`:

- One project frame, "Project: acme-status-prod", parented to the page. The organization and folders are out of scope, and the companion report says so.
- Two location-only region frames side by side inside the project, each labelled "Region: <name> (location only; outside any VPC network)", with mirrored rows. The us-east1 frame also holds the nightly job.
- The load balancer sits in the project frame on the left, the side the traffic arrives from. Spanner and the bucket sit in the project frame on the right, outside both region frames.
- Users sit below the title block on the left, outside the project frame.
- An 80 px channel between the region frames is reserved for the edges that leave a region, so none crosses a service.
- Badges: 1 HTTPS to the load balancer, 2 to the nearest healthy backend, 3 reads and writes.
- The right-side legend distinguishes:
  - synchronous request: solid
  - scheduled, asynchronous work (the nightly report): dashed and labelled
  - "cross-region" in the label of every edge that may leave its region
  - the house boundary colours, which are not Google shapes
  - the note that replication inside Spanner and inside the bucket is managed by the service and is not an edge

Each region frame is a real container, so a region's service and job are parented to it and move with it. The load balancer, Spanner and the bucket are parented to the project, and the users to cell `1`. `google-cloud-icons-and-visual-language`: Cloud Run, Spanner and Cloud Storage have core product icons, at 48x47.75, 48x43.89 and 47.91x48; Cloud Load Balancing draws the Networking category icon, and its label names the product. Every style was copied whole from draw.io's current Google Cloud library, with only the typography changed. The edge from the users is labelled "HTTPS", because S1 states it; no other edge carries a protocol, and none carries a port.

## Validation

- Structural checks: `check_drawio.py --strict` exited 0 with every Google Cloud icon current in the catalog (draw.io 32.8.2), unique IDs, resolvable parents and edge endpoints, and no compression. Reading the XML confirmed that every edge ends on an icon or a neutral shape, that no service is parented across regions, that neither region frame is a child of the other, and that Helvetica is used throughout.
- `check_visual.py` ran in STANDARD mode and reported no finding.
- Visual check:
  - `drawio-render-export-and-review` rendered a review PNG to a scratch folder with `-x -k -f png`, using the detected Draw.io Desktop, which also printed its version. Every icon drew completely.
  - At the 1280 px review width, the label of the edge from the europe-west1 service to Spanner sat on the us-east1 frame's border, so the edge read as ending at that frame.
  - Fix: a waypoint moved the edge into the channel and its label clear of the border. Both checkers ran again and passed.
  - The re-render, to a new file name because `-k` does not overwrite, was clean, and `diagram-validation-and-evidence` was completed on it.

## Completion report

Pack: google-cloud-expert-designer.

Outcome: pattern diagram delivered as a designed reference.

### scope_and_inputs

- Operation: CREATE, a pattern model for active-active multi-region; a new file.
- Inputs: requirements S1–S4 and the products named in the team's design note — observed. No source code, infrastructure code or project exists.

### source_facts

- Two regions, nearest-healthy routing over HTTPS, writes in either region, survival of a region outage, and reports kept in two regions (S1–S4) — observed.
- The products and the single project named in the design note — observed.
- Scope facts relied on, from this pack's skills: a global external Application Load Balancer is a global resource at project level; a Cloud Run service is regional; a multi-region Spanner instance or a dual-region or multi-region bucket is a project resource whose location is its named multi-region configuration or location, which spans several regions, so it sits at project level and in no single region frame — observed in the pack's skills, not re-checked against current documentation.

### assumptions_and_design_decisions

- The load balancer's health checks are the failover authority — designed.
- Replication inside Spanner and inside the bucket is described in notes, not drawn as edges — designed.
- The dual-region bucket is drawn at project level, like a multi-region one, because it belongs to no single region frame — designed.
- No VPC network is drawn, because the note configures no VPC egress — designed.
- Report production is active/passive; this is a recorded deviation — observed from the note, which names one job in one region.

### output_files

- `architecture/status-multi-region.drawio`: new, uncompressed, one page, `layoutMode="STANDARD"`.
- `architecture/status-multi-region.md`: new companion report with the pattern table and the deviation.
- Review PNG in a scratch folder: not a deliverable.

### structural_checks

- `check_drawio.py --strict`: exit 0; parse, root cells, IDs, parents, edge endpoints, compression, and every Google Cloud icon current in the catalog (draw.io 32.8.2) — structurally-validated.
- `check_visual.py` in STANDARD mode: no finding — structurally-validated.
- Edges ending on icons or neutral shapes, region containment and fonts, checked by reading the XML — structurally-validated.

### visual_checks

- Render inspected at 1280 px. One label defect was fixed and the re-render was clean — visually-validated.

### live_or_external_checks

- Load balancer routing and health-check behaviour, Spanner multi-region configurations, dual-region bucket behaviour and cross-region transfer pricing were not checked against current Google Cloud documentation — not-verified.

### unresolved_risks

- The Spanner instance configuration and its leader region are not stated. Until they are, the diagram cannot say which region's writes cross regions — not-verified.
- The bucket's two regions are not stated — not-verified.
- Failover time is not stated. Requirement S3 is met only by design, because no region-outage test has been run — not-verified.
- A us-east1 outage stops report production. The business has not confirmed that this is acceptable — not-verified.

### next_safe_action

- Ask the design's owner for the Spanner instance configuration and the bucket's regions, and whether the report job should also run in europe-west1. Each answer is an UPDATE of this diagram under an approved change manifest.
