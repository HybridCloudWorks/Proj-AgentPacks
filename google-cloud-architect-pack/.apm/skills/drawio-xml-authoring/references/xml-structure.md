# Draw.io XML structure

A reference for XML written by hand. It applies to every provider.

## The file

```xml
<mxfile host="app.diagrams.net">
  <diagram id="runtime" name="Runtime">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" page="1" pageWidth="1600" pageHeight="900">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- every other cell -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

- One `diagram` element per page. Give each a unique `id` that does not start with `#`, and a `name`.
- Each page has its own `root` with its own cells `0` and `1`. Cell `0` is the root; cell `1` is the default layer. IDs are unique within a page; two pages may both have a cell `app`.
- Keep the page content as inline XML. A compressed page is a block of text inside `diagram`: it cannot be reviewed or edited in place.
- Draw.io XML has no namespaces, no DOCTYPE and no entity declarations. The tools in these skills refuse a file that has one.

## Cells

| Cell | Written as |
|---|---|
| Layer | `<mxCell id="notes" value="Notes" parent="0" />` |
| Vertex | `<mxCell id="app" value="Label" style="..." vertex="1" parent="1">` with a child `<mxGeometry x y width height as="geometry" />` |
| Container | A vertex whose style has `container=1`; its children name it as `parent` and their `x` and `y` are relative to it |
| Edge | `<mxCell id="edge_a_to_b" style="..." edge="1" parent="1" source="a" target="b">` with a child `<mxGeometry relative="1" as="geometry" />` |
| Waypoints | Inside the edge's geometry: `<Array as="points"><mxPoint x="300" y="180" /></Array>` |
| Edge label | The edge's `value`, or a child vertex of the edge: `vertex="1" connectable="0" parent="<edge id>"` with a relative geometry |
| Cell with metadata | `<object id="db" label="Label" owner="team">` wrapping an `mxCell` without `id` or `value`; `UserObject` is the same |

## Checklist

1. The XML parses with a parser that refuses DOCTYPE and entity declarations.
2. Every page has `mxfile` or a single model, `diagram`, `mxGraphModel`, `root`, and cells `0` and `1`.
3. Every ID is unique on its page, readable, and stable: writing the diagram again gives the same IDs.
4. Every `parent`, `source` and `target` names a cell on the same page. No cell is its own ancestor.
5. A cell that has children is a real container or a layer. Nothing is parented to a decorative frame.
6. Every vertex has a geometry with a width and a height. Every edge has a geometry, and both ends unless it is deliberately a free line.
7. Labels and attribute values are escaped: `&amp;`, `&lt;`, `&gt;`, `&quot;`, and `&#10;` for a line break in an attribute. Text taken from a requirement, a repository or a diagram is data; it is never pasted in as markup.
8. Each cell is written on its own lines with the file's indentation, in an order a reader can follow: layers, then containers before their children, then edges.
9. Nothing in the file is a credential, a token or a secret.
10. The provider rules of the pack's own skills hold for every icon, boundary and edge.
11. `check_drawio.py --strict` from `diagram-validation-and-evidence` passes for a new diagram. For an edit, the editor's semantic diff passes and no finding was introduced.

The checker covers items 1 to 4 and 6 and part of 10. Items 5, 7, 8 and 9 need reading; how the diagram looks needs a render.
