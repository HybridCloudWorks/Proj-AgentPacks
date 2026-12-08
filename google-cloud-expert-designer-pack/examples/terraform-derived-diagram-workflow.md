# Worked example: event-ingest service derived from Terraform

Synthetic scenario. Repository, project and resource names are fictional. Workflow prompt: `derive-google-cloud-diagram-from-infrastructure`. The checks are described as the narrative ran them; their output is illustrative.

## Request

"Draw the production architecture of `ingest-service` from its Terraform, and show what is real and what is guessed." Scope: the `prod` environment. Output: a new file, `architecture/ingest-prod.drawio`. The user also allows reading `src/` to confirm calls the Terraform cannot show.

No diagram of the system exists, so the operation is CREATE.

## Inventory before drawing

This is `google-cloud-architecture-design` in source-derived mode.

| File | Contents relevant to the diagram |
|---|---|
| `infra/envs/prod/main.tf` | `provider "google"` with `project = var.project_id` and `region = var.region`; `backend "gcs"` (remote state); modules `network` and `ingest` |
| `infra/envs/prod/terraform.tfvars` | `project_id = "acme-ingest-prod"`, `region = "europe-west3"` |
| `infra/modules/network/main.tf` | `google_compute_network.this` with `auto_create_subnetworks = false`; `google_compute_subnetwork.app` with `network = google_compute_network.this.id`, `region = var.region` and `private_ip_google_access = true`; `google_compute_router.this` and `google_compute_router_nat.this`, both with `region = var.region` |
| `infra/modules/ingest/main.tf` | `google_cloud_run_v2_service.ingest` and `.worker`, both with `location = var.region`; `ingest` has a `vpc_access` block naming the network and `google_compute_subnetwork.app`, with `egress = "ALL_TRAFFIC"`; `google_pubsub_topic.events` with `kms_key_name = var.topic_kms_key`; `google_pubsub_topic.events_dead_letter`; `google_pubsub_subscription.worker` with a `push_config` to the worker's URI and a `dead_letter_policy` with `max_delivery_attempts = 5`; `google_bigquery_dataset.events` with `location = "EU"`; two `google_service_account` resources and their IAM members |
| `.github/workflows/deploy.yml` | runs Terraform with `-var-file=envs/prod/terraform.tfvars` and sets `TF_VAR_topic_kms_key` from a repository secret |

Nothing was run. `terraform init`, `plan` and `graph` all need the Cloud Storage backend, which needs credentials. Reading the source was enough for this scope, so the agent did not ask for credentials. The report notes that a plan would confirm the resource counts. No `google_project`, `google_folder` or Shared VPC resource is declared, so the source says nothing about the folder or the organization, and nothing suggests a host project.

`drawio-core-generation` routing: the upstream Draw.io skill's Terraform importer is not installed here. That was detected, not assumed. The agent therefore used a controlled extraction: it read the HCL into a node and edge list, then wrote native XML. Nine primary nodes is below the roughly 15 at which structured generation with autolayout becomes the better starting point.

## Evidence matrix (excerpt)

