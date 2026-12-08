# Design Decisions

## Draw.io is the primary product

The pack is optimized for editable `.drawio` XML, not a generic architecture-writing Agent. Mermaid and other importers may accelerate standard diagrams, but custom AWS4 icons, boundaries, edge routing, and reviewable layout require native Draw.io XML or a controlled normalization step.

## Thin router plus focused Skills

The Agent contains only shared scope, evidence, safety, and routing. Generic Draw.io generation is separate from AWS semantics so a diagram task does not load every AWS pattern and icon rule.

## AWS correctness is semantic and visual

The pack checks both whether relationships are plausible and whether the drawing communicates them correctly. An account, Region, AZ, VPC, subnet, NAT gateway, endpoint, Transit Gateway, replication path, or egress edge must not be represented by a merely decorative shape.

## Source-derived diagrams have precedence

When CloudFormation, CDK, Terraform, or application code is available, the diagram starts from extracted evidence. Missing relationships are labeled as assumptions or design proposals rather than silently invented.

## Cost-bearing edges are first-class

Cross-AZ, cross-Region, internet, hybrid, and data-transfer paths should be visible when relevant. The diagram does not calculate a bill, but it makes cost-sensitive design choices reviewable.

## Static and visual evidence are separate

XML parsing, schema checks, the icon catalog check (`check_drawio.py`, which judges each AWS icon by style and name, because the `mxgraph.aws4` namespace is shared with the legacy AWS18 library), and edge-reference checks are structural evidence. Opening or rendering in Draw.io and inspecting the result is visual evidence. Neither proves a deployed or secure AWS system.

## Gap fill 2026-10-18

This pass added `.apm/prompts/`, `examples/` and `templates/`, which the pack lacked, and updated `docs/PROMPT_INVENTORY.md` (new), `README.md`, `tests/capability-coverage.yml` and `tests/trigger-cases.yml` to match. Agents, skills, instructions, `apm.yml` and `compatibility/tool-permissions.yml` were not changed. Nobody was available to answer questions, so the decisions below are assumptions made on the evidence in the pack.

### Workflows and prompts

1. **Seven primary workflows.** The agent names four task types: design, reconstruction, review and export. The skills define three more workflows of their own:
   - `aws-architecture-patterns` defines pattern modeling;
   - `aws-xml-authoring` defines repair and normalization;
   - `aws-layout-and-composition` defines reflow.

   That gives seven prompts (eight from 1.7.0, which added `update-aws-diagram`). No prompt adds a capability the skills do not describe.
2. **One prompt covers CloudFormation, CDK and Terraform.** `aws-architecture-design` treats source-derived mode as one workflow with per-format rules, so the prompt follows it. Two trigger cases (Terraform and CloudFormation) and one blocked case (CDK) point to that prompt.
3. **Every prompt names `drawio-core-generation` and `diagram-validation-and-evidence`.** The agent says to always use both. Review and export apply the core skill's output contract as the standard they check against, not as a generator.
4. **Prompts reference only installed content:** skill names and the `aws-expert-designer-contract` instruction. They do not reference `templates/`, `examples/` or the pack's former Draw.io helper in `tooling/` (removed in 1.5.0), because APM installs none of them.
5. **Approval rules in prompts are restated from the agent.** The contract instruction defines only the completion report. The approval rules (ask before changing an existing diagram, overwriting source files, publishing externally, or using credentialed AWS snapshots) live in the agent body, so the prompts restate them from there.

### Review and report vocabulary

6. **Review impact scale.** The pack defines no severity scale for findings. Reviews classify impact on interpretation as misleading, ambiguous, structural or cosmetic, plus a yes/no "blocks the stated purpose". The four words come from the skills' own failure language: false containment, ambiguous direction, structural defects and readability. This is a reporting format, not a new capability.
7. **No status vocabulary was invented.** The contract defines report sections and evidence labels but no status names, so the examples state each outcome in one plain sentence.
8. **Two label sets, kept apart.** Completion reports use only the contract's seven labels. Companion-report evidence matrices use `observed`, `inferred`, `designed` and `unresolved`, the four that `diagram-validation-and-evidence` and `aws-architecture-design` define for semantic evidence.

### Templates

