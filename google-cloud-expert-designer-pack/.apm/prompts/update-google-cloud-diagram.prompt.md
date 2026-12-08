---
description: "Change named parts of an existing Google Cloud Draw.io diagram without regenerating the rest"
agent: google-cloud-expert-designer
---

# Update an existing Google Cloud diagram

## Inputs

The `.drawio` file; the change wanted, such as a renamed label, a corrected icon, an added or removed resource or flow, or a rerouted connector; the evidence for it, such as a requirement or a source file; cell IDs or positions that other documents reference; and where the result goes, in place or to a new file. Ask only what the file and the request cannot settle.

This is an UPDATE. Every cell the request does not name stays as it is: its ID, label, style, geometry, parent, connector endpoints and waypoints, and every page and layer. Do not rebuild the diagram, run an automatic layout over it, or pass it through an importer or converter. If the user asks for a regenerated diagram, that is a REBUILD: say what it would lose and get explicit authorization first. Never choose a REBUILD yourself to make an UPDATE easier, and never because the diagram is complex or crowded.

## Workflow

1. Apply `drawio-core-generation`, section "Changing an existing diagram". Run `diff_drawio.py --inventory` from `diagram-validation-and-evidence` on the file and keep its output: the digest, the page and cell IDs, and the baseline findings. If it reports a compressed page, duplicate IDs, missing root cells or a dangling parent, stop: that defect is repaired first with the `repair-google-cloud-drawio-xml` prompt.
2. Apply `google-cloud-architecture-design` to the change only. Decide which project, VPC network, region, subnet and zone a new or moved resource belongs to, whether it is zonal, regional or global, and with Shared VPC which project owns it. Mark each new relationship observed, inferred or designed.
3. Plan the smallest change set: the cells to change in place and which properties, the cells to add and their parents, the cells to remove, and the consequences, such as a subnet frame that must grow or an edge that must be rerouted around a new icon. Apply `google-cloud-icons-and-visual-language` for the style of an added or corrected icon only, and `google-cloud-layout-and-composition` to place new cells in free space and to name any geometry or waypoint change. Leave legacy icons, boundary styles and layout that the request did not name alone, and report them instead. The diagram keeps its layout mode: `check_visual.py --select-mode <file>` from `drawio-visual-quality-and-preservation` prints it, and a different mode is not part of an UPDATE. When the request is a visual correction, such as a stretched or legacy icon, an overlap, a font or a route, plan it as that skill describes, on the cells the finding names. Write a protocol or a port on an edge only when the request or its evidence states it.
4. Draft the change manifest as `references/change-manifest.md` in `diagram-validation-and-evidence` defines it, with `approval_status` `PROPOSED`. Show the user the cells to be added, changed and removed and the dependent changes, and wait for approval. Record the approval and the manifest digest, then run `diff_drawio.py --preflight`. Edit only when it prints PASS.
5. Apply `drawio-xml-authoring` to make the change at cell level with its editor, with the original kept: write the edits file, one edit per property of one cell, show the user `python scripts/edit_drawio.py --manifest <manifest> --edits <edits> --dry-run`, then run it without `--dry-run`. Apply `google-cloud-xml-authoring` for the Google Cloud invariants of the cells the edit adds or changes; an icon is corrected with one `set_style` that carries the whole library style `check_drawio.py --find "<product or category>"` prints. New cells get new readable IDs; no existing ID, parent, endpoint or waypoint changes unless the manifest names it.
6. The editor runs the semantic diff itself: exit 0 is written and verified, exit 1 is a result that failed and was withdrawn, with the target as it was, and exit 2 is `EDIT_NOT_APPLIED`, with nothing written. On exit 1, correct the edits file and run it again; it starts from the original each time. After a change made by hand, run `diff_drawio.py <original> <updated> --manifest <manifest>` yourself and, on FAIL, restore each unexpected cell from the original and apply the targeted correction. Stop after three failed rounds and report. Never regenerate the file to clear a failure. A change that needs more than the manifest allows needs an amended manifest and a new approval.
7. Run the `diagram-validation-and-evidence` structural checks with `check_drawio.py`. Findings in the baseline are reported, not fixed; a finding the edit introduced is fixed. When the change adds, moves, resizes or restyles a cell, also run `check_visual.py <updated> --baseline <original>`: only an introduced finding counts against the edit.
8. Apply `drawio-render-export-and-review` when Draw.io Desktop is available, including the Microsoft Store build, and review the changed area and its neighbours on the render. Then complete `diagram-validation-and-evidence`.

## Expected output

The updated file at the approved path, with the original kept; the approved change manifest; the semantic diff result with its counts and any unexpected change by page and cell ID; the baseline findings left in place; and a completion report.

Follow the `google-cloud-expert-designer-contract` instruction: report every section it lists, label evidence with its labels, and never describe an unexecuted check as passed.