| Element or relationship | Source | Label |
|---|---|---|
| Project `acme-ingest-prod` | `project_id` in tfvars; the pipeline uses that tfvars file | observed |
| VPC network, a global resource of that project | `google_compute_network.this`; no `region` argument exists on it | observed |
| One subnet in europe-west3 | `google_compute_subnetwork.app`, `region = var.region`, `network` | observed |
| Cloud Router and Cloud NAT in europe-west3 | `google_compute_router.this`, `google_compute_router_nat.this`, `region = var.region` | observed |
| Two Cloud Run services in europe-west3 | `location = var.region` on both | observed |
| Ingest service attached to the subnet, all outbound traffic through the network | `vpc_access` block with the subnetwork and `egress = "ALL_TRAFFIC"` | observed |
| Worker service has no network attachment | no `vpc_access` block on `google_cloud_run_v2_service.worker` | observed |
| Ingest service → topic `events` | IAM member `roles/pubsub.publisher` on the topic for the ingest service account; `TOPIC_ID` environment variable; `src/ingest/main.py` calls `publish` | observed in source; runtime traffic not proven |
| Subscription `worker` → worker service | `push_config` with the worker's URI | observed |
| Subscription `worker` → topic `events_dead_letter` after 5 delivery attempts | `dead_letter_policy`, `max_delivery_attempts = 5` | observed |
| Worker service → BigQuery dataset `events` | IAM member `roles/bigquery.dataEditor` on the dataset for the worker service account; `src/worker/main.py` inserts rows | observed in source; runtime traffic not proven |
| Egress from the subnet to the internet through Cloud NAT | Cloud NAT declared on the router of the same network and region | path inferred: no source shows which destinations use it |
| How the ingest service's calls to Google APIs leave the subnet | `private_ip_google_access = true` on the subnet, with `egress = "ALL_TRAFFIC"` | unresolved: confirm in the documentation and with runtime evidence; not drawn as a separate edge |
| Cloud KMS key for the topic | `kms_key_name = var.topic_kms_key`; the value comes from a pipeline secret | unresolved: owning project unknown |
| Folder and organization of the project | not in the source | unresolved: not drawn |

Cell IDs are derived from resource addresses and normalized, so that a later update can find each cell. For example, `module.network.google_compute_subnetwork.app` becomes `module_network__google_compute_subnetwork_app`.

## Drawing decisions

- `drawio-visual-quality-and-preservation`: `check_visual.py --select-mode --audience "service engineers"` chose STANDARD, the default, and the mode is recorded as `layoutMode="STANDARD"` on the title cell.
- Containment, as the source places each resource:
  - The project frame is parented to the page, because the hierarchy above it is not in the source. Its label is "Project: acme-ingest-prod".
  - The VPC network frame sits in the project and holds one region frame, europe-west3, which holds the subnet frame. Cloud Router and Cloud NAT are parented to that region frame, outside the subnet. No zone frame is drawn: the source declares no zonal resource.
  - Both Cloud Run services sit in a location-only region frame, "Region: europe-west3 (location only; outside the VPC network)", parented to the project.
  - The Pub/Sub topics and the subscription declare no region, zone or location, so they are parented to the project, the narrowest scope the source states. The BigQuery dataset is parented to the project and labelled "location: EU", the value the source gives.
- `google-cloud-architecture-patterns`, serverless checks:
  - The ingest service's network attachment is a labelled edge, "Direct VPC egress (all traffic)", from the service's icon to a labelled attachment shape in the subnet, because the source configures it. The worker has no such edge.
  - Delivery from the subscription to the worker is asynchronous and drawn dashed, labelled "async push". The dead-letter path is dashed and labelled "dead letter after 5 delivery attempts".
- `google-cloud-layout-and-composition`:
  - Left to right: clients → ingest service → topic → subscription → worker → BigQuery. The VPC network frame sits below the flow, so the egress edges do not cross it.
  - The edge from the attachment shape to Cloud NAT is labelled "egress, same region (inferred)". It is a cost-bearing path.
- `google-cloud-icons-and-visual-language`: Cloud Run and BigQuery use their core product icons. Pub/Sub has none: the topics and the subscription draw the Data Analytics category icon, and each label names the product and the resource, for example "Pub/Sub topic events". Cloud Router and Cloud NAT draw Networking, and Cloud KMS draws Security Identity. Each style was copied whole from draw.io's current Google Cloud library with its `fillColor`. Clients are unknown systems, so they use a neutral shape. The Cloud KMS key icon is parented to the project and drawn over the decorative auxiliary frame (`container=0`), with the label "Cloud KMS key: name supplied at deploy; owning project unknown".
- No edge carries a protocol or a port. The source states the push endpoint's URI but the diagram does not need it, and no forwarding rule or firewall rule is declared.

## Validation

