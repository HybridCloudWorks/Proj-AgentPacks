---
description: "Repair or normalize Draw.io XML so an Azure diagram is uncompressed, reviewable and structurally valid"
agent: azure-expert-designer
---

# Repair Draw.io XML

## Inputs

- The `.drawio` file, and the validation errors or symptoms the user has seen.
- Whether overwriting the file is authorized, or the path for a repaired copy.
- Whether other documents or tools refer to cell IDs in the file.

Ask before writing over the existing file. Without that approval, write a repaired copy under a new name next to it.

This is a REPAIR: it fixes the named structural defects and changes nothing the diagram claims. It follows "Changing an existing diagram" in `drawio-core-generation`. Run `scripts/diff_drawio.py --inventory` from `diagram-validation-and-evidence` first, list the defects and the cells each repair touches in a change manifest, with `authorized_structural_repairs` for a compressed page, duplicate IDs, missing root cells or a dangling parent, and get the user's approval of it before the first write. Decoding a compressed page is a REPAIR of its own: decode it, compare, then take a new inventory and a new manifest for the defects that remain. A file that cannot be parsed has no cell inventory: follow the `unparseable_xml` entry in `references/change-manifest.md` of `diagram-validation-and-evidence`, write the result to a new file only, and report that the repair was not diff-verified. Never rebuild or regenerate the diagram to repair it. A file that cannot be repaired cell by cell is reported; rebuilding it is a REBUILD that needs the user's explicit authorization.

## Workflow

1. Record the file path, a content hash and the reported problems.
2. Apply `drawio-xml-authoring` and read its `references/xml-structure.md`; make each repair with its editor, `scripts/edit_drawio.py` (`decode_page`, `set_id`, `add_root_cells`, `set_parent`), after `--dry-run` has shown the text that will change. Apply `azure-xml-authoring` and read its `references/azure-xml-checklist.md` before any low-level repair of an Azure cell. Decode a compressed diagram payload into an inline `mxGraphModel`; resolve duplicate IDs, dangling parents, edges with a missing source or target, invalid geometry and unescaped labels.
3. Assign stable, semantic IDs to cells that need new ones, keep existing unique IDs, and record an old-to-new ID map.
4. Legacy shapes (`mxgraph.azure.*`, `mxgraph.mscae.*`, `img/lib/mscae/`) are not structural defects. Report them with `azure-icons-and-visual-language`, and replace them as an UPDATE with the `update-azure-diagram` prompt.
5. False containment is not a structural defect either. Judge it by `drawio-core-generation` workflow step 4 and the scope rules in `diagram-validation-and-evidence`'s `references/provider-checks.md`, report each case, and correct it as an UPDATE with evidence. A REPAIR changes a parent only for a cell whose parent does not exist, and then to the container that its geometry and label support.
6. Do not change what the diagram means. Do not add or remove services or flows. Reconnect a broken edge only when the manifest names it and its label and geometry make the target unambiguous, and label that `inferred`. Otherwise leave the edge as it is and list it as an unresolved risk.
7. Apply `drawio-core-generation` to confirm the output contract. Run `scripts/diff_drawio.py <original> <repaired> --manifest <manifest>`: every difference must be AUTHORIZED or DEPENDENT, and an UNEXPECTED change is restored from the original and repaired again. A repair does not change how the diagram looks or its layout mode: `scripts/check_visual.py <repaired> --baseline <original>` from `drawio-visual-quality-and-preservation` must list no introduced finding. Then apply `diagram-validation-and-evidence` after the write, including its checker; findings the original had and the manifest does not cover are the baseline, reported and left. Apply `drawio-render-export-and-review` when Draw.io Desktop is detected, including the Microsoft Store build that `drawio-render-export-and-review` lists; export with `-k`, never with `--layout` or `--normalize`, and with `--embed-svg-images` for SVG, and confirm that every Azure icon drew. Run `diagram-validation-and-evidence` again after the last edit.

## Expected output

- A repaired, uncompressed `.drawio` file at the approved path.
- The approved change manifest and the semantic diff result.
- A change log: each defect, the fix, the old-to-new ID map, and the corrections left for an UPDATE.
- A completion report that follows the `azure-expert-designer-contract` instruction.
