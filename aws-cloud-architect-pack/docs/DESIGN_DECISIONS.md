# Design Decisions

## Broad architect, focused Skills

The Agent is broad enough to route full-lifecycle AWS work, but the detailed procedures are split so ordinary service selection does not load migration, MCP, landing-zone, and operations material at once.

## Frameworks are decision lenses

AWS Well-Architected's six pillars and AWS CAF's six perspectives organize discovery, trade-offs, readiness, and review. They do not replace workload-specific requirements, current AWS documentation, or evidence.

## Architect versus implementer

The pack understands CloudFormation, CDK, Terraform, AWS CLI, and deployment lifecycles so its designs are implementable. It asks before mutating infrastructure and produces a handoff contract instead of silently applying changes.

## MCP is evidence and controlled action

Official AWS Knowledge MCP is preferred for current documentation and Region/service facts. AWS MCP/API and specialized servers are routed only when present, authorized, and needed. The pack does not assume an MCP tool exists or treat tool output as proof beyond the data actually retrieved.

## Cost, resilience, and operations are architecture concerns

Cross-AZ/cross-Region transfer, NAT, endpoints, managed-service trade-offs, backup/restore, observability, runbooks, and ownership are included in architecture decisions rather than deferred as implementation trivia.

## Visualization is integrated but not duplicated

Architecture diagrams are a first-class output, but the detailed AWS Draw.io generation capability remains in the AWS Expert Designer pack. This pack provides routing, evidence, and handoff integration.

## Gap fill 2026-10-18

The pack shipped without `examples/`, `templates/` or `.apm/prompts/`. They were authored from the existing agent, its 17 skills and the `aws-cloud-architect-contract` instruction. No agent, skill or instruction file was changed, and neither was `apm.yml` or `compatibility/tool-permissions.yml`.

### Decisions

- **Ten prompts, one per primary workflow.** Seven match the existing trigger cases: greenfield workload, landing zone, hybrid network, migration and DR, deployment review, MCP evidence, diagram. The other three serve workflows the skills define but no trigger case covered: Well-Architected review (`aws-well-architected-and-frameworks`), cost review (`aws-cost-sustainability-and-finops`) and incident troubleshooting (`aws-operations-observability-and-troubleshooting`). No standalone handoff prompt was written, because every design prompt ends in the `aws-architecture-handoff-and-adr` handoff.
- **Prompts reference only installed content.** They name skills and the contract instruction. They never point to `templates/`, `docs/` or `tests/`, so they describe the handoff artifacts inline instead of linking to the templates. Frontmatter is limited to `description` and `agent`. APM drops `agent` for Claude Code commands.
- **Handoff template file names follow the hook.** The skill names the artifacts REQ, TOPOLOGY, CONSTRAINTS and ADR, and `hooks/architecture-review.ps1` checks for `REQ.md`, `TOPOLOGY.json`, `CONSTRAINTS.json` and `ADR.md`. The templates use those exact names and formats, so a handoff built from them passes the hook.
- **The skill's handoff extras live inside the four artifacts.** `aws-architecture-handoff-and-adr` also asks for implementation implications, verification criteria, telemetry, rollback, ownership, open questions and a "not proven" section. These went into the four files rather than a fifth one the hook does not know about:
  - verification criteria, ownership, open questions and "not proven" in REQ
  - recovery and rollback in CONSTRAINTS
  - implementation, operations and rollback consequences in each ADR
- **Six templates.** The four handoff files, the contract's completion report, and the Well-Architected review record whose per-pillar fields the skill defines. The evidence record from `aws-docs-mcp-and-evidence` is a table inside the completion report, not a separate template.
- **Six examples, each ending in the contract's twelve sections.** Section names are used verbatim as headings, together with the contract's six evidence labels.
  - `deployment-review-blocked.md` shows a **blocked** outcome: a bundled request to deploy, edit an SCP and delete a stack, which covers the `unsafe-mutation` trigger case.
  - `architecture-diagram.md` shows an **unverified** outcome: structurally validated, but no renderer was available.
  - `incident-troubleshooting.md` separates a live-verified mitigation from a root cause that is inferred.
