# Prompt inventory

There are eight prompts, one per primary workflow, all in `.apm/prompts/` and all aimed at the `google-cloud-expert-designer` agent. Each prompt states its inputs, the skills it applies and its expected output. Each one follows the always-on `google-cloud-expert-designer-contract` instruction for the completion report and evidence labels. Prompts reference only installed content: skill names and that instruction.

| Prompt | Workflow | Skills applied | Expected output | Worked example |
|---|---|---|---|---|
| design-google-cloud-diagram.prompt.md | Design from written requirements (interactive design mode) | drawio-core-generation, google-cloud-architecture-design, google-cloud-architecture-patterns, google-cloud-icons-and-visual-language, drawio-visual-quality-and-preservation, google-cloud-layout-and-composition, drawio-xml-authoring, google-cloud-xml-authoring, diagram-validation-and-evidence, drawio-render-export-and-review | New `.drawio`, companion report, completion report | examples/requirements-to-drawio-workflow.md |
| derive-google-cloud-diagram-from-infrastructure.prompt.md | Derivation from Terraform, Kubernetes manifests, and Cloud Run, Cloud Build or Cloud Deploy configuration (source-derived mode) | google-cloud-architecture-design, drawio-core-generation, drawio-visual-quality-and-preservation, google-cloud-icons-and-visual-language, google-cloud-layout-and-composition, drawio-xml-authoring, google-cloud-xml-authoring, google-cloud-architecture-patterns, diagram-validation-and-evidence, drawio-render-export-and-review | `.drawio`, source-to-element evidence matrix, relationships needing deployment or runtime evidence, completion report | examples/terraform-derived-diagram-workflow.md, examples/source-blocked-workflow.md |
| model-google-cloud-architecture-pattern.prompt.md | A recognizable Google Cloud pattern drawn honestly | google-cloud-architecture-patterns, google-cloud-architecture-design, drawio-visual-quality-and-preservation, google-cloud-layout-and-composition, google-cloud-icons-and-visual-language, drawio-core-generation, drawio-xml-authoring, google-cloud-xml-authoring, diagram-validation-and-evidence, drawio-render-export-and-review | Pattern diagram with legend, deviations and unresolved assumptions, completion report | examples/multi-region-pattern-workflow.md |
| update-google-cloud-diagram.prompt.md | UPDATE: change named parts of an existing diagram under an approved change manifest | drawio-core-generation, diagram-validation-and-evidence, google-cloud-architecture-design, google-cloud-icons-and-visual-language, google-cloud-layout-and-composition, drawio-visual-quality-and-preservation, drawio-xml-authoring, google-cloud-xml-authoring, drawio-render-export-and-review | Updated file with the original kept, approved manifest, semantic diff result, baseline findings, completion report | examples/incremental-update-workflow.md |
| review-google-cloud-diagram.prompt.md | REVIEW: read-only review of an existing diagram | diagram-validation-and-evidence, drawio-core-generation, drawio-xml-authoring, google-cloud-xml-authoring, google-cloud-icons-and-visual-language, google-cloud-architecture-patterns, google-cloud-architecture-design, drawio-visual-quality-and-preservation, google-cloud-layout-and-composition, drawio-render-export-and-review | Located findings with evidence, impact and correction, including the static visual findings and, for a DETAILED diagram or on request, the communication matrix; checks run; completion report | examples/diagram-review-workflow.md |
| repair-google-cloud-drawio-xml.prompt.md | REPAIR: structural repair or normalization of `.drawio` XML | drawio-core-generation, diagram-validation-and-evidence, drawio-xml-authoring, google-cloud-xml-authoring, google-cloud-icons-and-visual-language, drawio-visual-quality-and-preservation, google-cloud-architecture-design, drawio-render-export-and-review | Repaired file, approved manifest, semantic diff result, change list, corrections left for an UPDATE, completion report | examples/repair-reflow-export-workflow.md |
| reflow-google-cloud-diagram-layout.prompt.md | REFLOW: layout, routing and readability | drawio-core-generation, diagram-validation-and-evidence, drawio-visual-quality-and-preservation, google-cloud-layout-and-composition, drawio-xml-authoring, google-cloud-xml-authoring, google-cloud-icons-and-visual-language, drawio-render-export-and-review | Reflowed file, approved manifest, semantic diff result, account of what moved and why, completion report | examples/repair-reflow-export-workflow.md |
| export-google-cloud-diagram.prompt.md | EXPORT: PNG, SVG, PDF or JPG with renderer review | diagram-validation-and-evidence, drawio-core-generation, drawio-visual-quality-and-preservation, drawio-render-export-and-review, google-cloud-layout-and-composition, drawio-xml-authoring, google-cloud-xml-authoring | Exports, render record, completion report; static checks only when Draw.io Desktop is absent | examples/repair-reflow-export-workflow.md |

