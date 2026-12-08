# Prompt inventory

There are eight prompts, one per primary workflow, all in `.apm/prompts/` and all aimed at the `aws-expert-designer` agent. Each prompt states its inputs, the skills it applies and its expected output. Each one follows the always-on `aws-expert-designer-contract` instruction for the completion report and evidence labels. Prompts reference only installed content: skill names and that instruction.

| Prompt | Workflow | Skills applied | Expected output | Worked example |
|---|---|---|---|---|
| design-aws-diagram.prompt.md | Design from written requirements (interactive design mode) | drawio-core-generation, aws-architecture-design, aws-architecture-patterns, aws-icons-and-visual-language, drawio-visual-quality-and-preservation, aws-layout-and-composition, drawio-xml-authoring, aws-xml-authoring, diagram-validation-and-evidence, drawio-render-export-and-review | New `.drawio`, companion report, completion report | examples/requirements-to-drawio-workflow.md |
| diagram-from-infrastructure-code.prompt.md | Reconstruction from CloudFormation, CDK or Terraform (source-derived mode) | aws-architecture-design, drawio-core-generation, aws-icons-and-visual-language, drawio-visual-quality-and-preservation, aws-layout-and-composition, drawio-xml-authoring, aws-xml-authoring, aws-architecture-patterns, diagram-validation-and-evidence, drawio-render-export-and-review | `.drawio`, source-to-element evidence matrix, relationships needing runtime evidence, completion report | examples/terraform-derived-diagram-workflow.md, examples/cdk-source-blocked-workflow.md |
| model-aws-architecture-pattern.prompt.md | A recognizable AWS pattern drawn honestly | aws-architecture-patterns, aws-architecture-design, drawio-visual-quality-and-preservation, aws-layout-and-composition, aws-icons-and-visual-language, drawio-core-generation, drawio-xml-authoring, aws-xml-authoring, diagram-validation-and-evidence, drawio-render-export-and-review | Pattern diagram with legend, deviations and unresolved assumptions, completion report | examples/multi-region-pattern-workflow.md |
| update-aws-diagram.prompt.md | UPDATE: change named parts of an existing diagram under an approved change manifest | drawio-core-generation, aws-architecture-design, aws-icons-and-visual-language, aws-layout-and-composition, drawio-visual-quality-and-preservation, drawio-xml-authoring, aws-xml-authoring, diagram-validation-and-evidence, drawio-render-export-and-review | Updated file with the original kept, approved manifest, semantic diff result, baseline findings, completion report | examples/incremental-update-workflow.md |
| review-aws-diagram.prompt.md | Read-only review of an existing diagram | diagram-validation-and-evidence, drawio-core-generation, drawio-xml-authoring, aws-xml-authoring, aws-icons-and-visual-language, aws-architecture-patterns, drawio-visual-quality-and-preservation, aws-layout-and-composition, drawio-render-export-and-review | Located findings, with the static visual findings and, for a DETAILED diagram or on request, the communication matrix with evidence, impact and correction; checks run; completion report | examples/diagram-review-workflow.md |
| repair-aws-drawio-xml.prompt.md | Structural repair or normalization of `.drawio` XML | drawio-xml-authoring, aws-xml-authoring, drawio-core-generation, aws-icons-and-visual-language, drawio-visual-quality-and-preservation, aws-architecture-design, diagram-validation-and-evidence, drawio-render-export-and-review | Repaired file, approved manifest, semantic diff result, change list, corrections left for an UPDATE, completion report | examples/repair-reflow-export-workflow.md |
| reflow-aws-diagram-layout.prompt.md | Layout, routing and readability reflow | drawio-visual-quality-and-preservation, aws-layout-and-composition, drawio-xml-authoring, aws-xml-authoring, drawio-core-generation, aws-icons-and-visual-language, drawio-render-export-and-review, diagram-validation-and-evidence | Reflowed file, approved manifest, semantic diff result, before-and-after account, completion report | examples/repair-reflow-export-workflow.md |
| export-drawio-diagram.prompt.md | Export to PNG, SVG, PDF or JPG with renderer review | diagram-validation-and-evidence, drawio-core-generation, drawio-render-export-and-review, drawio-visual-quality-and-preservation, aws-layout-and-composition, drawio-xml-authoring, aws-xml-authoring | Exports, render record, completion report; static checks only when Draw.io Desktop is absent | examples/repair-reflow-export-workflow.md |