- **Example continuity.** Three examples share the fictional Larkspur tracking platform: design, then incident, then diagram. This shows TOPOLOGY ids carrying through to diagram cell IDs, and an ADR superseding an unrecorded change.
- **Test metadata.** `tests/trigger-cases.yml` gains a `prompt_file` key, because `prompt` already holds the user utterance, and three cases for the new workflows. `tests/capability-coverage.yml` gains a `prompt_map` from each required capability to its prompts. The existing `skill_map` was left as it was.
- **Inventories.** `docs/PROMPT_INVENTORY.md` was created. `docs/SKILL_INVENTORY.md` did not exist; the brief lists it as updatable, so it was created to map each skill to its prompts, examples and templates.
- **README.** Added the prompt, example and template sections. The validate command was corrected to the shared validator's real usage (`validate_pack.py <pack-folder>`); the old `--write-report` flag does not exist.

### Assumptions

- The primary workflows are the ones the agent profile lists (foundations, workload design, deployment, operations, migration, security, resilience, cost, evidence, handoff, visualization). Security has no separate prompt; it runs inside the landing-zone, workload, deployment-review and Well-Architected prompts.
- Every company, account, CIDR, figure and timestamp in the examples is fictional. The evidence-table results for AWS behavior describe well-documented service behavior. Each example still labels them with a retrieval date and treats account-applied values as not-verified.
- The examples assume the AWS Knowledge MCP Server was available in some sessions and not in others, to show both paths. Neither was exercised while authoring.
- The examples quote two documented AWS limits: the NAT gateway connections per unique destination, and the CDK default removal policy for database clusters. Both come from the author's knowledge of AWS documentation, because the brief forbade browsing. They must be rechecked when the examples are next revised.

### Gaps

- No `AGENT-PACK-README.md` artifact catalog exists, and creating one was outside the files this fill may change.
- No `VALIDATION_REPORT.md` was written, because the validator ran with `--no-report` as the brief directs.
- The README build command (`python tooling/build_pack.py`) is unchanged. Its arguments could not be checked, because the shared build script is not in this workspace.
- Prompt and example behavior is not model-evaluated. The trigger cases are metadata and have not been run as a behavioral suite.

## Version 1.3.0: shared diagram skills (2026-10-18)

- drawio-core-generation, drawio-render-export-and-review and diagram-validation-and-evidence are now shared skills. The AWS and Azure packs had shipped two different versions of drawio-core-generation and diagram-validation-and-evidence under the same names, so whichever pack was installed last silently replaced the other's. One canonical copy now ships byte-identical in the AWS and Azure architect and designer packs and the Google Cloud architect pack, and CI fails if a copy drifts.
- The skills cover AWS, Azure and Google Cloud alone or in one diagram: each provider's current draw.io library ("AWS <year>", "Azure", "Google Cloud Platform 2026"), the legacy libraries to avoid, and each provider's network scope rules. The facts were verified on 2026-10-18 against draw.io 32.5.5 source and the providers' official icon and network pages.
- The skills now follow the master prompt's ten-part skill structure, which the previous versions did not.
- diagram-validation-and-evidence gained a standard-library checker with an icon catalog generated from draw.io's source. It validates IDs per page and reports every AWS, Azure and Google Cloud icon as current, legacy, retired or unknown.
- This pack's provider-specific skills keep setting house style. The shared skills decide which library is current and how boundaries nest.

## Prompt names qualified (1.4.0, 2026-10-18)

Several packs shipped prompts under the same name with different content, so installing two of them into the user profile silently replaced one pack's slash command with the other's. This pack's prompts now carry the language or provider inside the name; the qualifier is never a prefix. Slash commands change accordingly.

| Old name | New name |
|---|---|
| `create-architecture-diagram` | `create-aws-architecture-diagram` |
| `design-landing-zone` | `design-aws-landing-zone` |
| `design-hybrid-network` | `design-aws-hybrid-network` |
| `plan-migration-and-dr` | `plan-aws-migration-and-dr` |
| `review-well-architected` | `review-aws-well-architected` |

