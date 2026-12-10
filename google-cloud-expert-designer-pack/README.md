# Google Cloud Expert Designer Pack

Portable Agent/Skill package for producing correct Google Cloud architecture diagrams in Draw.io. The canonical source combines reusable Draw.io mechanics with Google Cloud-specific architecture semantics, the rules for draw.io's current Google Cloud icon library (`gcp3`), boundaries, patterns, layout, and evidence.

The designer draws and checks diagrams. It does not choose the architecture: service selection, sizing, security design and cost belong to the architect or to the user's approved design. It is a separate product from the Google Cloud Architect pack (`google-cloud-architect-pack`) and does not need it at runtime; the two can be installed together.

## Build outputs

The archives are not committed. Build them from this pack's folder with the shared tooling:

```text
python ../tooling/build_pack.py .
```

It writes these files under `dist/`:

- `google-cloud-expert-designer-full-pack.zip` — every source file in the pack.
- `google-cloud-expert-designer-canonical.zip` — `apm.yml` and `.apm/`.
- `google-cloud-expert-designer-prompt.zip` — the pack-authoring prompt.
- `google-cloud-expert-designer-validation.zip` — `VALIDATION_REPORT.md`, `compatibility/`, `tests/` and `templates/`.
- `google-cloud-expert-designer-skills.zip` — one `skill.zip` per Skill, also under `dist/skills/<skill>/`.
- `<target>-google-cloud-expert-designer.zip` — one package for each target in `apm.yml`. This step needs the APM CLI; `--no-vendor` skips it.
- `SHA256SUMS.txt` — a checksum for every archive.

## Workflows

Invoke the `google-cloud-expert-designer` agent directly, or start from one of the eight workflow prompts in `.apm/prompts/`. Copilot installs them as prompt files and Claude Code installs them as commands. Every workflow ends with the completion report defined by the always-on `google-cloud-expert-designer-contract` instruction.

| Prompt | Use it to |
|---|---|
| `design-google-cloud-diagram` | design a new diagram from written requirements |
| `derive-google-cloud-diagram-from-infrastructure` | derive a diagram from Terraform, Kubernetes manifests or deployment configuration, labeling observed versus inferred |
| `model-google-cloud-architecture-pattern` | draw a VPC or Shared VPC, serverless, GKE, event-driven, data, hybrid, CI/CD or multi-region pattern honestly |
| `update-google-cloud-diagram` | change named parts of an existing diagram under an approved change manifest, without regenerating the rest |
| `review-google-cloud-diagram` | review an existing diagram read-only, with located findings |
| `repair-google-cloud-drawio-xml` | repair named structural defects, cell by cell, under an approved change manifest |
| `reflow-google-cloud-diagram-layout` | fix spacing, routing and readability of the cells an approved change manifest names |
| `export-google-cloud-diagram` | export PNG, SVG, PDF or JPG through Draw.io Desktop and review the render |

`docs/PROMPT_INVENTORY.md` maps each prompt to its skills, outputs and worked example.

Every task is one of seven operations: CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT or REBUILD. A task on an existing diagram is an UPDATE unless the user names another operation. No prompt performs a REBUILD: it needs the user's explicit authorization for that diagram.

## Skills

Ten skills ship in `.apm/skills/`. Five are this pack's Google Cloud skills and five are provider-neutral Draw.io skills. The pack owns its copy of all ten: nothing is synchronized from a central folder, and a change to one is made here and released with this pack. Five other packs in this repository ship skills under the same five provider-neutral names; see `docs/DESIGN_DECISIONS.md` for what that means when two of them are installed together.