9. **No handoff template.** The pack has one agent and no specialists. The contract instruction's description mentions handoff, but its body defines no handoff rules. Continuity is carried by the companion report and the completion report's `next_safe_action`, so a handoff form would have invented a contract.
10. **Skeleton boundaries are plain rectangles.** `templates/aws-diagram-skeleton.drawio` draws its boundaries as plain styled rectangles in the colors from the `aws-icons-and-visual-language` reference, not as AWS4 group shapes. The skill forbids asserting shape names that have not been checked against the installed library, and the skeleton cannot know which library a user has. Its header comment explains how to add services with names from that library. Superseded in 1.5.0: the skeleton now uses the library's group styles.
11. **The skeleton was not run through the pack's former Draw.io helper** (removed in 1.5.0). This session could not execute the helper. Instead it was reviewed by hand against that script's rules: unique IDs, resolvable parents, no edges, no `image=` paths, no legacy namespace and no compression.

### Examples

12. **Examples are synthetic.** Names, paths, CIDRs and counts are fictional. The AWS behaviors they rely on come from general knowledge and were not re-checked against current AWS documentation, because this gap fill could not browse. The behaviors are:
    - a NAT gateway is scoped to one AZ;
    - an RDS Multi-AZ standby does not serve reads;
    - Aurora storage replicates across AZs;
    - an uncached CDK context lookup needs credentials;
    - S3 Replication is one-way unless configured both ways;
    - DynamoDB global tables replicate asynchronously with last-writer-wins.

    Each example labels live and documentation checks as not-verified.
13. **Draw.io Desktop flags and paths are illustrative.** The CLI flags in the examples (`--export`, `--format`, `--page-index`, `--scale`, `--border`, `--output`) and the Windows install paths come from general knowledge. `drawio-render-export-and-review` requires detecting the executable and recording its version before use. Superseded in 1.5.0: the examples now use the options verified in the shared skill's export reference and include the Microsoft Store build in detection.

### Docs and tests

14. **`docs/SKILL_INVENTORY.md` was not created.** The gap-fill rules allow creating only the prompt inventory. The skill-to-prompt map is in `docs/PROMPT_INVENTORY.md` instead.
15. **`tests/trigger-cases.yml` gained a `prompt_file` key,** because its existing `prompt` key holds the user's request text. `tests/capability-coverage.yml` gained a `workflow_prompts` map.
16. **README build commands corrected.** They called per-pack `tooling/build_pack.py` and a `--write-report` flag that does not exist. They now call the shared tooling from the repository root.

### Gaps left open