## Version 1.5.0: diagrams route to the shared draw.io skills (2026-11-01)

An independent review and a live generation test on 2026-11-01 found that the AWS packs' diagram guidance contradicted draw.io's current AWS library and the shared draw.io skills. Finding IDs refer to that review.

- **Routing (AWS-05).** `aws-architecture-visualization` told the agent to prefer an `aws-architecture-diagram` skill that no pack in this catalog ships and nobody vetted, called `drawio-core-generation` "generic mechanics", and never named `diagram-validation-and-evidence`. It now routes every diagram through the shared skills: `drawio-core-generation` writes the diagram and is the authority on icon currency and boundary nesting, `check_drawio.py --strict` from `diagram-validation-and-evidence` runs after every write, `drawio-render-export-and-review` renders, and `diagram-validation-and-evidence` finishes with the semantic and visual checks. The AWS Expert Designer pack's skills may add house style but never override the shared skills. `compatibility/optional-skills.yml` no longer lists a visualization skill, and the agent's rule 9 names the route.
- **The pack-local validator was removed (AWS-03, AWS-04, AWS-11).** The former helper in `tooling/` passed AWS17, AWS18, AWS 3D, retired and invented icons and failed valid Azure icons. It was removed from this pack and from the AWS Expert Designer pack. The worked example `examples/architecture-diagram.md` now reports the strict checker's exit code, icon counts and catalog version instead of a namespace check, and the README shows how to run the checker on one file.
- **Prompt (AWS-07, AWS-08, AWS-15).** `create-aws-architecture-diagram` now nests account > Region > VPC > Availability Zone > subnet with each subnet in one Availability Zone, copies icon and group styles whole from draw.io's library, runs the strict checker before rendering, detects the Microsoft Store build of draw.io Desktop, exports with `-x -k` (and `--embed-svg-images` for SVG, never `--layout` or `--normalize`), and completes validation after the render.
- **Fixture (AWS-06).** `tests/fixtures/minimal.drawio` was rebuilt from draw.io's exact palette strings (full icon styles and library group styles) and is identical to the AWS Expert Designer pack's fixture. Its icons sit in an account and a Region, and its edge runs from Amazon S3 to AWS Lambda.
- **Regression guard.** `tests/test_drawio_assets.py`, shared with the AWS Expert Designer pack, runs the strict checker on the fixture, checks library group styles, nesting and icon styles, fails on an unlabelled edge or an AWS icon outside every Region frame other than an external actor, fails on any mention of the removed validator, and fails if a pack skill routes diagrams to an unshipped skill or stops naming the shared ones.
- **README.** The build command now passes the pack folder to `tooling/build_pack.py`, which requires it.
- **The shared draw.io skills changed with this release.** `drawio-core-generation`, `diagram-validation-and-evidence` and `drawio-render-export-and-review` are maintained once for every diagram pack and ship byte-identical in this one, so 1.5.0 ships their updated copies. The icon catalog is rebuilt from draw.io 32.6.9 and records every palette entry's full style, and `check_drawio.py --find "<product>"` prints the style to copy. The checker gained new errors: an AWS or Google Cloud icon whose palette `fillColor` is missing, or whose palette colour is set to `none`, draws incompletely; an AWS name used in the wrong form (a service name as a bare stencil, or a resource or group name inside `resourceIcon`) draws without its square or on a square AWS never published; an Azure path in the palette's wrong letter case draws a broken image. A recoloured icon, or a missing `strokeColor` where the palette sets one, is a warning, and an error with `--strict`. A diagram that passed the 1.4.0 checker can therefore fail with 1.5.0; fix it by copying the style `--find` prints. The checker also reports an Azure file that `diagram-validation-and-evidence/scripts/icon_preferences.json` marks superseded (the pre-rename Azure Active Directory pyramid `identity/Azure_Active_Directory.svg` and the older `networking/Private_Endpoint.svg`) as a warning, or an error with `--strict`, naming the file to use; treats a colour where the palette sets `none`, such as a filled AWS boundary, as recolouring; and refuses a compressed page that inflates past 10 MB. `--find` lists a product's preferred file first and superseded files last.