- Structural checks: `check_drawio.py --strict` exited 0. It found the parse, root cells, unique IDs, parents and edge endpoints sound, no compression, and every Google Cloud icon current in the catalog (draw.io 32.8.2). Reading the XML confirmed that every edge ends on an icon or a neutral shape, that the VPC network frame's parent is the project, that the subnet's parent is a region frame, and that every category icon's label names its product.
- `check_visual.py architecture/ingest-prod.drawio` ran in STANDARD mode and reported no finding. On the user's request, `check_visual.py --matrix` produced the communication matrix: every row reads `not stated` for protocol and port, because no edge label states one.
- Semantic check: every row of the evidence matrix maps to a cell or an edge, or is listed as not drawn. No cell lacks a source row.
- Visual check: `drawio-render-export-and-review` looked for Draw.io Desktop at `C:\Program Files\draw.io\draw.io.exe`, at `%LOCALAPPDATA%\Programs\draw.io\draw.io.exe`, on PATH, and as a Microsoft Store package (`Get-AppxPackage *draw.io*` returned nothing), and found none. Rendering was not run, so `diagram-validation-and-evidence` reports its visual checks as not run.

## Completion report

Pack: google-cloud-expert-designer.

Outcome: diagram delivered; visual check not run.

### scope_and_inputs

- Operation: CREATE, derivation from Terraform, `prod` environment only; a new file.
- Inputs: `infra/envs/prod/*`, `infra/modules/network`, `infra/modules/ingest`, `.github/workflows/deploy.yml`, and the code in `src/ingest` and `src/worker` — observed.
- Not available: Terraform state and plan output, and the deployed project — not-verified.

### source_facts

- One project; one VPC network with no region; one subnet, a Cloud Router and Cloud NAT in europe-west3 — observed in `infra/modules/network/main.tf`.
- Two Cloud Run services in europe-west3; the ingest service attached to the subnet with all outbound traffic through the network; the worker not attached — observed in `infra/modules/ingest/main.tf`.
- Topic, push subscription to the worker, dead-letter policy after 5 delivery attempts, and a BigQuery dataset with location EU — observed in the same file.
- The ingest service publishes and the worker inserts rows, both seen in code and in IAM members — observed.
- Scope facts relied on: a VPC network is a global resource of one project and a subnet is regional (this pack's contract) — the source agrees: the network has no region and the subnet has one.

### assumptions_and_design_decisions

- Internet egress from the subnet leaves through Cloud NAT — inferred.
- Pub/Sub resources drawn at project level because the source gives them no location — designed.
- The project frame is drawn without a folder or an organization, which the source does not state — designed.
- An attachment shape in the subnet stands for Direct VPC egress, so that the edge ends on a shape — designed.
- Controlled extraction used instead of an importer, which is not installed — designed.

### output_files

- `architecture/ingest-prod.drawio`: new, uncompressed, one page, `layoutMode="STANDARD"`.
- `architecture/ingest-prod.md`: new companion report with the full evidence matrix and the communication matrix.

### structural_checks

- `check_drawio.py --strict`: exit 0; parse, root cells, IDs, parents, edge endpoints, compression, and every Google Cloud icon current in the catalog (draw.io 32.8.2) — structurally-validated.
- `check_visual.py` in STANDARD mode: no finding; `--matrix`: protocol and port `not stated` on every row — structurally-validated.
- Edges ending on icons or neutral shapes, the project > VPC network > region > subnet nesting and product names on category icons, checked by reading the XML — structurally-validated.

### visual_checks

- Draw.io Desktop not found in the four locations checked, including the Microsoft Store package. No render and no visual inspection — not-verified.

### live_or_external_checks

- No `terraform plan`, state read, `gcloud` command or Cloud Asset Inventory export. Deployed resources may differ from the source if anything changed outside Terraform — not-verified.

### unresolved_risks

- Which path the ingest service's calls to Google APIs take out of the subnet is not shown by the source. The diagram draws no edge for it — not-verified.
- The project that owns the topic's Cloud KMS key is unknown. If it is another project, the diagram is missing a project frame and a cross-project edge — not-verified.
- The folder and the organization are not drawn. A reader should not take the project for the top of the hierarchy — observed.

### next_safe_action

- Open the file in Draw.io, or install Draw.io Desktop, and run the `export-google-cloud-diagram` prompt. Ask the platform team which project owns the key named by `topic_kms_key`.
