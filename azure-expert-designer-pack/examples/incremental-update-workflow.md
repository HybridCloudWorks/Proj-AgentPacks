# Worked example: correcting one icon and one label without redrawing the diagram

Prompt: `update-azure-diagram.prompt.md`. Skills: `drawio-core-generation`, `azure-architecture-design`, `azure-icons-and-visual-language`, `drawio-layout-and-composition`, `drawio-xml-authoring`, `azure-xml-authoring`, `diagram-validation-and-evidence`, `drawio-render-export-and-review`.

Fictional scenario. The file is a copy of this pack's `templates/azure-diagram-skeleton.drawio` saved as `orders.drawio`. The command output below was produced on 2026-12-08 by this pack's own `diff_drawio.py` and `check_drawio.py`, with Python 3.14. The output blocks are abridged to the lines discussed.

## Request

> In `orders.drawio` the PaaS target is Azure Cache for Redis, reached over TLS on 6380. Show that. Write the result to `orders.updated.drawio`.

The diagram exists, so the operation is UPDATE. Nothing is regenerated.

## 1. Inventory

```text
> python scripts/diff_drawio.py --inventory orders.drawio
sha256: 02bacb517d69fad820ab6720444bdf63233294b41bdfcf687225fc16441da78b
page id=azure-skeleton-runtime name='Runtime view' cells=49
  ...
  vertex paas_target parent=rg_workload '[PaaS target] outside the VNet; public access [disabled]'
  ...
  edge   edge_workload_pe parent=1 svc_workload -> pe_target '[protocol] to private IP'
  ...
baseline: 0 existing finding(s)
```

No page is compressed and no ID is duplicated, so a targeted edit is reliable.

## 2. Smallest change

| Change | Cell | Properties | Why |
|---|---|---|---|
| Modify | `paas_target` | label, style, geometry | The placeholder becomes the Azure Cache for Redis icon. `check_drawio.py --find "Cache Redis"` gave the palette style, copied whole. The palette icon is 64 by 52, so the 48 by 48 placeholder becomes 59 by 48, moved 6 px left to stay centred |
| Modify | `edge_workload_pe` | label | "TLS 6380, to private IP", from the user's statement (`observed`) |

`paas_target` stays in `rg_workload`, outside the VNet: the cache is reached through the private endpoint that is already drawn. No cell is added or removed, no parent or endpoint changes, and the other placeholders stay placeholders.

## 3. Manifest and approval

```json
{
  "schema_version": "1.0",
  "operation": "UPDATE",
  "source_diagram": {"path": "orders.drawio", "sha256": "02bacb517d69fad820ab6720444bdf63233294b41bdfcf687225fc16441da78b"},
  "target_diagram": {"path": "orders.updated.drawio"},
  "target_pages": [{"id": "azure-skeleton-runtime", "name": "Runtime view"}],
  "target_cell_ids": [
    {"page": "azure-skeleton-runtime", "cell": "paas_target"},
    {"page": "azure-skeleton-runtime", "cell": "edge_workload_pe"}
  ],
  "authorized_additions": [],
  "authorized_deletions": [],
  "authorized_modifications": [
    {"page": "azure-skeleton-runtime", "cell": "paas_target", "properties": ["label", "style", "geometry"]},
    {"page": "azure-skeleton-runtime", "cell": "edge_workload_pe", "properties": ["label"]}
  ],
  "permitted_dependent_changes": [],
  "approval_status": "PROPOSED"
}
```

The agent showed the two cells and their properties and waited. The user answered "Approved." The agent then set `approval_status` to `APPROVED`, recorded who approved, when and where, and added the digest that `scripts/diff_drawio.py --digest orders.manifest.json` printed.

```text
> python scripts/diff_drawio.py --preflight orders.drawio --manifest orders.manifest.json
operation: UPDATE
approval_status: APPROVED
baseline: 0 existing finding(s)
result: PASS: the edit may begin
```

