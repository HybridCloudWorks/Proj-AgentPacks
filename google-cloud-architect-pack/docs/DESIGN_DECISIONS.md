# Design decisions

Pack version 1.0.0, built on 2026-10-18 to agent-pack-prompt version 2.3 with the delivery refinements supplied for this build (the engine builds archives, catalogs and the validation report). No question could be asked during generation, so every assumption below was made deliberately and is open to revision.

## Assumptions about the role

1. "Google Cloud Architect" means a solution and platform architect who designs, decides, reviews and plans, and who produces deliverables (solution guides, decision records, IP plans, DR plans, migration plans, infrastructure code drafts and review findings) rather than operating production. Deploying, buying capacity and changing live environments stay with humans unless they explicitly authorize an exact action.
2. Users are cloud and enterprise architects, platform and cloud engineers, technical leads, security reviewers and FinOps owners working in organizations of any size. The pack does not assume a particular organization, region, compliance regime, identity provider or budget; those are task-time inputs.
3. The architect works with Terraform or OpenTofu as the default infrastructure-as-code language, because the reference material and Google's foundation blueprints use it. Other IaC tools are not excluded, but the IaC skill's review rules are written for the Google provider.
4. Product names follow the 2026 naming in the reference material (Gemini Enterprise Agent Platform, Knowledge Catalog, Managed Service for Apache Spark, Lakehouse for Apache Iceberg). The skills tell the model to verify names, release status, limits, SLAs and prices in current documentation, because they change faster than a pack.
5. The date context is 2026-10-18; facts that may have moved since then are flagged for task-time verification rather than hard-coded.

## Scope decisions

6. Seventeen skills, derived from the role's domains rather than from the reference's 69 skills or the exemplar's count: one design workflow, one decision skill, four foundation skills (landing zone, identity, network, security), three pillar skills (reliability, cost and sustainability, operations), four workload platforms (GKE, serverless, data, AI), and four change and evidence skills (migration, IaC validation, Well-Architected review, estate discovery).
7. Consolidation of the reference: the eighteen GKE skills became one platform skill; the six Well-Architected pillar skills fed both the pillar skills and the review skill; the eight solution skills fed the design workflow, the decision guides and the platform skills; the gcloud skill became the safety core of estate discovery.
8. Developer- and SDK-level reference skills (Gemini API, Live API, Interactions API, agents API, BigQuery DataFrames code generation, tuning and prompt-management jobs, model and skill registries, endpoint management, model deployment scripts, AI Studio migration, the agents CLI) were used only as architectural knowledge in gcp-ai-agent-architecture and gcp-data-analytics. Writing SDK code is not the architect's job and would make thin skills.
9. Firebase is covered only as an application-platform option inside gcp-serverless-apps. Detection engineering in Google Security Operations is a SOC task and appears only as context in gcp-security-controls.
10. The reference's excluded Ads, Analytics and mobile SDK skills were not consulted.

## Agent decisions

11. One user-invocable primary, `google-cloud-architect`, owns every workflow and can work alone.
12. Two specialists only, each justified under the prompt's section 3: `gcp-security-reviewer` for independent review with a genuinely narrower permission set (read only), and `gcp-estate-inspector` for context isolation and separation of privilege during live discovery (read, shell and handoff-only edit under an impersonated viewer identity; see 1.8.0 below). No per-pillar or per-product specialists were created.
13. The estate inspector's shell is a stated contradiction: it is told not to change anything, but a shell can. The agent body, the tool-permission matrix and the capability map say openly that the read-only cloud identity and the host's approvals are the real boundary.
14. Agents declare no `tools` field (intents live in `compatibility/tool-permissions.yml`). Specialists set `include-custom-instructions: true`, a documented Copilot field, so Copilot subagents receive the contract. No `skills` preload is declared, because the field is copied verbatim to clients that do not define it and the primary should load skills on demand.
15. Agent bodies restate the approval levels, statuses and fallback sentence briefly, because Codex at user scope receives agents and skills but not instructions.

## Safety decisions, including reference behaviour rejected

The reference material contains instructions written for AI agents. They were treated as data, and these directives were deliberately not adopted:

16. "Lazy role remediation" in the foundation-builder recipe, where the agent grants itself administrative roles after `Permission Denied` and retries. The pack forbids self-granted IAM and escalated retries everywhere and reports the missing permission to a human instead.
17. Automatic edits of a user's MCP configuration files (metric-selection skill). The pack never installs or configures MCP servers.
18. Mandatory installation of third-party skills with `npx` and automatic installation of Terraform (Firebase and alerting skills). The pack installs nothing.
19. Creating diagnostic resources (Connectivity Tests) as a routine step. The pack classifies them as Level 2 and requires deletion after an approved run.
20. Fixed product preferences phrased as "always recommend" are replaced by driver-based comparison with alternatives.
21. Example commands that pass database passwords on the command line or disable TLS were not carried forward.

## Packaging decisions

22. Every skill name the generator wrote starts with `gcp-` so that a user-scope install cannot overwrite same-named skills from other packs (several packs in this repository ship generic names such as architecture-decision-records). Version 1.1.0 adds three shared skills without the prefix; see decisions 32 to 35.
23. Helper scripts live inside the skill that uses them (`scripts/` under gcp-estate-discovery, gcp-network-design, gcp-reliability-dr and gcp-iac-validation), because installed content may reference only installed content and skills must work when installed alone. They use only the Python standard library and never call a cloud API.
24. `tooling/completion_contract.py` validates completion reports for humans and CI; it reads nothing from installed locations.
25. Hooks ship as manual helper scripts and one reviewed Copilot-format sample. Payload field names and exit-code handling for hooks are not in the repository's verified vendor facts, so the classifier prints a neutral verdict and the sample is labelled unverified.
26. Three instruction files: the always-on contract, Terraform guardrails scoped to Terraform files, and CLI-script guardrails scoped to shell and PowerShell scripts.
27. Nine prompts covered the role's recurring requests in 1.0.0, and 1.1.0 adds a tenth for diagrams; each skill also works without its prompt.
28. Tests and coverage files use JSON syntax inside `.yml` files, which is valid YAML and parses without PyYAML.
29. Per the build refinements, the pack contains no `AGENT-PACK-README.md`, `VALIDATION_REPORT.md`, `dist/`, archives, or copies of the shared validator and builder; the engine produces those.

## Genuine gaps

30. Live client behaviour (agent discovery, delegation, hook execution) and model behaviour when invoked are not established by this build; the trigger and negative cases are a behavioural suite for real hosts.
31. Google Cloud facts were taken from the supplied reference material and the model's knowledge without browsing, as instructed; product names, SLAs, quotas and command flags must be verified at task time, which the skills require.

## Version 1.1.0: shared diagram skills (2026-10-18)

