# Worked example: adding a cache to an existing diagram without redrawing it

Synthetic scenario. The file is a copy of this pack's `templates/aws-diagram-skeleton.drawio` saved as `orders.drawio`; the workload is fictional. Workflow prompt: `update-aws-diagram`. The command output below was produced on 2026-12-08 by this pack's own `diff_drawio.py` and `check_drawio.py`, with Python 3.14. The output blocks are abridged to the lines discussed.

## Request

"Add an ElastiCache node next to the EC2 instance in private subnet a of `orders.drawio`, connect the instance to it, and rename that instance 'Orders API instance a'. Write the result to `orders.updated.drawio`."

The diagram exists, so the operation is UPDATE. Nothing is regenerated.

## 1. Inventory

```text
> python scripts/diff_drawio.py --inventory orders.drawio
sha256: a22c4985ccb697168319be5c8ee2addf95ab28271dbd3f42248055e0d6bee756
page id=aws-skeleton name='Overview' cells=35
  ...
  vertex subnet_private_a parent=az_a 'Private subnet a (no route to the internet gateway)'
  vertex app_a parent=subnet_private_a 'Amazon EC2 instance a'
  ...
baseline: 0 existing finding(s)
```

No page is compressed and no ID is duplicated, so a targeted edit is reliable.

## 2. Smallest change

| Change | Cell | Property or parent | Why |
|---|---|---|---|
| Modify | `app_a` | label | The requested name |
| Add | `cache_a` | parent `subnet_private_a` | The cache node, in the same subnet and Availability Zone as the instance (designed) |
| Add | `edge_app_a_cache_a` | parent `1`, `app_a` to `cache_a` | The requested connection, labelled "TCP 6379" (designed) |

`aws-icons-and-visual-language`: `check_drawio.py --find "ElastiCache"` gave the current service icon style, copied whole. `aws-layout-and-composition`: the subnet frame is 300 px wide and the instance sits at x=126, so the cache fits at x=226 on the same row, 100 px from the instance, tighter than the 180 px default for a new diagram and chosen so the frame does not grow. `container_resize` is permitted in the manifest in case it had to. No other cell moves.

## 3. Manifest and approval

```json
{
  "schema_version": "1.0",
  "operation": "UPDATE",
  "source_diagram": {"path": "orders.drawio", "sha256": "a22c4985ccb697168319be5c8ee2addf95ab28271dbd3f42248055e0d6bee756"},
  "target_diagram": {"path": "orders.updated.drawio"},
  "target_pages": [{"id": "aws-skeleton", "name": "Overview"}],
  "target_cell_ids": [
    {"page": "aws-skeleton", "cell": "app_a"},
    {"page": "aws-skeleton", "cell": "subnet_private_a"}
  ],
  "authorized_additions": [
    {"id": "cache_a", "page": "aws-skeleton", "parent": "subnet_private_a", "kind": "vertex", "purpose": "Session cache in private subnet a"},
    {"id": "edge_app_a_cache_a", "page": "aws-skeleton", "parent": "1", "kind": "edge", "purpose": "Application to cache"}
  ],
  "authorized_modifications": [{"page": "aws-skeleton", "cell": "app_a", "properties": ["label"]}],
  "authorized_deletions": [],
  "permitted_dependent_changes": ["container_resize"],
  "approval_status": "PROPOSED"
}
```

The agent showed the three changes and waited. The user answered "Approved." The agent then set `approval_status` to `APPROVED`, recorded who approved, when and where, and added the digest that `diff_drawio.py --digest orders.manifest.json` printed.

```text
> python scripts/diff_drawio.py --preflight orders.drawio --manifest orders.manifest.json
operation: UPDATE
approval_status: APPROVED
baseline: 0 existing finding(s)
result: PASS: the edit may begin
```

## 4. Edit and comparison

`aws-xml-authoring`: one attribute changed on `app_a`, and two `mxCell` elements were inserted, `cache_a` after `app_a` and the edge among the other edges. No other line of the file changed.

```text
> python scripts/diff_drawio.py orders.drawio orders.updated.drawio --manifest orders.manifest.json
operation: UPDATE
changes: 3 (AUTHORIZED 3)
  AUTHORIZED  [aws-skeleton] cache_a: cell added (vertex): authorized_additions
  AUTHORIZED  [aws-skeleton] edge_app_a_cache_a: cell added (edge): authorized_additions
  AUTHORIZED  [aws-skeleton] app_a: label changed: authorized_modifications
authorized and not applied: 0
baseline: 0 existing finding(s) unchanged, 0 introduced or raised, 0 resolved
result: PASS
```

`check_drawio.py --strict orders.updated.drawio` reported 26 vertices, 9 edges, `icons AWS: current 18`, 0 errors, 0 warnings, `result: PASS`.

## What a strayed edit looks like

For contrast, the same change was made a second time with two extra edits of the kind a regeneration produces: the label of `nat_a` was shortened and edge `edge_app_b_nat_b` came back under a new ID.

```text
> python scripts/diff_drawio.py orders.drawio orders.strayed.drawio --manifest orders.manifest.json
changes: 6 (AUTHORIZED 3, UNEXPECTED 3)
  UNEXPECTED  [aws-skeleton] edge_7: cell added: not listed in authorized_additions
  UNEXPECTED  [aws-skeleton] nat_a: label changed: the cell is not listed in target_cell_ids
  UNEXPECTED  [aws-skeleton] edge_app_b_nat_b: cell removed (the same content reappears as 'edge_7': its id changed): not listed in authorized_deletions
failure: 3 unexpected change(s)
result: FAIL
```

The correction is to restore `nat_a` and `edge_app_b_nat_b` from the original and compare again, not to regenerate the file.

## Completion report

Pack: aws-expert-designer.

Outcome: `orders.updated.drawio` written; `orders.drawio` unchanged.

### scope_and_inputs

- Operation: UPDATE of page `aws-skeleton` in `orders.drawio`: one label, one added node, one added edge — observed.
- Inputs: the diagram and the user's request — observed.

### source_facts

- The instance `app_a` is in `subnet_private_a` in Availability Zone a (the diagram) — observed.
- No infrastructure source was supplied for the cache — not-verified.

### assumptions_and_design_decisions

- The cache is placed in the instance's subnet, and the edge is labelled "TCP 6379" — designed.
- The cache uses the current ElastiCache service icon from the catalog at draw.io 32.8.2 — designed.

### output_files

- `orders.drawio`: the original, unchanged, sha256 `a22c4985…e756` — observed.
- `orders.updated.drawio`: the result — observed.
- `orders.manifest.json`: the change manifest, approved by the user in the conversation on 2026-12-08 before the first write — observed.

### structural_checks

- `diff_drawio.py --preflight`: exit 0, PASS — structurally-validated.
- `diff_drawio.py` with the manifest: exit 0, PASS; 3 authorized, 0 dependent, 0 unexpected; baseline 0 findings, 0 introduced — structurally-validated.
- `check_drawio.py --strict orders.updated.drawio`: exit 0, PASS, 18 current AWS icons — structurally-validated.

### visual_checks

- No render was made: Draw.io Desktop was not available. Icon drawing, label clipping and the new edge's route — not-verified.

### live_or_external_checks

- None requested; the AWS account was not read — not-verified.

### unresolved_risks

- The cache's subnet, engine and port are design choices without source evidence.
- The edge has no waypoints; its route is draw.io's default until a render is reviewed.

### next_safe_action

- Open `orders.updated.drawio` in Draw.io Desktop or run the `export-drawio-diagram` prompt to complete the visual checks.
