# Edit operations

`scripts/edit_drawio.py` changes an existing `.drawio` file one cell at a time. This page lists what it accepts. The change manifest it needs is described in `diagram-validation-and-evidence`, in that skill's change-manifest reference.

## Running it

```text
python scripts/edit_drawio.py --manifest change.json --edits edits.json --dry-run
python scripts/edit_drawio.py --manifest change.json --edits edits.json
```

| Option | Meaning |
|---|---|
| `--manifest` | The change manifest. Its `source_diagram.path` and `target_diagram.path` say which file is read and which is written |
| `--edits` | The edits file below |
| `--dry-run` | Print the text diff the edits would make. Nothing is written. Works with a manifest that is still `PROPOSED`, provided it is complete: every required field is present, `approval_reference` included, which may be an empty string until approval |
| `--json` | Print the report as JSON |
| `--validator` | Path of `diff_drawio.py`, when it is not in the skill folder beside this one |

| Exit status | Meaning |
|---|---|
| 0 | The target was written and the semantic diff passed, or a dry run finished |
| 1 | The result failed the semantic diff. It was withdrawn: the target is as it was before the run |
| 2 | `EDIT_NOT_APPLIED`. Nothing was written, or the result could not be verified and was withdrawn. The reasons are printed |

The editor always applies the edits to the original. Run it again with a corrected edits file and the earlier attempt is replaced, not built upon. For an edit in place, the manifest names a `kept_copy`; the editor writes the original there before it changes the file, and compares against it afterwards.

The editor never replaces work it did not make. A file already at the target, or a file edited in place since its copy was kept, is replaced only when it is itself a result that passes the semantic diff under the same manifest. Otherwise the run stops with exit 2 and the file is left as it is.

## The edits file

```json
{
  "edits": [
    {"op": "set_label", "page": "runtime", "cell": "app", "value": "Orders API"},
    {"op": "set_geometry", "page": "runtime", "cell": "app", "x": 320, "y": 180},
    {"op": "set_waypoints", "page": "runtime", "cell": "edge_app_to_db", "points": [[400, 204], [400, 260]]}
  ]
}
```

`page` is the page id that `diff_drawio.py --inventory` prints. An edit may carry a `note` for the reader; any other unknown field is refused, so a misspelt field cannot be silently ignored. Edits are applied in order.

## Operations on a cell

| `op` | Fields | What changes | What cannot change |
|---|---|---|---|
| `set_label` | `value` | The `value` attribute, or the `label` of the `object` wrapper when the cell has one | Everything else in the cell, its metadata included |
| `set_style` | `style` | The whole `style` attribute. Use it for an icon correction: paste the complete palette style | ID, label, geometry, parent |
| `set_style` | `set`, `remove` | Single style keys, in place and in their old order; a new key goes at the end; `null` writes a bare token | The other keys of the style and their values. The attribute is written again with double quotes |
| `set_geometry` | any of `x`, `y`, `width`, `height` | Those attributes of the cell's `mxGeometry`; `null` removes one | The other geometry attributes, and every edge attached to the cell |
| `set_parent` | `parent` | The `parent` attribute. The new parent must be on the same page | The cell's place in the file and its ID |
| `set_endpoints` | `source`, `target` | Either end of an edge; `null` detaches it | The edge's ID, style, label and waypoints |
| `set_waypoints` | `points` as `[[x, y], ...]` | The edge's list of waypoints; `[]` removes it | Source and target points, the label offset, endpoints |
| `set_visibility` | `visible` | `visible="0"` on the cell or layer, or its removal | Everything else |
| `move_cell` | `after` or `before`, a cell id | Where the cell stands in the file, which is the drawing order | The cell's text |
| `add_cell` | `xml`, optional `after` or `before` | Inserts one `mxCell`, or an `object` or `UserObject` that wraps exactly one, beside the named cell or as the last cell of the page, indented like its neighbours. The cell may contain only its `mxGeometry` with `mxPoint`, `Array` and `mxRectangle`; a second cell needs its own edit | Every existing cell |
| `delete_cell` | | Removes the cell's lines | Its edges and label cells, which need their own edits. Cells `0` and `1` are never deleted |

A cell whose ID occurs twice on its page cannot be edited until the duplicate is repaired.

## Operations on a page

| `op` | Fields | What changes |
|---|---|---|
| `rename_page` | `name` | The `name` of the `diagram` |
| `add_page` | `id`, `name`, optional `after` | A new `diagram` with cells `0` and `1`, after the named page or last |
| `remove_page` | | The whole `diagram`. The only page of a file is never removed |

Each needs an entry in the manifest's `authorized_page_changes`.

## Operations for a REPAIR

| `op` | Fields | Repairs |
|---|---|---|
| `set_id` | `cell`, `occurrence`, `new_id` | `duplicate_id`: the cell with that ID at that occurrence, counted from 1 in file order, gets a new one; name the occurrence that should change, usually the second or a later one. Cells that named the old ID as parent, source or target are not re-pointed; list those as authorized modifications if they belong to the renamed cell |
| `add_root_cells` | | `missing_root_cells`: restores cell `0`, cell `1`, or both |
| `set_parent` | `cell`, `parent` | `dangling_parent`: points the cell at a parent that exists |
| `decode_page` | | `compressed_page`: stores the page as inline XML. The cells are the same; only the encoding changes |

A file that does not parse (`unparseable_xml`) is outside the editor: it has no cells to address. Repair it by hand into a new file.

## What the editor does to the text

- It reads the file as bytes and finds the exact span of the start tag, geometry element or cell it must change. Only that span is rewritten.
- A changed attribute keeps its place in the tag. A new attribute is added at the end of the tag.
- Inserted lines take the indentation of the cell they are placed beside and the file's own line ending. A file written on one line stays on one line, unless the inserted XML itself contains line breaks.
- A byte order mark, comments, blank lines and the order of attributes are left as they are.
- New attribute values are escaped; `<`, `>`, `&`, `"` and line breaks in a label are written as entities.

## Limits

- The editor proves the result stays inside the approved manifest. It does not judge whether the change is right for the architecture, and it does not look at a render.
- It does not move a container's children, reroute edges or resize a container as a consequence of another edit. A consequence is its own edit, and the manifest names it as an authorized modification or permits its dependent class.
- Attributes of the page's `mxGraphModel` (page size, grid, background) cannot be changed: schema 1.0 of the manifest cannot authorize them.
- One run applies at most 500 edits to a file of at most 64 MB. Every edit scans the file again, so a long list on a large diagram is slow; split it.
- A target that is a symbolic link is followed: the file it names is the one written.
- A cell and the whitespace in front of it are removed and inserted together. Deleting a cell removes the blank lines in front of it; a cell added `before` another takes a copy of the whitespace that cell has.
- A target that is a byte-for-byte copy of the original counts as replaceable.
- An edit in place needs a `kept_copy`. A kept copy that already exists must be the original the manifest names; one left from other work, one that names the diagram itself or one that is a folder stops the run with exit 2 before anything is written. So does a diagram, a target or a kept copy that changes while the edits are being prepared: the editor replaces only the bytes it checked. An original kept only as a git revision cannot be compared by the editor; write to a new file instead.
