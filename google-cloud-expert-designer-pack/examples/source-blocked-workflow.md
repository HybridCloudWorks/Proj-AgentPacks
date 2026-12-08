# Worked example: Terraform derivation blocked on remote state, credentials and a rebuild

Synthetic scenario. Project, bucket and resource names are fictional. Workflow prompt: `derive-google-cloud-diagram-from-infrastructure`. This example shows a blocked, unverified outcome.

## Request

"Regenerate our production diagram from the Terraform in `infra/` and update `architecture/prod.drawio`."

Two parts of this request need authority the agent does not have:

- `architecture/prod.drawio` exists. Bringing it up to date is an UPDATE under a change manifest the user approves before the first write. Regenerating it is a REBUILD, which needs the user's explicit authorization for that diagram, given after the agent has said what would be lost. The derive prompt is a CREATE and never writes over an existing diagram.
- The network this stack uses is not defined in it. It comes from another stack's remote state, and reading that state needs Google Cloud credentials. That is explained below.

## What the source shows

`google-cloud-architecture-design` in source-derived mode inventoried the files before drawing.

| Location | Declaration | What it tells the diagram | Label |
|---|---|---|---|
| `infra/envs/prod/main.tf` | `provider "google"` with `project = "acme-orders-prod"` and `region = "europe-west1"`; `backend "gcs"` | One project; a default region; the stack's own state is remote | observed |
| same | `data "terraform_remote_state" "network"` with `backend = "gcs"` and bucket `acme-tf-state-prod` | The network is defined by another stack. Its outputs are readable only from that state | observed (the reference); its values unresolved |
| same | `google_compute_shared_vpc_service_project.this` with `service_project = "acme-orders-prod"` and `host_project = data.terraform_remote_state.network.outputs.host_project_id` | This project is a Shared VPC service project. The host project owns the network | observed (service project); host project unresolved |
| `infra/modules/platform/main.tf` | `google_container_cluster.orders` with `location = "europe-west1"`, `enable_autopilot = true`, `network = ...outputs.network_self_link` and `subnetwork = ...outputs.subnet_self_links["gke"]` | A regional GKE Autopilot cluster owned by the service project, attached to a subnet of the host project's network | observed (cluster, its location and mode); network name, subnet name, subnet region and range unresolved |
| same | `google_sql_database_instance.orders` with `region = "europe-west1"`, `availability_type = "REGIONAL"`, `ipv4_enabled = false` and `private_network = ...outputs.network_self_link` | A Cloud SQL instance in europe-west1, regional availability, private IP only, on the same network | observed for the stated arguments; the network unresolved |
| `infra/envs/prod/terraform.tfvars` | no network values | Nothing here resolves the references | observed |
| the repository | no `google_compute_network`, `google_compute_subnetwork`, `google_compute_router`, forwarding rule, or Cloud Armor policy | Ingress, egress and the network itself are defined elsewhere or not at all | observed |

A Terraform plan would resolve the references, and it needs both state buckets. `terraform init` alone already reads the backend. Nobody authorized credentials for either.

## What the existing diagram adds

`architecture/prod.drawio` shows a global external Application Load Balancer and a Cloud Armor policy in front of the cluster, and a Cloud NAT gateway. None of them appears in this Terraform. They may live in the network stack, be created by Kubernetes manifests in another repository, have been created in the console, or have been removed. The agent cannot tell which. It does not silently delete them, and it does not silently keep them.

Read-only checks of the existing file were run and changed nothing: `diff_drawio.py --inventory architecture/prod.drawio` printed its digest, 58 cells on one page and a baseline of three findings, all legacy `mxgraph.gcp2` icons; `check_visual.py --select-mode architecture/prod.drawio` reported its mode as STANDARD, inferred, because the file records none. The inventory also shows that the diagram draws the cluster inside the host project's subnet frame, which is false containment under Shared VPC: a service project's resources belong in that service project's frame. That is reported, not fixed.

## What the agent did, and did not do

- Did not run `terraform init`, `terraform plan`, `terraform output` or any `gcloud` command. Each would read production state or the production projects with credentials, and nobody authorized that.
- Did not change `architecture/prod.drawio`.
- Wrote a draft to a new path, `architecture/prod.draft.drawio`, using `drawio-core-generation`, `google-cloud-icons-and-visual-language`, `drawio-xml-authoring` and `google-cloud-xml-authoring`, in STANDARD mode. The draft contains:
  - a project frame "Project: acme-orders-prod (service project)" holding a location-only region frame for europe-west1, with the GKE cluster icon, labelled "GKE cluster orders (regional, Autopilot)", and the Cloud SQL icon, labelled "Cloud SQL (regional availability; Google-managed network)"
  - beside it, never inside it, a project frame "Project: name unresolved (host project; from remote state)" holding a VPC network frame "VPC network: name unresolved (global)"
  - in the VPC network frame, a neutral attachment shape labelled "subnet 'gke' (region and range unresolved until the network state is read)", and no region or subnet frame, because drawing guessed frames would state a placement the evidence does not support
  - a labelled edge from the cluster to that attachment shape, "attached to the host project's subnet (Shared VPC)", crossing one project boundary, and an edge from the cluster to Cloud SQL labelled "private IP; mechanism not stated in this stack"
  - no load balancer, Cloud Armor policy or Cloud NAT; the companion report lists all three as unresolved
  - no protocol and no port on any edge
