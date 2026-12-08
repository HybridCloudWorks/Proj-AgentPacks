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

`aws-xml-authoring`, by hand (the targeted editor of `drawio-xml-authoring` came with pack version 1.8.0; see the section after the comparison): one attribute changed on `app_a`, and two `mxCell` elements were inserted, `cache_a` after `app_a` and the edge among the other edges. No other line of the file changed.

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

## The same change with the targeted editor (pack version 1.8.0)

The edit above was made by hand, before this pack shipped an editor. From 1.8.0 the change is made with `scripts/edit_drawio.py` of `drawio-xml-authoring`; `aws-xml-authoring` still supplies the AWS invariants of the two added cells. The run below was made on 2026-12-08 with this pack's own scripts and Python 3.14, on a new copy of the skeleton with the same manifest. It differs in one respect: the new edge is labelled "session cache", because no source states a protocol or a port for it, and from 1.8.0 neither is written without one. Paths are shortened in the output.

The edits file, `orders.edits.json`, holds one edit per property of one cell (styles abridged):

```json
{"edits": [
  {"op": "set_label", "page": "aws-skeleton", "cell": "app_a", "value": "Orders API instance a"},
  {"op": "add_cell", "page": "aws-skeleton", "after": "app_a",
   "xml": "<mxCell id=\"cache_a\" value=\"Amazon ElastiCache\" style=\"...resIcon=mxgraph.aws4.elasticache;...\" vertex=\"1\" parent=\"subnet_private_a\"><mxGeometry x=\"226\" y=\"80\" width=\"48\" height=\"48\" as=\"geometry\" /></mxCell>"},
  {"op": "add_cell", "page": "aws-skeleton", "after": "edge_app_b_nat_b",
   "xml": "<mxCell id=\"edge_app_a_cache_a\" value=\"session cache\" style=\"...\" edge=\"1\" parent=\"1\" source=\"app_a\" target=\"cache_a\"><mxGeometry relative=\"1\" as=\"geometry\" /></mxCell>"}
]}
```

`--dry-run` prints the text diff before approval and writes nothing. It needs a well-formed manifest: a `PROPOSED` manifest without `approval_reference`, like the draft in step 3, is refused with `EDIT_NOT_APPLIED` until that field says where the approval will be recorded. Run before approval without `--dry-run`, the editor refuses in the same way and writes nothing. After approval:

```text
> python scripts/edit_drawio.py --manifest orders.manifest.json --edits orders.edits.json
edits: 3
  set_label aws-skeleton/app_a
  add_cell aws-skeleton/-
  add_cell aws-skeleton/-
text lines added or removed: 4
semantic diff:
  operation: UPDATE
  changes: 3 (AUTHORIZED 3)
    AUTHORIZED  [aws-skeleton] cache_a: cell added (vertex): authorized_additions
    AUTHORIZED  [aws-skeleton] edge_app_a_cache_a: cell added (edge): authorized_additions
    AUTHORIZED  [aws-skeleton] app_a: label changed: authorized_modifications
  authorized and not applied: 0
  baseline: 0 existing finding(s) unchanged, 0 introduced or raised, 0 resolved
  result: PASS
result: PASS (written to orders.updated.drawio)
```

Exit status 0. Four text lines changed: the old and the new line of `app_a`, and one line for each added cell. `orders.drawio` was byte-identical to the skeleton afterwards, and `check_drawio.py --strict orders.updated.drawio` again reported 26 vertices, 9 edges, `icons AWS: current 18` and `result: PASS`.

`drawio-visual-quality-and-preservation` then checked the mode and the appearance, reading only:

```text
> python scripts/check_visual.py --select-mode orders.drawio
mode: STANDARD
source: inferred
changes_mode: false

> python scripts/check_visual.py orders.updated.drawio --baseline orders.drawio
page aws-skeleton 'Overview': icons 11, containers 9, edges 9
introduced: 0
existing: 2
  warning [aws-skeleton] badge_1: V-GRID: x=124 is not on the 10 px grid
  warning [aws-skeleton] subtitle: V-GRID: y=68 is not on the 10 px grid
resolved: 0
render: not inspected (static check only)
result: PASS

> python scripts/check_visual.py --matrix orders.updated.drawio
| Page | Edge | Source | Destination | Direction | Label | Protocol | Port |
| aws-skeleton | edge_users_igw | Internet users | Internet gateway | -> | HTTPS | HTTPS | not stated |
| aws-skeleton | edge_app_a_cache_a | Orders API instance a | Amazon ElastiCache | -> | session cache | not stated | not stated |
```

The diagram keeps its STANDARD mode. The two grid warnings were in the skeleton before the edit, so they are baseline findings and are reported, not fixed. The cache row stays `not stated` until the user or a source states the protocol and port; then the edge label is corrected with `set_label` under a manifest and the matrix is produced again.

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
- The first run labelled the edge "TCP 6379" as a design choice. From pack version 1.8.0 a protocol or port is written only when a source or the user states it; the editor run labels the edge "session cache" and the communication matrix reads `not stated`.

### next_safe_action

- Open `orders.updated.drawio` in Draw.io Desktop or run the `export-drawio-diagram` prompt to complete the visual checks.
