---
description: "Change named parts of an existing Azure Draw.io diagram without regenerating the rest"
agent: azure-expert-designer
---

# Update an existing Azure diagram

## Inputs

- The `.drawio` file and the change wanted: a renamed label, a corrected icon, an added or removed resource or flow, or a rerouted connector.
- The evidence for the change, such as a requirement, a source file or an audit's drift table.
- Whether other documents or tools refer to cell IDs or positions in the file.
- Where the result goes: in place, or the path for an updated copy.

This is an UPDATE. Every cell the request does not name stays as it is. Do not rebuild the diagram, run an automatic layout over it, or pass it through an importer or converter. If the user asks for a regenerated diagram, that is a REBUILD: say what it would lose and get explicit authorization first.

## Workflow

1. Apply `drawio-core-generation`, section "Changing an existing diagram". Run `scripts/diff_drawio.py --inventory` from `diagram-validation-and-evidence` on the file and keep its output: the digest, the page and cell IDs, and the baseline findings. If it reports a compressed page, duplicate IDs, missing root cells or a dangling parent, stop: that defect is repaired first with the `repair-azure-drawio-xml` prompt.
2. Apply `azure-architecture-design` to the change only. Decide which subscription, resource group, region, VNet and subnet a new or moved resource belongs to, by the scope rules in `drawio-core-generation` workflow step 4, and label each new relationship `observed`, `inferred` or `designed`.
3. Plan the smallest change set: the cells to change in place and which properties, the cells to add and their parents, the cells to remove, and the consequences, such as a subnet frame that must grow or an edge that must be rerouted around a new icon. Apply `azure-icons-and-visual-language` for the style of an added or corrected icon only, and `drawio-layout-and-composition` to place new cells in free space and to name any geometry or waypoint change. Leave legacy icons, boundary styles and layout that the request did not name alone, and report them instead.
4. Draft the change manifest as `references/change-manifest.md` in `diagram-validation-and-evidence` defines it, with `approval_status` `PROPOSED`. Show the user the cells to be added, changed and removed and the dependent changes, and wait for approval. Record the approval and the manifest digest, then run `scripts/diff_drawio.py --preflight`. Edit only when it prints PASS.
5. Apply `drawio-xml-authoring` to make the change at cell level, with the original kept. New cells get new readable IDs; no existing ID, parent, endpoint or waypoint changes unless the manifest names it.
6. Run `scripts/diff_drawio.py <original> <updated> --manifest <manifest>`. On FAIL, restore each unexpected cell from the original, apply the targeted correction and run it again, for at most three rounds. Never regenerate the file to clear a failure. A change that needs more than the manifest allows needs an amended manifest and a new approval.
7. Apply `diagram-validation-and-evidence` after the write, including its checker. Findings in the baseline are reported, not fixed; a finding the edit introduced is fixed.
8. Apply `drawio-render-export-and-review` when Draw.io Desktop is detected, including the Microsoft Store build that skill lists; export with `-k`, never with `--layout` or `--normalize`, and with `--embed-svg-images` for SVG. Review the changed area and its neighbours on the render, then run `diagram-validation-and-evidence` again after the last edit.

## Expected output

- The updated uncompressed `.drawio` file at the approved path, with the original kept.
- The approved change manifest, and the semantic diff result with its counts and any unexpected change by page and cell ID.
- The baseline findings left in place.
- A completion report that follows the `azure-expert-designer-contract` instruction.