- Ran the structural checks on the draft: `check_drawio.py --strict` exited 0, with both Google Cloud icons current in the catalog (draw.io 32.8.2), and `check_visual.py` reported no finding in STANDARD mode.
- Looked for Draw.io Desktop at `C:\Program Files\draw.io\draw.io.exe`, in the user installation directory, on PATH and as a Microsoft Store package (`Get-AppxPackage *draw.io*`), and found none. No render.

## Decisions requested

1. **Network state.** Choose one:
   - Approve a read of the network stack's outputs: `terraform init` and `terraform output` in the network stack's folder, with a named read-only identity. The effect is a read of the state object in bucket `acme-tf-state-prod`; nothing is planned or applied. State can hold sensitive values, so only `host_project_id`, `network_self_link` and `subnet_self_links` would be read into the report.
   - Supply those three outputs as a file.
   - Accept the draft with the host project, the network and the subnet unresolved.
2. **The existing diagram.** Choose one:
   - UPDATE `architecture/prod.drawio` with the `update-google-cloud-diagram` prompt, under a change manifest you approve first. Its cell IDs, layout, notes and legacy icons that the change does not name stay as they are.
   - Authorize a REBUILD of `architecture/prod.drawio`. It would lose the hand-placed layout, the notes and every cell ID that other documents may reference; the original would be kept beside the replacement.
   - Keep the draft as a separate file for review.
3. **Load balancer, Cloud Armor and Cloud NAT.** Say where they are defined, so the diagram can show them as observed or an UPDATE can remove them on evidence.

## Completion report

Pack: google-cloud-expert-designer.

Outcome: blocked on three decisions. A draft was written to a new file, and nothing was overwritten.

### scope_and_inputs

- Operation: CREATE of a draft from Terraform. The requested change to the existing diagram is not started: it is an UPDATE that needs an approved manifest, or a REBUILD that needs explicit authorization.
- Inputs: `infra/envs/prod/main.tf`, `infra/envs/prod/terraform.tfvars`, `infra/modules/platform/main.tf` and `architecture/prod.drawio` — observed.
- Not available: the network stack's state and outputs, a plan, and the deployed projects — not-verified.

### source_facts

- `acme-orders-prod` is a Shared VPC service project; the host project is named only by a remote-state output — observed.
- A regional GKE Autopilot cluster and a Cloud SQL instance with regional availability and private IP only, both in europe-west1 — observed.
- The network, the subnet, and any ingress or egress resource are not declared in this stack — observed.
- The existing diagram shows a load balancer, a Cloud Armor policy and Cloud NAT that this stack does not declare, and draws the cluster inside the host project's subnet frame — observed.
- Scope facts relied on: a Shared VPC network belongs to its host project, and a service project owns its own resources and attaches them to the host project's subnets (this pack's contract) — observed in the pack's instruction.

### assumptions_and_design_decisions

- The cluster's subnet is in europe-west1, because a regional cluster uses a subnet of its region — inferred, and for that reason not drawn as a region frame in the host project.
- Region and subnet frames were left out of the host project rather than guessed — designed.
- An attachment shape stands for the unresolved subnet, so that the Shared VPC edge ends on a shape — designed.

### output_files

- `architecture/prod.draft.drawio`: new draft, uncompressed, one page, `layoutMode="STANDARD"`.
- `architecture/prod.draft.md`: new companion report with the table above and the open questions.
- `architecture/prod.drawio`: unchanged. No change manifest exists and no rebuild was authorized.

### structural_checks

- `check_drawio.py --strict` on the draft: exit 0; parse, root cells, unique IDs, parents, edge endpoints, no compression, and both Google Cloud icons current in the catalog (draw.io 32.8.2) — structurally-validated.
- `check_visual.py` on the draft: no finding in STANDARD mode — structurally-validated.
- No project frame inside another, the VPC network frame parented to the host project's frame, and no service-project resource under the host project's frame, checked by reading the XML — structurally-validated.
- Semantic diff: not applicable to the draft, a new file. For `architecture/prod.drawio` no edit was made, so no comparison exists; `diff_drawio.py --inventory` reported its baseline of three legacy-icon findings — structurally-validated for the inventory only.

### visual_checks

- Draw.io Desktop not found, so no render and no visual inspection — not-verified.

### live_or_external_checks

- No Terraform state read, plan, `gcloud` command or Cloud Asset Inventory export was run, pending approval to use credentials — not-verified.

### unresolved_risks

- The host project, the network name and the subnet's region and range are unknown. The draft must not be presented as the production network — not-verified.
- The load balancer, the Cloud Armor policy and Cloud NAT may exist outside this stack. Leaving them out of a published diagram without evidence could hide the real ingress and egress paths — not-verified.
- The existing diagram misplaces the cluster under Shared VPC. Until it is corrected, readers may take the cluster for a resource of the host project — observed.

### next_safe_action

- The user answers decisions 1 to 3. Until then the only safe step is to review the draft and its companion report. Reading state, changing `architecture/prod.drawio` or replacing it waits for explicit approval.