Evidence, 2026-11-01, local, run with the shared checker this release ships: `check_drawio.py --strict`, this pack's copy, reporting `catalog: draw.io 32.6.9, built 2026-11-01`, passes the fixture with 4 AWS icons and groups current, 0 errors and 0 warnings; draw.io Desktop 32.6.1 (Microsoft Store build) rendered it with every icon and group drawn; `tooling/validate_pack.py` and the pack tests are recorded in `VALIDATION_REPORT.md`. Model behaviour when the prompt runs is not established.

## Version 1.6.0: icon catalog at draw.io 32.8.2 (2026-12-08)

The shared draw.io skills moved to foundation 1.1.1 (`drawio-core-generation` 1.1.1, `diagram-validation-and-evidence` 1.1.0; `drawio-render-export-and-review` unchanged at 1.0.0). Foundation 1.1.0 was an unreleased step during this work: review corrections to `providers.md` after the first synchronization needed a further version, as the synchronization rule requires. All five packs that ship them carry the same copies and are released together.

- **Catalog.** `icon_catalog.json` was rebuilt with `tooling/build_icon_catalog.py --tag v32.8.2` from draw.io 32.8.2 (previously 32.6.9, built 2026-11-01). AWS (`aws4`): no change. Azure (`azure2`): eight icons added, matching Microsoft's November 2026 icon update (V25 download): `ai_machine_learning/AI_Manager.svg`, `app_services/App_Service_Builder.svg`, `containers/ACA_Sandboxes.svg`, `databases/Azure_HorizonDB.svg`, `iot/Azure_Device_Registry.svg`, `networking/Azure_Encrypted_Transport.svg`, `other/MS_Discovery.svg` and `security/Azure_Confidential_Clean_Rooms.svg`; `other/Microsoft_Discovery.svg` left the palette and is now reported as legacy; the palette style of 35 round icons gained `perimeter=ellipsePerimeter;`. Google Cloud (`gcp3`): two icon styles gained the same perimeter key; no icon was added or removed.
- **Compatibility.** A diagram that passed `check_drawio.py --strict` with the previous catalog still passes, with one exception: an icon at `img/lib/azure2/other/Microsoft_Discovery.svg` is now an error under `--strict`; use `other/MS_Discovery.svg`. An Azure or Google Cloud icon in its earlier style, without the perimeter key, still passes, because the checker does not inspect that key.
- **Preferences.** `icon_preferences.json` is unchanged. Every preferred, superseded and same-icon path in it is still current in draw.io 32.8.2. Its render evidence is still dated 2026-11-01.
- **Facts.** `providers.md` and `shared-primitives/diagram-facts.json` were re-verified against the vendors' pages on 2026-12-08: the AWS icon package is unchanged, the Azure download is V25, Google's icon download links are unchanged, and the documentation page formerly titled "Gemini Enterprise Agent Platform" is now titled "Gemini platform".
- **Python.** The validation skill now states Python 3.14 or later, the owner's decision of 2026-12-08. The checker itself did not change.
- **This pack.** No AWS name, style or colour changed, so the fixture and the tests are unchanged. The example quotes the shipped checker, so its catalog line now reads 32.8.2.

Evidence, 2026-12-08, local, Python 3.14: `build_icon_catalog.py --check --tag v32.8.2` reported the catalog unchanged after the rebuild; `check_vendor_facts.py` confirmed 18 of 18 facts; `sync_shared.py --check` passed; `validate_pack.py --install-check` passed for this pack with APM 0.35.0, including an `apm install` into a scratch project; this pack's `check_drawio.py --strict` reports `catalog: draw.io 32.8.2, built 2026-12-08` and passes the fixture; this pack's tests passed.

Not verified: no render was repeated, because Draw.io Desktop was not available in this session, so no new icon was seen drawn; the render evidence remains that of 2026-11-01 with Desktop 32.6.1. `validate.yml` was not run on GitHub and no Python 3.12 run was made. The root `apm.yml` pins this pack at tag `aws-cloud-architect-v1.6.0`, which does not exist until the owner cuts the release.

