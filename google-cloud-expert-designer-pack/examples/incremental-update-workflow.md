# Worked example: adding a cache to an existing diagram without redrawing it

Synthetic scenario. The file is a copy of this pack's `templates/google-cloud-diagram-skeleton.drawio` saved as `orders.drawio`; the workload is fictional. Workflow prompt: `update-google-cloud-diagram`. The command output below follows a run made on 2026-12-08 with this pack's own `diff_drawio.py`, `edit_drawio.py`, `check_drawio.py` and `check_visual.py` and Python 3.14, on the skeleton as it stood that day. The skeleton's bytes have changed since, so file digests are shown as placeholders that your own run fills in, the output blocks are abridged to the lines discussed, and paths are shortened. Treat the blocks as the shape of the output, not as a record to reproduce byte for byte.

## Request

"Add a Memorystore instance to `orders.drawio`, in the same region as Cloud SQL and reached by private IP like it. Connect instance a to it, and rename that instance 'Orders API instance a'. Write the result to `orders.updated.drawio`."

The diagram exists, so the operation is UPDATE. Nothing is regenerated.

## 1. Inventory

```text
> python scripts/diff_drawio.py --inventory orders.drawio
sha256: <sha256 of orders.drawio>
page id=google-cloud-skeleton name='Overview' cells=31
  ...
  vertex vpc_main parent=project_workload 'VPC network: name (global)'
  vertex region_primary parent=vpc_main 'Region: name'
  vertex subnet_app parent=region_primary 'Subnet: name (regional, CIDR)'
  vertex zone_a parent=subnet_app 'Zone: name-a'
  vertex vm_a parent=zone_a 'Compute Engine instance a'
  ...
  vertex region_managed parent=project_workload 'Region: name (location only; outside the VPC network)'
  vertex sql_main parent=region_managed 'Cloud SQL (Google-managed network)'
  ...
baseline: 0 existing finding(s)
```

No page is compressed and no ID is duplicated, so a targeted edit is reliable. The inventory also shows the nesting the diagram already has: the VPC network frame in the project, the region frame in the VPC network, the subnet in the region and the zones in the subnet.

The diagram keeps its layout mode:

```text
> python scripts/check_visual.py --select-mode orders.drawio
mode: STANDARD
source: recorded
reason: layoutMode is recorded on cell 'title' of page 'google-cloud-skeleton'; an existing diagram keeps its mode unless another is requested
changes_mode: false
```

## 2. Smallest change

`google-cloud-architecture-design`, applied to the change only: the user says the cache is in the database's region and is reached by private IP. A managed service reached by private IP runs in a Google-managed network, not in the customer's subnet, so the new icon belongs in `region_managed`, the location-only region frame that already holds Cloud SQL, and not in `subnet_app` or a zone. The request does not say which private connectivity the cache uses, nor a protocol or a port.

| Change | Cell | Property or parent | Why |
|---|---|---|---|
| Modify | `vm_a` | label | The requested name |
| Add | `cache_main` | parent `region_managed` | The cache, in the location-only region frame beside Cloud SQL (observed: the request states the region and private IP) |
| Add | `edge_vm_a_cache` | parent `1`, `vm_a` to `cache_main` | The requested connection, labelled "session cache"; no protocol or port is stated, so none is written |

`google-cloud-icons-and-visual-language`: Memorystore has no core product icon, and `check_drawio.py --find "Memorystore"` matches nothing. The provider reference lists Memorystore under Databases, so the icon is the Databases category icon and the label names the product:

```text
> python scripts/check_drawio.py --find "Google Cloud Databases"
1 palette entries match 'Google Cloud Databases' in the draw.io 32.8.2 catalog
- Google Cloud current category: Databases [GCP Categories] default size 36.33x50
  sketch=0;html=1;verticalAlign=top;labelPosition=center;verticalLabelPosition=bottom;align=center;fontSize=11;fontStyle=0;fontColor=#000000;aspect=fixed;pointerEvents=1;shape=mxgraph.gcp3.databases;fillColor=#9aa0a6
```

The style is copied whole, with only the house typography changed (`fontSize=10`, `fontFamily=Helvetica`), as the diagram's other icons have it. The palette size 36.33x50 scaled to 48 px on the longer side is 34.88x48: the icon is not forced to 48x48.

`google-cloud-layout-and-composition`: Cloud SQL sits at x=130, y=270 in a frame 270 px wide and 560 px high, so the cache fits below it at x=130, y=400, on the diagram's 10 px grid, and the frame does not grow. `container_resize` is permitted in the manifest in case it had to. No other cell moves.

## 3. Manifest and approval

