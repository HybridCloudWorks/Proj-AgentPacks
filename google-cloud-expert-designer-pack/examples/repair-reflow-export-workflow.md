# Worked example: repair, update, reflow and export for the change board

Synthetic scenario. It continues `diagram-review-workflow.md`. Workflow prompts: `repair-google-cloud-drawio-xml`, then `update-google-cloud-diagram`, then `reflow-google-cloud-diagram-layout`, then `export-google-cloud-diagram`. The checks are described as the narrative ran them; their output is illustrative. `incremental-update-workflow.md` shows the same commands with real output.

Each part is its own operation, as `drawio-core-generation` defines them, with its own change manifest approved before the first write: the structural repair (S1) as a REPAIR, the corrections that change what the diagram claims or how a cell is styled (S2 to S5, M1 to M5, A1, A2, C1, V3) as an UPDATE, the geometry changes (V1, V2) as a REFLOW, and the export as an EXPORT, which never writes the source. Every edit is made with the targeted editor of `drawio-xml-authoring` (`scripts/edit_drawio.py`), which runs the semantic diff itself. Nothing is regenerated.

## Authority

The user replies: "Fix everything in a new file, `network-overview.v2.drawio`, and keep the original. Export SVG and PNG into `exports/` for the deck. Don't upload anything to the wiki."

That covers new source files and one export folder. It does not cover changing `network-overview.drawio` or publishing anywhere. It does not replace the approval of each change manifest: the agent shows each one and waits.

Each step reads the previous step's result and writes a new file, so every comparison has two files: `network-overview.drawio` → `work/network-overview.r1.drawio` (repair) → `work/network-overview.u1.drawio` (update) → `network-overview.v2.drawio` (reflow).

## Repair

`diff_drawio.py --inventory network-overview.drawio` reports the compressed page among its unsafe defects, so no targeted edit is reliable until the page is decoded. Decoding is a REPAIR of its own. The manifest, before approval:

```json
{
  "schema_version": "1.0",
  "operation": "REPAIR",
  "source_diagram": {"path": "network-overview.drawio", "sha256": "<sha256 from --inventory>"},
  "target_diagram": {"path": "work/network-overview.r1.drawio"},
  "target_pages": [{"id": "page-1", "name": "Network"}],
  "target_cell_ids": [],
  "authorized_additions": [],
  "authorized_modifications": [],
  "authorized_deletions": [],
  "permitted_dependent_changes": [],
  "authorized_structural_repairs": [{"page": "page-1", "class": "compressed_page"}],
  "approval_status": "PROPOSED",
  "approval_reference": ""
}
```

The user approved it; the agent recorded the approval and the digest from `diff_drawio.py --digest`, and `diff_drawio.py --preflight` printed PASS. The edits file holds one edit, `{"op": "decode_page", "page": "page-1"}`. `edit_drawio.py --manifest repair.manifest.json --edits repair.edits.json` exited 0: the page is stored as inline XML, the cells are the same, and any other difference on the page would have been UNEXPECTED.

What the repair did not do, as `repair-google-cloud-drawio-xml` requires:

- It did not replace the three legacy `mxgraph.gcp2` icons (S3). A legacy icon is not a structural defect.
- It did not re-point edge `e12` (S2). The cell it should end on does not exist, and a REPAIR cannot add a cell.
- It did not move the VPC network frame out of the region frame or the subnet out of the zone (M1, M2). A correction that changes what the diagram claims needs evidence and is an UPDATE.

A new inventory of `work/network-overview.r1.drawio` then showed no unsafe defect and a baseline of four findings: the three legacy icons and the dangling target of `e12`.

## Update

`update-google-cloud-diagram`, with `google-cloud-architecture-design` applied to the changes only. The evidence is the Terraform in `infra/network/` and the user's statement about Jenkins, as the review recorded them.

