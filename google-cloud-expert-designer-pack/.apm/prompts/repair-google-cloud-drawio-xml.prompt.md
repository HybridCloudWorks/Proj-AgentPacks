---
description: "Repair or normalize the Draw.io XML of a Google Cloud diagram"
agent: google-cloud-expert-designer
---

# Repair the Draw.io XML of a Google Cloud diagram

## Inputs

The `.drawio` file; the symptoms, such as a file that does not open, missing or dangling edges, a compressed payload, duplicate IDs or broken containment; and where to write the result. Repairing in place overwrites a source file and needs explicit approval. Without that approval, write a new file beside the original.

This is a REPAIR: it fixes the named structural defects and changes nothing the diagram claims. It follows "Changing an existing diagram" in `drawio-core-generation`. Run `diff_drawio.py --inventory` from `diagram-validation-and-evidence` first, list the defects and the cells each repair touches in a change manifest, with `authorized_structural_repairs` for a compressed page, duplicate IDs, missing root cells or a dangling parent, and get the user's approval of it before the first write. Decoding a compressed page is a REPAIR of its own: decode it, compare, then take a new inventory and a new manifest for the defects that remain. A file that cannot be parsed has no cell inventory: follow the `unparseable_xml` entry in `references/change-manifest.md` of `diagram-validation-and-evidence`, write the result to a new file only, and report that the repair was not diff-verified. Never rebuild the diagram to repair it. A file that cannot be repaired cell by cell is reported; rebuilding it is a REBUILD that needs the user's explicit authorization.

## Workflow

1. Apply `drawio-xml-authoring` and make each repair with its editor, `scripts/edit_drawio.py`: `set_id` for a duplicate ID, `add_root_cells` for missing root cells, `set_parent` for a dangling parent and `decode_page` for a compressed page. A file that does not parse is outside the editor. Apply `google-cloud-xml-authoring` and read its checklist reference before making any low-level repair. The repaired file needs `mxfile`, `diagram`, `mxGraphModel`, `root` and cells `0` and `1`, unique stable IDs, resolvable parents, edges with existing sources and targets, and escaped labels.
2. Apply `drawio-core-generation` for the output contract: uncompressed, diffable and editable.
3. Legacy icons (`mxgraph.gcp2.*`, `mxgraph.gcp.*`, embedded console images), invented shape names, recoloured icons and false containment are not structural defects. Report them with `google-cloud-icons-and-visual-language`, and correct them as an UPDATE with the `update-google-cloud-diagram` prompt. Do not modernize an icon the manifest does not name. The same holds for what `check_visual.py` from `drawio-visual-quality-and-preservation` finds, such as a stretched icon or an overlap: a repair reports it, keeps the diagram's layout mode, and does not correct appearance.
4. Keep every existing ID that is valid, so the change diffs cleanly. A correction that changes what the diagram claims, such as moving a VPC network frame out of a region frame or a subnet out of a zone, is not made here: it needs evidence under `google-cloud-architecture-design` and is an UPDATE. Re-point an edge whose source or target does not exist only when the manifest names it and its label and geometry make the target unambiguous; otherwise leave it and report it.
5. The editor runs the semantic diff itself: exit 1 is a result that failed and was withdrawn, exit 2 is `EDIT_NOT_APPLIED`. After a change made by hand, run `diff_drawio.py <original> <repaired> --manifest <manifest>` yourself. Run the `diagram-validation-and-evidence` structural checks on the repaired file and, when the original can be parsed, `check_visual.py <repaired> --baseline <original>` from `drawio-visual-quality-and-preservation`: a repair must introduce no visual finding. Every difference must be AUTHORIZED or DEPENDENT. On an UNEXPECTED change, restore that cell from the original and repair it again. Findings the original had and the manifest does not cover are the baseline: report them.
6. Apply `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build, then complete `diagram-validation-and-evidence` with its visual checks on that render.

## Expected output

The repaired file; the approved change manifest and the semantic diff result; a change list giving, for each change, the cell ID, the defect, the repair, and whether the meaning changed and on what evidence; and a completion report.

Follow the `google-cloud-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