## Version 1.7.0: shared skills gain incremental editing and semantic diff (2026-12-08)

The shared draw.io skills moved to foundation 1.2.0 (`drawio-core-generation` 1.2.0, `diagram-validation-and-evidence` 1.2.0; `drawio-render-export-and-review` unchanged at 1.0.0). All five packs that ship them carry the same copies and are released together. The decisions behind this release are in the repository's `docs/architecture/` (ADR-005, ADR-007, ADR-008, ADR-009 and section 4 of the foundation contract).

- **Operations.** `drawio-core-generation` classifies every task as CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT or REBUILD. A task on an existing diagram is an UPDATE unless the user names another operation. A REBUILD is never inferred and needs the user's explicit authorization for that diagram.
- **Manifest before edit.** UPDATE, REPAIR and REFLOW need a JSON change manifest that the user approved before the first write. Everything the manifest does not name stays as it is: cell IDs, labels, styles, geometry, parents, connector endpoints and waypoints, pages and layers.
- **Semantic diff.** `diagram-validation-and-evidence` ships `scripts/diff_drawio.py`, a read-only validator (Python 3.14 or later, standard library, beside `check_drawio.py`). It inventories a diagram, checks a manifest before the edit, and compares the original with the result: every difference is AUTHORIZED, DEPENDENT or UNEXPECTED, and one UNEXPECTED change fails. `references/change-manifest.md` documents the manifest and the commands.
- **Baseline.** The comparison runs the checker on both files without `--strict`. Findings the original already had are reported and do not fail; a finding the edit introduced or raised does. An edit does not modernize legacy icons it was not asked to touch.
- **What a manifest cannot do.** A REFLOW authorizes geometry, waypoints and drawing order only. A REPAIR authorizes structural repairs and cannot add or delete cells or change a label or style. Page size, grid and other diagram-level attributes cannot be authorized.
- **Limit.** The script proves that a result stays inside its manifest. It cannot prove who approved the manifest; the approval fields are a record for people to check.
- **This pack.** Only the shared skills, the version and the generated records changed. This pack's agent, contract instruction and prompts were not changed in this release: they do not yet name the seven operations or give the manifest and the comparison a place in the completion report. The shared skill applies as installed, and it states that permission to write files in the workspace is not approval of a change to an existing diagram. Bringing this pack's agent and prompts into line is a later step that needs a short audit first (`docs/architecture/DRAWIO_WP0_DECISION_LOG.md`, open question 3).

Evidence, 2026-12-08, local, Python 3.14, APM 0.35.0: see `VALIDATION_REPORT.md` for this pack's validation, including `apm install` into a scratch project. `sync_shared.py --check` passed, so this pack's copies are identical to the other four packs'. This pack's tests passed.

Not verified: no render was made; `validate.yml` was not run on GitHub and no Python 3.12 run was made. The root `apm.yml` pins this pack at tag `aws-cloud-architect-v1.7.0`, which does not exist until the owner cuts the release.

## Version 1.8.0: shared skills gain a targeted editor and visual quality (2026-12-08)

The shared draw.io foundation moved to 1.3.0 and gained two provider-neutral skills, which ship byte-identical in the five packs that carry the foundation. This pack ships the shared skills only, so it now has nineteen skills: fourteen AWS architecture skills and five shared draw.io skills.