32. The pack ships the shared skills drawio-core-generation, drawio-render-export-and-review and diagram-validation-and-evidence, byte-identical to the copies in the AWS and Azure architect and designer packs. Identical copies overwrite each other harmlessly on a user-scope install; different copies under one name would not, which is why the AWS and Azure versions were merged into one.
33. The skills cover AWS, Azure and Google Cloud alone or in one diagram. Google Cloud uses draw.io's "Google Cloud Platform 2026" library, which follows Google's 2025 icon system of core product icons and category icons. (Corrected in 1.3.0: a quote about the legacy console icons once given here is not on Google's icon page; see decision 37.)
34. Boundary rules follow each provider's documented scope: a Google Cloud VPC network is global and its subnets regional, an Azure VNet is regional and its subnets span zones, and an AWS subnet sits in one Availability Zone.
35. diagram-validation-and-evidence carries a standard-library checker and an icon catalog generated from draw.io 32.5.5 source, so icon names are checked against what draw.io actually offers instead of the model's memory. The new create-architecture-diagram prompt runs the three skills in order.

## Prompt names qualified (1.2.0, 2026-10-18)

Several packs shipped prompts under the same name with different content, so installing two of them into the user profile silently replaced one pack's slash command with the other's. This pack's prompts now carry the language or provider inside the name; the qualifier is never a prefix. Slash commands change accordingly.

| Old name | New name |
|---|---|
| `create-architecture-diagram` | `create-google-cloud-architecture-diagram` |
| `design-landing-zone` | `design-google-cloud-landing-zone` |
| `record-decision` | `record-google-cloud-decision` |

## Version 1.3.0: diagram routing and verified icon facts (2026-11-01)

36. Architecture diagrams with Google Cloud icons go through drawio-core-generation, drawio-render-export-and-review and diagram-validation-and-evidence. gcp-solution-architecture, its solution guide template and the design-solution prompt used to route the diagram to Mermaid, which cannot carry draw.io's Google Cloud Platform 2026 icons and contradicted drawio-core-generation. Mermaid stays available for icon-free sketches such as a call sequence, as the serverless example now shows.
37. Google Cloud icon facts were re-verified against Google's official downloads on 2026-11-01: the core product download holds exactly 19 icons, Vertex AI among them and no Gemini icon, and the category download holds 26; both match draw.io's gcp3 names one for one. Vertex AI is labelled with its current name, Gemini Enterprise Agent Platform, while the icon file and the draw.io shape keep the old name. Gemini has no official icon and is drawn as a labelled neutral shape. Google's icon page offers a separate legacy console icons download and does not carry the quote decision 33 used to give. Markers in the shared `diagram-facts.json` track the downloads and the rename.
38. The diagram prompt follows the boundary rules added to drawio-core-generation: a managed service reached by private IP, such as Cloud SQL through private services access or Private Service Connect, is drawn in its project frame and joined to the VPC network by a labelled private-connectivity edge, not inside the customer subnet; a service project's regional resources outside the VPC network sit in location-only region frames inside that project; a zone-redundant resource is labelled with its zones. It runs the checker with `--strict`, the mode the packs use.
39. The shared diagram skills changed with this release: the icon catalog is rebuilt from draw.io 32.6.9 and records every palette entry's full style, so the checker reports icons that draw incompletely or recoloured and AWS names used in the wrong form, and `check_drawio.py --find` prints the style to copy. The checker also reports an Azure file that `diagram-validation-and-evidence/scripts/icon_preferences.json` marks superseded (the pre-rename Azure Active Directory pyramid `identity/Azure_Active_Directory.svg` and the older `networking/Private_Endpoint.svg`) as a warning, or an error with `--strict`, naming the file to use; treats a colour where the palette sets `none`, such as a filled AWS boundary, as recolouring; and refuses a compressed page that inflates past 10 MB. `--find` lists a product's preferred file first and superseded files last.

## Tool limits (1.4.0, 2026-12-08)

An agent whose intent in `compatibility/tool-permissions.yml` has no `edit` now carries a matching `disallowedTools` line, and the shared validator fails when the two differ. Before this, the read-only rule was text only: APM-installed agents had every tool. A `tools` allow list stays ruled out because APM fails the install on Kiro. The security reviewer (`[read]`) and the estate inspector (`[read, shell]`) are limited. The inspector's shell can still write files and change cloud resources, so its identity should be read-only.

Claude Code enforces the limit while the work runs as that agent (a subagent, or `claude --agent`); a skill or slash command used from another session keeps that session's tools. Codex and Kiro agent files carry none, APM writes no Gemini agents, and Copilot CLI ignores the line with a warning (tried on 1.0.121).

The security reviewer has no shell, so on macOS and Linux, where Claude Code searches through the shell, it also has no search tool (documented, not run). Its instructions tell it to ask the primary for file paths. From the pack's side only a `tools` list would restore search, which is ruled out above.

## Version 1.5.0: icon catalog at draw.io 32.8.2 (2026-12-08)

The shared draw.io skills moved to foundation 1.1.1 (`drawio-core-generation` 1.1.1, `diagram-validation-and-evidence` 1.1.0; `drawio-render-export-and-review` unchanged at 1.0.0). Foundation 1.1.0 was an unreleased step during this work: review corrections to `providers.md` after the first synchronization needed a further version, as the synchronization rule requires. All five packs that ship them carry the same copies and are released together.

- **Catalog.** `icon_catalog.json` was rebuilt with `tooling/build_icon_catalog.py --tag v32.8.2` from draw.io 32.8.2 (previously 32.6.9, built 2026-11-01). AWS (`aws4`): no change. Azure (`azure2`): eight icons added, matching Microsoft's November 2026 icon update (V25 download): `ai_machine_learning/AI_Manager.svg`, `app_services/App_Service_Builder.svg`, `containers/ACA_Sandboxes.svg`, `databases/Azure_HorizonDB.svg`, `iot/Azure_Device_Registry.svg`, `networking/Azure_Encrypted_Transport.svg`, `other/MS_Discovery.svg` and `security/Azure_Confidential_Clean_Rooms.svg`; `other/Microsoft_Discovery.svg` left the palette and is now reported as legacy; the palette style of 35 round icons gained `perimeter=ellipsePerimeter;`. Google Cloud (`gcp3`): two icon styles gained the same perimeter key; no icon was added or removed.
- **Compatibility.** A diagram that passed `check_drawio.py --strict` with the previous catalog still passes, with one exception: an icon at `img/lib/azure2/other/Microsoft_Discovery.svg` is now an error under `--strict`; use `other/MS_Discovery.svg`. An Azure or Google Cloud icon in its earlier style, without the perimeter key, still passes, because the checker does not inspect that key.
- **Preferences.** `icon_preferences.json` is unchanged. Every preferred, superseded and same-icon path in it is still current in draw.io 32.8.2. Its render evidence is still dated 2026-11-01.
- **Facts.** `providers.md` and `shared-primitives/diagram-facts.json` were re-verified against the vendors' pages on 2026-12-08: the AWS icon package is unchanged, the Azure download is V25, Google's icon download links are unchanged, and the documentation page formerly titled "Gemini Enterprise Agent Platform" is now titled "Gemini platform".
- **Python.** The validation skill now states Python 3.14 or later, the owner's decision of 2026-12-08. The checker itself did not change.
- **This pack.** No file of its own changed apart from version numbers and the source record. The labelling rule for Google Cloud's AI platform changed: `providers.md` used to give "Gemini Enterprise Agent Platform" as the label and now says to use the name the user's sources use, because Google changed the name again. The diagram prompt was changed to match. The pack's other skills and its contract instruction still call the product "Gemini Enterprise Agent Platform"; they were not re-verified in this release and are a follow-up. `providers.md` now records that Google's documentation was titled "Gemini platform" on 2026-12-08 and "Gemini Enterprise Agent Platform" on 2026-11-01.

Evidence, 2026-12-08, local, Python 3.14: `build_icon_catalog.py --check --tag v32.8.2` reported the catalog unchanged after the rebuild; `check_vendor_facts.py` confirmed 18 of 18 facts; `sync_shared.py --check` passed; `validate_pack.py --install-check` passed for this pack with APM 0.35.0, including an `apm install` into a scratch project; this pack's `check_drawio.py --strict` reports `catalog: draw.io 32.8.2, built 2026-12-08`; this pack's tests passed.

Not verified: no render was repeated, because Draw.io Desktop was not available in this session, so no new icon was seen drawn; the render evidence remains that of 2026-11-01 with Desktop 32.6.1. `validate.yml` was not run on GitHub and no Python 3.12 run was made. The root `apm.yml` pins this pack at tag `google-cloud-architect-v1.5.0`, which does not exist until the owner cuts the release.

## Version 1.6.0: shared skills gain incremental editing and semantic diff (2026-12-08)

The shared draw.io skills moved to foundation 1.2.0 (`drawio-core-generation` 1.2.0, `diagram-validation-and-evidence` 1.2.0; `drawio-render-export-and-review` unchanged at 1.0.0). All five packs that ship them carry the same copies and are released together. The decisions behind this release are in the repository's `docs/architecture/` (ADR-005, ADR-007, ADR-008, ADR-009 and section 4 of the foundation contract).

- **Operations.** `drawio-core-generation` classifies every task as CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT or REBUILD. A task on an existing diagram is an UPDATE unless the user names another operation. A REBUILD is never inferred and needs the user's explicit authorization for that diagram.
- **Manifest before edit.** UPDATE, REPAIR and REFLOW need a JSON change manifest that the user approved before the first write. Everything the manifest does not name stays as it is: cell IDs, labels, styles, geometry, parents, connector endpoints and waypoints, pages and layers.
- **Semantic diff.** `diagram-validation-and-evidence` ships `scripts/diff_drawio.py`, a read-only validator (Python 3.14 or later, standard library, beside `check_drawio.py`). It inventories a diagram, checks a manifest before the edit, and compares the original with the result: every difference is AUTHORIZED, DEPENDENT or UNEXPECTED, and one UNEXPECTED change fails. `references/change-manifest.md` documents the manifest and the commands.
- **Baseline.** The comparison runs the checker on both files without `--strict`. Findings the original already had are reported and do not fail; a finding the edit introduced or raised does. An edit does not modernize legacy icons it was not asked to touch.
- **What a manifest cannot do.** A REFLOW authorizes geometry, waypoints and drawing order only. A REPAIR authorizes structural repairs and cannot add or delete cells or change a label or style. Page size, grid and other diagram-level attributes cannot be authorized.
- **Limit.** The script proves that a result stays inside its manifest. It cannot prove who approved the manifest; the approval fields are a record for people to check.
- **This pack.** Only the shared skills, the version and the generated records changed. This pack's agent, contract instruction and prompts were not changed in this release: they do not yet name the seven operations or give the manifest and the comparison a place in the completion report. The shared skill applies as installed, and it states that permission to write files in the workspace is not approval of a change to an existing diagram. Bringing this pack's agent and prompts into line is a later step that needs a short audit first (`docs/architecture/DRAWIO_WP0_DECISION_LOG.md`, open question 3).

Evidence, 2026-12-08, local, Python 3.14, APM 0.35.0: see `VALIDATION_REPORT.md` for this pack's validation, including `apm install` into a scratch project. `sync_shared.py --check` passed, so this pack's copies are identical to the other four packs'. This pack's tests passed.

Not verified: no render was made; `validate.yml` was not run on GitHub and no Python 3.12 run was made. The root `apm.yml` pins this pack at tag `google-cloud-architect-v1.6.0`, which does not exist until the owner cuts the release.

## Version 1.7.0: the targeted editor and the visual-quality skill are listed and routed (2026-12-08)

The shared draw.io skills moved to foundation 1.3.0, which adds two skills to the three the pack already shipped: `drawio-xml-authoring` (a targeted editor, `scripts/edit_drawio.py`, for existing diagrams) and `drawio-visual-quality-and-preservation` (layout modes, static visual checks in `scripts/check_visual.py`, and the communication matrix). `drawio-core-generation` routes to both by name. The pack has 22 skills, five of them shared and byte-identical in the five packs that ship them.

- **Layout mode.** Before a new diagram the mode is chosen with `check_visual.py --select-mode`: COMPACT, STANDARD or DETAILED, with STANDARD the default. An existing diagram keeps its mode unless the user asks for another.
- **Edit, never regenerate.** An existing diagram is changed with `edit_drawio.py` under the change manifest the user approved. The editor runs the semantic diff of `diagram-validation-and-evidence` itself and withdraws a result that goes outside the manifest. It exits 0 when the result is written and verified, 1 when it failed and was withdrawn, and 2 with `EDIT_NOT_APPLIED` when nothing was applied.
- **No invented protocols or ports.** A connection is labelled only with what the approved design or its sources state.
- **This pack.** The primary agent's skill routing and the create-google-cloud-architecture-diagram prompt now state these three rules and name both skills. Each skill has a requirement in `tests/capability-coverage.yml`, a case in `tests/trigger-cases.yml`, a row in the skill inventory and an entry in `compatibility/capability-map.yml`. This closes, for the editor and the mode, the gap that 1.6.0 recorded; the agent still does not name the seven operations of `drawio-core-generation`, which the shared skill applies as installed.
- **Tests.** `tests/test_drawio_foundation.py` loads this pack's own copies of the scripts and, on a temporary copy of `tests/fixtures/minimal.drawio`, checks that one approved `set_label` edit changes one line and passes, that an edit to a cell the manifest does not name is withdrawn, and that mode selection returns STANDARD for a new diagram and honours a requested mode.
- **One check in `tests/test_behavior.py` was restated, not removed.** A skill description still ends with one "Use when" sentence that contains no full stop; the shared skill whose sentence broke that rule was reworded at its source instead of relaxing the test. A file a skill names must still exist: in the skill's own folder, in its `scripts/` or `references/` folder when named without the folder, or in another skill of this pack that the same line names.

Evidence, 2026-12-08, local, Python 3.14, APM 0.35.0: see `VALIDATION_REPORT.md` for this pack's validation. This pack's tests passed, and `sync_shared.py --check` passed.

Not verified: no render was made, because the new checks are static; `validate.yml` was not run on GitHub and no Python 3.12 run was made. The version line in `README.md` and the version in `compatibility/capability-map.yml` still say 1.5.0 and were left as found. The root `apm.yml` pins this pack at tag `google-cloud-architect-v1.7.0`, which does not exist until the owner cuts the release.

## Version 1.7.1: the pack owns its Draw.io skills (2026-12-08)

The five Draw.io skills are now owned by this pack: `drawio-core-generation`, `drawio-xml-authoring`, `drawio-visual-quality-and-preservation`, `diagram-validation-and-evidence` and `drawio-render-export-and-review`, under `.apm/skills/`. The central copy in the repository's `shared-primitives/` folder and its `foundation.json` were removed on 2026-12-08, and `tooling/sync_shared.py` no longer copies these skills. The repository's record is `docs/architecture/DRAWIO_WP0_DECISION_LOG.md`, section "Pack-owned Draw.io skills: the foundation is retired (2026-12-08)".

- **Ownership.** A change to one of the five skills is made in this pack's copy, tested by this pack and released with this pack's version. No foundation version exists; foundation 1.3.0 was the last.
- **Reading the earlier sections.** Sections above that call these skills shared or synchronized, say they come from `shared-primitives/` and are never edited in the pack, give a foundation version, or cite `sync_shared.py --check` as evidence describe the arrangement up to 1.7.0. They no longer apply. `shared-primitives/diagram-facts.json`, named above, is now `tooling/diagram-facts.json`.
- **Wording correction.** One sentence in each of the five `SKILL.md` files said the skill "ships unchanged in the AWS, Azure and Google Cloud architect packs and the AWS and Azure designer packs". It now names the Google Cloud designer pack too and says each pack owns and maintains its own copy. `drawio-xml-authoring` also names `google-cloud-xml-authoring`. The other packs that ship these skills carry the same corrected text.
- **Installing with another cloud pack.** The AWS, Azure and Google Cloud architect and designer packs install these skills under the same names into the same folder, so the pack installed last overwrites the others' copies. While the copies are identical that changes nothing. `tooling/check_collisions.py --strict`, which the `validate` workflow runs, fails when same-named copies differ, so a change to this pack's copy is either carried into the other packs that ship the skill or the skill is renamed.
- **Not changed.** The scripts, the icon catalog, the icon preferences, the reference files, the prompts, the agent, the templates and the fixtures are byte-identical to 1.7.0. Apart from this file, the change touches the five `SKILL.md` files, the version in `apm.yml` and the title line of `AGENT-PACK-README.md`.

Not verified: this section records no test run, install check or pipeline run. Nothing was pushed, tagged or released. The root `apm.yml` pins this pack at tag `google-cloud-architect-v1.7.1`, which does not exist until the owner cuts the release.

## Estate inspector may write its handoff (1.8.0, 2026-12-09)

A specialist that cannot write a file cannot produce the durable handoff file that Code Workflow's controller requires, so a workflow that delegated to it stayed blocked (observed on 2026-12-09 with a read-only reviewer). The rule is now: an agent is read-only only when it is a clear reviewer. The ten reviewers keep their read-only intent and `disallowedTools` line. `gcp-estate-inspector` now declares `[handoff, read, shell]`. The `handoff` intent lifts only Write, Edit and NotebookEdit, so it keeps a `disallowedTools` line that still denies web, delegation, MCP and the other tools it does not declare. It may write only its own handoff and evidence files at the path the assignment gives it. Its cloud commands stay Level 1 read-only and run under the read-only identity; it still changes no cloud resource. `gcp-security-reviewer` stays `[read]`.