```json
{
  "schema_version": "1.0",
  "operation": "UPDATE",
  "source_diagram": {"path": "orders.drawio", "sha256": "<sha256 of orders.drawio>"},
  "target_diagram": {"path": "orders.updated.drawio"},
  "target_pages": [{"id": "google-cloud-skeleton", "name": "Overview"}],
  "target_cell_ids": [
    {"page": "google-cloud-skeleton", "cell": "vm_a"},
    {"page": "google-cloud-skeleton", "cell": "region_managed"}
  ],
  "authorized_additions": [
    {"id": "cache_main", "page": "google-cloud-skeleton", "parent": "region_managed", "kind": "vertex", "purpose": "Memorystore instance, in the location-only region frame"},
    {"id": "edge_vm_a_cache", "page": "google-cloud-skeleton", "parent": "1", "kind": "edge", "purpose": "Instance a to the cache"}
  ],
  "authorized_modifications": [{"page": "google-cloud-skeleton", "cell": "vm_a", "properties": ["label"]}],
  "authorized_deletions": [],
  "permitted_dependent_changes": ["container_resize"],
  "approval_status": "PROPOSED",
  "approval_reference": ""
}
```

The edits file, `orders.edits.json`, holds one edit per property of one cell (styles abridged):

```json
{"edits": [
  {"op": "set_label", "page": "google-cloud-skeleton", "cell": "vm_a", "value": "Orders API instance a"},
  {"op": "add_cell", "page": "google-cloud-skeleton", "after": "sql_main",
   "xml": "<mxCell id=\"cache_main\" value=\"Memorystore instance\" style=\"...shape=mxgraph.gcp3.databases;fillColor=#9aa0a6;fontFamily=Helvetica;\" vertex=\"1\" parent=\"region_managed\"><mxGeometry x=\"130\" y=\"400\" width=\"34.88\" height=\"48\" as=\"geometry\" /></mxCell>"},
  {"op": "add_cell", "page": "google-cloud-skeleton", "after": "edge_vm_b_sql",
   "xml": "<mxCell id=\"edge_vm_a_cache\" value=\"session cache\" style=\"...\" edge=\"1\" parent=\"1\" source=\"vm_a\" target=\"cache_main\"><mxGeometry relative=\"1\" as=\"geometry\" /></mxCell>"}
]}
```

Before approval the agent showed the three changes and the text diff. `--dry-run` works with a `PROPOSED` manifest that is complete, with `approval_reference` present, and writes nothing:

```text
> python scripts/edit_drawio.py --manifest orders.manifest.json --edits orders.edits.json --dry-run
edits: 3
  set_label google-cloud-skeleton/vm_a
  add_cell google-cloud-skeleton/-
  add_cell google-cloud-skeleton/-
text lines added or removed: 4
--- original
+++ result
  ...
manifest approved: no; the edit will not be written until it is
result: DRY_RUN (nothing was written)
```

Run before approval without `--dry-run`, the editor refuses and writes nothing (exit 2):

```text
not applied: preflight: the manifest is PROPOSED; show the user what will change and wait for approval
result: EDIT_NOT_APPLIED
```

The user answered "Approved." The agent then set `approval_status` to `APPROVED`, recorded the approver's role, when and where, and added the digest that `diff_drawio.py --digest orders.manifest.json` printed.

```text
> python scripts/diff_drawio.py --preflight orders.drawio --manifest orders.manifest.json
operation: UPDATE
approval_status: APPROVED
baseline: 0 existing finding(s)
result: PASS: the edit may begin
```

## 4. Edit and comparison

`drawio-xml-authoring` makes the change with its editor; `google-cloud-xml-authoring` supplies the Google Cloud invariants of the two added cells: the whole library style with its `fillColor`, the palette's proportions, a label that names the product on a category icon, the real parent, and an edge that ends on icons.

```text
> python scripts/edit_drawio.py --manifest orders.manifest.json --edits orders.edits.json
edits: 3
  set_label google-cloud-skeleton/vm_a
  add_cell google-cloud-skeleton/-
  add_cell google-cloud-skeleton/-
text lines added or removed: 4
semantic diff:
  operation: UPDATE
  changes: 3 (AUTHORIZED 3)
    AUTHORIZED  [google-cloud-skeleton] cache_main: cell added (vertex): authorized_additions
    AUTHORIZED  [google-cloud-skeleton] edge_vm_a_cache: cell added (edge): authorized_additions
    AUTHORIZED  [google-cloud-skeleton] vm_a: label changed: authorized_modifications
  authorized and not applied: 0
  baseline: 0 existing finding(s) unchanged, 0 introduced or raised, 0 resolved
  result: PASS
result: PASS (written to orders.updated.drawio)
```

Exit status 0. Four text lines changed: the old and the new line of `vm_a`, and one line for each added cell. `orders.drawio` was byte-identical to the skeleton afterwards. Running `diff_drawio.py orders.drawio orders.updated.drawio --manifest orders.manifest.json` separately gave the same three AUTHORIZED changes and `result: PASS`.

```text
> python scripts/check_drawio.py --strict orders.updated.drawio
cells: 23 vertices, 8 edges
catalog: draw.io 32.8.2, built 2026-12-08
icons Google Cloud: current 8
errors: 0
warnings: 0
result: PASS
```

`drawio-visual-quality-and-preservation` then checked the appearance, reading only:

```text
> python scripts/check_visual.py orders.updated.drawio --baseline orders.drawio
mode: STANDARD (baseline: the original is STANDARD (recorded), and an existing diagram keeps its mode unless another is requested)
page google-cloud-skeleton 'Overview': icons 8, containers 8, edges 8
introduced: 0
existing: 0
resolved: 0
render: not inspected (static check only)
result: PASS

> python scripts/check_visual.py --matrix orders.updated.drawio      (three of the eight rows shown; the separator row and the footer are left out)
| Page | Edge | Source | Destination | Direction | Label | Protocol | Port |
| google-cloud-skeleton | edge_users_lb | Internet users | Cloud Load Balancing (global, external) | -> | requests | not stated | not stated |
| google-cloud-skeleton | edge_vm_a_sql | Orders API instance a | Cloud SQL (Google-managed network) | -> | private services access | not stated | not stated |
| google-cloud-skeleton | edge_vm_a_cache | Orders API instance a | Memorystore instance | -> | session cache | not stated | not stated |
```

The diagram keeps its STANDARD mode and the edit introduced no visual finding. The cache row stays `not stated` until the user or a source states the protocol and port; then the edge label is corrected with `set_label` under a manifest and the matrix is produced again.

## What a strayed edit looks like

For contrast, the same change was made a second time with two extra edits of the kind a regeneration produces: the label of `nat_region` was shortened and edge `edge_vm_b_nat` came back under a new ID. The result was written to `orders.strayed.drawio` and compared under a manifest that differs only in its target path.

```text
> python scripts/diff_drawio.py orders.drawio orders.strayed.drawio --manifest strayed.manifest.json
changes: 6 (AUTHORIZED 3, UNEXPECTED 3)
  UNEXPECTED  [google-cloud-skeleton] edge_7: cell added: not listed in authorized_additions
  UNEXPECTED  [google-cloud-skeleton] nat_region: label changed: the cell is not listed in target_cell_ids
  UNEXPECTED  [google-cloud-skeleton] edge_vm_b_nat: cell removed (the same content reappears as 'edge_7': its id changed): not listed in authorized_deletions
failure: 3 unexpected change(s)
result: FAIL
```

Exit status 1. The correction is to restore `nat_region` and `edge_vm_b_nat` from the original and compare again, not to regenerate the file.

## Completion report

Pack: google-cloud-expert-designer.

Outcome: `orders.updated.drawio` written; `orders.drawio` unchanged.

### scope_and_inputs

- Operation: UPDATE of page `google-cloud-skeleton` in `orders.drawio`: one label, one added node, one added edge — observed.
- Inputs: the diagram and the user's request — observed.

### source_facts

- The instance `vm_a` is in `zone_a`, in `subnet_app`, in `region_primary` of the VPC network `vpc_main` (the diagram) — observed.
- The cache is in the same region as Cloud SQL and is reached by private IP (the request) — observed.
- A managed service reached by private IP runs in a Google-managed network, not in the customer's subnet (this pack's `google-cloud-architecture-design`) — observed in the pack's skill, not re-checked against current documentation.
- No infrastructure source was supplied for the cache — not-verified.

### assumptions_and_design_decisions

- The cache is drawn in the location-only region frame beside Cloud SQL, not in the subnet — designed, from the facts above.
- The cache uses the Databases category icon, with the product name in its label, from the catalog at draw.io 32.8.2 — designed.
- The edge is labelled "session cache", without a protocol, a port or a private connectivity mechanism, because the request states none — observed.

### output_files

- `orders.drawio`: the original, unchanged. Its SHA-256 after the edit equals the one `diff_drawio.py --inventory` printed for it before the edit — observed.
- `orders.updated.drawio`: the result — observed.
- `orders.manifest.json`: the change manifest, approved by the user in the conversation on 2026-12-08 before the first write — observed.
- `orders.edits.json`: the edits file — observed.

### structural_checks

- `diff_drawio.py --preflight`: exit 0, PASS — structurally-validated.
- Semantic diff, run by `edit_drawio.py` and again by `diff_drawio.py` with the manifest: exit 0, PASS; 3 authorized, 0 dependent, 0 unexpected; baseline 0 findings, 0 introduced — structurally-validated.
- `check_drawio.py --strict orders.updated.drawio`: exit 0, PASS, 8 current Google Cloud icons — structurally-validated.
- `check_visual.py orders.updated.drawio --baseline orders.drawio`: exit 0, PASS, 0 introduced findings, mode STANDARD kept — structurally-validated. It is a static check of stored geometry and styles.

### visual_checks

- No render was made: Draw.io Desktop was not used. Icon drawing, label clipping and the new edge's route — not-verified.

### live_or_external_checks

- None requested; no Google Cloud project was read — not-verified.

### unresolved_risks

- How the cache is connected (private services access, Private Service Connect or another mechanism), its protocol and its port are not stated. The edge label and the matrix say so.
- The new edge has no waypoints; its route is draw.io's default until a render is reviewed. It runs from the subnet's zone to the location-only region frame and may cross the Cloud SQL edges.

### next_safe_action

- Open `orders.updated.drawio` in Draw.io Desktop or run the `export-google-cloud-diagram` prompt to complete the visual checks. If the route needs waypoints, that is a `set_waypoints` edit under a new manifest.