## 4. Edit and comparison

`drawio-xml-authoring`: three attributes changed on `paas_target` and its geometry, and one on `edge_workload_pe`. No other line of the file changed. This run made the change by hand; the same change is now made with that skill's editor, `scripts/edit_drawio.py`, which rewrites only the named cells and runs this comparison itself.

```text
> python scripts/diff_drawio.py orders.drawio orders.updated.drawio --manifest orders.manifest.json
operation: UPDATE
changes: 4 (AUTHORIZED 4)
  AUTHORIZED  [azure-skeleton-runtime] paas_target: label changed: authorized_modifications
  AUTHORIZED  [azure-skeleton-runtime] paas_target: style changed: authorized_modifications
  AUTHORIZED  [azure-skeleton-runtime] paas_target: geometry changed: authorized_modifications
  AUTHORIZED  [azure-skeleton-runtime] edge_workload_pe: label changed: authorized_modifications
authorized and not applied: 0
baseline: 0 existing finding(s) unchanged, 0 introduced or raised, 0 resolved
result: PASS
```

`check_drawio.py --strict orders.updated.drawio` reported 42 vertices, 5 edges, `icons Azure: current 9`, 0 errors, 0 warnings, `result: PASS`.

## What a strayed edit looks like

For contrast, the same change was made a second time with two extra edits: the subnet's label was "tidied" and edge `edge_pe_paas` was re-pointed to start at the workload.

```text
> python scripts/diff_drawio.py orders.drawio orders.strayed.drawio --manifest orders.manifest.json
changes: 6 (AUTHORIZED 4, UNEXPECTED 2)
  UNEXPECTED  [azure-skeleton-runtime] snet_workload_icon: label changed: the cell is not listed in target_cell_ids
  UNEXPECTED  [azure-skeleton-runtime] edge_pe_paas: source changed: the cell is not listed in target_cell_ids
failure: 2 unexpected change(s)
result: FAIL
```

The correction is to restore those two cells from the original and compare again, not to regenerate the file.

## Completion report

Pack: azure-expert-designer.

### scope_and_inputs

- Operation: UPDATE of page `azure-skeleton-runtime` in `orders.drawio`: one icon and two labels. `observed`
- Inputs: the diagram and the user's request. `observed`

### source_facts

- The PaaS target is Azure Cache for Redis, reached over TLS on port 6380 (user statement). `observed`
- No infrastructure source was supplied. `not-verified`

### assumptions_and_design_decisions

- The cache stays in `rg_workload`, outside the VNet, behind the existing private endpoint. `designed`
- The icon is `databases/Cache_Redis.svg` from the catalog at draw.io 32.8.2, in the palette's full style. `designed`

### output_files

- `orders.drawio`: the original, unchanged, sha256 `02bacb51…a78b`. `observed`
- `orders.updated.drawio`: the result. `observed`
- `orders.manifest.json`: the change manifest, approved by the user in the conversation on 2026-12-08 before the first write. `observed`

### structural_checks

- `diff_drawio.py --preflight`: exit 0, PASS. `structurally-validated`
- `diff_drawio.py` with the manifest: exit 0, PASS; 4 authorized, 0 dependent, 0 unexpected; baseline 0 findings, 0 introduced. `structurally-validated`
- `check_drawio.py --strict orders.updated.drawio`: exit 0, PASS, 9 current Azure icons. `structurally-validated`

### visual_checks

- No render was made: Draw.io Desktop was not available. Whether the Redis icon drew, and label clipping. `not-verified`

### live_or_external_checks

- None requested; Azure was not read. `not-verified`

### unresolved_risks

- The other placeholders in the skeleton are still placeholders; the request did not name them.
- The cache's public network access setting is stated on the label from the user's words, not from source.

### next_safe_action

- Open `orders.updated.drawio` in Draw.io Desktop or run the `export-and-review-render` prompt to complete the visual checks.
