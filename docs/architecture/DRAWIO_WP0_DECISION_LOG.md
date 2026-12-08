# Draw.io foundation: Work Package 0 decision log

Work Package 0 (WP0) records the architecture decisions and the foundation contract that later work packages implement. It changes documentation only.

- Date: 2026-12-08
- Decisions: [architecture decision records](DRAWIO_FOUNDATION_ADR.md)
- Contract: [foundation contract](DRAWIO_FOUNDATION_CONTRACT.md)
- Tracking issue: [issue 34](https://github.com/saulpatinojr/Proj-Agent_Packs/issues/34)

## Sources

- The WP0 brief from the repository owner, which states all fourteen decisions.
- The Phase 1 audit of the AWS and Azure Expert Designer packs, completed 2026-12-08 at commit `bc62fd85fc69b53d6b35f33ab38870584c34e8de`. The audit was published as a private report and is not a file in this repository. Its findings are restated here and in the two companion documents wherever a decision rests on one.
- The repository at the same commit.

## Baseline verification

Checked on 2026-12-08 before any file was written.

| Item | Phase 1 baseline | At WP0 start |
|---|---|---|
| Repository root | `Proj-Agent_Packs` | Same |
| Branch | `main` | Same |
| Commit | `bc62fd8` | Same |
| Working tree | Clean | Clean |
| `shared-primitives/` | Present, canonical for three diagram skills | Same |
| Consumers of each shared diagram skill | Five packs | Same five, read from `consumers.json` |
| Foundation skills present | `drawio-core-generation`, `diagram-validation-and-evidence`, `drawio-render-export-and-review` | Same |
| Designer pack versions | 1.5.0 | Same |

No difference from the Phase 1 baseline.

Documentation conventions found: each pack keeps a prose `docs/DESIGN_DECISIONS.md` for that pack; `cloud-documentation-archivist-pack/templates/adr.md` gives a record layout of status, date, deciders, context, options, decision, consequences and review. The repository had no root-level `docs/` folder and no cross-pack decision record. These decisions span five packs, so they are recorded once at the root under `docs/architecture/`, using that record layout. Tooling treats a folder as a pack only when it has an `apm.yml`, so this folder is outside pack validation, synchronization and the collision check.

## How the Phase 1 open questions were answered

| Phase 1 question | Answer | Record |
|---|---|---|
| One repository or two? | One. Keep the monorepo and `shared-primitives/` as the authoring source | ADR-001, ADR-003 |
| Which packs carry the foundation? | All five consumers in `consumers.json` | ADR-004 |
| What does "user-modified files" protect? | Both pack copies during synchronization and installed copies during installation | ADR-012, ADR-013 |
| Where do provider XML invariants go? | Outside the shared XML skill, in provider skills. Which provider skill, and the fate of `aws-xml-authoring`, are still open | ADR-006; open question 1 |
| Who writes the change manifest, and in what format? | JSON. The agent drafts it; the user approves before any edit | ADR-008; contract section 4 |
| How are existing defects treated in UPDATE? | Baseline them; fail only on new or worse; unsafe structural defects are repaired first | ADR-009 |
| Should house style be unified? | No. Provider identity stays; the foundation sets a minimum | ADR-010 |

## Implementation sequence after WP0

Each work package is a separate change with its own review. A package does not start until the packages it is blocked by are merged.

| Package | Content | Blocked by | Blocks |
|---|---|---|---|
| WP1 | Icon catalog refresh: rebuild the catalog at the current draw.io release, re-verify the vendor facts and icon preferences, synchronize to all five consumers. Closes issue 34 | Nothing | WP4 fixtures; the first checksum record in WP2 is taken after it merges |
| WP2 | Foundation version contract and safe synchronization: foundation and per-skill versions, shipped checksum record, dry run and conflict detection in synchronization, release check against released tags, installation-order, upgrade and removal tests | WP0 | WP4, WP5, WP6, and any change that adds, renames or removes a foundation skill |
| WP3 | Operation lifecycle: the seven operations, the change-manifest requirement and rebuild authorization in `drawio-core-generation`, in all five consumers' agents, and in each pack's `*-contract` instruction file; fix handoffs; baseline-aware checking rule. WP3 does not name `drawio-xml-authoring` or `drawio-visual-quality-and-preservation` in the shared skill, because they do not exist in every consumer yet; until WP5, a targeted edit is made under the same preservation rules by the generation skill with the pack's existing XML guidance, which in the three architect packs is only the generation skill's own output contract | WP0 | WP4, WP5, WP6, WP7 |
| WP4 | Semantic-diff implementation: lossless cell model, manifest schema and parser, read-only diff validator, fixture pairs for pages, layers, wrappers and waypoints | WP1, WP2, WP3 | WP7; enforcement of ADR-007 and ADR-009 |
| WP5 | XML authoring consolidation: `drawio-xml-authoring` as a foundation skill in all five consumers, with provider invariants given a provider home; the generation skill then routes to it by name | WP2, WP3, open question 1 | WP6, WP7 |
| WP6 | Shared visual-quality skill and layout modes: `drawio-visual-quality-and-preservation` in every consumer; provider layout skills state their values per mode | WP2, WP3, WP5 | WP7 |
| WP7 | Prompt routing: an update prompt per pack that requires a manifest, bounded repair, local layout correction separate from reflow, page-change approval, export that never edits | WP3, WP4, WP5, WP6 | WP8 |
| WP8 | Regression testing and release preparation: shared containment checks, negative tests in both designer packs, supported Python versions run, regenerated validation reports and pack documents, version bumps and root manifest | All | Release, which needs the owner's tags |

Blocking dependencies in one line each:

- Nothing that adds, renames or removes a same-named skill may merge before WP2, or version skew can be introduced silently.
- No skill content moves before WP3, or the new foundation inherits generate-on-edit.
- WP1 comes before fixtures and checksums are frozen, or they are frozen against an outdated catalog.
- WP5 cannot finish until open question 1 is decided.

WP1, WP2 and WP3 can be developed in parallel. WP2 takes its first checksum record after WP1 merges.

WP1 and WP3 change foundation content before the WP2 safeguards exist. Until WP2 merges, the existing steps in `shared-primitives/README.md` apply without exception: synchronize to every listed consumer and bump every changed pack in one pull request. This log adds one rule that the README does not state: the five consumers are then released together, so no two released consumers carry different content under one skill name.

## Open questions

1. **Provider home for XML invariants, and `aws-xml-authoring`.** Decided on 2026-12-08, see "Status after WP5 and WP6". The target architecture has no provider XML skill. Either `aws-xml-authoring` stays as a thin AWS skill, or its AWS rules move into the AWS icon and layout skills and it is retired. The same choice applies to the Azure rules now inside the Azure pack's `drawio-xml-authoring`. Retirement removes an installed skill name. Needed before WP5.
2. **`drawio-layout-and-composition` in the Azure designer pack.** Keep the name, or rename it to `azure-layout-and-composition` to match the AWS pack. A rename removes an installed skill name. Needed before WP6.
3. **Lifecycle in the three architect packs.** ADR-004 gives them the foundation. Their agents and prompts were not audited in Phase 1. WP3 needs a short audit of those three packs before it changes them.
4. **APM behaviour.** How APM orders installs, treats a modified installed file, and cleans up a removed skill was not verified. WP2 must establish it by test before ADR-013 can be called met.
5. **Approval reference outside a pull request.** The contract accepts a dated statement when work happens only in a conversation. The owner may want a stricter form.
6. **Where a manifest is kept.** Beside the diagram or in the pull request. A repository-level convention would help WP4 and WP7.
7. **Supported Python versions.** Decided by the repository owner on 2026-12-08: Python 3.14 is the minimum supported version for the Draw.io tooling, and compatibility with 3.9 or 3.12 is not required. What remains open is where it takes effect:
   - The validation skill stated "Python 3.9 or later". WP1 changed it to "Python 3.14 or later" in all five consumers together, with `diagram-validation-and-evidence` raised to 1.1.0 and the foundation to 1.1.1.
   - `watch-diagram-sources.yml`, the Draw.io-only workflow, runs Python 3.14. `validate.yml`, `release.yml` and `generate.yml` serve every pack and still run 3.12, so the Draw.io tests in CI run on 3.12 until the owner decides to move those shared workflows. Until then the Draw.io tooling must not use syntax or library features newer than 3.12, or CI fails.

## Design items carried to WP4

- Which properties each operation may authorize. REFLOW never changes meaning (ADR-005), so the manifest schema should reject a REFLOW manifest that lists `label` or `style`. Schema 1.0 as written does not state this per operation.

## WP0 validation

Recorded after the documents were written. An independent read-only review then checked the three documents against the WP0 brief and the repository; its findings were applied before this log was finalized. The same reviewer then re-read the corrected documents, found the five High findings resolved, and raised eleven smaller points; ten were corrected in the text and one is carried to WP4 above.

| Check | Result |
|---|---|
| Every decision ADR-001 to ADR-014 is recorded | Yes, in one file |
| Every foundation skill has one owner area | Yes, contract section 1 and section 3 |
| Provider responsibilities are preserved | Yes, contract sections 2 and 7.2; ADR-010 |
| Only one skill can route a full-file regeneration, and not on its own authority | Yes, ADR-005, ADR-006, contract section 3 |
| No operational file was modified | Confirmed from `git status`: only `docs/architecture/` is new |
| No duplicate architecture document | Confirmed: no cross-pack decision record existed; pack `DESIGN_DECISIONS.md` files are unchanged |
| Decisions align with the Phase 1 audit | Yes; each record's context cites the finding it answers |
| Monorepo structure preserved | Yes; one new root folder that tooling ignores |
| Five consumers accounted for | Yes, ADR-004 |
| Later dependencies explicit | Yes, the sequence above |

## Status after WP3 and WP4 (2026-12-08)

WP1, WP2, WP3 and WP4 were carried out one after another on one local branch at the owner's direction, instead of each merging before the next began. Nothing was pushed, merged, tagged or released by this work.

Delivered, as foundation 1.2.0 (`drawio-core-generation` 1.2.0, `diagram-validation-and-evidence` 1.2.0, `drawio-render-export-and-review` unchanged at 1.0.0), synchronized to all five consumers:

- **WP3, shared part.** `drawio-core-generation` defines the seven operations, makes UPDATE the default for an existing diagram, requires an approved change manifest before the first write of an UPDATE, REPAIR or REFLOW, and requires explicit authorization for a REBUILD. It names no provider skill.
- **WP4.** `diagram-validation-and-evidence` ships `scripts/diff_drawio.py`, a read-only validator with the manifest parser, the approval gate, the AUTHORIZED, DEPENDENT and UNEXPECTED classification, and the baseline comparison of ADR-009. `references/change-manifest.md` is its installed documentation. Tests are in `tooling/tests/test_diff_drawio.py`.
- **The design item carried to WP4** is implemented: a REFLOW manifest may authorize geometry, waypoints and drawing order only, with no additions, deletions or page changes.
- **REPAIR is bounded in the validator.** A REPAIR manifest cannot add or delete cells, change pages, or authorize a change of label or style (contract section 4.4: a structural repair changes nothing else).
- **Independent review.** Two read-only reviews, of the validator and of the routing text, were made on 2026-12-08 and their findings applied. The validator review found false passes, now closed and covered by tests: content beside a page's cells, coordinates Python reads and draw.io does not, loose dependent-change classes, unchecked cells on an added page, and a baseline keyed by page name.
- **Two details the contract left open** are now stated: the `approved_at` format and how `manifest_sha256` is computed (contract section 4).

Done differently from the sequence above:

- **Agents and contract instructions.** WP3 names all five consumers. The owner's brief for this work covered the AWS and Azure Expert Designer packs, so only those two agents, their `*-contract` instructions, their prompts and their XML, layout and icon skills were changed. The three architect packs carry the new shared skills, and their agents and prompts were not changed. Open question 3 still stands: they need the short audit before they are changed.
- **Update prompts.** `update-aws-diagram` and `update-azure-diagram` were added now, with the manifest requirement in the repair and reflow prompts and the rule that an export never edits. That is part of WP7, brought forward because the brief asked for prompt routing. The rest of WP7 waits for WP5 and WP6.
- **Not done, as planned:** XML authoring consolidation (WP5), the shared visual-quality skill and layout modes (WP6). Until WP5, a targeted edit follows the pack's own XML skill where one exists.

Open question 6 (where a manifest is kept) is still open; the skills say "beside the diagram or in the pull request". Open question 5 (approval outside a pull request) is still open; the validator checks that the approval fields are present and that the digest matches, and it cannot check who approved.

## Status after WP5 and WP6 (2026-12-08)

Carried out on the same local branch, after WP3 and WP4 were committed. Nothing was pushed, merged, tagged or released by this work.

Delivered, as foundation 1.3.0 (`drawio-core-generation` 1.3.0, `diagram-validation-and-evidence` 1.3.0, `drawio-xml-authoring` 1.0.0, `drawio-visual-quality-and-preservation` 1.0.0; `drawio-render-export-and-review` unchanged at 1.0.0), synchronized to all five consumers:

- **WP5.** `drawio-xml-authoring` is a foundation skill. It ships `scripts/edit_drawio.py`, which changes an existing diagram one property of one cell at a time on the original's bytes, so that everything an edit does not name is byte-identical. It refuses to write without an approved manifest, runs the semantic diff after writing, withdraws a result that fails, and refuses to replace a file that was changed outside the manifest. Its operations cover labels, styles, geometry, parents, edge ends, waypoints, visibility, drawing order, added and deleted cells, pages, and the four structural repairs. Tests are in `tooling/tests/test_edit_drawio.py`.
- **WP6.** `drawio-visual-quality-and-preservation` is a foundation skill. It defines COMPACT, STANDARD and DETAILED, how a mode is chosen and that an existing diagram keeps its mode, the static visual rules, how each finding is corrected as a targeted edit, and the communication matrix. Tests are in `tooling/tests/test_check_visual.py`.
- **Routing.** `drawio-core-generation` names both skills. The AWS and Azure layout skills state their values per mode.

Decisions taken, each of which the owner can reverse before merge:

- **Open question 1 is decided as the contract's section 7.3 required.** The Azure designer pack's `drawio-xml-authoring` became the shared skill. Its Azure rules moved, unchanged, to a new skill `azure-xml-authoring` in that pack, with the checklist as `references/azure-xml-checklist.md`. `aws-xml-authoring` stays as the AWS provider XML skill and routes the neutral part to the shared skill. No installed skill was renamed or deleted, so no major version was needed.
- **The visual-quality skill ships a checker.** The contract described it as criteria only. Layout-mode selection and the communication matrix had to be testable and repeatable, so the skill carries `scripts/check_visual.py`. It is read-only, it reports that no render was inspected, and it does not take over structural validation or the semantic diff. Contract section 1.3 now says so.
- **Protocols and ports.** The matrix reads them only from edge labels. Where a label does not state one, the value is `not stated`. Nothing is derived from the services at either end.
- **Open question 2 is unchanged.** `drawio-layout-and-composition` in the Azure designer pack keeps its name.

- **The semantic diff also guards the text.** Tests written for the designer packs showed that a file parsed and written out again, with every cell and property kept, passed the diff. From `diagram-validation-and-evidence` 1.3.0 a cell whose meaning did not change must keep its text, and so must the text around the cells unless a page changed; anything else is listed as `REWRITTEN` and fails. `--meaning-only` is the stated exception for a file the user saved from draw.io.
- **Independent review.** A read-only review of the editor and the visual checker, made on 2026-12-08 without sight of the author's conclusions, returned thirteen findings and asked for changes. Those acted on, each with a test: an existing target or an in-place file that is not a result of the same manifest is never replaced; a failure after writing withdraws the result; a wrongly shaped edit is refused, not a crash; an added cell cannot carry a second cell; numbers that are not ports (durations, ratios, CIDR prefixes, protocol versions) are no longer reported as ports; a check against a baseline uses the original's mode; an option of another action is refused. A run is capped at 500 edits and a 64 MB file; the editor's repeated scans were not optimised. Protocol recognition was widened but is still a fixed list: an unrecognised wording reads `not stated`, with the label shown beside it.

Not done:

- WP7 beyond the update prompts already added, and WP8.
- A second independent read-only review, of those fixes, found that an approved delete, add-before or move-before was withdrawn as rewritten when a blank line or unusual whitespace stood in front of the neighbouring cell, and that times, ratios, HTTP status codes and some protocol versions were read as ports. Both were corrected with tests: the editor now removes and inserts a cell together with the whitespace in front of it. The corrections to that second review were tested and not reviewed a third time.
- Left as stated limits from the second review: a count or year written straight after a protocol name is read as a port; text outside the cells is compared with its whitespace removed, and not at all when a page-level change was made; a target that is a byte copy of the original counts as replaceable; a stale `kept_copy` is found only after the write, where the result is withdrawn.
- Open question 3: the three architect packs list and route the new skills, but their agents and prompts were not audited beyond that.
- Open question 4: APM install order and cleanup of a removed skill were not tested. An install of each designer pack into an empty project was tested; see the report of this work.
- No render was made of any diagram, and the pipeline on GitHub was not run.

## Status after WP7 and WP8 (2026-12-08)

Carried out on the same local branch. Nothing was pushed, merged, tagged or released by this work. The foundation stays at 1.3.0, which has not been released.

Corrected, each with a regression test:

- **Ports.** After a protocol name or the word port, a number is reported only when it ends its phrase. A number followed by any other word is `not stated`, and a list or range is read whole or not at all. Lists and ranges of protocol versions and of HTTP status codes, product years, numbers with a thousands separator, a count before the word ports, and numbered steps are not ports. Each label cell of an edge is read on its own. This is stricter than the rule delivered with WP6: labels such as `TCP 1433 MS SQL` and `HTTPS 443 via the gateway`, which the first rule read, now read `not stated`, and six expectations in `tooling/tests/test_check_visual.py` were changed to say so. The communication-matrix reference tells authors to write the port last in its phrase.
- **Page-level text.** The semantic diff compares the text around the cells page by page whether or not a page change is authorized. An authorized page change excuses only the opening tags of that page's `diagram` and `mxGraphModel` elements. A `diagram` element nested inside a cell no longer shifts the page count.
- **Stale files.** The editor checks the diagram, the target and the kept copy before anything is written and again immediately before the write, and in place it replaces only the bytes it checked.
- **Whitespace.** A cell is removed and inserted together with the whitespace in front of it.

Routing: the AWS and Azure designer agents name the seven operations (CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT, REBUILD) and the skills each one uses; REVIEW and EXPORT are read-only, and REBUILD needs explicit authorization and is never chosen to make an UPDATE, REPAIR or REFLOW easier. Each pack has `tests/test_operation_routing.py`. No prompt or skill was added.

Rendering: Draw.io Desktop 32.8.0 was already installed on the workstation used. Each designer pack was installed with APM into an empty project, and its installed scripts carried an UPDATE and a REFLOW through the editor, the semantic diff, the structural check and the visual check before the result was exported to PNG and inspected. The AWS render showed three defects the static check cannot see (two labels overlapping, an edge through a new icon, an edge along a subnet border); they were corrected as a REFLOW of four named cells and the diagram was rendered again.

Independent reviews: the corrections were reviewed read-only six times by reviewers that had not seen the author's conclusions. The first five asked for changes, which were made, each with a test; the last two findings of note were a pattern that took exponential time on a long list followed by a word, and lists of versions and status codes read as ports. The sixth verified those fixes by running them and returned READY_FOR_REVIEW with one low finding, kept as a limit below.

Stated limits:

- A number that ends its phrase directly after a protocol name is read as a port, whatever it means (`TCP 3`, `Kafka 3 TCP 9092`, `TCP 5 to port 80`). `TCP 1,433` reads as 1 and 433, and `TCP 80,110` reads `not stated`. After HTTP or HTTPS a number from 100 to 599 other than 443 is taken as a status code, and `HTTP 400-443` is read as a port range. A line break inside one label cell is read as a space. The host form reads `main.py:42` as a port.
- An added page and a page under a `compressed_page` repair have no text to compare; only the meaning of their cells is compared.
- The rendered diagrams were the packs' skeleton templates with small edits. No diagram of a real workload at DETAILED, with ports stated on every flow, was rendered.
- The pipeline on GitHub was not run. The tools were run on Python 3.14 only; the shared pipeline uses 3.12.
- Open questions 3, 4, 5 and 6 are unchanged.

## Google Cloud Expert Designer pack (2026-12-08)

Added after the WP7 and WP8 work was merged, on its own branch, `pack/google-cloud-expert-designer`.

- **A sixth consumer.** `google-cloud-expert-designer-pack` (1.0.0) is the Google Cloud counterpart of the AWS and Azure Expert Designer packs. It is listed in `shared-primitives/consumers.json` and `foundation.json` and receives complete copies of the five diagram skills through `tooling/sync_shared.py`, like the other five consumers. No shared skill changed, so the foundation stays at 1.3.0. The test that pins the consumer list in `tooling/tests/test_tooling.py` names six packs.
- **Separate from the architect pack.** `google-cloud-architect-pack` was not changed. The designer does not use its skills or agents, and its skill and prompt names (`google-cloud-*`) do not collide with the architect's (`gcp-*`, `create-google-cloud-architecture-diagram`).
- **Icons.** The approved mapping mechanism is the existing catalog: draw.io's current Google Cloud library, gcp3, 19 core product and 26 category icons. Google's icon page is the authority. A community draw.io library of the same icons was inspected as a cross-check and is recorded in the pack's `compatibility/vendor-sources.yml` as not official and not vendored.
- **Proportions.** The gcp3 palette icons are not all square, and the visual check reports a non-square icon forced to 48 by 48 as stretched. The pack's house size is the palette size scaled to 48 px on the longer side.
- **Boundaries.** gcp3 has no boundary shapes. The pack defines house styles for organization, folder, project, VPC network, region, subnet and zone, and nests the VPC network in its project, never in a region, and a subnet in a region, never in a zone.
- **Not done.** No diagram of a real workload at DETAILED was rendered for this pack either; that acceptance test stays deferred.

## Pack-owned Draw.io skills: the foundation is retired (2026-12-08)

Decided by the repository owner on 2026-12-08, after the Google Cloud Expert Designer pack was added. This section replaces the ownership and versioning arrangement that the sections above, the [architecture decision records](DRAWIO_FOUNDATION_ADR.md) and the [foundation contract](DRAWIO_FOUNDATION_CONTRACT.md) describe. Those texts are kept as the record of how the skills were designed. What the skills do did not change.

### Decision

Each of the six cloud packs owns its copy of the five Draw.io skills. No central copy exists, nothing synchronizes the copies, and no foundation version exists.

The reason is that each pack must stand on its own: installable, maintainable, testable, versioned and releasable without another pack or a central folder. Under the earlier arrangement a change to one skill had to be made in `shared-primitives/`, copied into every consumer by `tooling/sync_shared.py`, and released in all consumers together under a foundation version that no pack shipped.

### What moved where

- **The five skills.** `drawio-core-generation`, `drawio-xml-authoring`, `drawio-visual-quality-and-preservation`, `diagram-validation-and-evidence` and `drawio-render-export-and-review` are owned at `<pack>/.apm/skills/<skill>/` by `aws-cloud-architect-pack`, `aws-expert-designer-pack`, `azure-cloud-architect-pack`, `azure-expert-designer-pack`, `google-cloud-architect-pack` and `google-cloud-expert-designer-pack`. The packs already held complete copies, so no file was copied into a pack.
- **The central copies.** The 21 files under `shared-primitives/skills/` that made up those five skills were removed. They remain in Git history; the last commit that holds them is `a79969a`.
- **Each pack's own data.** Each pack owns its `icon_catalog.json` and `icon_preferences.json` (in `diagram-validation-and-evidence/scripts/`) and its `drawio-core-generation/references/providers.md`.
- **Changing a skill.** A change is made in the pack's copy, tested by the pack and released with the pack's own version.

### The 21 files

The SHA-256 is of the committed blob at `a79969a`, where line endings are LF. A checkout with CRLF line endings gives a different checksum for the same file. The path is relative to the skill folder. Before the removal, each central file and its six pack copies were compared as Git objects at `a79969a`; every one of the 21 was identical in all six packs.

| Skill | File | SHA-256 before removal | Identical pack copies |
|---|---|---|---|
| `drawio-core-generation` | `SKILL.md` | `1b28f872232f8c84c76438369f64aa668a966c9576d8debd9db41645826d1820` | 6 |
| `drawio-core-generation` | `references/providers.md` | `8ffcf32e0966bb84a2ccd130121c5bd793eb15fe89b429ec18aa209cd7382ea7` | 6 |
| `drawio-core-generation` | `references/upstream-routing.md` | `e519c40a26d774957e7038946aa55b27e3c8adb5e2295eea3493c828fb641aa1` | 6 |
| `drawio-xml-authoring` | `SKILL.md` | `7eabfaefa5789d4d8a27ee68e3b31738bb8235c2a483e27dc2bb4c357e681bce` | 6 |
| `drawio-xml-authoring` | `references/edit-operations.md` | `8f314f7f7ee26c013427883568f2e2f55f878607b35ba6a2e5c2643521f172de` | 6 |
| `drawio-xml-authoring` | `references/xml-structure.md` | `d5fbe8d2a8d930930b266f8c823410115bab7cefd83143a5e5f11e29c5e3e63d` | 6 |
| `drawio-xml-authoring` | `scripts/edit_drawio.py` | `3e06cadc3124f8bfa1d332723de12efbf6890ddd2cff1fd27f003304dd6311ad` | 6 |
| `drawio-visual-quality-and-preservation` | `SKILL.md` | `16e7781b70449663950cd0d71a4e588c6a382612e65d5eb8cb010b2d3c76d30f` | 6 |
| `drawio-visual-quality-and-preservation` | `references/communication-matrix.md` | `4df96df85ce564c505791c694d3228d920d99d750715bc98d8facff1c1f6236e` | 6 |
| `drawio-visual-quality-and-preservation` | `references/layout-modes.md` | `ebbfc2638983eaeaa5bfb3608d64ff4b6d9a7242308702f5f4d7bf583946977d` | 6 |
| `drawio-visual-quality-and-preservation` | `references/visual-corrections.md` | `8570dcf2d0a1bee975d68bc92821c2bd41c86483e3287d061b35017e521fedac` | 6 |
| `drawio-visual-quality-and-preservation` | `scripts/check_visual.py` | `944f84a3c284e7601e309fb29776c3895301c1a3568147d938bb6baca01b0d0c` | 6 |
| `diagram-validation-and-evidence` | `SKILL.md` | `0f16990556ec06a0b238273f70b201b2d1cf3365ec9bc0346a9f0797d30806bf` | 6 |
| `diagram-validation-and-evidence` | `references/change-manifest.md` | `cca3975b1c8ab6619351444d9746fcc6425e1e3c7b34f1073082cb9b297d37bd` | 6 |
| `diagram-validation-and-evidence` | `references/provider-checks.md` | `2a4194c340e0e22a863aceae642884608cc558c040775dd73349e1294b734cc6` | 6 |
| `diagram-validation-and-evidence` | `scripts/check_drawio.py` | `56955e28bdcad1eccb6afaed3ccdc1d0d00b29b6270a862605fe3e3e78917860` | 6 |
| `diagram-validation-and-evidence` | `scripts/diff_drawio.py` | `554efa0e24e0c3d672bb117d41309a36325ff0a41b71a011b07d44646661a800` | 6 |
| `diagram-validation-and-evidence` | `scripts/icon_catalog.json` | `e732ac4935bf23fbda5c95fd40e7a87d807c629c3bb41941a23da1c49e46bf1a` | 6 |
| `diagram-validation-and-evidence` | `scripts/icon_preferences.json` | `11cb53d803272227800691886687f08bd582b0ceb743dc47902d97afe7983611` | 6 |
| `drawio-render-export-and-review` | `SKILL.md` | `7287001c24826a9799377ee392a7b49672a4f36ff6ace58612168e096d138949` | 6 |
| `drawio-render-export-and-review` | `references/export-cli.md` | `43cbb71a9c06207e91acb713f4893b116245b4ba953a70a271ae5df6e251558c` | 6 |

The five `SKILL.md` files were changed in the packs after this comparison (see "Wording correction" below), so their checksums in the packs no longer match this table. The other 16 files were not changed.

### The other files in `shared-primitives/`

| File | Outcome |
|---|---|
| `foundation.json` | Removed. It recorded foundation 1.3.0, the version of each skill and the foundation version each consumer was validated against. It remains in Git history. |
| `diagram-facts.json` | Moved to `tooling/diagram-facts.json`. |
| `consumers.json` | Kept. It now lists only the Python and TypeScript set. |
| `checksums.json` | Kept. It now records only the Python and TypeScript set. |
| `README.md` | Rewritten to describe only what the folder holds now. Its Draw.io maintenance guidance is preserved in this section. |
| The 16 files of the Python and TypeScript set | Unchanged: four skills (`agent-evaluation`, `agentic-workflow-design`, `playwright-validation`, `secure-agent-engineering`), one agent (`agent-evaluation-engineer`), one instruction (`agentic-security`) and two prompts (`evaluate-agent`, `validate-web-flow`). |

### Wording correction

One sentence in each of the five `SKILL.md` files was corrected in all six packs. It said the skill "ships unchanged in the AWS, Azure and Google Cloud architect packs and the AWS and Azure designer packs". It now names the Google Cloud designer pack too and says that each pack owns and maintains its own copy. `drawio-xml-authoring` also names `google-cloud-xml-authoring` beside `aws-xml-authoring` and `azure-xml-authoring`. The six packs carry the same corrected text.

Pack versions raised for this correction: the AWS and Azure architect and designer packs from 1.8.0 to 1.8.1, and `google-cloud-architect-pack` from 1.7.0 to 1.7.1. `google-cloud-expert-designer-pack` stays at 1.0.0, which is not yet released.

### Installing several cloud packs together

All six packs install each of these skills by name into the same folder, so a pack installed later overwrites the same-named skill of a pack installed earlier. While the copies are identical, that changes nothing.

`python tooling/check_collisions.py --strict`, which the `validate` workflow runs, reports same-named primitives with identical content as shared and same-named primitives with different content as a collision, and fails on a collision. So a pack that changes its copy of one of these skills has two ways to pass: carry the same change in the other packs that ship the skill, or rename its skill.

A pack that renames a skill to change it alone keeps the old name as a suffix (`drawio-xml-authoring` becomes, say, `azure-drawio-xml-authoring`). The rename covers the folder, the name in its `SKILL.md`, every place the pack's agent, prompts and other skills name it, `tests/skill-coverage.yml` and the pack's own tests. `tooling/tests` and `tooling/build_icon_catalog.py` find a skill renamed that way, and tests cover it. Until a pack does that, a change to one of the five skills, or to the icon catalog, is the same change in all six packs in one pull request, made by hand: no tool copies it.

### Tooling and tests

- **`tooling/sync_shared.py`.** It no longer copies or checks any Draw.io skill. It still synchronizes the Python and TypeScript set, and `--check` still runs in CI.
- **`tooling/build_icon_catalog.py`.** It writes or checks every pack's own catalog at `<pack>/.apm/skills/diagram-validation-and-evidence/scripts/icon_catalog.json`. `--pack <pack>`, which can be repeated, limits it to the packs named.
- **`tooling/check_vendor_facts.py`.** The facts file is `tooling/diagram-facts.json`.
- **`watch diagram sources`.** The weekly workflow checks every pack's catalog.
- **Script test suites.** `tooling/tests/test_edit_drawio.py`, `test_diff_drawio.py`, `test_check_visual.py` and the checker tests in `test_tooling.py` run against one pack's copy. The environment variable `DIAGRAM_SKILLS_PACK` names the pack; the default is `aws-expert-designer-pack`.
- **`DiagramSkillOwnershipTests` in `test_tooling.py`.** It reruns those suites for any pack whose copy differs from the default pack's, checks that every cloud pack ships every file of the five skills, and checks that no central copy and no `foundation.json` exist.

### Keeping the diagram facts current

This guidance was in `shared-primitives/README.md`. It is restated here with the paths that apply now. `<pack>` is any of the six cloud packs.

- `<pack>/.apm/skills/diagram-validation-and-evidence/scripts/icon_catalog.json` is generated by `python tooling/build_icon_catalog.py --tag <draw.io tag>` from draw.io's public source. Without `--pack` the tool writes every pack's catalog, which keeps the copies identical; with `--pack <pack>` it writes only the packs named, and the collision rule above then applies. The catalog records every AWS, Azure and Google Cloud palette entry: palette title, form, default size and full style, so the checker can catch icons that draw incompletely or recoloured, and `check_drawio.py --find "<product>"` can print the style to copy. Do not edit it by hand. The catalogs in the six packs were built from draw.io 32.8.2 and were not rebuilt by this change.
- A few draw.io palette entries cannot be taken as they are. Four Azure palette paths differ in letter case from their file and draw a broken image; the catalog records the file's spelling. Where draw.io offers one Azure product under several paths, or Microsoft publishes the icon outside the Azure set (Microsoft Entra ID), `<pack>/.apm/skills/diagram-validation-and-evidence/scripts/icon_preferences.json` names the file to use, the superseded paths, and the reason, render evidence, sources and verification date of each choice. Within a pack it is the one place these choices live, maintained by hand because they are verified facts, not draw.io data: `check_drawio.py --find` ranks and marks entries from it, the checker reports a superseded file (an error with `--strict`), and the pack's `drawio-core-generation/references/providers.md` points to it. Re-check it whenever the catalog or a Microsoft icon set changes; `build_icon_catalog.py --check` reports any path it names that a new draw.io release no longer offers.
- `tooling/diagram-facts.json` ties each provider's current icon release, and the facts `providers.md` states about it, to a marker on its official page. Run `python tooling/check_vendor_facts.py --facts tooling/diagram-facts.json` after changing either.
- The weekly `watch diagram sources` workflow rebuilds the catalog from the newest draw.io release, compares icon lists and palette styles with each pack's committed catalog, and checks the markers. It opens one issue when anything changes, with the steps to adopt the change. `build_icon_catalog.py` exits 1 only for a real change and 2 when it could not fetch or parse draw.io's source; exit 2 fails the run without opening or commenting on the issue.
- A tooling test runs `check_drawio.py --strict` on every committed `.drawio` file, so templates, fixtures and examples cannot teach an icon that draws wrongly. It uses the checker and catalog of the pack that `DIAGRAM_SKILLS_PACK` names.

### Python version for the Draw.io scripts

Unchanged by this migration. Python 3.14 is the minimum supported version for the Draw.io scripts in each pack (`check_drawio.py`, `diff_drawio.py`, `edit_drawio.py`, `check_visual.py`), for `tooling/build_icon_catalog.py` and `tooling/check_vendor_facts.py`, and for their tests. Develop, validate and run regression tests on Python 3.14 or later; compatibility with 3.9 or 3.12 is not a goal. Each pack's `diagram-validation-and-evidence/SKILL.md` states the same minimum.

One place still does not match, as open question 7 above records: the `validate`, `release` and `generate pack` workflows serve every pack and run Python 3.12. Only `watch diagram sources`, which is Draw.io-only, runs 3.14.

### Reading the earlier text

- Statements above, in the architecture decision records and in the foundation contract that a foundation skill is edited in `shared-primitives/`, copied by `sync_shared.py`, or carries a foundation version describe the arrangement up to foundation 1.3.0. They no longer apply.
- The compatibility rules for foundation versions and the checks `sync_shared.py` made against `foundation.json` have nothing to act on. A pack's own version is the only version of its copy.
- The rule that a foundation skill is identical in every consumer is no longer enforced by synchronization. It is enforced, for as long as the packs use the same skill names, by the collision check.
- What each skill is responsible for, the change manifest, the seven operations and the three layout modes are unchanged.

### Not done

- The Python and TypeScript shared set is still held in `shared-primitives/` and synchronized by `tooling/sync_shared.py`. Those two packs were not changed. Retiring that remaining part is a separate decision for the repository owner.
- Nothing was pushed, tagged or released. The root `apm.yml` names the new pack versions as tags, and those tags do not exist until the owner cuts the releases.
- This section records the decision and the arrangement. It does not record a test run, a pipeline run on GitHub or an install check.
- Open questions 3, 4, 5 and 6 are unchanged.

## `shared-primitives/` is removed (2026-12-08, later the same day)

The owner decided to finish the retirement: the content stays only in the packs that ship it, and the central folder goes.

- **What was left.** After the Draw.io skills moved out, the folder held the set the Python and TypeScript Distinguished Engineer packs share: skills `agent-evaluation`, `agentic-workflow-design`, `playwright-validation` and `secure-agent-engineering`, agent `agent-evaluation-engineer`, instruction `agentic-security`, and prompts `evaluate-agent` and `validate-web-flow` (16 files), plus `consumers.json`, `checksums.json` and `README.md`.
- **Verified before removal.** Each of the 16 files was the same Git blob as the copy in `python-distinguished-engineer-pack/.apm/` and in `typescript-distinguished-engineer-pack/.apm/`. Neither pack's files were changed by the removal.
- **Removed.** The whole `shared-primitives/` folder, `tooling/sync_shared.py`, its tests, and the `sync_shared.py --check` step of the `validate` workflow. All remain in Git history. The statements in the section above that the folder, `consumers.json`, `checksums.json` and the synchronizer remain no longer hold.
- **What keeps the copies identical now.** `python tooling/check_collisions.py --github --strict`, which the `validate` workflow still runs, fails when two packs ship a primitive of the same name with different content. `LanguagePrimitiveTests` in `tooling/tests/test_tooling.py` fails when either language pack drops one of the 16 files, when the two copies differ, or when the central folder or the synchronizer comes back.
- **Changing one of these primitives.** Make the same edit in both packs in one pull request, by hand; no tool copies it. `sync_shared.py` also refused to overwrite a copy that had been changed in a pack; that guard is gone, and the collision check reports the difference instead.
- **Accepted coupling.** The owner accepted that packs shipping a primitive under the same name keep identical copies, for the language set and for the five Draw.io skills. A pack that must differ renames its skill as described above.

SHA-256 of each file's committed (LF) content at removal; both packs hold an identical copy under `.apm/`:

| File | SHA-256 |
|---|---|
| `agents/agent-evaluation-engineer.agent.md` | `f200f36e7caf41d494e89d89e0192c8d6d525f50181798a250f416777d93224e` |
| `instructions/agentic-security.instructions.md` | `56e968a862cbf00e9d6b909388df2121ba8a529f22837c41d4f9ac67c5358b50` |
| `prompts/evaluate-agent.prompt.md` | `ba3e0be3c0a286d933cd0bcf8ca34822adf55a7ce2b39f30593fce98e4be6b3f` |
| `prompts/validate-web-flow.prompt.md` | `10082a58a90970104e615d4eb26fac5ed69252e9ac7f0b1f3d212a41bad79923` |
| `skills/agent-evaluation/SKILL.md` | `ffaa6c32ac6b126f6599c843e27be06e04faaf4f33818ff31b349e56ad775288` |
| `skills/agent-evaluation/references/python.md` | `f042cdbd0ec2de724567363636c4a39b5f6456c0577e898e7478f540458f2434` |
| `skills/agent-evaluation/references/typescript.md` | `3b12ad4680a58fc578330db49338b2d9150eb304dbb84a2ceb14a69393d86743` |
| `skills/agentic-workflow-design/SKILL.md` | `f1e386862bd7a7d6aa5d531cc5f1f8778924b7ea9a4a08805c1f5078f5fd6235` |
| `skills/agentic-workflow-design/references/python.md` | `c9e2a78a944946246810a5acc8b9820773792585f1546765dcff3479e6720619` |
| `skills/agentic-workflow-design/references/typescript.md` | `c5e1dfc52317def1c4c0a701e6d2c0f6a7f773d6e00a5bd0c3a12201e10b7f30` |
| `skills/playwright-validation/SKILL.md` | `df6e8f2695d9f9952039319a1b5a15df0d31bcec330f55599ce35cca4133924d` |
| `skills/playwright-validation/references/python.md` | `5a6b807e6588f2bf871c7435f32e93d3af33d5835951a0ef428db6b0d8f08be1` |
| `skills/playwright-validation/references/typescript.md` | `6867c99c070338aa0a6bda81a3c91d2bf49a6d2d0a7a4676809e881e864df909` |
| `skills/secure-agent-engineering/SKILL.md` | `09aeabfe66944c3d5604f8f46b5564ace8d2af52d1b4d09f1d66add65564382e` |
| `skills/secure-agent-engineering/references/python.md` | `59b1e2e4344da4a3cbde0ef60363c0c27496f7ad8c1ecbb1658795604681cfd7` |
| `skills/secure-agent-engineering/references/typescript.md` | `8903a48a36be2ce7c63fd9874ffc03dfb2ed4ba3604eb2ddc2c8ea30a80a8088` |

Not done: nothing was tagged or released, and the language packs' versions are unchanged because their content is unchanged.