## Operations

Each prompt serves one operation, as `drawio-core-generation` defines them: design, derive and pattern are CREATE; update is UPDATE; repair is REPAIR; reflow is REFLOW; review is REVIEW; export is EXPORT. No prompt performs a REBUILD: replacing an existing diagram needs the user's explicit authorization for that diagram, and the agent then builds it with the CREATE workflow. UPDATE, REPAIR and REFLOW need a change manifest approved before the first write, make the change with the targeted editor of `drawio-xml-authoring` (`scripts/edit_drawio.py`) and end with `diff_drawio.py`, which that editor runs itself. The three CREATE prompts choose a layout mode (COMPACT, STANDARD or DETAILED) before drawing; every prompt on an existing diagram keeps the mode the diagram has.

## Skill coverage

Every skill is applied by at least one prompt. `drawio-core-generation` and `diagram-validation-and-evidence` appear in all eight, because the agent always uses them. Review and export use the core skill's output contract as the standard they check against.

| Skill | Prompts |
|---|---|
| drawio-core-generation | all eight |
| aws-architecture-design | design-aws-diagram, diagram-from-infrastructure-code, model-aws-architecture-pattern, update-aws-diagram, repair-aws-drawio-xml |
| aws-architecture-patterns | design-aws-diagram, diagram-from-infrastructure-code, model-aws-architecture-pattern, review-aws-diagram |
| aws-icons-and-visual-language | all except export-drawio-diagram |
| aws-layout-and-composition | design-aws-diagram, diagram-from-infrastructure-code, model-aws-architecture-pattern, update-aws-diagram, review-aws-diagram, reflow-aws-diagram-layout, export-drawio-diagram |
| aws-xml-authoring | all eight: the AWS invariants of the cells written or checked |
| drawio-xml-authoring | all eight: file structure and stable IDs in the three CREATE prompts; the targeted editor `scripts/edit_drawio.py` in update, repair and reflow; the structure checklist in review; named as the follow-up route in export |
| drawio-visual-quality-and-preservation | all eight: mode selection in design, derive and pattern; the diagram's mode kept and `check_visual.py --baseline` in update, repair and reflow; the read-only visual check and the communication matrix in review; findings reported, not corrected, in repair and export |
| diagram-validation-and-evidence | all eight |
| drawio-render-export-and-review | all eight, when Draw.io Desktop is available |

## Templates the prompts produce

The templates are not installed. They are reference forms for people and for copying into a repository.

| Template | Produced by |
|---|---|
| templates/diagram-brief.md | The framing step of every workflow |
| templates/diagram-companion-report.md | design-aws-diagram, diagram-from-infrastructure-code, model-aws-architecture-pattern, repair-aws-drawio-xml |
| templates/diagram-review-findings.md | review-aws-diagram |
| templates/export-and-render-record.md | export-drawio-diagram, plus the render step of the other workflows |
| templates/completion-report.md | Every workflow |
| templates/aws-diagram-skeleton.drawio | A starting file for design-aws-diagram and model-aws-architecture-pattern |

## How APM installs prompts

APM installs the prompts as Copilot prompt files, which honour the `agent` field, and as Claude Code commands. Claude Code drops the `agent` key with a warning, because its commands support only `description`, `input`, `allowed-tools`, `model` and `argument-hint`. At user scope (`apm install -g`), APM deploys prompts for Copilot and none for Codex. A user of a client without prompts invokes `aws-expert-designer` directly and names the workflow.
