# Visual findings and their corrections

Every correction below is one or more operations of `scripts/edit_drawio.py` in `drawio-xml-authoring`, on the cells the finding names, under an approved change manifest. None of them needs the file to be written again.

## The rules

| Rule | Severity | What it proves | Correct it with | Manifest property |
|---|---|---|---|---|
| `V-ICON-ASPECT` | error | An icon's width and height are not in its palette's proportions | `set_geometry` with the width and height of the provider skill | `geometry` |
| `V-ICON-SIZE` | warning | Icons of more than one size on a page (boundary title icons are not counted) | `set_geometry` on the icons that differ from the page's usual size | `geometry` |
| `V-OVERLAP` | error | Two sibling shapes, neither a container, intersect | `set_geometry` on one of them, into free space on the grid | `geometry` |
| `V-OUTSIDE` | error | A shape extends beyond its parent container | `set_geometry` to move it inside, or to enlarge the container | `geometry` |
| `V-GAP` | warning | Two sibling icons are closer than 20 px | `set_geometry` on one of them | `geometry` |
| `V-GRID` | warning | Neither the edge nor the centre of a shape is on the 10 px grid | `set_geometry` with the nearest grid value | `geometry` |
| `V-FONT` | error below 8, warning below 10 | A labelled cell's `fontSize` | `set_style` with `"set": {"fontSize": "10"}` or larger | `style` |
| `V-LEGEND` | warning | Two or more line styles on a page and no cell whose label starts with "Legend" | `add_cell` for the legend and one sample line per style | an added cell |
| `V-EDGE-THROUGH` | warning | A horizontal or vertical run between two waypoints crosses another shape | `set_waypoints` on that edge | `waypoints` |
| `V-DENSITY` | warning | More icons on a page than the mode's budget | No edit. Propose a split view or another mode | |
| `V-MODE-FONT` | warning | COMPACT: a font from 10 to below 12 | `set_style` with `"set": {"fontSize": "12"}` | `style` |
| `V-FLOW-LABEL` | warning | DETAILED: an attached edge has no label | `set_label` on the edge, with what the source states | `label` |
| `V-MATRIX` | warning | DETAILED: eight or more flows and no text naming a communication matrix | `add_cell` for a note that names the matrix delivered with the diagram | an added cell |

## Consequences are their own edits

Moving or resizing one cell can need others to follow. Each is named, never implied:

- A container that must grow to hold a moved child: a second `set_geometry`, on the container, and the manifest's `container_resize` class or an authorized modification of that container.
- An edge whose end moved: its waypoints are left alone unless the manifest permits `edge_reroute_incident` or names the edge. Then `set_waypoints`.
- A label cell attached to an edge moves with the edge by itself; it is not edited.

When following every consequence would touch most of the page, stop: the request is a REFLOW with its own manifest, or a REBUILD that needs the user's explicit authorization.

## Correcting an icon

1. Take the current palette style for the service from the pack's icon skill. Do not write a style from memory.
2. `set_style` with the whole style. The cell keeps its ID, label, geometry, parent and edges.
3. If the palette's proportions differ from the cell's, add a `set_geometry` for width and height and keep the centre where it was.
4. Do not change `fillColor`, `strokeColor` or the image of an official icon to match a theme. `diagram-validation-and-evidence` reports a recoloured icon.

## Checking the correction

```text
python scripts/check_visual.py UPDATED --baseline ORIGINAL
```

The report sorts the findings into `introduced`, `existing` and `resolved`. Only an introduced finding counts against the edit. The semantic diff the editor runs proves the change stayed inside the manifest; this check proves the change did not make the page worse.

## What the static check cannot see

Label width and wrapping, text that overflows its shape, the path draw.io gives an edge without waypoints, edge labels that sit on a frame border, and colour contrast as drawn. These need a render and `drawio-render-export-and-review`.
