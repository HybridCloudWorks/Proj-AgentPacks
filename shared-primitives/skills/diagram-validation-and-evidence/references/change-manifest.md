# Change manifest and semantic diff

A change to an existing diagram (UPDATE, REPAIR or REFLOW) is authorized by a JSON change manifest that the user approves before anything is written. `scripts/diff_drawio.py` then compares the original with the result and classifies every difference against that manifest. It reads files and writes none.

## Commands

Run from this skill's folder. Python 3.14 or later, standard library only.

| Command | Use | Exit status |
|---|---|---|
| `python scripts/diff_drawio.py --inventory <file.drawio>` | Before drafting: the file's digest, every page ID and cell ID with parent and label, unsafe defects, and the baseline of existing findings | 0; 2 the file cannot be read. For a file that cannot be parsed it still prints the digest |
| `python scripts/diff_drawio.py --digest <manifest.json>` | On approval: the value to record as `manifest_sha256` | 0; 2 the file is not a JSON object |
| `python scripts/diff_drawio.py --preflight <original.drawio> --manifest <manifest.json>` | Before editing: is the manifest well formed, approved, and written for this version of the file? | 0 the edit may begin; 1 not approved (proposed or rejected); 2 cannot be used |
| `python scripts/diff_drawio.py <original.drawio> <updated.drawio> --manifest <manifest.json>` | After editing: classify every difference | 0 PASS; 1 FAIL; 2 `SEMANTIC_DIFF_NOT_RUN` |
| `python scripts/diff_drawio.py <original.drawio> <updated.drawio>` | In a review: list the differences without classifying them | 2 |

Add `--json` for machine-readable output. Exit status 2 always means that nothing was established: report `SEMANTIC_DIFF_NOT_RUN` with the reasons the script printed. It is never a pass.

## Manifest fields (schema 1.0)

| Field | Meaning |
|---|---|
| `schema_version` | `"1.0"` |
| `operation` | `UPDATE`, `REPAIR` or `REFLOW`. A REBUILD has no manifest |
| `source_diagram` | `path` and `sha256` of the original, as `--inventory` prints it. For an edit in place it also has `original`: `{"kept_copy": "<path>"}` or `{"git_revision": "<commit>"}` |
| `target_diagram` | `path` the result is written to |
| `target_pages` | Pages that may change: `{"id": "<page id>", "name": "<name>"}`, each page once. The `id` identifies the page. The `name` is optional; when given it must be the page's name in the original, or the manifest is refused as written for another page or version. A page with no `id` of its own is `#1`, `#2` and so on, by position in the original |
| `target_cell_ids` | Every existing cell that may change at all, directly or as a dependent change: `{"page": "<page id>", "cell": "<cell id>"}`. Listing a cell authorizes nothing by itself |
| `authorized_additions` | Cells to add: `id`, `page`, `parent`, `kind` (`vertex`, `edge`, `container`, `label` or `layer`) and `purpose` |
| `authorized_modifications` | For each existing cell, the `properties` that may change: `label`, `style`, `geometry`, `parent`, `source`, `target`, `waypoints`, `order`, `visibility`, `locked`, `metadata` |
| `authorized_deletions` | Cells to remove. An edge attached to a deleted cell is listed too, or re-attached under `authorized_modifications` |
| `permitted_dependent_changes` | The dependent classes below that the user accepts |
| `authorized_page_changes` | Optional. `{"action": "add" | "remove" | "rename" | "reorder", "id": "<page id>", "name": "<name>"}`. `name` is required for `add` and `rename`, and the page must carry exactly that name. The cells of an added page are listed in `authorized_additions`; its cells `0` and `1` need no entry |
| `authorized_structural_repairs` | Optional, REPAIR only. See below |
| `approval_status` | `PROPOSED` while drafting, then `APPROVED` or `REJECTED` |
| `approval_reference` | Where the approval is recorded: a pull request or issue comment, a commit, or a dated statement that it was given in the conversation |
| `approved_by`, `approved_at`, `manifest_sha256` | Filled on approval: the approver's role (not a personal identifier), the time in UTC as `YYYY-MM-DDThh:mm:ssZ`, and the digest that `--digest` prints |

`manifest_sha256` covers the manifest without the five approval fields, with keys sorted, no spaces, in UTF-8. Changing anything else after approval makes the manifest unusable until it is approved again. A field the schema does not define is refused, so a misspelt field cannot be silently ignored.