| Skill | Kind | Owns |
|---|---|---|
| `google-cloud-architecture-design` | Google Cloud | the diagram model, its scope facts and its evidence labels |
| `google-cloud-architecture-patterns` | Google Cloud | honest modelling of recognizable Google Cloud patterns |
| `google-cloud-icons-and-visual-language` | Google Cloud | the house style on top of draw.io's current Google Cloud icons, and the house boundary styles |
| `google-cloud-layout-and-composition` | Google Cloud | spacing, hierarchy and routing, and the Google Cloud values of each layout mode |
| `google-cloud-xml-authoring` | Google Cloud | the Google Cloud invariants of the cells written: containment, icon styles, edges |
| `drawio-core-generation` | provider-neutral | the operation (CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT, REBUILD) and the change manifest rule |
| `drawio-xml-authoring` | provider-neutral | file structure, stable cell IDs and the targeted editor `scripts/edit_drawio.py`, which changes the named cells of an existing diagram and leaves every other byte alone |
| `drawio-visual-quality-and-preservation` | provider-neutral | the COMPACT, STANDARD and DETAILED layout modes, the static visual check `scripts/check_visual.py`, targeted visual corrections and the communication matrix |
| `diagram-validation-and-evidence` | provider-neutral | `check_drawio.py`, the icon catalog, and `diff_drawio.py` with the change manifest |
| `drawio-render-export-and-review` | provider-neutral | export through Draw.io Desktop and review of the render |

## What the designer keeps true

- **Scope.** Ownership nests organization > folder > project. A project is an ownership, billing and IAM scope, not a network. A VPC network is global: its frame sits in its project and is never drawn inside a region. A subnet is regional: its frame sits in a region frame of its VPC network and is never drawn inside a zone. A zone belongs to one region and holds zonal resources only.
- **Shared VPC.** The host project owns the network. Each service project's resources stay in that service project's frame and are joined to the host project's subnets by labelled edges.
- **Where regional and global resources go.** Cloud NAT and Cloud Router are regional and sit in the region frame, not in a subnet or a zone. A global external Application Load Balancer sits at project level, outside every region frame. Cloud SQL reached through private services access runs in a Google-managed network and is drawn in a location-only region frame, outside the VPC network.
- **Icons.** Every icon style is copied whole from draw.io's current Google Cloud library, "Google Cloud Platform" `gcp3` (`shape=mxgraph.gcp3.<name>`): 19 core product icons with `fillColor=#4285f4` and 26 category icons with `fillColor=#9aa0a6`. A product without a core icon uses its category's icon, and the label names the product. `mxgraph.gcp2.*`, `mxgraph.gcp.*` and the embedded "GCP Icons" images are legacy. Gemini has no official icon and is drawn as a labelled neutral shape. Icons keep the palette's proportions with the longer side 48 px; they are not forced to 48x48.
- **Boundaries.** The `gcp3` library has no boundary shapes, so every boundary is a plain labelled container in the house styles of the visual rules reference in `google-cloud-icons-and-visual-language`.
- **Layout modes.** COMPACT, STANDARD or DETAILED is chosen before a new diagram is drawn; STANDARD is the default. An existing diagram keeps its mode.
- **Existing diagrams.** UPDATE, REPAIR and REFLOW need a change manifest approved before the first write. The semantic diff classifies every difference as AUTHORIZED, DEPENDENT or UNEXPECTED, and one UNEXPECTED change fails the task.
- **No invented facts.** A protocol, a port, an encryption setting or a direction is written only when the requirement, the infrastructure code or the user states it. Otherwise the communication matrix says `not stated`.

Google's icon page, https://cloud.google.com/icons, is the authority for which icons are current. The draw.io library is a copy of it maintained by the draw.io project, not by Google.

## Examples and templates

`examples/` holds seven synthetic walkthroughs. `incremental-update-workflow.md` shows an UPDATE with its change manifest, the targeted editor and the semantic diff, followed by the visual check and the communication matrix. Each one ends with a completion report in the contract's format. `source-blocked-workflow.md` shows a blocked, unverified outcome: a derivation that needs Terraform remote state and credentials nobody authorized.

`templates/` holds the documents the workflows produce:

