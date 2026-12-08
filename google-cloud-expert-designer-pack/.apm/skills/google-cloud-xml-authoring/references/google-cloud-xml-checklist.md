# Google Cloud XML Checklist

Before returning a `.drawio` file, check:

1. The XML parses with a standard parser that refuses DOCTYPE and ENTITY declarations, as `check_drawio.py` does. Draw.io XML has no namespaces.
2. `mxfile`, `diagram`, `mxGraphModel`, `root`, cells `0` and `1` exist on every page.
3. IDs are unique within each page and stable; all parent references resolve.
4. All edges have existing source and target cells.
5. `check_drawio.py --strict` from `diagram-validation-and-evidence` exits 0: every Google Cloud icon name is in the catalog's current list, with no legacy (`gcp2`, `gcp`, embedded console image) or unknown names. Record the catalog's draw.io version. A product with no core icon uses its category icon; Gemini and anything the library lacks is a neutral labelled shape, not a guessed icon.
6. Every Google Cloud icon carries its full library style: `shape=mxgraph.gcp3.<name>`, `fillColor=#4285f4` for a core product or `#9aa0a6` for a category, and `verticalLabelPosition=bottom;verticalAlign=top`. Only typography and size differ from the library, and the geometry keeps the palette's proportions.
7. Every category icon's label names its product.
8. No compressed diagram payload is used when reviewable diffs are required.
9. Labels are escaped and no untrusted input is interpreted as XML markup.
10. Organization, folder, project, VPC network, region, subnet and zone are real containers. No VPC network frame has a region frame among its ancestors. No subnet frame has a zone frame among its ancestors. Every subnet frame's parent is a region frame, and every zone frame has a region frame among its ancestors.
11. With Shared VPC, the VPC network frame is a child of the host project's frame, no service-project resource is a descendant of the host project's frame, and no project frame is inside another.
12. No cell is parented to a `container=0` cell, and decorative frames create no containment.
13. No edge states a protocol, a port or encryption that the source does not state.
14. Geometry fits the page and does not place labels or icons outside their intended cells.
15. The render through `drawio-render-export-and-review` is reviewed when Draw.io Desktop is available, and validation is completed after it. The structural checks above do not count as a visual check.
