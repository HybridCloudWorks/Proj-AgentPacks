# Worked example: read-only review before a change board

Synthetic scenario. File names, cell IDs and resources are fictional. Workflow prompt: `review-google-cloud-diagram`. The checks are described as the narrative ran them; their output is illustrative.

## Request

"Is `network-overview.drawio` right? We present it to the change advisory board on Thursday. Compare it with `infra/network/`. Don't change anything yet."

The operation is REVIEW: read-only. The audience is the change board, and the diagram will appear on a 1920×1080 slide.

## How the review ran

1. `diagram-validation-and-evidence`, structural pass.
   - `check_drawio.py --strict network-overview.drawio` exited 1 with `result: FAIL`. The user wants the diagram current, so strict mode applied. The checker decoded the compressed page in memory without rewriting the source, and reported the compressed page, edge `e12`, which references the missing target `node_44`, and three cells that use pre-2025 Google Cloud icons (`mxgraph.gcp2`), each as legacy. It reported its catalog as draw.io 32.8.2.
   - `diff_drawio.py --inventory network-overview.drawio` printed the digest and the 63 cells of the decoded page with their parents. It reads only.
2. `drawio-xml-authoring` for the file structure and `google-cloud-xml-authoring` with its checklist reference: IDs, parents, edge endpoints, escaping, geometry, and the organization > folder > project and VPC network > region > subnet > zone nesting, read from the inventory and the decoded XML.
3. `google-cloud-icons-and-visual-language`: library styles, legacy shapes, category icons whose label does not name the product, and Google Cloud icons used for components that are not Google Cloud products.
4. Semantic comparison with `infra/network/*.tf` under `google-cloud-architecture-patterns` and `google-cloud-architecture-design`: whether each scope is drawn honestly.
5. `drawio-visual-quality-and-preservation`: `check_visual.py --select-mode network-overview.drawio` reported the mode as STANDARD, inferred, because the file records none. `check_visual.py network-overview.drawio` read the file, decoded the page in memory and reported two findings, V2 and V3 below. The user asked for the communication matrix, so `check_visual.py --matrix` was run as well: 11 edges, each with protocol and port `not stated`, because no edge label states one.
6. `google-cloud-layout-and-composition` readability review, and a `drawio-render-export-and-review` render to `%TEMP%\cab-review\`, outside the source folder, using the detected Draw.io Desktop (`-x -k -f png`). The render was inspected at slide size, and the visual checks were recorded after it.

## Findings

| ID | Page / cell | Finding | Evidence | Impact | Recommended correction | Blocks? |
|---|---|---|---|---|---|---|
| M1 | Page 1 / `vpc_main` | The VPC network frame is a child of the region frame `region_euw1`, so the drawing says the network belongs to one region | `vpc_main` has `parent="region_euw1"`; `google_compute_network.main` has no region, and `google_compute_subnetwork.app` and `.dr` are in two regions (observed). A VPC network is a global resource of one project (pack contract) | misleading | Re-parent `vpc_main` to the project frame, and give it a region frame for each of the two regions | yes |
| M2 | Page 1 / `subnet_app` | The subnet frame sits inside the zone frame `zone_b` | `subnet_app` has `parent="zone_b"`; `google_compute_subnetwork.app` has `region = "europe-west1"` (observed). A subnet is regional | misleading | Re-parent the subnet to the region frame of its VPC network, and the zone frames into the subnet | yes |
| M3 | Page 1 / `nat` | Cloud NAT sits inside a zone frame | `google_compute_router_nat.main` and its router have `region = "europe-west1"` (observed) | misleading | Re-parent to the region frame, outside the subnet | yes |
| M4 | Page 1 / `sql_main` | Cloud SQL sits inside the subnet frame `subnet_data`, as if it had an address in the customer's subnet | `google_sql_database_instance.main` has `private_network` set and `ipv4_enabled = false`; `google_service_networking_connection.main` is declared (observed). A managed service reached by private IP runs in a Google-managed network | misleading | Move it to a location-only region frame in the project, joined to the instances by an edge labelled "private services access" | yes |
| M5 | Page 1 / `fw_allow_app` | A firewall rule is drawn as a real container (`container=1`) whose children are both subnets. That implies subnets live inside a firewall rule and that it forms a network boundary | `google_compute_firewall.allow_app` belongs to the network and has `target_tags = ["app"]` (observed) | misleading | Replace it with a note or a labelled badge on the app instances; re-parent the subnets to their region frame | yes |
| S1 | file | The payload is compressed, so reviews and diffs cannot see changes | `<diagram>` has no inline `mxGraphModel` | structural | Decode the page, as a REPAIR of its own | no |
| S2 | Page 1 / `e12` | The edge labeled "VPN" references the missing target `node_44` and renders as a loose line | Target ID not present among the 63 cells | structural | Re-point it to the on-premises gateway shape; `google_compute_vpn_tunnel.corp` and `google_compute_external_vpn_gateway.corp` exist (observed) | yes |
| S3 | Page 1 / `lb`, `sql_main`, `nat` | Three cells use the legacy pre-2025 library (`mxgraph.gcp2`) | Cell styles; `check_drawio.py --strict` reports them as legacy | structural | One `set_style` each with the whole current style that `check_drawio.py --find` prints, and a `set_geometry` where the proportions differ | no |
| S4 | Page 1 / `jenkins` | A Compute Engine icon represents Jenkins, which the user says runs in the corporate data center | Cell style; user statement (observed) | misleading | Use a neutral server shape in an on-premises frame | no |
| S5 | Page 1 / `net_1` | A Networking category icon is labelled "Gateway", so the reader cannot tell which product it is | Cell style `mxgraph.gcp3.networking` and its label; several products share that icon | ambiguous | Name the product in the label; the Terraform declares `google_compute_ha_vpn_gateway.main` (observed) | no |
| A1 | Page 1 / `e7` | The load balancer edge ends on the container `subnet_app`, not on a target | Edge `target="subnet_app"` | ambiguous | Attach it to the instance group's icon | no |
| A2 | Page 1 / `e3`, `e4` | Web-to-app edges have `endArrow=none`, so direction is unclear, and they carry no label | Cell styles; `google_compute_firewall.allow_app` allows `tcp` on port `8080` from `source_tags = ["web"]` to `target_tags = ["app"]` (observed) | ambiguous | Add arrowheads from web to app. The label may read "TCP 8080", because the firewall rule states it | no |
| C1 | Page 1 / many | Arial and Helvetica are mixed | Cell styles | cosmetic | Helvetica throughout | no |
| V1 | Page 1 / `vpn_label` | "HA VPN tunnel to the corporate data center" is clipped at slide size | Scratch render (visually inspected) | cosmetic | Widen the label or wrap it | no |
| V2 | Page 1 / `gke_main` | The GKE icon is stretched to 48x48; its palette size is 45.37x50 | `check_visual.py`, rule `V-ICON-ASPECT` | cosmetic | `set_geometry` to 43.56x48 | no |
| V3 | Page 1 / `e5`, `e9` | Edge labels are 9 px | `check_visual.py`, rule `V-FONT` | cosmetic | `set_style` with `fontSize` 11 | no |

Not reviewed: page 2 ("DR notes"), which the user did not ask about. IAM bindings, routes and firewall rules beyond what M5 and A2 needed.

Recommended follow-up. Each correction is a targeted change of the cells named, never a redraw:

| Findings | Workflow | Approval needed |
|---|---|---|
| S1, then S2 | `repair-google-cloud-drawio-xml`: decoding the page is a REPAIR of its own; the dangling target is a second one, with a new inventory | An approved change manifest for each; a new file, or `network-overview.drawio` changed in place with a kept copy |
| S3, S4, S5, M1–M5, A1, A2, C1, V3 | `update-google-cloud-diagram` | An approved change manifest; the same file decision. Icon, parent, label and font changes are an UPDATE |
| V1, V2 | `reflow-google-cloud-diagram-layout` | An approved change manifest naming those cells; geometry only |
| Slide images | `export-google-cloud-diagram` | An output folder |

## Completion report

Pack: google-cloud-expert-designer.

Outcome: review delivered; no files changed.

### scope_and_inputs

- Operation: REVIEW, read-only, of page 1 of `network-overview.drawio` against `infra/network/`, for the change board on a 1920×1080 slide.
- Inputs: the diagram, `infra/network/*.tf`, and the user's statement that Jenkins runs on premises — observed.

### source_facts

- The VPC network has no region; its two subnets are in europe-west1 and europe-west4 — observed in `infra/network/main.tf`.
- Cloud Router and Cloud NAT are declared with a region — observed.
- The Cloud SQL instance has a private network and no public IPv4 address, and a service networking connection is declared — observed.
- The firewall rule allows `tcp` port `8080` from tag `web` to tag `app` — observed.
- An HA VPN gateway, a tunnel and an external VPN gateway are declared — observed.
- Scope facts relied on: a VPC network is a global resource of one project, a subnet is regional, a zone belongs to one region (this pack's contract) — observed in the pack's instruction; the Terraform agrees.

### assumptions_and_design_decisions

- The missing `node_44` was the on-premises VPN gateway. Inferred from the edge label and the Terraform — inferred.
- The impact scale used is misleading, ambiguous, structural or cosmetic, and "Blocks?" is judged against the change board's purpose — designed.

### output_files

- None written in the repository. The diagram was not written or changed. Scratch render in `%TEMP%\cab-review\`, not a deliverable.

### structural_checks

- `check_drawio.py --strict`: exit 1; the compressed page, the dangling `node_44` target and three legacy `mxgraph.gcp2` icons; catalog draw.io 32.8.2. Findings S1–S3 resulted — structurally-validated.
- `diff_drawio.py --inventory`: parents and edge endpoints of the 63 cells. Findings M1, M2, M3, M5 and A1 rest on it — structurally-validated.
- `check_visual.py`: mode STANDARD (inferred); findings V2 and V3. `check_visual.py --matrix`: 11 edges, protocol and port `not stated` on each — structurally-validated. These are static checks.
- No semantic diff applies: nothing was edited.

### visual_checks

- Scratch render inspected at slide size. Finding V1 resulted — visually-validated. This applies only to the current file, and no corrected version exists yet.

### live_or_external_checks

- No Google Cloud project was consulted. The findings compare the diagram with Terraform, not with the deployed network — not-verified.

### unresolved_risks

- If anything was changed outside Terraform, the deployed network may differ from both the diagram and the source — not-verified.
- Six blocking findings mean the current file should not be presented as accurate — observed.

### next_safe_action

- Decide whether the corrections go into a new file, such as `network-overview.v2.drawio`, or into the original with a kept copy. Then run the repair, update and reflow workflows, each under its own approved change manifest.