## Operations

Each prompt serves one operation, as `drawio-core-generation` defines them: design, derive and pattern are CREATE; update is UPDATE; repair is REPAIR; reflow is REFLOW; review is REVIEW; export is EXPORT. No prompt performs a REBUILD: replacing an existing diagram needs the user's explicit authorization for that diagram, and the agent then keeps the original and builds the replacement with the build workflow of `drawio-core-generation`. UPDATE, REPAIR and REFLOW need a change manifest approved before the first write, make the change with the targeted editor of `drawio-xml-authoring` (`scripts/edit_drawio.py`) and end with `diff_drawio.py`, which that editor runs itself. The three CREATE prompts choose a layout mode (COMPACT, STANDARD or DETAILED; STANDARD is the default) before drawing; every prompt on an existing diagram keeps the mode the diagram has. REVIEW and EXPORT never write the diagram.

## Skill coverage

Every skill is applied by at least one prompt. `drawio-core-generation` and `diagram-validation-and-evidence` appear in all eight, because the agent always uses them. Review and export use the core skill's output contract as the standard they check against.

| Skill | Prompts |
|---|---|
| drawio-core-generation | all eight |
| google-cloud-architecture-design | design-google-cloud-diagram, derive-google-cloud-diagram-from-infrastructure, model-google-cloud-architecture-pattern, update-google-cloud-diagram, review-google-cloud-diagram, repair-google-cloud-drawio-xml |
| google-cloud-architecture-patterns | design-google-cloud-diagram, derive-google-cloud-diagram-from-infrastructure, model-google-cloud-architecture-pattern, review-google-cloud-diagram |
| google-cloud-icons-and-visual-language | all except export-google-cloud-diagram |
| google-cloud-layout-and-composition | all except repair-google-cloud-drawio-xml |
| google-cloud-xml-authoring | all eight: the Google Cloud invariants of the cells written or checked |
| drawio-xml-authoring | all eight: file structure and stable IDs in the three CREATE prompts; the targeted editor `scripts/edit_drawio.py` in update, repair and reflow; the structure reference in review; named as the follow-up route in export |
| drawio-visual-quality-and-preservation | all eight: mode selection in design, derive and pattern; the diagram's mode kept and `check_visual.py --baseline` in update, repair and reflow; the read-only visual check and the communication matrix in review; findings reported, not corrected, in repair and export |
| diagram-validation-and-evidence | all eight |
| drawio-render-export-and-review | all eight, when Draw.io Desktop is available |

## Templates the prompts produce

The templates are not installed. They are reference forms for people and for copying into a repository.

| Template | Produced by |
|---|---|
| templates/diagram-brief.md | The framing step of every workflow |
| templates/diagram-companion-report.md | design-google-cloud-diagram, derive-google-cloud-diagram-from-infrastructure, model-google-cloud-architecture-pattern, and the change list of repair-google-cloud-drawio-xml |
| templates/diagram-review-findings.md | review-google-cloud-diagram |
| templates/export-and-render-record.md | export-google-cloud-diagram, plus the render step of the other workflows |
| templates/completion-report.md | Every workflow |
| templates/google-cloud-diagram-skeleton.drawio | A starting file for design-google-cloud-diagram and model-google-cloud-architecture-pattern |

## How APM installs prompts

APM installs the prompts as Copilot prompt files, which honour the `agent` field, and as Claude Code commands. Claude Code drops the `agent` key with a warning, because its commands support only `description`, `input`, `allowed-tools`, `model` and `argument-hint`. At user scope (`apm install -g`), APM deploys prompts for Copilot and none for Codex. A user of a client without prompts invokes `google-cloud-expert-designer` directly and names the workflow. These statements are carried over from the AWS and Azure Expert Designer packs' inventories and were not re-run for this pack.
