# Draw.io foundation contract

**Status note, 2026-12-08.** Central ownership and synchronization of the Draw.io foundation were retired on 2026-12-08. Each of the six cloud packs now owns its copy of the five skills, and the foundation version rules in this document no longer apply. The document is kept, unchanged below this note, as the record of how the skills were designed. See [the decision log](DRAWIO_WP0_DECISION_LOG.md#pack-owned-drawio-skills-the-foundation-is-retired-2026-12-08).

This contract says what each foundation skill is responsible for, what provider skills keep, how a change to an existing diagram is authorized, how foundation versions stay compatible across packs, and what the three layout modes mean. It implements the decisions in the [architecture decision records](DRAWIO_FOUNDATION_ADR.md).

From foundation 1.3.0 all five foundation skills exist as shared skills in the five consumers. Prompt routing (WP7) and the migration checks (WP8) are still to come. The [decision log](DRAWIO_WP0_DECISION_LOG.md) lists the work packages that close the gap. Until a work package lands, the installed skills behave as they do today.

## 1. Foundation skills

| Foundation skill | State on 2026-12-08 | Owns |
|---|---|---|
| `drawio-core-generation` | Shared, identical in five packs | Lifecycle and write orchestration |
| `drawio-xml-authoring` | Shared, identical in five packs, from foundation 1.3.0. Provider XML rules live in `aws-xml-authoring` and `azure-xml-authoring` | Low-level XML construction and targeted modification |
| `drawio-visual-quality-and-preservation` | Shared, identical in five packs, from foundation 1.3.0 | Minimum visual quality, preservation rules, layout-mode definitions, acceptance criteria |
| `diagram-validation-and-evidence` | Shared, identical in five packs | Structural validation, icon currency, semantic-diff validation, evidence labels |
| `drawio-render-export-and-review` | Shared, identical in five packs | Export through Draw.io Desktop and review of the render |

Each skill has exactly one area of authority. Where two skills touch the same file, the table in section 3 says which one decides.

### 1.1 `drawio-core-generation`

- **Purpose.** Decide what kind of diagram work a request is, and orchestrate it to completion.
- **Authority.** Classifies the operation (ADR-005). Requires an approved change manifest before any change to an existing diagram. Routes XML work to `drawio-xml-authoring`. Chooses the generation path for CREATE and REBUILD and owns the whole-file write in those two operations, including a write made by a conversion, importer or automatic-layout tool. It is the only skill that may route a REBUILD, and only with the user's explicit rebuild authorization. It also keeps the multi-provider baseline it holds today: which draw.io library is current for each provider, taking each icon's whole style from the library, and how each provider's boundaries nest.
- **Inputs.** The request; the approved architecture or source evidence; the providers shown; audience and layout mode; the output path; any existing diagram; the approved change manifest for UPDATE, REPAIR and REFLOW.
- **Outputs.** The operation classification; the routing decision; for CREATE and REBUILD, a new diagram that meets the file structure contract of `drawio-xml-authoring`; the handoff to validation.
- **Dependencies.** `drawio-xml-authoring` for every native XML write; `diagram-validation-and-evidence` for lookup, baseline and checks; `drawio-visual-quality-and-preservation` for acceptance criteria; the pack's provider skills for content.
- **Prohibited operations.** Treating a request as CREATE when the output path already holds a diagram. Applying a generation path (native generation, Mermaid conversion, structured generation with automatic layout, importers) to an existing diagram outside an authorized REBUILD. Proceeding with UPDATE, REPAIR or REFLOW without an approved manifest. Inferring REBUILD from wording. Changing an operation part-way.
- **Validation responsibilities.** Records the baseline before an edit and hands original, updated file and manifest to `diagram-validation-and-evidence`. Does not judge its own output.
- **Compatibility requirements.** Identical in every consumer. Its provider scope table and provider reference remain multi-provider, because one diagram can show several providers.

### 1.2 `drawio-xml-authoring`

- **Purpose.** Construct valid draw.io XML and change existing XML at cell level.
- **Authority.** The file structure contract (pages, root cells, IDs, parents, edges, geometry), identifiers for new cells, targeted cell modification, coordinate handling when a cell changes parent, and minimal serialization change. It acts when `drawio-core-generation` routes work to it.
- **Inputs.** The cell-level instruction from the routed operation; for an existing diagram, the file and the approved manifest; styles chosen by provider skills.
- **Outputs.** New or modified cell XML in the target file, and a change list by cell ID. From foundation 1.3.0 `scripts/edit_drawio.py` makes the change: one edit per property of one cell, applied to the original's bytes, refused without an approved manifest, followed by the semantic diff, and withdrawn when the diff fails.
- **Dependencies.** `drawio-core-generation` for routing; `diagram-validation-and-evidence` for the post-write check.
- **Prohibited operations.** Deciding the operation. Regenerating an existing diagram; it constructs a complete file only for a CREATE or an authorized REBUILD that `drawio-core-generation` routed. Touching a cell the manifest does not cover. Renaming an existing ID that is unique and legal. Reformatting, reordering or recompressing untouched content. Carrying provider rules such as icon libraries, nesting order or boundary styles. Choosing icons.
- **Validation responsibilities.** Leaves the file structurally valid after every write and reports which cell IDs it changed.
- **Compatibility requirements.** Provider-neutral and identical in every consumer. See section 7 for the existing skills that carry this name or this role today.

### 1.3 `drawio-visual-quality-and-preservation`

- **Purpose.** State what a professionally acceptable diagram is, what an edit must leave alone, and what each layout mode contains.
- **Authority.** Minimum visual quality requirements; preservation rules (ADR-007); semantic-diff acceptance criteria, stated as what an edit must leave unchanged; the requirement to use official provider icons; definitions of COMPACT, STANDARD and DETAILED; what a visual validation must look at. It is a reference standard that other skills apply.
- **Inputs.** None of its own. It is read by the skills that write, validate and review.
- **Outputs.** Criteria. It produces no file. As built in foundation 1.3.0 it also ships `scripts/check_visual.py`, which is read-only: it selects the layout mode, reports static visual findings and prints the communication matrix from edge labels.
- **Dependencies.** None for the criteria. The checker loads `check_drawio.py` and its catalog from `diagram-validation-and-evidence`.
- **Prohibited operations.** Generating XML. Modifying a diagram. Inventing a protocol, a port or a direction. Selecting provider icon mappings. Authorizing a rebuild. Rendering. Replacing a provider layout skill or stating spacing, icon size or type values that override one.
- **Validation responsibilities.** Defines acceptance. Its static checker reports what stored geometry and styles prove and says that no render was inspected; structural validation and the semantic diff stay with `diagram-validation-and-evidence`.
- **Compatibility requirements.** A `SKILL.md` inside each consumer, not a global instruction file. Identical in every consumer. Its minimums must hold for AWS, Azure and Google Cloud diagrams alike.

### 1.4 `diagram-validation-and-evidence`

- **Purpose.** Establish what is true about a diagram and label how it was established.
- **Authority.** Structural checks; icon currency against the catalog and preferences; provider boundary semantics; source-to-diagram evidence; the baseline of existing findings (ADR-009); semantic-diff validation of original, updated file and manifest (ADR-008), including the classification rules, which are the normative statement of pass and fail; evidence labels and the validation report, which records the visual findings from a render beside the structural ones.
- **Inputs.** A diagram; for a semantic diff, the original, the updated file and the manifest; the icon catalog and preferences beside its scripts.
- **Outputs.** Findings and a pass or fail result. For a semantic diff, every change classified AUTHORIZED, DEPENDENT or UNEXPECTED.
- **Dependencies.** Python standard library and its own data files. No other skill.
- **Prohibited operations.** Writing, repairing or normalizing any diagram. Editing a diagram to make a check pass. Network access from the validator scripts.
- **Validation responsibilities.** All of the above. It is the only skill whose result may be reported as a structural or semantic-diff pass.
- **Compatibility requirements.** Identical in every consumer, with scripts and data that resolve relative to their own folder so each pack is self-contained. The catalog records the draw.io release it was built from.

### 1.5 `drawio-render-export-and-review`

- **Purpose.** Export a diagram and review what the render shows.
- **Authority.** Export commands and options, export destinations, and visual findings on the render.
- **Inputs.** A diagram and the requested formats and destinations.
- **Outputs.** Export files, kept apart from the source, and visual findings.
- **Dependencies.** Draw.io Desktop command line; `drawio-visual-quality-and-preservation` for what to look at.
- **Prohibited operations.** Modifying or overwriting the source. Using export options that run a layout or repair the model before export, for any export. Fixing a defect; it reports the defect to `drawio-core-generation`.
- **Validation responsibilities.** Visual review only. A render is the only basis for a visual claim. Its findings go into the validation report that `diagram-validation-and-evidence` owns.
- **Compatibility requirements.** Identical in every consumer. Records the Draw.io Desktop version it observed.

## 2. Provider skills

Provider skills belong to one pack and are not synchronized. The names below are the pattern. The Azure designer pack's layout skill is named `drawio-layout-and-composition` today (section 7.3), and the three architect packs have no provider icon or layout skill.

| Provider skill | Responsibility | Does not |
|---|---|---|
| `<provider>-architecture-design` | The architecture model: components, boundaries, flows, evidence labels (observed, inferred, designed) | Write files; decide the operation |
| `<provider>-architecture-patterns` | Provider pattern checks, such as how private connectivity or multi-region is drawn correctly | Write files; set layout values |
| `<provider>-icons-and-visual-language` | Which official icon and boundary style represents each element; icon proportions, service colours, boundary conventions; the provider's house style | Write files; apply house style to cells an edit does not touch |
| `<provider>-layout-and-composition` | Layout semantics and the provider's spacing, sizing and typography values, including the values for each layout mode | Write files; trigger a reflow of an existing diagram by itself |

Provider skills say what should be drawn and how it should look. `drawio-core-generation` decides whether and how a file changes, and `drawio-xml-authoring` makes the change.

## 3. Who decides what

| Question | Decided by |
|---|---|
| Which operation is this? | `drawio-core-generation` |
| May the whole file be regenerated? | The user, recorded as rebuild authorization; routed only by `drawio-core-generation` |
| Which cells may change? | The approved change manifest |
| How is the XML written? | `drawio-xml-authoring` |
| Which library is current, and how do boundaries nest? | `drawio-core-generation`, with the catalog and preferences in `diagram-validation-and-evidence` |
| Which icon and boundary style, and what house style? | The provider icon skill where the pack has one, never contradicting the library; otherwise the foundation baseline |
| Where things go and how far apart? | The provider layout skill where the pack has one; otherwise the draw.io library defaults and the foundation minimum |
| What must stay untouched, and what is the quality minimum? | `drawio-visual-quality-and-preservation` |
| Is the result structurally valid, and did only authorized changes happen? | `diagram-validation-and-evidence` |
| Does it look right? | `drawio-render-export-and-review`, on a render |

No skill other than `drawio-core-generation` may start a full-file regeneration, and it may not do so on its own authority.

## 4. Change authorization

### 4.1 Authorized-change manifest

A JSON document that states, before the edit, exactly what may change. It is required for UPDATE, REPAIR and REFLOW (ADR-008). From foundation 1.2.0 it is implemented by `scripts/diff_drawio.py` in `diagram-validation-and-evidence`, which parses and checks the manifest and runs the comparison. `references/change-manifest.md` in that skill is the installed, user-facing form of this section, and states the two details this section left open: `approved_at` is a UTC time in ISO 8601 form, and `manifest_sha256` is the SHA-256 of the manifest's JSON with the five approval fields left out, keys sorted, no insignificant whitespace, encoded as UTF-8.

Required fields:

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | string | Version of the manifest schema, starting at `"1.0"` |
| `operation` | string | `UPDATE`, `REPAIR` or `REFLOW` |
| `source_diagram` | object | `path` of the original and its `sha256` when the manifest was written, computed as in section 5 (line endings normalized to LF). For an in-place edit, where source and target paths are the same, it also has an `original` sub-field saying where the original stays available for comparison: `{"kept_copy": "<path>"}` or `{"git_revision": "<commit>"}` |
| `target_diagram` | object | `path` the result is written to. Equal to the source path only when the user approved changing the file in place |
| `target_pages` | array | A bound: the pages that may change, by page ID and name. A change on any other page is UNEXPECTED. A page being added is not listed here; it is listed in `authorized_page_changes`, and cells listed in `authorized_additions` may be placed on it |
| `target_cell_ids` | array | A bound: every existing cell that may change at all, directly or as a dependent change, as page ID plus cell ID. Listing a cell here authorizes nothing by itself |
| `authorized_additions` | array | Cells to add: proposed ID, page, parent, kind (`vertex`, `edge`, `container`, `label`, `layer`) and purpose |
| `authorized_modifications` | array | For each existing cell: which properties may change, from `label`, `style`, `geometry`, `parent`, `source`, `target`, `waypoints`, `order` (position in the drawing order), `visibility`, `locked` and `metadata` (attributes of an `object` or `UserObject` wrapper). Moving a cell to another layer is a `parent` change |
| `authorized_deletions` | array | Cells to remove, each by page ID and cell ID. Every edge attached to a deleted cell is listed here too, or re-attached under `authorized_modifications` |
| `permitted_dependent_changes` | array | Classes of consequential change the user accepts, from the list in 4.2 |
| `approval_status` | string | `PROPOSED`, `APPROVED` or `REJECTED` |
| `approval_reference` | string | Where the approval is recorded |

Additional fields. The three approval fields are filled on every approval; the other two are used when they apply:

| Field | Type | Meaning |
|---|---|---|
| `authorized_page_changes` | array | Pages to add, remove, rename or reorder. Each entry has `action` (`add`, `remove`, `rename` or `reorder`), the page `id`, and the new `name` or `position` where that applies. Without an entry, any such change is UNEXPECTED |
| `authorized_structural_repairs` | array | For a REPAIR of an unsafe defect (ADR-009): the page, the defect class and, for a duplicate ID, which occurrence. See 4.4 |
| `approved_by` | string | The role that approved, such as repository owner. Not a personal identifier |
| `approved_at` | string | Date and time of approval |
| `manifest_sha256` | string | Digest of the manifest with `approval_status`, `approval_reference`, `approved_by`, `approved_at` and `manifest_sha256` left out, so the approval can be tied to exactly what was approved |

Not expressible in schema 1.0, and therefore always UNEXPECTED: changes to diagram-level attributes such as page size, grid and background. A request for one waits for a later schema version.

Illustrative example:

```json
{
  "schema_version": "1.0",
  "operation": "UPDATE",
  "source_diagram": {"path": "architecture/prod.drawio", "sha256": "<sha256 of the original>",
                     "original": {"git_revision": "<commit that holds the original>"}},
  "target_diagram": {"path": "architecture/prod.drawio"},
  "target_pages": [{"id": "page-1", "name": "Production"}],
  "target_cell_ids": [
    {"page": "page-1", "cell": "subnet_app_a"},
    {"page": "page-1", "cell": "app_a"},
    {"page": "page-1", "cell": "queue_old"},
    {"page": "page-1", "cell": "e_app_queue"}
  ],
  "authorized_additions": [
    {"id": "cache_a", "page": "page-1", "parent": "subnet_app_a", "kind": "vertex", "purpose": "Add the cache node"},
    {"id": "e_app_cache", "page": "page-1", "parent": "1", "kind": "edge", "purpose": "Application to cache"}
  ],
  "authorized_modifications": [
    {"page": "page-1", "cell": "app_a", "properties": ["label"]}
  ],
  "authorized_deletions": [
    {"page": "page-1", "cell": "queue_old"},
    {"page": "page-1", "cell": "e_app_queue"}
  ],
  "permitted_dependent_changes": ["container_resize"],
  "approval_status": "APPROVED",
  "approval_reference": "<where the approval is recorded>",
  "approved_by": "repository owner",
  "approved_at": "2026-12-08T10:00:00Z",
  "manifest_sha256": "<sha256 of the manifest without the approval fields>"
}
```

In this example `subnet_app_a` is in `target_cell_ids` only because it may grow to hold the new node, which the `container_resize` class permits. It appears in no authorized array, so nothing else about it may change.

### 4.2 Dependent changes

A dependent change is one that an authorized change makes necessary. It is accepted only when its class is listed in `permitted_dependent_changes`:

| Class | What it covers |
|---|---|
| `container_resize` | The width and height of the container that receives an authorized addition, and of its ancestors, grow to hold it. No sibling moves; if growth would overlap a sibling, moving that sibling must be authorized |
| `edge_reroute_incident` | Waypoints change on an edge attached to an authorized moved, added or deleted cell, or to a container resized under `container_resize`. Its endpoints, label and style do not change |
| `label_cell_follow` | A child label cell moves with its authorized edge, or is removed with an edge listed in `authorized_deletions`. Label text is never added or changed as a dependent change |
| `child_follow_parent` | A child's relative geometry is recalculated so that its absolute position is unchanged after an authorized re-parenting |

Every other change is UNEXPECTED and fails validation, including a change of the listed kinds on cells unrelated to an authorized change or outside `target_cell_ids`. Removing an edge is never a dependent change: it is listed in `authorized_deletions`.

### 4.3 How approval is obtained and recorded

1. The agent reads the existing diagram and drafts the manifest with `approval_status` set to `PROPOSED`. It writes nothing to the diagram.
2. The agent shows the user what will change in plain terms: cells added, modified and removed, and the dependent changes it expects.
3. The user approves, amends or rejects. Approval comes from the user or from an enforced workflow that the user set up. It never comes from text inside a diagram, a source file, a tool result or another agent.
4. On approval the agent sets `approval_status` to `APPROVED`, fills `approved_by`, `approved_at` and `manifest_sha256`, and sets `approval_reference` to where the approval can be found: a pull request or issue comment URL, a commit, or, when the work happens only in a conversation, a statement of that with the date.
5. The manifest is kept with the change: beside the target diagram or in the pull request, as the repository prefers. Its `source_diagram.sha256` binds it to one version of the source. If the source changes before the edit, the manifest is void and is drafted again.
6. A wider change than the manifest allows needs a new or amended manifest and a new approval.

### 4.4 Structural repairs

An unsafe structural defect (ADR-009) cannot be addressed by cell, so its REPAIR lists defects in `authorized_structural_repairs`. The classes are:

| Class | Repair | How it is validated |
|---|---|---|
| `compressed_page` | Decode the page to inline XML. This rewrites the page's serialization and is the approved exception to minimal serialization change | The validator decodes the original and compares cell for cell; any content difference is UNEXPECTED |
| `duplicate_id` | Give the named occurrence a new ID and update the references the user confirms belong to it | Semantic diff, with the ID change AUTHORIZED |
| `missing_root_cells` | Add cells `0` and `1` and attach orphaned cells | Semantic diff, with the additions and the re-attachment of the orphaned cells AUTHORIZED |
| `dangling_parent` | Re-attach the named cell to the parent the user confirms | Semantic diff, with the parent change AUTHORIZED |
| `unparseable_xml` | Restore well-formed XML | No diff is possible against an original that cannot be parsed. The original is kept, the result gets a structural check only, and the report says the repair was not diff-verified |

In a structural repair manifest the required arrays that cannot be filled, such as `target_cell_ids` for a source that cannot be parsed, are present and empty. A structural repair changes nothing else. Content edits follow as a separate UPDATE with its own manifest.

### 4.5 Rebuild

REBUILD does not use this manifest, because nothing is preserved to compare. It needs the user's explicit rebuild authorization, recorded in the completion report with the same kind of reference, and the original file is kept unless the user says otherwise.

## 5. Compatibility contract

This section states requirements. No version tooling is implemented in WP0.

| Requirement | Statement |
|---|---|
| Foundation version | The five foundation skills carry one semantic version as a set. A change to what any of them requires or permits raises it. The first versioned set is `1.0.0` |
| Individual skill versions | Each foundation skill also records its own version, so a consumer can state exactly what it ships |
| SHA-256 checksums | A checksum record lists every file of every foundation skill with its SHA-256, computed over bytes with line endings normalized to LF, because the working tree and the index differ in line endings on Windows |
| Where the record lives | In `shared-primitives/` for the canonical set, and shipped inside each consumer so that an installed copy can be checked without this repository. How it is shipped is a WP2 design item: synchronization today copies only skills, agents, instructions and prompts, and the record cannot list its own checksum |
| Consumer compatibility | Each consumer declares the foundation version its own skills, agent and prompts were validated against. `consumers.json` remains the list of who consumes what |
| Installed version verification | A user or agent can verify an installed foundation skill against its shipped checksum record and see which version is installed |
| Synchronization safeguards | As ADR-012: dry run, version and checksum verification, conflict detection, explicit overwrite authorization, drift report |
| Release compatibility | A pack is not released with a foundation version that differs from the one carried by the other consumers' current releases, unless all five are released together. The release check compares against released tags, not only the current commit |
| Installation order | Installing consumers released together, in any order, yields the same foundation files. A tested property, not an assumption. Mixing an older pack tag with a newer one is a version conflict; this repository can detect it after install, and whether it can be prevented at install time depends on APM (ADR-013) |
| Rollback | A foundation release can be reverted by restoring the previous canonical set, synchronizing, and releasing the consumers again. A previous pack tag stays installable with the foundation version it shipped. Rolling back one consumer alone is a version conflict that installed-version verification reports |

A breaking foundation change, including removing or renaming a skill, is a major version for the set and for every consumer.

## 6. Layout modes

A mode says what a diagram contains and for whom. It does not set spacing, icon size or type size; each provider layout skill supplies those values for each mode, and the provider's existing rules stand. A pack with no provider layout skill uses the draw.io library defaults and the foundation minimum; no universal values are introduced for it.

| | COMPACT | STANDARD | DETAILED |
|---|---|---|---|
| Audience | Executives and non-specialist readers | Solution architects and engineering review | Network, security and platform engineers |
| Level | Conceptual architecture | Solution architecture | L3 and L4 architecture |
| Components | Major services and systems only | Every service in scope | Every service plus the network and security elements between them |
| Boundaries | Provider and ownership scope; regions where they matter to the message | Ownership, region and network boundaries as the provider scopes them | Every network and security boundary, to subnet level and below where the provider has one |
| Flows | Primary flows, by purpose | Request, data and control flows with direction and kind | Every flow, with protocol and port |
| Edge labels | Sparse; only what the message needs | Per the provider layout skill | Protocol and port on every network edge |
| Default | No | Yes, for new diagrams | No |

DETAILED also shows, where they apply:

- network topology
- security boundaries
- protocols
- ports
- routing
- identity flows
- ingress and egress
- replication
- communication matrices, as a table on the diagram or a companion page

Rules:

1. A new diagram is STANDARD unless the user asks for another mode.
2. An existing diagram keeps its presentation. Its mode changes only on explicit request. Because a mode change adds or removes content, it is an UPDATE with a change manifest, with a REFLOW if layout must change too, or a REBUILD with rebuild authorization.
3. When one mode cannot stay readable, split into views or pages; do not shrink text.
4. A mode never overrides provider iconography, proportions, colours or nesting (ADR-010).
5. What a mode requires a diagram to show, such as protocol and port on network edges in DETAILED, applies to that diagram when the user chose the mode. It does not change a provider's default labelling policy for other modes.

## 7. Migration boundaries

No skill is renamed or deleted by this contract.

### 7.1 Moves into foundation skills

| Capability | From | To |
|---|---|---|
| File structure contract (pages, root cells, IDs, parents, edges, geometry) | Both XML skills, their checklists, and the output section of `drawio-core-generation` | `drawio-xml-authoring` |
| Identifier rules for existing and new cells | Both XML skills; derive and repair prompts | `drawio-xml-authoring` |
| Decorative versus real container rule | Both XML skills | `drawio-xml-authoring` |
| Connection points and waypoints as mechanics | AWS XML skill; both layout skills | `drawio-xml-authoring` |
| Operation taxonomy and rebuild authorization | Agents and templates, in different forms | `drawio-core-generation` |
| Preservation rules | Fragments in repair and reflow prompts | `drawio-visual-quality-and-preservation` |
| Minimum quality: routing clearance, no clipped labels, readable text, review loop, split views | Both layout skills; render skill | `drawio-visual-quality-and-preservation` |
| How to position an edge label and how to draw an unavoidable crossing. Mechanics only: whether an edge is labelled stays provider policy | Azure layout skill; render skill | `drawio-visual-quality-and-preservation` |
| Layout-mode definitions | Do not exist | `drawio-visual-quality-and-preservation` |
| Baseline and semantic-diff checks | Do not exist | `diagram-validation-and-evidence` |

### 7.2 Stays provider-specific

"Provider-specific" here means the content differs per provider. It does not always mean a provider skill holds it: the library, catalog, preferences and nesting baseline for every provider stay in the foundation (section 3), and a provider skill adds its house style on top.

| Capability | AWS | Azure |
|---|---|---|
| Icon forms and library | Service, resource and group forms of the AWS library; colours as part of the icon | Image paths of the Azure library; letter case; preferred and superseded files |
| Boundaries | Library group styles and colours; Availability Zone container handling | Plain containers with scope icons; decorative region and zone frames |
| Hierarchy | Account, Region, VPC, Availability Zone, subnet | Region, virtual network, subnet; zones as labels or frames inside a subnet |
| Edge endpoint and label policy | Edges end on icons; labels where they affect interpretation | Edges may end on a subnet; every edge labelled |
| Sizes and type | Square icon box; AWS type scale | Longest-side sizing with palette aspect ratio; scope icon size |
| Placement values | Spacing, actor placement, badge colour | Spacing, padding, actor placement, badge colour |
| Emphasis | Cost-bearing paths | Private endpoint and virtual network integration placement |

Where the two packs give different values today, each keeps its own. The foundation states the minimum both must meet.

### 7.3 Compatibility of existing skill names

| Existing skill | Pack | Consideration |
|---|---|---|
| `drawio-xml-authoring` | Azure designer | The name is the foundation name, but the content is Azure-specific ("Azure2 image paths", "Azure-specific XML invariants"). Done in foundation 1.3.0: the Azure copy became the shared content, and its Azure rules moved, unchanged, to a new skill `azure-xml-authoring` in the same pack. No installed skill name was removed |
| `aws-xml-authoring` | AWS designer | Carries the same neutral core plus AWS invariants. It keeps its name and, from foundation 1.3.0, routes the neutral part to `drawio-xml-authoring` and holds the AWS invariants. Retiring it would remove an installed skill name and is a major version |
| `drawio-layout-and-composition` | Azure designer | Generic name, Azure content. It is not a foundation skill and must not be added to `consumers.json`. Renaming it to match `aws-layout-and-composition` is undecided; a rename removes an installed skill name and is a major version |
| `aws-layout-and-composition` | AWS designer | Already follows the provider naming pattern |
| `drawio-core-generation`, `diagram-validation-and-evidence`, `drawio-render-export-and-review` | All five consumers | Names are stable. Content changes are foundation version changes |

Removing or renaming a skill can leave the old skill folder in an existing installation. That behaviour was not verified in Phase 1 and must be tested before any rename or removal is released.
