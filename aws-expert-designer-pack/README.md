# AWS Expert Designer Pack

Portable Agent/Skill package for producing correct AWS architecture diagrams in Draw.io. The canonical source combines reusable Draw.io mechanics with AWS-specific architecture semantics, AWS4 icon rules, boundaries, patterns, layout, and evidence.

## Build outputs

The archives are not committed. Build them from this pack's folder with the shared tooling:

```text
python ../tooling/build_pack.py .
```

It writes these files under `dist/`:

- `aws-expert-designer-full-pack.zip` — every source file in the pack.
- `aws-expert-designer-canonical.zip` — `apm.yml` and `.apm/`.
- `aws-expert-designer-prompt.zip` — the pack-authoring prompt.
- `aws-expert-designer-validation.zip` — `VALIDATION_REPORT.md`, `compatibility/`, `tests/` and `templates/`.
- `aws-expert-designer-skills.zip` — one `skill.zip` per Skill, also under `dist/skills/<skill>/`.
- `<target>-aws-expert-designer.zip` — one package for each target in `apm.yml`. This step needs the APM CLI; `--no-vendor` skips it.
- `SHA256SUMS.txt` — a checksum for every archive.

## Workflows

Invoke the `aws-expert-designer` agent directly, or start from one of the eight workflow prompts in `.apm/prompts/`. Copilot installs them as prompt files and Claude Code installs them as commands. Every workflow ends with the completion report defined by the always-on `aws-expert-designer-contract` instruction.

| Prompt | Use it to |
|---|---|
| `design-aws-diagram` | design a new diagram from written requirements |
| `diagram-from-infrastructure-code` | derive a diagram from CloudFormation, CDK or Terraform, labeling observed versus inferred |
| `model-aws-architecture-pattern` | draw a VPC, serverless, container, data, hybrid, CI/CD or multi-Region pattern honestly |
| `update-aws-diagram` | change named parts of an existing diagram under an approved change manifest, without regenerating the rest |
| `review-aws-diagram` | review an existing diagram read-only, with located findings |
| `repair-aws-drawio-xml` | repair named structural defects, cell by cell, under an approved change manifest |
| `reflow-aws-diagram-layout` | fix spacing, routing and readability of the cells an approved change manifest names |
| `export-drawio-diagram` | export PNG, SVG, PDF or JPG through Draw.io Desktop and review the render |

`docs/PROMPT_INVENTORY.md` maps each prompt to its skills, outputs and worked example.

## Skills

Ten skills ship in `.apm/skills/`. Five are this pack's AWS skills and five are provider-neutral Draw.io skills. The pack owns its copy of all ten; five other packs in this repository ship skills under the same five provider-neutral names, and `docs/DESIGN_DECISIONS.md` says what that means when two of them are installed together.

| Skill | Kind | Owns |
|---|---|---|
| `aws-architecture-design` | AWS | the architecture model and its evidence labels |
| `aws-architecture-patterns` | AWS | honest modelling of recognizable AWS patterns |
| `aws-icons-and-visual-language` | AWS | the house style on top of draw.io's AWS library icons and group styles |
| `aws-layout-and-composition` | AWS | spacing, hierarchy and routing, and the AWS values of each layout mode |
| `aws-xml-authoring` | AWS | the AWS invariants of the cells written: containment, icon forms, edges |
| `drawio-core-generation` | shared | the operation (CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT, REBUILD) and the change manifest rule |
| `drawio-xml-authoring` | shared | file structure, stable cell IDs and the targeted editor `scripts/edit_drawio.py`, which changes the named cells of an existing diagram and leaves every other byte alone |
| `drawio-visual-quality-and-preservation` | shared | the COMPACT, STANDARD and DETAILED layout modes, the static visual check `scripts/check_visual.py`, targeted visual corrections and the communication matrix |
| `diagram-validation-and-evidence` | shared | `check_drawio.py`, the icon catalog, and `diff_drawio.py` with the change manifest |
| `drawio-render-export-and-review` | shared | export through Draw.io Desktop and review of the render |

## Examples and templates

`examples/` holds seven synthetic walkthroughs. `incremental-update-workflow.md` shows an UPDATE with its change manifest and semantic diff, made by hand and again with the targeted editor, followed by the visual check and the communication matrix. Each one ends with a completion report in the contract's format. `cdk-source-blocked-workflow.md` shows a blocked, unverified outcome.

`templates/` holds the documents the workflows produce:

- diagram brief
- companion report with evidence matrices
- review findings
- export and render record
- completion report
- `aws-diagram-skeleton.drawio`, a starting file built from draw.io's AWS library styles: account, Region, VPC, two Availability Zones with public and private subnets, sample icons, Amazon S3 in the Region outside the VPC reached through an S3 gateway endpoint, an auxiliary-services frame and a legend

Templates and examples are reference material for people. They are not installed with the agent.

## Build and validate

From the pack repository root, which holds the shared tooling:

```text
python tooling/skill_coverage.py aws-expert-designer-pack
python tooling/validate_pack.py aws-expert-designer-pack --install-check
python tooling/build_pack.py aws-expert-designer-pack
```

The validator writes `VALIDATION_REPORT.md` unless it is given `--no-report`. It also runs the pack's tests: `tests/test_incremental_edit.py` and `tests/test_targeted_edit.py`, which run this pack's own `diff_drawio.py`, `edit_drawio.py` and `check_visual.py` on temporary copies of the skeleton and the fixture, and `tests/test_drawio_assets.py`, which checks the skeleton and the test fixture with the shared checker in strict mode and fails on hand-typed boundary styles, stripped icon styles, children under a `container=0` frame, unlabelled edges, or an AWS icon outside every Region frame other than an external actor.

To check a single diagram, run the checker that ships with the shared `diagram-validation-and-evidence` skill:

```text
python aws-expert-designer-pack/.apm/skills/diagram-validation-and-evidence/scripts/check_drawio.py --strict <file.drawio>
```

It checks the XML structure, IDs, parents and edges, and matches every AWS, Azure and Google Cloud icon against draw.io's catalog; `--strict` fails legacy and retired icons as well as unknown ones. For icon proportions, spacing, fonts, routes, the layout mode and the communication matrix, run `check_visual.py` from the `drawio-visual-quality-and-preservation` skill the same way; it reads the file and never writes it. The build is deterministic and does not call AWS, Draw.io, or modify external systems. Static validation does not prove visual legibility in a renderer, live account topology, IAM effectiveness, cost behavior, or production safety.

## Rendering prerequisite

For true PNG/SVG/PDF render checks, install Draw.io Desktop: the installer, or the Microsoft Store build, whose executable is `app\draw.io.exe` inside the package folder that `Get-AppxPackage *draw.io*` reports. Without it, the pack can still run the checker above and its packaging checks, but the report must say that visual rendering was not executed.

## Design boundary

The supplied AWS files are reference material. Duplicate exports are consolidated. The current public Draw.io skill is reused as the generic foundation; the canonical pack adds AWS-specific architecture semantics, AWS4 icon rules, layout invariants, and evidence contracts instead of copying a large generic prompt into every Skill.
