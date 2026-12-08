# Completion report

Use this form at the end of every Google Cloud Expert Designer task. The section names and evidence labels come from the always-on `google-cloud-expert-designer-contract` instruction. Keep them verbatim so that reports from different tasks can be compared and checked.

Evidence labels:

- `observed`: read directly from a source file, requirement text or the user's answer, with its location.
- `inferred`: implied by the evidence but not stated by it.
- `designed`: chosen by the agent or the user to satisfy a requirement.
- `structurally-validated`: confirmed by an XML or reference check that was actually run.
- `visually-validated`: confirmed by opening or rendering the actual output and inspecting it.
- `live-verified`: confirmed against a live Google Cloud project, API or current documentation under the authority stated.
- `not-verified`: not checked. Say why.

Never describe an unexecuted check as passed. State what was not verified.

---

Pack: google-cloud-expert-designer.

Outcome: one sentence in plain words (for example, "diagram delivered", "review delivered, no files changed", or "blocked on two decisions").

## scope_and_inputs

- Operation: CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT or REBUILD.
- Task type: design from requirements, reconstruction from source, pattern model, update, review, repair, layout reflow, or export.
- Purpose and audience:
- Scope (organization, folders, projects, regions, environments, pages):
- Inputs read, with paths:
- Inputs requested but not available:
- Existing diagram affected, and the approval that covered the change (the approved change manifest, or the explicit authorization of a REBUILD):

## source_facts

One line for each fact the diagram depends on.

| Fact | Location | Label |
|---|---|---|
|  |  | observed |

## assumptions_and_design_decisions

| Item | Reason | Label |
|---|---|---|
|  |  | inferred / designed |

## output_files

| Path | Kind | New or changed | Approval |
|---|---|---|---|
|  | `.drawio` source / change manifest / companion report / export / review record | new / changed | not needed for a new file / granted by the user for this path |

Name scratch renders too, and say they are not deliverables.

## structural_checks

| Check | Method | Result | Label |
|---|---|---|---|
| XML parses; `mxfile`, `diagram`, `mxGraphModel`, `root`, cells `0` and `1` |  |  | structurally-validated / not-verified |
| Unique stable IDs; parents resolve |  |  |  |
| Edges have existing sources and targets, attached to icons or neutral shapes, not boundaries |  |  |  |
| Uncompressed payload |  |  |  |
| Icon catalog check: `check_drawio.py --strict` from `diagram-validation-and-evidence`; record the exit code, the icon counts per provider and status, and the catalog's draw.io version | command and exit code |  |  |
| Correct product for each component, and a label that names the product on every category icon (the checker cannot judge this) | manual comparison with the source or model |  | observed / not-verified |
| Icon styles copied whole from draw.io's library, with their `fillColor`; organization > folder > project and VPC network > region > subnet > zone nesting; no VPC network frame under a region frame, no subnet frame under a zone frame; nothing parented to a `container=0` cell |  |  |  |
| Static visual check: `check_visual.py`, with the layout mode and, for an edit, `--baseline`; record introduced and existing findings | command and exit code |  |  |
| Semantic diff, for an edit to an existing diagram: the result the editor printed, with the counts of AUTHORIZED, DEPENDENT and UNEXPECTED changes; or `SEMANTIC_DIFF_NOT_RUN` and the reason |  |  |  |
| Font and boundary styles |  |  |  |
| Outputs exist at the requested paths |  |  |  |

A namespace check (`mxgraph.gcp3`) is not an icon check: the checker compares each shape name with its catalog, and a name that is not in the catalog is not a current icon.

## visual_checks

- Renderer, path and version (installer, per-user install, PATH or Microsoft Store build), or the locations checked and the reason it was unavailable:
- Output inspected and the size it was reviewed at:
- Defects found and fixed:
- Label: `visually-validated` only after the actual output was opened or rendered and inspected. Otherwise `not-verified`.

## live_or_external_checks

- Google Cloud project, `gcloud`, API, Cloud Asset Inventory or documentation checks, and the authority that covered them:
- Label: `live-verified` or `not-verified`.

## unresolved_risks

- What the diagram might still misrepresent, and the evidence that would settle it.

## next_safe_action

- The single next step that needs no new authority, or the exact decision the user must make: the action, the target and the effect.