Properties: `style` is compared as keys and values exactly as written, so key order is not a change and added spaces are. A coordinate is compared as a number only when it is written as a plain decimal. `locked` is the `locked` key of the style. `waypoints` are an edge's points and its floating end points. `order` is the position in the drawing order. `metadata` is every attribute of an `object` or `UserObject` wrapper and any other attribute of the cell, such as `connectable`. Moving a cell to another layer is a `parent` change.

What a REFLOW may authorize: `geometry`, `waypoints` and `order` only. It cannot add or delete cells, change pages, or change a label, style, parent or endpoint; those are an UPDATE. An edge's connection points (`exitX`, `entryX` and the like) are style keys, so changing them is an UPDATE too.

What a REPAIR may authorize: the structural repairs below, and modifications of any property except `label` and `style`. It cannot add or delete cells or change pages. Replacing a legacy icon, correcting containment that is wrong but resolvable, and removing an edge are an UPDATE.

Kinds of addition: an `edge` is an edge and not a vertex; a `vertex`, `container` or `label` is a vertex; a `label` has an edge as its parent; a `layer` is a plain cell under the root cell `0`.

## Classification

| Result | Meaning |
|---|---|
| AUTHORIZED | The manifest names the cell and the property, the addition, the deletion or the page change, and the page and cell are inside its bounds |
| DEPENDENT | A consequence of an authorized change, of a class in `permitted_dependent_changes`, on a cell in `target_cell_ids` |
| UNEXPECTED | Everything else. One is enough to fail |

Dependent classes:

| Class | Accepted when |
|---|---|
| `container_resize` | The container that receives an authorized addition, or one of its ancestors, grows in width, height or both, and nothing else about its geometry changes |
| `edge_reroute_incident` | Only the waypoints change, on an edge attached to a cell that an authorized change added, deleted or moved, or to a container resized as above |
| `label_cell_follow` | A label cell's position changes when its edge has an authorized change of waypoints, endpoint or geometry, or the label cell is removed with an edge in `authorized_deletions`. Its text and size do not change |
| `child_follow_parent` | A cell with an authorized `parent` change gets new `x` and `y`, and its absolute position, its size and the rest of its geometry stay the same |

Always UNEXPECTED, whatever the manifest says: a change to a page's diagram-level attributes (page size, grid, background), content in a page that is not a cell (text or another element beside the page's model, a second root), and a new duplicate ID. Text or extra child elements inside a cell, wrapper attributes and other cell attributes are that cell's `metadata`: they change only when the manifest authorizes `metadata` for that cell.

The comparison also fails when:

- an authorized addition, deletion or page change is not in the result;
- the update introduces a finding of `check_drawio.py`, or raises one from warning to error. Both files are checked without `--strict`. Findings the original already had are listed as existing and do not fail.

An authorized modification that left its cell unchanged is listed and is not a failure.

## Structural repairs

Reliable targeted editing is not possible on a file with duplicate IDs on a page, missing root cells, a cell whose parent does not exist, or a compressed page. `--preflight` refuses such a file until a REPAIR resolves the defect. Its manifest lists each defect in `authorized_structural_repairs`. A structural repair authorizes that repair and nothing else. Decode a compressed page in a REPAIR of its own, then take a new inventory and a new manifest for whatever else is wrong:

| Entry | Authorizes |
|---|---|
| `{"page": "<id>", "class": "compressed_page"}` | Decoding that page to inline XML. Any other difference on the page is UNEXPECTED |
| `{"page": "<id>", "class": "duplicate_id", "cell": "<id>", "occurrence": 2, "new_id": "<new id>"}` | A new ID for that occurrence, counted from 1 in file order. References that must follow it are listed under `authorized_modifications` |
| `{"page": "<id>", "class": "missing_root_cells"}` | Adding cells `0` and `1`, bare as draw.io writes them, and a parent for the cells that had none |
| `{"page": "<id>", "class": "dangling_parent", "cell": "<id>"}` | A new parent for that cell |
| `{"class": "unparseable_xml"}` | Rewriting a file that cannot be parsed into a new file, never in place. `--inventory` exits 2 and still prints the digest for `source_diagram`; `--preflight` prints PASS for an approved manifest with this entry and that digest; the comparison exits 2, because an original that cannot be parsed cannot be compared. Run `check_drawio.py` on the result and report that the repair was not diff-verified |

## Example