- diagram brief
- companion report with evidence matrices
- review findings
- export and render record
- completion report
- `google-cloud-diagram-skeleton.drawio`, a starting file built from draw.io's Google Cloud library styles and the house boundary styles: an organization and one project, a global VPC network with one region, one regional subnet and two zones with Compute Engine instances, a global external Application Load Balancer at project level, a regional Cloud NAT gateway, Cloud SQL in a location-only region frame reached through private services access, an auxiliary-services frame, a step badge and a legend

Templates and examples are reference material for people. They are not installed with the agent.

## Build and validate

From the pack repository root, which holds the shared tooling:

```text
python tooling/skill_coverage.py google-cloud-expert-designer-pack
python tooling/validate_pack.py google-cloud-expert-designer-pack --install-check
python tooling/build_pack.py google-cloud-expert-designer-pack
```

The validator writes `VALIDATION_REPORT.md` unless it is given `--no-report`. It also runs the pack's tests in `tests/`: `test_drawio_assets.py` for the skeleton and the test fixtures, `test_google_cloud_scopes.py` for the resource hierarchy, the global VPC network, regional subnets and Shared VPC ownership in the pack's own diagrams, `test_incremental_edit.py` and `test_targeted_edit.py` for this pack's own copies of `diff_drawio.py`, `edit_drawio.py` and `check_visual.py`, and `test_operation_routing.py` for the routing text. `--install-check` needs the APM command line.

To check a single diagram, run the checker that ships with this pack's `diagram-validation-and-evidence` skill:

```text
python google-cloud-expert-designer-pack/.apm/skills/diagram-validation-and-evidence/scripts/check_drawio.py --strict <file.drawio>
```

It checks the XML structure, IDs, parents and edges, and matches every AWS, Azure and Google Cloud icon against draw.io's catalog; `--strict` fails legacy and retired icons as well as unknown ones. `check_drawio.py --find "<product or category>"` prints the library style to copy. The checker does not judge Google Cloud scope, and neither does `check_visual.py` or `diff_drawio.py`. No script that ships in this pack validates Google Cloud containment: a VPC network drawn inside a region, a subnet inside a zone, a zone outside its region, a project nested in another project, or a Shared VPC diagram that draws a service project's resources inside the host project, or gives the VPC network to a service project, passes all three scripts. Shared VPC ownership in particular is carried only by frame parents, labels and labelled edges, which the scripts read as ordinary cells. These errors are caught by the skills' rules and checklist and by review. `tests/test_google_cloud_scopes.py` checks the rules, but only on the diagrams this pack ships; it is a development test, it is not installed, and it does not check a diagram you draw. For icon proportions, spacing, fonts, routes, the layout mode and the communication matrix, run `check_visual.py` from the `drawio-visual-quality-and-preservation` skill the same way; it reads the file and never writes it. The build is deterministic and does not call Google Cloud, Draw.io, or modify external systems. Static validation does not prove visual legibility in a renderer, the topology of a live organization or project, IAM effectiveness, cost behavior, or production safety.

## Rendering prerequisite

For true PNG/SVG/PDF render checks, install Draw.io Desktop: the installer, or the Microsoft Store build, whose executable is `app\draw.io.exe` inside the package folder that `Get-AppxPackage *draw.io*` reports. Without it, the pack can still run the checker above and its packaging checks, but the report must say that visual rendering was not executed.

## Design boundary

This pack had no user-supplied source files. Its structure was adapted from this repository's AWS and Azure Expert Designer packs, and its Google Cloud facts come from the sources listed in `docs/SOURCE_TRACEABILITY.md`. The current public Draw.io skill is reused as the generic foundation through the five shared skills; the canonical pack adds Google Cloud architecture semantics, `gcp3` icon rules, house boundary styles, layout invariants and evidence contracts instead of copying a large generic prompt into every Skill. Other providers in the same diagram are drawn by the shared skills: AWS and Azure components use their own provider's current icons, and only custom applications, teams and third-party or on-premises systems get labelled neutral shapes.