| Finding | Cells | Edits | Evidence |
|---|---|---|---|
| M1 | `vpc_main`, `region_euw1`, new `region_net_euw4`, `subnet_dr` | `set_parent` of `vpc_main` to the project frame and of `region_euw1` to `vpc_main`, each with its new `x` and `y`; `add_cell` for a second region frame in the VPC network; `set_parent` of `subnet_dr` into it | the network has no region; its subnets are in two regions (observed) |
| M2 | `subnet_app`, `zone_a`, `zone_b` | `set_parent` of the subnet to `region_euw1` and of the zone frames to the subnet | the subnet's `region` (observed) |
| M3 | `nat` | `set_parent` to `region_euw1`, outside the subnet | the router's and the NAT gateway's `region` (observed) |
| M4 | new `region_loc_euw1`, `sql_main`, `e8` | `add_cell` for a location-only region frame parented to the project; `set_parent` of `sql_main` into it; `set_label` of `e8` to "private services access" | private network and service networking connection (observed) |
| M5 | `fw_allow_app`, `subnet_app`, `subnet_data`, new `note_fw_allow_app` | the subnets re-parented to their region frame; `delete_cell` for the container; `add_cell` for a note, "Firewall rule allow-app: tag web to tag app, TCP 8080" | the firewall rule (observed) |
| S2 | new `onprem_site`, new `onprem_vpn_gw`, `e12` | `add_cell` for an on-premises frame and a neutral gateway shape; `set_endpoints` of `e12` to it | the external VPN gateway and tunnel are declared (observed); that `node_44` was that gateway is inferred |
| S3 | `lb`, `sql_main`, `nat` | one `set_style` each with the whole style `check_drawio.py --find` prints: the Networking category icon for `lb` and `nat`, the Cloud SQL core icon for `sql_main`, each with its `fillColor`; `set_geometry` for `sql_main` to 48x47.58 | the catalog at draw.io 32.8.2 |
| S4 | `jenkins` | `set_style` to a neutral server shape; `set_parent` to `onprem_site` | the user's statement (observed) |
| S5 | `net_1` | `set_label` to "Cloud VPN: HA VPN gateway" | `google_compute_ha_vpn_gateway.main` (observed) |
| A1 | `e7` | `set_endpoints`, target `mig_app` | the edge ended on a container |
| A2 | `e3`, `e4` | `set_style` with `"set": {"endArrow": "block"}`; `set_label` "TCP 8080" | the firewall rule states the protocol and the port (observed) |
| C1, V3 | 14 cells, each named | `set_style` with `"set": {"fontFamily": "Helvetica"}`, and `"fontSize": "11"` on `e5` and `e9` | house style; `check_visual.py` rule `V-FONT` |

The manifest names every one of those cells in `target_cell_ids`, lists the five additions and the one deletion, gives each modified cell its properties (`parent`, `geometry`, `style`, `label`, `target`), and permits `child_follow_parent` and `container_resize`. The label "TCP 8080" is written only because the firewall rule states it; no other edge gets a protocol or a port. Legacy boundary styles that the findings do not name stay as they are, and the diagram keeps its STANDARD mode.

The agent showed the user the manifest and `edit_drawio.py ... --dry-run`, and the user approved. The first run then failed:

```text
> python scripts/edit_drawio.py --manifest update.manifest.json --edits update.edits.json
semantic diff:
  UNEXPECTED  [page-1] e9: waypoints changed: the cell is authorized for style only
  failure: 1 unexpected change(s)
  result: FAIL
result: FAIL (the result was withdrawn)
```

Exit status 1: the target was as it had been before the run. The edits file had carried a `set_waypoints` for `e9` that belongs to the reflow. The agent removed that edit and ran the editor again; it starts from the original each time. The second run exited 0, with every difference AUTHORIZED or DEPENDENT and none UNEXPECTED. The baseline's four findings were all resolved by authorized changes, and none was introduced.

`check_drawio.py --strict work/network-overview.u1.drawio` exited 0. `check_visual.py work/network-overview.u1.drawio --baseline work/network-overview.r1.drawio` reported no introduced finding; `V-ICON-ASPECT` on `gke_main` was listed as existing, and it is left for the reflow.

## Reflow

`reflow-google-cloud-diagram-layout`. The manifest's operation is REFLOW, so it can authorize `geometry`, `waypoints` and `order` only, on the cells it names: `gke_main` (V2), `vpn_label` (V1), the frames that the update re-parented and that now need room, and the edges attached to them.

- `check_visual.py --select-mode` still reports STANDARD, and the reflow keeps it. With 13 products on the page, the cells the manifest names are spaced at about 220 px by 160 px.
- `gke_main` gets the palette's proportions with one `set_geometry`: 43.56x48. `vpn_label` is widened.
- Frames are moved and resized, never re-parented: the VPC network frame holds its two region frames side by side, the location-only region frame sits beside it, and the on-premises frame sits at the bottom left, outside the project frame. Its edge already reads "hybrid: HA VPN tunnel".
- Edges get waypoints with `set_waypoints`, one edit per edge, with clearance from unrelated shapes. Edge labels, edge styles and connection points stay as they are.
- A legend and numbered badges are new cells, so they are not part of the reflow. The agent proposed them as a follow-up UPDATE; the user declined for this deck.

The editor exited 0. The comparison showed geometry and waypoint changes only, all AUTHORIZED, on the cells the manifest names. `check_visual.py network-overview.v2.drawio --baseline work/network-overview.u1.drawio` reported 0 introduced findings and `V-ICON-ASPECT` on `gke_main` as resolved. `check_drawio.py --strict network-overview.v2.drawio` exited 0.

The first render at slide size showed every label readable. Had it not, the agent would have proposed splitting the page into views, which is an UPDATE with its own manifest, rather than shrinking text.

## Export

`export-google-cloud-diagram` applies `drawio-render-export-and-review`. It reads `network-overview.v2.drawio` and never writes it.

- The structural checks on the source passed first, as above; `check_visual.py` reported no finding.
- The detection checked the installer path, the per-user install, PATH and the Microsoft Store build. Draw.io Desktop was found at `C:\Program Files\draw.io\draw.io.exe`, and the version `--version` printed was recorded in the render record.
- Commands. `-k` refuses to overwrite an existing export, SVG adds `--embed-svg-images`, and neither `--layout` nor `--normalize` is used, because both change the diagram before it is drawn:

```text
"C:\Program Files\draw.io\draw.io.exe" -x -k -f svg --embed-svg-images -p 1 -b 20 -o exports\network-overview.v2.svg network-overview.v2.drawio
"C:\Program Files\draw.io\draw.io.exe" -x -k -f png -p 1 -s 2 -b 20 -o exports\network-overview.v2.png network-overview.v2.drawio
```

- Both commands exited with code 0. Exit codes were recorded, but not treated as quality evidence.
- The PNG was inspected at slide size (1920×1080, image scaled to fit) and the SVG in a Windows browser at 100%. Every icon drew completely, with its blue or grey parts, and every category icon's label named its product. Two defects appeared. The firewall note overlapped the egress edge's label. In the SVG, labels referencing Helvetica rendered in a substitute font on Windows, slightly wider.
- An export never edits the source, so the agent reported the overlap. The user approved a one-cell REFLOW manifest for the geometry of `note_fw_allow_app`; the editor moved it 40 px, the comparison passed with one AUTHORIZED change, and the result replaced `network-overview.v2.drawio` with the previous version kept as the manifest's `kept_copy`. The two exports this task had written were deleted, because `-k` will not overwrite them, and both were exported again. Under the substitute font every label still fit its geometry, so the font substitution is recorded as a limit rather than changed.
- `diagram-validation-and-evidence` was completed after the final exports: `check_drawio.py --strict` exited 0 on the delivered source, and the visual checks rest on the final renders.
- Nothing was uploaded to the wiki.

## Completion report

Pack: google-cloud-expert-designer.

Outcome: corrected diagram and slide exports delivered; the original file is untouched.

### scope_and_inputs

- Operations: REPAIR, UPDATE, REFLOW and EXPORT of `network-overview.drawio` into new files, in that order, then a one-cell REFLOW after the export review. The user authorized the new files and `exports/`, and approved each change manifest before its first write. No other changes and no publishing.
- Inputs: the original diagram, `infra/network/*.tf`, the review findings and the user's statement about Jenkins — observed.

### source_facts

- The VPC network has no region and its subnets are in two regions; Cloud Router and Cloud NAT are regional; the Cloud SQL instance is reached by private IP through a service networking connection; an HA VPN gateway, a tunnel and an external VPN gateway are declared — observed in `infra/network/`.
- The firewall rule allows `tcp` port `8080` from tag `web` to tag `app` — observed.
- Scope facts relied on: a VPC network is a global resource of one project, a subnet is regional, a zone belongs to one region (this pack's contract) — observed in the pack's instruction; the Terraform agrees.

### assumptions_and_design_decisions

- The dangling target of `e12` was the on-premises VPN gateway — inferred.
- The firewall rule is shown as a note, not a container — designed.
- Cloud SQL is drawn in a location-only region frame, outside the VPC network — designed, from the facts above.
- Helvetica substitution in the SVG on Windows was accepted after inspection — designed.
- No legend or badges were added; the user declined the follow-up — observed.

### output_files

- `network-overview.drawio`: the original, unchanged.
- `work/network-overview.r1.drawio`, `work/network-overview.u1.drawio`: intermediate results, kept.
- `network-overview.v2.drawio`: the result, uncompressed, one page, with its kept copy from the last reflow.
- `repair.manifest.json`, `update.manifest.json`, `reflow.manifest.json`, `reflow2.manifest.json` and their edits files: each manifest approved by the user in the conversation before the first write of its step.
- `network-overview.v2.md`: new companion report with the change list and decisions.
- `exports/network-overview.v2.svg` and `exports/network-overview.v2.png`: new.

### structural_checks

- Semantic diff, run by the editor in each step: REPAIR PASS (the page decoded, nothing else changed); UPDATE FAIL on the first run, with 1 unexpected change that was withdrawn, then PASS with 0 unexpected; REFLOW PASS; second REFLOW PASS with 1 authorized change. The baseline of four findings in the decoded file was resolved by authorized changes; none was introduced — structurally-validated.
- `check_drawio.py --strict` on the delivered source: exit 0; root cells, unique IDs, parents, edge endpoints, no compression, and every Google Cloud icon current in the catalog (draw.io 32.8.2) — structurally-validated.
- `check_visual.py` with `--baseline` after the update and each reflow: 0 introduced findings; mode STANDARD kept — structurally-validated.
- No VPC network frame under a region frame, every subnet's parent a region frame, edges ending on icons or neutral shapes, checked by reading the XML — structurally-validated.

### visual_checks

- The page was inspected as PNG at slide size and as SVG at 100%. The note overlap was corrected by a targeted reflow and re-exported, and the font substitution was inspected and found acceptable — visually-validated.

### live_or_external_checks

- The deployed network was not compared. Evidence is Terraform plus the user's statement — not-verified.

### unresolved_risks

- Changes made outside Terraform would not appear in either file — not-verified.
- On a machine with Helvetica, SVG text may render narrower than reviewed. It will still fit — inferred.
- Legacy boundary styles that no finding named were left as they are — observed.

### next_safe_action

- The user inserts the two exports into the deck. Replacing the original file or publishing to the wiki needs a separate go-ahead.