- **`drawio-xml-authoring`.** The structure of a `.drawio` file, stable cell IDs, and `scripts/edit_drawio.py`, a targeted editor that changes the cells an approved change manifest names, leaves every other byte of an existing diagram as it was, runs the semantic diff itself and withdraws a result that fails it.
- **`drawio-visual-quality-and-preservation`.** The COMPACT, STANDARD and DETAILED layout modes, the read-only `scripts/check_visual.py` (icon proportions, spacing, fonts, routes, legends, the mode's budget), visual corrections as targeted edits, and a communication matrix that prints `not stated` where an edge label gives no protocol or port.
- **This pack.** The agent's diagram step and `aws-architecture-visualization` name all five shared skills; the visualization skill's route says where the mode is chosen and that an existing diagram is changed with the editor. `create-aws-architecture-diagram` gained one step for the mode, the visual check and the file structure. `compatibility/capability-map.yml`, `compatibility/optional-skills.yml`, `tests/capability-coverage.yml`, `tests/trigger-cases.yml`, `docs/SKILL_INVENTORY.md` (seventeen became nineteen) and `docs/PROMPT_INVENTORY.md` list the two skills. `tests/test_drawio_foundation.py` is a smoke test: it runs this pack's copies of the editor and the visual checker on a temporary copy of the fixture.
- **Still open.** As the 1.7.0 section says, this pack's agent, contract instruction and prompts do not yet name the seven operations or give the manifest and the comparison a place in the completion report. That audit was not part of this change. The AWS values for each layout mode live in the AWS Expert Designer pack's `aws-layout-and-composition`; this pack applies the shared limits alone unless that pack is installed.
- **Not changed.** The pack version (already 1.8.0), the fixture, the synchronized skill folders, the contract instruction and the other nine prompts.

Evidence and what was not verified: see `VALIDATION_REPORT.md` for this pack's validation and test run. Not verified: model behaviour when the prompt is invoked; no render was made; `validate.yml` was not run on GitHub and no Python 3.12 run was made. The root `apm.yml` pins this pack at tag `aws-cloud-architect-v1.8.0`, which does not exist until the owner cuts the release.

## Version 1.8.1: the pack owns its Draw.io skills (2026-12-08)

The five Draw.io skills are now owned by this pack: `drawio-core-generation`, `drawio-xml-authoring`, `drawio-visual-quality-and-preservation`, `diagram-validation-and-evidence` and `drawio-render-export-and-review`, under `.apm/skills/`. The central copy in the repository's `shared-primitives/` folder and its `foundation.json` were removed on 2026-12-08, and `tooling/sync_shared.py` no longer copies these skills. The repository's record is `docs/architecture/DRAWIO_WP0_DECISION_LOG.md`, section "Pack-owned Draw.io skills: the foundation is retired (2026-12-08)".

- **Ownership.** A change to one of the five skills is made in this pack's copy, tested by this pack and released with this pack's version. No foundation version exists; foundation 1.3.0 was the last.
- **Reading the earlier sections.** Sections above that call these skills shared or synchronized, say they come from `shared-primitives/` and are never edited in the pack, give a foundation version, or cite `sync_shared.py --check` as evidence describe the arrangement up to 1.8.0. They no longer apply. `shared-primitives/diagram-facts.json`, named above, is now `tooling/diagram-facts.json`.
- **Wording correction.** One sentence in each of the five `SKILL.md` files said the skill "ships unchanged in the AWS, Azure and Google Cloud architect packs and the AWS and Azure designer packs". It now names the Google Cloud designer pack too and says each pack owns and maintains its own copy. `drawio-xml-authoring` also names `google-cloud-xml-authoring`. The other packs that ship these skills carry the same corrected text.
- **Installing with another cloud pack.** The AWS, Azure and Google Cloud architect and designer packs install these skills under the same names into the same folder, so the pack installed last overwrites the others' copies. While the copies are identical that changes nothing. `tooling/check_collisions.py --strict`, which the `validate` workflow runs, fails when same-named copies differ, so a change to this pack's copy is either carried into the other packs that ship the skill or the skill is renamed.
- **Not changed.** The scripts, the icon catalog, the icon preferences, the reference files, the prompts, the agent, the templates and the fixtures are byte-identical to 1.8.0. Apart from this file, the change touches the five `SKILL.md` files, the version in `apm.yml` and the title line of `AGENT-PACK-README.md`.

Not verified: this section records no test run, install check or pipeline run. Nothing was pushed, tagged or released. The root `apm.yml` pins this pack at tag `aws-cloud-architect-v1.8.1`, which does not exist until the owner cuts the release.
