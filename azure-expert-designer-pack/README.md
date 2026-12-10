# Azure Expert Designer Pack

Portable Agent/Skill package for producing correct Azure architecture diagrams in Draw.io. The canonical source uses a thin routing Agent and ten focused Skills so generic Draw.io mechanics, Azure semantics, layout, XML, visual quality, templates, rendering, and evidence are loaded only when relevant.

## Skills

Five Skills are this pack's own and carry the Azure rules: `azure-architecture-design`, `azure-architecture-patterns`, `azure-icons-and-visual-language`, `azure-xml-authoring` (the Azure XML invariants and `references/azure-xml-checklist.md`) and `drawio-layout-and-composition` (spacing, routing and the Azure values for each layout mode).

Five are provider-neutral Draw.io skills that this pack owns in its own copy (five other packs ship skills under the same names; see `docs/DESIGN_DECISIONS.md`): `drawio-core-generation` (operations and the change manifest), `drawio-xml-authoring` (file structure, stable IDs and the targeted editor `scripts/edit_drawio.py`, which changes the named cells of an existing diagram and leaves every other byte alone), `drawio-visual-quality-and-preservation` (the COMPACT, STANDARD and DETAILED layout modes, the static visual check `scripts/check_visual.py`, in-place visual corrections and the communication matrix), `diagram-validation-and-evidence` (the checker, the icon catalog and the semantic diff) and `drawio-render-export-and-review`.

## Build outputs

The archives are not committed. Build them from this pack's folder with the shared tooling:

```text
python ../tooling/build_pack.py .
```

It writes these files under `dist/`:

- `azure-expert-designer-full-pack.zip` — every source file in the pack.
- `azure-expert-designer-canonical.zip` — `apm.yml` and `.apm/`.
- `azure-expert-designer-prompt.zip` — the pack-authoring prompt.
- `azure-expert-designer-validation.zip` — `VALIDATION_REPORT.md`, `compatibility/`, `tests/` and `templates/`.
- `azure-expert-designer-skills.zip` — one `skill.zip` per Skill, also under `dist/skills/<skill>/`.
- `<target>-azure-expert-designer.zip` — one package for each target in `apm.yml`. This step needs the APM CLI; `--no-vendor` skips it.
- `SHA256SUMS.txt` — a checksum for every archive.

## Prompts, examples and templates

- `.apm/prompts/`: nine installed prompts, one per primary workflow. They cover designing from requirements, deriving from infrastructure source, modeling a pattern, updating named parts of an existing diagram under an approved change manifest, reviewing a diagram, auditing a diagram against source, repairing XML, reflowing a layout, and exporting with a render review. `docs/PROMPT_INVENTORY.md` maps each prompt to its Skills, expected output and worked example.
- `examples/`: seven worked walkthroughs, each ending with a completion report in the contract format. `incremental-update-workflow.md` shows an UPDATE with its change manifest and semantic diff. `export-blocked-workflow.md` shows a blocked outcome, and `terraform-derived-diagram-workflow.md` shows a partly unverified one.
- `templates/`: the documents the workflows produce: diagram brief, source inventory, companion report, review findings and completion report. It also holds `azure-diagram-skeleton.drawio`, a starting file with real subscription, resource group, VNet and subnet containers, each with its scope icon in the top-left corner labelled with the frame's name; decorative region and global-resource frames with no child cells; a private endpoint in its subnet whose resource group differs from the VNet's; a private DNS zone with a VNet link; a label on every edge; and a legend for edge styles, boundaries, placeholders and numbered badges. Replace each dashed placeholder with an icon from draw.io's Azure library (ID `azure2`), copying the palette's full style as `check_drawio.py --find "<product>"` prints it, `image;aspect=fixed;html=1;align=center;fontSize=12;image=img/lib/azure2/<category>/<File_Name>.svg;` (the palette's `points` are optional connection points), at 48 px on the longest side. `drawio-core-generation`'s `references/providers.md` describes the library.

Templates and examples are pack documentation and are not installed. The installed prompts describe the documents they produce instead of pointing at these files.

## Build and validate

From this pack folder, using the tooling shared at the pack repository root:

```text
python ../tooling/validate_pack.py . --install-check
python ../tooling/build_pack.py .
```

The validator writes `VALIDATION_REPORT.md` unless `--no-report` is passed.

To check a single diagram, run the shared checker that ships in the `diagram-validation-and-evidence` Skill:

```text
python .apm/skills/diagram-validation-and-evidence/scripts/check_drawio.py --strict <file.drawio>
```

It checks the page layout, compression, root cells, IDs per page, parents, edges and geometry, and looks every AWS, Azure and Google Cloud icon up in its catalog of draw.io's palettes (draw.io 32.8.2): current, legacy, retired, wrong-form or unknown, plus the palette colours of AWS and Google Cloud icons. An Azure path in the wrong letter case, which draws a broken image, is an error. `--strict` turns legacy, retired and recoloured icons into errors. `--find "<product>"` prints the palette style to copy. The pack no longer ships its own Draw.io helper.

The validator also runs the pack's `tests/test_drawio_assets.py`. It runs that checker with `--strict` on `templates/azure-diagram-skeleton.drawio` and `tests/fixtures/minimal.drawio`, and checks what the checker does not decide for Azure: each icon keeps the palette style `--find` prints with `aspect=fixed` and only typography and label placement appended, at 48 px (24 px for a scope icon); no cell is parented to a `container=0` frame; no subnet sits inside a zone frame; scope icons and edges are labelled.

The build is deterministic and does not call Azure, Draw.io, or modify external systems. Static validation does not prove that a diagram is visually legible in a renderer, that an Azure service relationship is deployable, or that a live architecture is secure, resilient, or cost-effective.

## Rendering prerequisite

For true PNG/SVG/PDF render checks, Draw.io Desktop must be installed. It does not need to be on PATH: the `drawio-render-export-and-review` Skill also looks in the installer and per-user locations and finds the Microsoft Store build, whose executable is `app\draw.io.exe` inside the folder that `Get-AppxPackage *draw.io*` reports. Exports pass `-k`, SVG exports pass `--embed-svg-images`, and review exports never use `--layout` or `--normalize`. Without a renderer, the pack can still perform XML, schema, icon-catalog, ID, parentage, edge, and packaging checks, but the report must say that visual rendering was not executed.

## Design boundary

The supplied Azure Designer files are treated as reference material. Duplicate exports are consolidated. The current public Draw.io skill is treated as the generic upstream foundation; the canonical pack adds Azure-specific architecture semantics, Azure icon house style, layout invariants, and evidence contracts instead of copying a large generic prompt into every Skill.