```json
{
  "schema_version": "1.0",
  "operation": "UPDATE",
  "source_diagram": {"path": "architecture/prod.drawio", "sha256": "<sha256 from --inventory>",
                     "original": {"kept_copy": "architecture/prod.original.drawio"}},
  "target_diagram": {"path": "architecture/prod.drawio"},
  "target_pages": [{"id": "page-1", "name": "Production"}],
  "target_cell_ids": [
    {"page": "page-1", "cell": "subnet_app_a"},
    {"page": "page-1", "cell": "app_a"}
  ],
  "authorized_additions": [
    {"id": "cache_a", "page": "page-1", "parent": "subnet_app_a", "kind": "vertex", "purpose": "Add the cache node"},
    {"id": "e_app_cache", "page": "page-1", "parent": "1", "kind": "edge", "purpose": "Application to cache"}
  ],
  "authorized_modifications": [
    {"page": "page-1", "cell": "app_a", "properties": ["label"]}
  ],
  "authorized_deletions": [],
  "permitted_dependent_changes": ["container_resize"],
  "approval_status": "APPROVED",
  "approval_reference": "<where the approval is recorded>",
  "approved_by": "repository owner",
  "approved_at": "2026-12-08T10:00:00Z",
  "manifest_sha256": "<value printed by --digest>"
}
```

Here `subnet_app_a` is in `target_cell_ids` only so that it may grow to hold the new node. Nothing else about it may change.

## Paths and page identity

- **The files compared are the files approved.** ORIGINAL must be the file `source_diagram.path` names and UPDATED the file `target_diagram.path` names; otherwise the result is `SEMANTIC_DIFF_NOT_RUN`. A relative path is read from the working directory or from the manifest's own folder, so keep the manifest beside the diagram or write paths from the repository root and run from there. When a relative path names one existing file from the working directory and a different one beside the manifest, it is ambiguous and nothing is compared. Source and target are one file, an edit in place, whenever they resolve to the same file, however each path is spelt. Before an edit in place, `--preflight` accepts the file itself or its `kept_copy`. After it, ORIGINAL must be the `kept_copy`; when the original is kept as a `git_revision`, any scratch file with the recorded `sha256` is accepted.
- **A page is its diagram `id`.** The name is never used to find a page, so a rename or two pages with the same name cannot confuse the comparison or the baseline. Findings from the checker are matched by the page's position in its file and reported under its page id.
- **A page without a usable `id`** (none, one that another page also has, or one that starts with `#`) is identified by its name while exactly one such page carries that name in each file, and by its position otherwise. Its `id` attribute is then compared like any other diagram-level attribute, so changing it is UNEXPECTED. A page added where such a page used to be is reported as `#new-N`, N being its position in the result; use that key in `authorized_page_changes`. Adding or removing a page beside pages that share a name and have no ids cannot be verified. Giving such a page an id is a page removal and a page addition with every cell listed, so do it only when the user asks.
- **Order.** A change of page order or of drawing order passes when every page or cell whose place changed relative to the others is authorized (`reorder`, or the `order` property); for a swap of two, naming either is enough.
- **A hidden cell.** The checker reports every hidden cell. When hiding it is an authorized `visibility` change, that finding is listed as authorized and does not fail the comparison.

## Limits

- Attributes and children of the `mxfile` element itself (host, agent, modified date) are not compared for meaning: draw.io rewrites them on every save. Pages and everything inside them are. Their text is covered by the rewritten-text rule below.
- The script and the checker it loads leave no file behind, a bytecode cache included.
- The script checks that the result stays inside the approved manifest. It cannot prove that the approval happened, by whom or when: whoever writes the manifest can also mark it approved. The approval fields are a record for people to check, not an access control.
- The baseline is the checker's findings without `--strict`. A cell added with a legacy icon is an introduced finding and fails, even when the user asked for it to match its neighbours; report that result as it is and let the user decide.
- For an edit in place whose original is kept as a commit, write that revision of the file to a scratch path first: the comparison needs two files.
- Meaning is compared first, then text. A cell whose meaning did not change must also keep its text, with the whitespace in front of it: attribute order, quoting, indentation and line endings. So must the text around the cells of each page (its wrapping elements, comments) and the text outside the pages (the declaration, comments, the `mxfile` element), exactly as written. An authorized page change (rename, reorder, a model attribute) excuses the opening tags of that page's `diagram` and `mxGraphModel` elements and nothing else; every other page and the rest of the file are still compared. Two cases have no text to compare: a page that an authorized change adds, and a page whose encoding changes under a `compressed_page` repair, where the meaning of every cell is compared and the text around them is not. A result that breaks this is listed as `REWRITTEN` and fails: the file was written again, not edited, which is what a regeneration, a formatter or a save from a diagram tool does. For a file that draw.io itself saved, at the user's request, `--meaning-only` lists the rewritten cells and does not fail on them; say in the report that it was used.
- A dependent change is recognized only in the forms above. A consequence that does not fit one, such as an edge to a child of a moved container, is listed in the manifest as an authorized modification.