- The contract instruction's description promises approval and handoff rules that its body does not contain. Fixing that means editing `.apm/instructions/`, which this pass may not do.
- The pack's former Draw.io helper checked ID uniqueness across the whole file. Every page of a multi-page diagram has its own root cells `0` and `1`, so the helper reported false duplicates on multi-page files, like the two-page result in `examples/repair-reflow-export-workflow.md`. This pass could not change the helper; 1.5.0 removed it.
- The pack has no `tests/test_*.py`, so trigger cases and examples are metadata, not executed behavior tests. Model behavior when the prompts are invoked is not established. (1.5.0 added `tests/test_drawio_assets.py` for the pack's draw.io files; prompt behavior is still not established.)

## Version 1.3.0: shared diagram skills (2026-10-18)

- drawio-core-generation, drawio-render-export-and-review and diagram-validation-and-evidence are now shared skills. The AWS and Azure packs had shipped two different versions of drawio-core-generation and diagram-validation-and-evidence under the same names, so whichever pack was installed last silently replaced the other's. One canonical copy now ships byte-identical in the AWS and Azure architect and designer packs and the Google Cloud architect pack, and CI fails if a copy drifts.
- The skills cover AWS, Azure and Google Cloud alone or in one diagram: each provider's current draw.io library ("AWS <year>", "Azure", "Google Cloud Platform 2026"), the legacy libraries to avoid, and each provider's network scope rules. The facts were verified on 2026-10-18 against draw.io 32.5.5 source and the providers' official icon and network pages.
- The skills now follow the master prompt's ten-part skill structure, which the previous versions did not.
- diagram-validation-and-evidence gained a standard-library checker with an icon catalog generated from draw.io's source. It validates IDs per page and reports every AWS, Azure and Google Cloud icon as current, legacy, retired or unknown.
- This pack's provider-specific skills keep setting house style. The shared skills decide which library is current and how boundaries nest.
- The shared checker validates IDs per page, so it does not repeat the false multi-page duplicates recorded above for the pack's former Draw.io helper.

## Prompt names qualified (1.4.0, 2026-10-18)

Several packs shipped prompts under the same name with different content, so installing two of them into the user profile silently replaced one pack's slash command with the other's. This pack's prompts now carry the language or provider inside the name; the qualifier is never a prefix. Slash commands change accordingly.

| Old name | New name |
|---|---|
| `repair-drawio-xml` | `repair-aws-drawio-xml` |

## Version 1.5.0: draw.io library styles and the shared checker (2026-11-01)

An independent review and a live generation test on 2026-11-01 found that this pack's own content contradicted draw.io's current AWS library and the shared draw.io skills. The shared skills were right about AWS; this release brings the pack in line with them. Finding IDs refer to that review.

- **Boundary styles come from the library (AWS-01, AWS-07, AWS-14).** `aws-visual-rules.md` gave hand-typed colours: public subnet `#248814`, private subnet `#147EBA`, "group text color matches the stroke", and a decorative Region. Those two colours are the library's label colours, not strokes, and `#147EBA` is also the Availability Zone stroke. The reference now tells the agent to copy every style from draw.io's library, restates the "AWS / Groups" palette from `Sidebar-AWS4.js` at draw.io 32.6.9 so that a drifted copy is recognisable, and sets the nesting account > Region > VPC > Availability Zone > subnet as real containers, with each subnet in exactly one Availability Zone and a Local Zone, Wavelength Zone or Outpost subnet in exactly one frame of that type. Library group styles carry `container=1`, so a decorative frame must set `container=0` explicitly; the library's Availability Zone rectangle lacks `container=1`, so the pack adds it. `aws-icons-and-visual-language`, `aws-xml-authoring`, `aws-layout-and-composition`, the prompts and the examples say the same. Fonts, sizes, badges and the legend stay the pack's house style.
- **Category containers are no longer parents (AWS-02).** The 120x120 category tile stays available as house style, but only as a decorative `container=0` sibling placed before its icon: never a parent, never an edge endpoint, never stroked or filled in a boundary colour such as the VPC purple. The skeleton and every example parent icons to their real boundary.
- **The pack-local validator was removed (AWS-03, AWS-04, AWS-11).** The former helper in `tooling/` passed AWS17, AWS18, AWS 3D, retired and invented icons, failed valid Azure icons, reported false duplicates on multi-page files and did not refuse DOCTYPE declarations. It was removed from this pack and from the AWS Cloud Architect pack. Skills, prompts, examples, templates and the README now name `check_drawio.py --strict` from `diagram-validation-and-evidence`, and the examples report its exit code, icon counts and catalog version instead of a namespace check. New-diagram, repair, reflow and export workflows use `--strict`; the default mode is kept only for a diagram that must keep a legacy icon set, and its warnings are reported.
- **Skeleton and fixture rebuilt (AWS-06, AWS-13).** `templates/aws-diagram-skeleton.drawio` and `tests/fixtures/minimal.drawio` were generated from the exact palette strings in `Sidebar-AWS4.js` (full icon styles with the category `fillColor`, `strokeColor` and bottom label, and the library group styles), with only typography changed. The skeleton adds an AWS account frame, sample icons (internet gateway, NAT gateways, EC2 instances, Amazon S3 in the Region outside the VPC), and a decorative auxiliary frame whose icons are parented to the Region. The fixture's edge now runs from Amazon S3 to AWS Lambda, the direction in which S3 event notifications flow, and its icons are 48x48 inside an account and a Region.
- **Rendering (AWS-08, AWS-09, AWS-15).** Renderer detection now includes the Microsoft Store build: `app\draw.io.exe` inside the InstallLocation that `Get-AppxPackage *draw.io*` reports, or, without PowerShell, the package that `reg query "HKCU\Software\Classes\Local Settings\Software\Microsoft\Windows\CurrentVersion\AppModel\Repository\Packages" | findstr draw.io` names under `C:\Program Files\WindowsApps\`. Exports use `-x -k`, SVG adds `--embed-svg-images`, review exports never use `--layout` or `--normalize`, and every prompt completes `diagram-validation-and-evidence` after the render.
- **Other providers (AWS-10).** Azure and Google Cloud components use their own provider's current library, as `drawio-core-generation` describes. Only custom applications, teams and third-party systems get labelled neutral shapes.
- **Application Load Balancer icon (AWS-12).** The examples use the `application_load_balancer` resource icon.
- **Regression guard.** `tests/test_drawio_assets.py` runs the shared checker in strict mode on every `.drawio` file in the pack. It fails on boundaries drawn without the library group styles, recoloured group styles, nesting other than account > Region > VPC > Availability Zone > subnet, a cell parented to anything but a boundary container, AWS icons without the palette `fillColor` or bottom label, an unlabelled edge, an AWS icon outside every Region frame other than an external actor, any mention of the removed validator, and visual rules that lose the library values. The same file ships in the AWS Cloud Architect pack.
- **The shared draw.io skills changed with this release.** `drawio-core-generation`, `diagram-validation-and-evidence` and `drawio-render-export-and-review` are maintained once for every diagram pack and ship byte-identical in this one, so 1.5.0 ships their updated copies. The icon catalog is rebuilt from draw.io 32.6.9 and records every palette entry's full style, and `check_drawio.py --find "<product>"` prints the style to copy. The checker gained new errors: an AWS or Google Cloud icon whose palette `fillColor` is missing, or whose palette colour is set to `none`, draws incompletely; an AWS name used in the wrong form (a service name as a bare stencil, or a resource or group name inside `resourceIcon`) draws without its square or on a square AWS never published; an Azure path in the palette's wrong letter case draws a broken image. A recoloured icon, or a missing `strokeColor` where the palette sets one, is a warning, and an error with `--strict`. A diagram that passed the 1.4.0 checker can therefore fail with 1.5.0; fix it by copying the style `--find` prints. The checker also reports an Azure file that `diagram-validation-and-evidence/scripts/icon_preferences.json` marks superseded (the pre-rename Azure Active Directory pyramid `identity/Azure_Active_Directory.svg` and the older `networking/Private_Endpoint.svg`) as a warning, or an error with `--strict`, naming the file to use; treats a colour where the palette sets `none`, such as a filled AWS boundary, as recolouring; and refuses a compressed page that inflates past 10 MB. `--find` lists a product's preferred file first and superseded files last.
- **Skeleton follow-up (pre-PR review F6, 2026-11-01).** Edge `edge_nat_b_igw` had no label while its twin read "to the internet"; both now carry it. Amazon S3 was already parented to the Region, outside the VPC, but stood unconnected. It is now reached from both private subnets through an S3 gateway endpoint drawn in the VPC, outside every Availability Zone and subnet: AWS documents a gateway endpoint as a gateway you specify in your route table, without AWS PrivateLink and without a NAT device, whereas an interface endpoint is network interfaces with private IP addresses from subnets and would be drawn in its subnet (sources in `SOURCE_TRACEABILITY.md`, read 2026-11-01). The edges read "to Amazon S3" and "bypasses NAT". Subnets narrowed to 300 and the Region and account widened by 40 to make room for the endpoint column. The styles were regenerated from the palette strings, and each was checked against the 32.6.9 catalog style that `--find` prints (the catalog omits connection points).
- **Skill description.** `aws-icons-and-visual-language` no longer advertises category containers. `tests/skill-coverage.yml` is generated from skill descriptions and must be regenerated with `tooling/skill_coverage.py aws-expert-designer-pack`.
- **Source traceability.** The AWS icon page is no longer credited with usage guidance it does not carry, and `Sidebar-AWS4.js` is recorded as the source of the group and icon styles.

Evidence, 2026-11-01, local, run with the shared checker this release ships:

- `check_drawio.py --strict`, this pack's copy, reporting `catalog: draw.io 32.6.9, built 2026-11-01`: the skeleton passes with 17 AWS icons and groups current, 0 errors and 0 warnings (25 vertices, 8 edges); the fixture passes with 4 current, 0 errors and 0 warnings.
- draw.io Desktop 32.6.1, the Microsoft Store build, rendered both files with `-x -k -f png`. Every icon and group drew its symbol. The first skeleton render showed an edge running through the internet gateway's label and an edge label sitting on the account border; both were fixed and the second render was clean. After the F6 follow-up, the first render showed the "bypasses NAT" label covering the VPC border; the Region was widened, and the final render is clean, with every edge labelled and Amazon S3 between the VPC and the Region border.
- `tooling/validate_pack.py` and the pack tests: see `VALIDATION_REPORT.md`.

Not verified:

- The catalog is built from draw.io 32.6.9 and the renders used Desktop 32.6.1, which is older. Every name the skeleton and fixture use is current in the 32.6.9 catalog and drew completely in 32.6.1; a name draw.io added after 32.6.1 could pass the checker and still not draw in that Desktop build.
- Decorative category tiles were not rendered; the live generation test and these renders used 48x48 icons without tiles.
- Model behaviour when the prompts run is not established.

## Version 1.6.0: icon catalog at draw.io 32.8.2 (2026-12-08)

The shared draw.io skills moved to foundation 1.1.1 (`drawio-core-generation` 1.1.1, `diagram-validation-and-evidence` 1.1.0; `drawio-render-export-and-review` unchanged at 1.0.0). Foundation 1.1.0 was an unreleased step during this work: review corrections to `providers.md` after the first synchronization needed a further version, as the synchronization rule requires. All five packs that ship them carry the same copies and are released together.

- **Catalog.** `icon_catalog.json` was rebuilt with `tooling/build_icon_catalog.py --tag v32.8.2` from draw.io 32.8.2 (previously 32.6.9, built 2026-11-01). AWS (`aws4`): no change. Azure (`azure2`): eight icons added, matching Microsoft's November 2026 icon update (V25 download): `ai_machine_learning/AI_Manager.svg`, `app_services/App_Service_Builder.svg`, `containers/ACA_Sandboxes.svg`, `databases/Azure_HorizonDB.svg`, `iot/Azure_Device_Registry.svg`, `networking/Azure_Encrypted_Transport.svg`, `other/MS_Discovery.svg` and `security/Azure_Confidential_Clean_Rooms.svg`; `other/Microsoft_Discovery.svg` left the palette and is now reported as legacy; the palette style of 35 round icons gained `perimeter=ellipsePerimeter;`. Google Cloud (`gcp3`): two icon styles gained the same perimeter key; no icon was added or removed.
- **Compatibility.** A diagram that passed `check_drawio.py --strict` with the previous catalog still passes, with one exception: an icon at `img/lib/azure2/other/Microsoft_Discovery.svg` is now an error under `--strict`; use `other/MS_Discovery.svg`. An Azure or Google Cloud icon in its earlier style, without the perimeter key, still passes, because the checker does not inspect that key.
- **Preferences.** `icon_preferences.json` is unchanged. Every preferred, superseded and same-icon path in it is still current in draw.io 32.8.2. Its render evidence is still dated 2026-11-01.
- **Facts.** `providers.md` and `shared-primitives/diagram-facts.json` were re-verified against the vendors' pages on 2026-12-08: the AWS icon package is unchanged, the Azure download is V25, Google's icon download links are unchanged, and the documentation page formerly titled "Gemini Enterprise Agent Platform" is now titled "Gemini platform".
- **Python.** The validation skill now states Python 3.14 or later, the owner's decision of 2026-12-08. The checker itself did not change.
- **This pack.** No AWS name, style or colour changed, so the skeleton, the fixture, `aws-visual-rules.md` and the tests are unchanged; their notes that cite `Sidebar-AWS4.js` at draw.io 32.6.9 record when that palette was read and still describe it. The examples quote the shipped checker, so their catalog lines now read 32.8.2.

Evidence, 2026-12-08, local, Python 3.14: `build_icon_catalog.py --check --tag v32.8.2` reported the catalog unchanged after the rebuild; `check_vendor_facts.py` confirmed 18 of 18 facts; `sync_shared.py --check` passed; `validate_pack.py --install-check` passed for this pack with APM 0.35.0, including an `apm install` into a scratch project; this pack's `check_drawio.py --strict` reports `catalog: draw.io 32.8.2, built 2026-12-08` and passes the skeleton and the fixture; this pack's tests passed.

Not verified: no render was repeated, because Draw.io Desktop was not available in this session, so no new icon was seen drawn; the render evidence remains that of 2026-11-01 with Desktop 32.6.1. `validate.yml` was not run on GitHub and no Python 3.12 run was made. The root `apm.yml` pins this pack at tag `aws-expert-designer-v1.6.0`, which does not exist until the owner cuts the release.

## Version 1.7.0: incremental editing and semantic diff (2026-12-08)

The shared draw.io skills moved to foundation 1.2.0 (`drawio-core-generation` 1.2.0, `diagram-validation-and-evidence` 1.2.0; `drawio-render-export-and-review` unchanged at 1.0.0). All five packs that ship them carry the same copies and are released together. The decisions behind this release are in the repository's `docs/architecture/` (ADR-005, ADR-007, ADR-008, ADR-009 and section 4 of the foundation contract).

- **Operations.** `drawio-core-generation` classifies every task as CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT or REBUILD. A task on an existing diagram is an UPDATE unless the user names another operation. A REBUILD is never inferred and needs the user's explicit authorization for that diagram.
- **Manifest before edit.** UPDATE, REPAIR and REFLOW need a JSON change manifest that the user approved before the first write. Everything the manifest does not name stays as it is: cell IDs, labels, styles, geometry, parents, connector endpoints and waypoints, pages and layers.
- **Semantic diff.** `diagram-validation-and-evidence` ships `scripts/diff_drawio.py`, a read-only validator (Python 3.14 or later, standard library, beside `check_drawio.py`). It inventories a diagram, checks a manifest before the edit, and compares the original with the result: every difference is AUTHORIZED, DEPENDENT or UNEXPECTED, and one UNEXPECTED change fails. `references/change-manifest.md` documents the manifest and the commands.
- **Baseline.** The comparison runs the checker on both files without `--strict`. Findings the original already had are reported and do not fail; a finding the edit introduced or raised does. An edit does not modernize legacy icons it was not asked to touch.
- **What a manifest cannot do.** A REFLOW authorizes geometry, waypoints and drawing order only. A REPAIR authorizes structural repairs and cannot add or delete cells or change a label or style. Page size, grid and other diagram-level attributes cannot be authorized.
- **Limit.** The script proves that a result stays inside its manifest. It cannot prove who approved the manifest; the approval fields are a record for people to check.
- **This pack: routing.** The agent's first step now names the operation, and a new "Existing diagrams" section sends UPDATE, REPAIR and REFLOW through the manifest and the comparison. The contract instruction says where the operation, the manifest and the comparison result go in the completion report; its report sections and evidence labels are unchanged.
- **This pack: prompts.** `update-aws-diagram` is new (seven prompts became eight). `repair-aws-drawio-xml` is limited to structural defects; legacy icons, false containment and edge removal are reported and corrected as an UPDATE. `reflow-aws-diagram-layout` changes geometry and waypoints of the cells its manifest names; new pages, badges, legends, labels and edge styles are proposed as a follow-up UPDATE. The design, derive and pattern prompts state that they are a CREATE and never write over an existing diagram. Export and review never edit.
- **This pack: skills.** `aws-xml-authoring`, `aws-layout-and-composition` and `aws-icons-and-visual-language` each gained a short "Editing an existing diagram" section. No AWS boundary, icon or layout rule was removed.
- **This pack: examples and tests.** `examples/incremental-update-workflow.md` records a real run of this pack's own scripts on a copy of the skeleton. `tests/test_incremental_edit.py` runs this pack's `diff_drawio.py` on skeleton copies (a targeted edit passes; a change outside the manifest, renamed IDs, a rebuild manifest and an unapproved manifest do not) and checks the routing text. The `multi-cloud-diagram` trigger case moved to the update prompt, because its request adds to an existing diagram.
- **Not changed.** The icon catalog, the icon preferences, the skeleton, the fixtures and every `.drawio` file.

Two independent read-only reviews were made before this release, one of the validator and one of the routing text; their findings were applied. Among them: content beside a page's cells (a second root, text or a second model) is now compared, coordinates are compared as draw.io reads them, the dependent-change classes are stricter, and a page rename no longer disturbs the baseline.

Evidence, 2026-12-08, local, Python 3.14, APM 0.35.0: see `VALIDATION_REPORT.md` for this pack's validation, including `apm install` into a scratch project. The repository's tooling tests, which include 58 tests of the validator, passed; this pack's tests passed; `apm install --target claude` and `--target copilot` into empty folders outside the repository installed `diff_drawio.py`, `check_drawio.py`, the catalog, the preferences and `change-manifest.md`, and the installed script ran there.

Not verified: how a model behaves when the prompts are invoked; no render was made, because Draw.io Desktop was not available; `validate.yml` was not run on GitHub and no Python 3.12 run was made (syntax was parsed as 3.12 only). Statements about what draw.io does with malformed input (text beside an inline model, a second root) come from review, not from running draw.io. The root `apm.yml` pins this pack at tag `aws-expert-designer-v1.7.0`, which does not exist until the owner cuts the release.

Open for the owner: the older examples that show a repair and a reflow were written before the manifest rule and carry a note instead of a rewrite; whether an edge's connection points should count as routing in a REFLOW (today they are style and need an UPDATE) belongs with the layout modes of a later work package.

## Version 1.8.0: targeted editor and visual quality (2026-12-08)

The shared draw.io foundation moved to 1.3.0 and gained two provider-neutral skills, which ship byte-identical in the five packs that carry the foundation: `drawio-xml-authoring` and `drawio-visual-quality-and-preservation`. `drawio-core-generation` routes to both by name. This pack now ships ten skills: five AWS skills and five shared ones.

- **Nothing was renamed or deleted.** `aws-xml-authoring` is kept. The structure of the file, stable cell IDs and the targeted editor belong to the shared `drawio-xml-authoring`; `aws-xml-authoring` holds the AWS invariants for the cells that skill writes (containment, icon forms, edges) and says so in its first paragraph.
- **Targeted editor.** `drawio-xml-authoring` ships `scripts/edit_drawio.py`. It applies one edit per property of one cell to the original's bytes, under the approved change manifest, runs the semantic diff of `diagram-validation-and-evidence` itself and withdraws a result that fails it. Exit 0 is written and verified, 1 is failed and withdrawn, 2 is `EDIT_NOT_APPLIED`. UPDATE, REPAIR and REFLOW in this pack now make their change with it; a change it has no operation for is still made by hand and compared with `diff_drawio.py`.
- **Layout modes.** `drawio-visual-quality-and-preservation` defines COMPACT, STANDARD and DETAILED (12, 25 and 40 provider icons on a page), chooses one before a new diagram is drawn and records it as `layoutMode`. An existing diagram keeps its mode; another mode is a REFLOW or a REBUILD the user asked for. `aws-layout-and-composition` gained a "Layout modes" section with the AWS values: 48x48 icons in every mode, 220 px by 160 px slots in COMPACT and DETAILED, the skill's existing defaults in STANDARD, fonts of 12 or larger in COMPACT, every flow labelled and a legend always in DETAILED, and a communication matrix from eight flows. No existing layout rule was removed or weakened, and the skill's frontmatter is unchanged.
- **Visual corrections are targeted edits.** The shared skill's `scripts/check_visual.py` reads a diagram and reports icon proportions, icon size, overlaps, containment, spacing, grid, fonts, routes, legends and the mode's budget. Each finding is corrected on the cells it names with one editor operation, never by regenerating the file or running an automatic layout. `aws-icons-and-visual-language` gained one sentence that sends an icon correction in an existing diagram through the two shared skills.
- **Protocols and ports are never invented.** One is written on an edge only when the requirement, the infrastructure code or the user states it. The communication matrix (`check_visual.py --matrix`) reads only edge labels and prints `not stated` otherwise.
- **This pack: routing.** The agent names both skills in its routing step, chooses the mode before a new diagram (new point 10), forbids invented protocols and ports (new point 11) and, under "Existing diagrams", keeps the mode and treats a visual correction as a targeted edit. All eight prompts name `drawio-xml-authoring`, `aws-xml-authoring` and `drawio-visual-quality-and-preservation`: the three CREATE prompts choose and record the mode and run the visual check; update, reflow and repair use the editor; review runs the read-only visual check and the matrix; export reports visual findings and never edits. No prompt was added.
- **This pack: records.** `compatibility/capability-map.yml`, `tests/capability-coverage.yml`, `tests/trigger-cases.yml` (new cases `choose-layout-mode`, `keep-layout-mode`, `correct-icon-in-place` and `communication-matrix`), `docs/PROMPT_INVENTORY.md` and `README.md` list the two skills. `examples/incremental-update-workflow.md` gained a section that records a real run of this pack's editor and visual checker on a copy of the skeleton; the other examples carry a short note where they predate 1.8.0.
- **This pack: tests.** `tests/test_targeted_edit.py` runs this pack's own `edit_drawio.py`, `diff_drawio.py`, `check_drawio.py` and `check_visual.py` on temporary copies of the skeleton and the fixture, written as bytes. It covers a label and geometry update that changes only the named lines, connectors that stay byte-identical when a node moves, a two-page copy and an extra layer, a localized REFLOW, an icon correction with the style `check_drawio.py --find` prints, mode selection, a regenerated file and an unapproved manifest (both refused), an edit outside the manifest (withdrawn), and a matrix that reads `not stated`. It also checks the routing text.
- **Corrections to earlier statements.** The "Gap fill 2026-10-18" list above says that `aws-xml-authoring` defines repair and normalization: from 1.8.0 the repair operations are the shared editor's, and `aws-xml-authoring` adds the AWS checklist. The 1.7.0 section says the comparison is run after the edit: with the editor it runs as part of the edit. `examples/incremental-update-workflow.md` labelled a designed edge "TCP 6379"; under the rule above that label would now need a source, and the example says so.
- **Not changed.** The pack version (already 1.8.0), the icon catalog, the icon preferences, the skeleton, the fixtures, every `.drawio` file and the five synchronized skill folders.

Known limits, observed while writing the tests on 2026-12-08 with this pack's scripts:

- A limit found while writing these tests, and since closed in the shared validator (1.3.0): the semantic diff used to compare meaning only, so a file that was parsed and written out again with every ID, attribute and coordinate kept passed it. It now also compares the text of every cell whose meaning did not change, lists a rewritten cell as `REWRITTEN` and fails; `--meaning-only` is the stated exception for a file the user saved from draw.io. The editor's byte-level guarantee is still asserted line by line in the tests.
- `edit_drawio.py --dry-run` works with a `PROPOSED` manifest only when the manifest already has `approval_reference`; without it the result is `EDIT_NOT_APPLIED`.
- `check_visual.py` judges stored geometry and styles. It does not see label width, wrapped text or the path of an edge without waypoints.

Evidence and what was not verified: see `VALIDATION_REPORT.md` for this pack's validation and its test run. Not verified: how a model behaves when the agent and the prompts are invoked; no render was made, because Draw.io Desktop was not used in this work; `validate.yml` was not run on GitHub and no Python 3.12 run was made. The root `apm.yml` pins this pack at tag `aws-expert-designer-v1.8.0`, which does not exist until the owner cuts the release.

## Version 1.8.1: the pack owns its Draw.io skills (2026-12-08)

The five Draw.io skills are now owned by this pack: `drawio-core-generation`, `drawio-xml-authoring`, `drawio-visual-quality-and-preservation`, `diagram-validation-and-evidence` and `drawio-render-export-and-review`, under `.apm/skills/`. The central copy in the repository's `shared-primitives/` folder and its `foundation.json` were removed on 2026-12-08, and `tooling/sync_shared.py` no longer copies these skills. The repository's record is `docs/architecture/DRAWIO_WP0_DECISION_LOG.md`, section "Pack-owned Draw.io skills: the foundation is retired (2026-12-08)".

- **Ownership.** A change to one of the five skills is made in this pack's copy, tested by this pack and released with this pack's version. No foundation version exists; foundation 1.3.0 was the last.
- **Reading the earlier sections.** Sections above that call these skills shared or synchronized, say they come from `shared-primitives/` and are never edited in the pack, give a foundation version, or cite `sync_shared.py --check` as evidence describe the arrangement up to 1.8.0. They no longer apply. `shared-primitives/diagram-facts.json`, named above, is now `tooling/diagram-facts.json`.
- **Wording correction.** One sentence in each of the five `SKILL.md` files said the skill "ships unchanged in the AWS, Azure and Google Cloud architect packs and the AWS and Azure designer packs". It now names the Google Cloud designer pack too and says each pack owns and maintains its own copy. `drawio-xml-authoring` also names `google-cloud-xml-authoring`. The other packs that ship these skills carry the same corrected text.
- **Installing with another cloud pack.** The AWS, Azure and Google Cloud architect and designer packs install these skills under the same names into the same folder, so the pack installed last overwrites the others' copies. While the copies are identical that changes nothing. `tooling/check_collisions.py --strict`, which the `validate` workflow runs, fails when same-named copies differ, so a change to this pack's copy is either carried into the other packs that ship the skill or the skill is renamed.
- **Not changed.** The scripts, the icon catalog, the icon preferences, the reference files, the prompts, the agent, the templates and the fixtures are byte-identical to 1.8.0. Apart from this file, the change touches the five `SKILL.md` files, the version in `apm.yml` and the title line of `AGENT-PACK-README.md`.

Not verified: this section records no test run, install check or pipeline run. Nothing was pushed, tagged or released. The root `apm.yml` pins this pack at tag `aws-expert-designer-v1.8.1`, which does not exist until the owner cuts the release.
