# Draw.io foundation: architecture decision records

**Status note, 2026-12-08.** Central ownership and synchronization of the Draw.io foundation were retired on 2026-12-08. Each of the six cloud packs now owns its copy of the five skills, and the foundation version rules in this document no longer apply. The document is kept, unchanged below this note, as the record of how the skills were designed. See [the decision log](DRAWIO_WP0_DECISION_LOG.md#pack-owned-drawio-skills-the-foundation-is-retired-2026-12-08).

These records govern how the diagram skills shared by five packs evolve. They were decided by the repository owner in the Phase 2 Work Package 0 brief on 2026-12-08, after the Phase 1 audit of the AWS and Azure Expert Designer packs at commit `bc62fd8`.

- Status of every record: Accepted
- Date: 2026-12-08
- Decider and owner: repository owner
- Related: [issue 34](https://github.com/saulpatinojr/Proj-Agent_Packs/issues/34), [foundation contract](DRAWIO_FOUNDATION_CONTRACT.md), [WP0 decision log](DRAWIO_WP0_DECISION_LOG.md)

"Phase 1" is the read-only audit of the two designer packs. "Phase 2" is the implementation that follows it, split into work packages WP0 to WP8; WP0 is this documentation.

These are decisions, not implementations. Nothing in this folder changes a skill, agent, prompt, pack manifest, script, catalog, workflow or diagram. Each record says which later work package implements it; the sequence is in the decision log.

Words used throughout:

- **Foundation skill**: one of the five skills in the contract, authored once in `shared-primitives/` and shipped as a local copy in every consuming pack.
- **Consumer**: a pack listed for a foundation skill in `shared-primitives/consumers.json`.
- **Provider skill**: a skill that belongs to one pack and carries one provider's architecture, icon or layout rules.
- **Existing diagram**: a `.drawio` file that exists before the request, whoever made it.
- **Change manifest**: the JSON authorized-change manifest of ADR-008. The record of foundation versions and checksums is called the checksum record, and a pack's `apm.yml` is called the pack manifest.

## ADR-001: Keep the monorepo

**Context.** The Phase 1 brief described two repositories. The audit found that both designer packs are folders in this one repository, with one tooling folder and one CI pipeline, beside 18 other packs.

**Options.** (1) Keep the monorepo. (2) Split the two packs into their own repositories. (3) Create a separate foundation repository that packs depend on.

**Decision.** Option 1. This repository stays the only source. No other foundation repository is created.

**Consequences.**
- Positive: one commit can change a foundation skill and every consumer together, and the existing checks keep working.
- Negative: every consumer shares one release cadence for foundation changes (see ADR-013).
- Follow-ups: none.

## ADR-002: Packs stay independent

**Context.** Each pack already carries complete local copies of the shared skills, including the validator and its data, and no pack's `apm.yml` has a `dependencies` block.

**Options.** (1) Keep full local copies in each pack. (2) Make provider packs depend on a foundation package at install or run time.

**Decision.** Option 1. Every consuming pack must install and work on its own. No pack may depend, at install or run time, on another provider pack or invoke another provider's agent.

**Consequences.**
- Positive: one pack can be installed, upgraded, removed or unavailable without breaking another.
- Negative: the same files exist in five places, so consistency has to be verified (ADR-012, ADR-013).
- Follow-ups: installation-order, upgrade and removal tests (WP2).

## ADR-003: `shared-primitives/` is the canonical authoring source

**Context.** `shared-primitives/` already holds the one editable copy of three diagram skills, and `tooling/sync_shared.py` copies them into consumers. It is a folder in this repository and is not installable.

**Options.** (1) Keep it as the authoring source. (2) Retire it and keep packs consistent with pack-to-pack contracts only.

**Decision.** Option 1. A foundation skill is edited only in `shared-primitives/`. Each consumer ships a local copy. A pack's copy is never edited by hand.

**Consequences.**
- Positive: one place to review a change; existing tooling and tests are reused.
- Negative: a pack copy that was edited by hand is a conflict that tooling must detect, not overwrite (ADR-012).
- Follow-ups: `drawio-xml-authoring` and `drawio-visual-quality-and-preservation` join `shared-primitives/` when they are built (WP5, WP6).

## ADR-004: All five consumers are in scope

**Context.** `shared-primitives/consumers.json` lists the same five packs for each shared diagram skill: `aws-cloud-architect-pack`, `aws-expert-designer-pack`, `azure-cloud-architect-pack`, `azure-expert-designer-pack` and `google-cloud-architect-pack`. A foundation change made in only two of them fails the collision and drift checks.

**Options.** (1) Treat all five as foundation consumers. (2) Limit the foundation to the two designer packs and give their skills different names.

**Decision.** Option 1. `consumers.json` is the authoritative consumer inventory. All five foundation skills go to every pack it lists for them.

**Consequences.**
- Positive: one installed copy of each foundation skill is correct for every pack on a machine.
- Negative: the three architect packs take on foundation changes, version bumps and releases that they did not ask for.
- Follow-ups: the architect packs' agents and prompts must follow the lifecycle in ADR-005 (WP3, WP7). Google Cloud has no provider layout or icon skill; the foundation minimum applies there.

## ADR-005: Diagram lifecycle

**Context.** Both designer agents classify work as "design, reconstruction, review, or export". Repair and reflow exist as prompts, and the generation skill activates on "any `.drawio` creation or substantive edit", but its workflow only chooses a generation path and writes a file. A request to change part of an existing diagram therefore has no defined update path.

**Options.** (1) Define a closed set of operations with a default for existing diagrams. (2) Keep the four task types and add preservation advice.

**Decision.** Option 1. Every diagram task is exactly one of these operations.

| Operation | Meaning | Writes the source | Needs |
|---|---|---|---|
| CREATE | Make a diagram where none exists. If the output path already holds a diagram, the task is an UPDATE or a REBUILD, never a CREATE | Yes, a new file | The request |
| UPDATE | Change named parts of an existing diagram and nothing else | Yes, targeted | An approved change manifest (ADR-008) |
| REPAIR | Fix named structural defects without changing what the diagram claims | Yes, targeted | An approved change manifest |
| REFLOW | Change layout only: geometry and routing, never meaning | Yes, bounded by the manifest | An approved change manifest |
| REVIEW | Read and report | No | Nothing |
| EXPORT | Render to an image or document format | No | Nothing |
| REBUILD | Replace an existing diagram with a regenerated one | Yes, whole file | Explicit rebuild authorization from the user |

Rules:

1. A request that names or implies an existing diagram is an UPDATE unless the user states another operation.
2. REBUILD is never chosen by inference. Words such as "regenerate", "redo" or "refresh from source" are a reason to ask, not an authorization.
3. A request that cannot be classified is clarified before anything is written.
4. An operation never turns into another one part-way. A REVIEW or EXPORT that finds a defect reports it; fixing it is a separate UPDATE, REPAIR or REFLOW.

**Consequences.**
- Positive: one rule closes four audit findings: the agents' task list has no update, the always-used generation skill runs a generate-and-write workflow on edits, the derive-from-infrastructure prompts treat regeneration as the way to update, and the render and validation skills hand every fix to the generation skill.
- Negative: users who relied on regenerate-on-request are asked one more question.
- Follow-ups: agents, the generation skill and prompts adopt the taxonomy (WP3, WP7).

## ADR-006: XML ownership

**Context.** `drawio-core-generation` ("Write the file to the output contract") and the XML authoring skills ("direct `.drawio` XML generation") both claim the write. The render and validation skills hand every fix to the generation skill, while prompts hand fixes to the XML and layout skills.

**Options.** (1) One lifecycle owner and one XML owner. (2) Let each skill write within its topic.

**Decision.** Option 1.

- `drawio-core-generation` owns the lifecycle and write orchestration. It classifies the operation, requires the manifest, decides which skill acts, and is the only skill that may route a REBUILD.
- `drawio-xml-authoring` owns low-level XML construction and targeted modification. Every change to cell XML is made under its rules, when `drawio-core-generation` routes the work to it.
- Provider architecture, icon and layout rules stay in provider skills and are never written into the shared XML skill.

No other skill writes a diagram source. Provider skills decide what should be drawn and how it should look; they do not write files.

A whole new file is written only in CREATE and in an authorized REBUILD. `drawio-core-generation` owns that write, whether it goes through `drawio-xml-authoring` for native XML or through a conversion, importer or automatic-layout tool. Either way the result must meet the file structure contract of `drawio-xml-authoring`.

**Consequences.**
- Positive: one place decides whether a file may be rewritten. The existing fix handoff to `drawio-core-generation` stays valid, because that skill then routes an UPDATE to `drawio-xml-authoring`.
- Negative: `drawio-core-generation` needs an edit path that it does not have today.
- Follow-ups: WP3 and WP5.

## ADR-007: Incremental preservation

**Context.** The audit found preservation rules only for cell IDs and meaningful containment, and only inside the repair and reflow prompts.

**Options.** (1) Preserve everything outside the authorized change. (2) Preserve IDs only and accept layout churn.

**Decision.** Option 1. In UPDATE, REPAIR and REFLOW, everything the manifest does not authorize stays as it is:

- cell IDs
- labels
- styles
- geometry
- parent relationships
- connector endpoints
- connector waypoints
- pages
- layers

A localized change never regenerates the whole diagram. Serialization changes are kept to the cells that changed. The one exception is an explicitly approved structural repair under ADR-009, such as decoding a compressed page, which rewrites that page's serialization without changing its content.

**Consequences.**
- Positive: diffs show the change that was asked for and nothing else.
- Negative: house-style rules written as "use one size throughout" must be scoped to new cells.
- Follow-ups: the preservation rules live in `drawio-visual-quality-and-preservation` (WP6) and are enforced by the semantic-diff validator (WP4).

## ADR-008: Semantic-diff validation

**Context.** `check_drawio.py` reads one file. Nothing compares an original with an updated diagram, and approval today is a yes or no on overwriting.

**Options.** (1) A read-only validator that compares original, updated and an authorized-change manifest. (2) Rely on review of the text diff.

**Decision.** Option 1.

- A JSON authorized-change manifest must exist and be approved before an existing diagram is modified.
- A read-only semantic-diff validator compares the original, the updated diagram and the manifest.
- Each detected change is classified AUTHORIZED, DEPENDENT or UNEXPECTED.
- Any UNEXPECTED change fails validation.

The manifest design is in the foundation contract.

**Consequences.**
- Positive: approval carries a scope, and the scope is checked. The validator checks the scope; it cannot verify that the approval happened, which is recorded and not proven.
- Negative: a small edit needs a small manifest; the validator's cell model must become lossless first.
- Follow-ups: WP4. No parser or validator is created in WP0.

## ADR-009: Existing defects during UPDATE

**Context.** Both agents run `check_drawio.py --strict` after every write. On an older diagram that turns every legacy, retired, superseded or recoloured icon into a blocking error for a one-cell edit, which invites a file-wide rewrite.

**Options.** (1) Baseline the defects and fail only on change for the worse. (2) Require a clean diagram before any edit. (3) Ignore existing defects.

**Decision.** Option 1. For UPDATE, REPAIR and REFLOW:

- Record the baseline findings of the original before the edit.
- Reject findings that the edit introduces.
- Reject findings that the edit makes worse: more findings of the same kind on a cell, or a finding that rises from warning to error.
- Report unchanged legacy findings; do not fail on them.
- Do not modernize icons in cells the manifest does not name.

Unsafe structural defects are the exception. If the original cannot be parsed, has duplicate cell IDs on a page, lacks root cells `0` and `1`, has a cell whose parent does not exist, or has a compressed page, reliable targeted editing is not possible. Those defects are resolved first, as a separate approved REPAIR. Its change manifest lists structural repairs by defect, in the form the foundation contract defines, and authorizes nothing else.

**Consequences.**
- Positive: a small edit stays small on an old diagram.
- Negative: the checker needs a baseline-aware mode.
- Follow-ups: WP3 for the rule, WP4 for the comparison.

## ADR-010: Provider visual identity

**Context.** The two designer packs differ where the providers differ: AWS icons are stencils whose colours are part of the icon, with library group styles for boundaries; Azure icons are images with palette proportions, in plain containers with scope icons. Their house styles also differ in icon box, type scale, badge colour and edge-label policy.

**Options.** (1) Foundation sets a minimum; provider identity stays with the provider. (2) One generic visual style for all providers.

**Decision.** Option 1. The following stay provider-specific:

- official iconography
- icon proportions
- service colours
- boundary conventions
- layout semantics
- architecture hierarchy

The foundation defines minimum quality requirements. It does not define a replacement visual style.

The foundation keeps what it holds today for every provider: which draw.io library is current, the icon catalog and preferences that the validator checks against, and how each provider's boundaries nest. That baseline is what makes a diagram correct for Google Cloud and in the architect packs, which have no provider icon skill. A provider icon skill adds the provider's house style on top and never contradicts the library. The new `drawio-visual-quality-and-preservation` skill selects no icons at all.

**Consequences.**
- Positive: no provider rule is flattened to make the two packs match.
- Negative: the two packs keep visible differences, by design.
- Follow-ups: the minimum is written in `drawio-visual-quality-and-preservation` (WP6).

## ADR-011: Layout modes

**Context.** Both packs carry a free-text "fidelity" field with different vocabularies, and no rule changes with it.

**Options.** (1) Three named modes with a default. (2) Keep free-text fidelity.

**Decision.** Option 1. The modes are COMPACT, STANDARD and DETAILED, defined in the foundation contract.

- STANDARD is the default for a new diagram.
- An existing diagram keeps its current presentation. Its mode changes only when the user asks for that explicitly. Moving between modes usually adds or removes content, so the request is an UPDATE with a change manifest, with a REFLOW if layout must also change, or a REBUILD with rebuild authorization. A REFLOW alone never changes mode, because REFLOW does not change content.
- A mode is defined by what the diagram shows. Spacing, icon size and type scale come from the provider layout skill.

**Consequences.**
- Positive: "how much detail" becomes a named choice with checkable content.
- Negative: provider layout skills must each state their values per mode. A pack with no provider layout skill uses the draw.io library defaults and the foundation minimum.
- Follow-ups: WP6.

## ADR-012: Safe synchronization

**Context.** `tooling/sync_shared.py` without `--check` deletes and replaces a pack's copy whenever its content differs from the canonical one. There is no dry run, backup or conflict check.

**Options.** (1) Add safeguards to synchronization. (2) Keep the unconditional overwrite and rely on git to recover.

**Decision.** Option 1. Synchronization must support:

- a dry run that reports what would change and writes nothing
- version verification
- checksum verification
- conflict detection, meaning a destination that matches neither the previous nor the new canonical version
- explicit overwrite authorization for a conflict
- drift reporting

A modified file is never overwritten silently.

**Consequences.**
- Positive: a hand edit in a pack copy is surfaced, not lost.
- Negative: synchronization needs a record of the previous canonical version (the compatibility contract).
- Follow-ups: WP2. The synchronization tooling is not changed in WP0.

## ADR-013: Installation compatibility

**Context.** Same-named skills from different packs install to the same path. Packs are released and pinned by separate tags, and the consistency checks run at one commit only. `aws-expert-designer-pack/docs/DESIGN_DECISIONS.md` records that two packs once shipped different versions under one name and the later install silently replaced the other.

**Options.** (1) Require compatible foundation versions across consumers and detect replacement. (2) Accept last-writer-wins.

**Decision.** Option 1.

- Every consumer released at a given time carries a compatible foundation version.
- Installing packs in any order must not silently replace a newer or modified foundation skill with an older one.
- The installed foundation version must be verifiable from the installed files.

What this repository can enforce is prevention at release (no consumer is released with a foundation version that conflicts with the others) and detection after install (an installed copy can be checked against its shipped checksum record). Installation itself is done by APM. Whether an older copy can be stopped from replacing a newer one at install time depends on APM behaviour that was not verified in Phase 1. Until WP2 establishes it by test, the second requirement is met by prevention at release plus detection, and is not yet shown to be met at install time.

**Consequences.**
- Positive: version skew becomes detectable before and after release.
- Negative: a foundation change is a coordinated release of all five consumers.
- Follow-ups: WP2. How APM treats a modified installed file was not verified in Phase 1 and must be established there.

## ADR-014: Validation independence

**Context.** `check_drawio.py` is read-only today, and the render skill already says "Never overwrite or modify the `.drawio` source to obtain an export". The AWS export prompt, however, lets an export lead into a layout edit.

**Options.** (1) Keep validation and rendering strictly separate from modification. (2) Let validators and exports fix what they find.

**Decision.** Option 1.

- Structural validation, semantic-diff validation and rendering review are independent of XML modification.
- A validator never repairs a source file.
- Rendering never modifies source XML. Export options that change the model before export are not used.
- A finding from any of them is reported and routed through the lifecycle in ADR-005.

**Consequences.**
- Positive: a passing check is evidence about the file the user has, not about a file the check altered.
- Negative: fixing a render defect takes a second, approved step.
- Follow-ups: WP3 and WP7 align the prompts.

## Review and supersession

Revisit a record when its context changes: APM gains per-skill versioning or ownership rules, a consumer is added to or removed from `consumers.json`, or draw.io changes its file format. A record is superseded by a new numbered record in this file that names the one it replaces; accepted records are not edited to change their meaning.
