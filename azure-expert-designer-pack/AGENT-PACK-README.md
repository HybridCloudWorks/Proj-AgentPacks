# azure-expert-designer 1.8.2: artifact catalog

Every file in this pack, with its purpose and location. Contents are in the files themselves.

| ARTIFACT NAME | PURPOSE | LOCATION |
|---|---|---|
| azure-expert-designer.agent.md | Canonical agent: Create and review technically correct Azure architecture diagrams in Draw.io from requirements, source code, infrastructure definitions, and repository evidence. | .apm/agents/azure-expert-designer.agent.md |
| azure-expert-designer-contract.instructions.md | Canonical instruction: Approval, handoff and completion-report rules for the azure expert designer pack. Always on; the agents, skills and prompts in this pack refer to it. | .apm/instructions/azure-expert-designer-contract.instructions.md |
| audit-diagram-against-source.prompt.md | Canonical prompt: Audit an existing Azure diagram against current infrastructure source and report drift | .apm/prompts/audit-diagram-against-source.prompt.md |
| derive-diagram-from-infrastructure.prompt.md | Canonical prompt: Derive an Azure diagram from Bicep, ARM, Terraform, Azure Developer CLI or Kubernetes source | .apm/prompts/derive-diagram-from-infrastructure.prompt.md |
| design-diagram-from-requirements.prompt.md | Canonical prompt: Design an editable Azure architecture diagram in Draw.io from written requirements | .apm/prompts/design-diagram-from-requirements.prompt.md |
| export-and-review-render.prompt.md | Canonical prompt: Export a Draw.io diagram to PNG, SVG, PDF or JPG and review the rendered output | .apm/prompts/export-and-review-render.prompt.md |
| model-azure-architecture-pattern.prompt.md | Canonical prompt: Model a recognizable Azure architecture pattern in Draw.io without misleading flows | .apm/prompts/model-azure-architecture-pattern.prompt.md |
| reflow-diagram-layout.prompt.md | Canonical prompt: Reflow a crowded or hard-to-read Azure Draw.io diagram without changing what it means | .apm/prompts/reflow-diagram-layout.prompt.md |
| repair-azure-drawio-xml.prompt.md | Canonical prompt: Repair or normalize Draw.io XML so an Azure diagram is uncompressed, reviewable and structurally valid | .apm/prompts/repair-azure-drawio-xml.prompt.md |
| review-azure-diagram.prompt.md | Canonical prompt: Review an existing Azure Draw.io diagram for semantic, boundary, icon, layout and structural correctness | .apm/prompts/review-azure-diagram.prompt.md |
| update-azure-diagram.prompt.md | Canonical prompt: Change named parts of an existing Azure Draw.io diagram without regenerating the rest | .apm/prompts/update-azure-diagram.prompt.md |
| SKILL.md | Canonical skill: Translate Azure requirements and repository evidence into an architecture model, separating observed resources, inferred relationships, design choices, and unresolved questions. | .apm/skills/azure-architecture-design/SKILL.md |
| SKILL.md | Canonical skill: Model common Azure architecture patterns such as private networking, AKS, serverless, analytics, CI/CD, landing zones, hybrid connectivity, and multi-region designs without misleading flows. | .apm/skills/azure-architecture-patterns/SKILL.md |
| azure-visual-rules.md | Canonical skill | .apm/skills/azure-icons-and-visual-language/references/azure-visual-rules.md |
| SKILL.md | Canonical skill: Apply Microsoft's Azure architecture icons from draw.io's current Azure library (azure2), product labels, boundary styles, typography, and visual conventions without distorting service meaning or implying false isolation. | .apm/skills/azure-icons-and-visual-language/SKILL.md |
| azure-xml-checklist.md | Canonical skill | .apm/skills/azure-xml-authoring/references/azure-xml-checklist.md |
| SKILL.md | Canonical skill: Apply the Azure rules to Draw.io XML that is written or edited by hand: current azure2 image paths in the palette's full style, no legacy Azure stencils, real containment that follows the network, labelled orthogonal edges. Use with drawio-xml-authoring when writing, editing, repairing or reviewing the XML of an Azure diagram. | .apm/skills/azure-xml-authoring/SKILL.md |
| change-manifest.md | Canonical skill | .apm/skills/diagram-validation-and-evidence/references/change-manifest.md |
| provider-checks.md | Canonical skill | .apm/skills/diagram-validation-and-evidence/references/provider-checks.md |
| check_drawio.py | Canonical skill | .apm/skills/diagram-validation-and-evidence/scripts/check_drawio.py |
| diff_drawio.py | Canonical skill | .apm/skills/diagram-validation-and-evidence/scripts/diff_drawio.py |
| icon_catalog.json | Canonical skill | .apm/skills/diagram-validation-and-evidence/scripts/icon_catalog.json |
| icon_preferences.json | Canonical skill | .apm/skills/diagram-validation-and-evidence/scripts/icon_preferences.json |
| SKILL.md | Canonical skill: Validate Draw.io diagrams for AWS, Azure, Google Cloud, or several providers together: structure, icon currency against draw.io's current libraries, boundary semantics, source evidence, and whether an edit to an existing diagram changed only what its approved change manifest allows, then report static, rendered, live and unresolved results without overstating what was proven. Use when reviewing, auditing or regression-checking a diagram, when comparing a diagram before and after an edit, or before any claim that a diagram is correct. | .apm/skills/diagram-validation-and-evidence/SKILL.md |
| providers.md | Canonical skill | .apm/skills/drawio-core-generation/references/providers.md |
| upstream-routing.md | Canonical skill | .apm/skills/drawio-core-generation/references/upstream-routing.md |
| SKILL.md | Canonical skill: Create native, editable Draw.io diagrams and change existing ones without regenerating them, for AWS, Azure, Google Cloud, or several providers in one diagram: classify the task as create, update, repair, reflow, review, export or rebuild, require an approved change manifest before an existing diagram is touched, take each provider's current icon library, and nest boundaries the way each provider scopes its networks. Use when creating a diagram file, when adding, removing, relabelling, moving or repairing anything in an existing one, when choosing provider icons, or when drawing account, subscription, project, region, zone, network or subnet boundaries. | .apm/skills/drawio-core-generation/SKILL.md |
| SKILL.md | Canonical skill: Compose Azure diagrams with deterministic spacing, hierarchy, orthogonal routing, readable labels, and clear flow direction across dense architecture views. | .apm/skills/drawio-layout-and-composition/SKILL.md |
| export-cli.md | Canonical skill | .apm/skills/drawio-render-export-and-review/references/export-cli.md |
| SKILL.md | Canonical skill: Export Draw.io diagrams through the installed Draw.io Desktop command line and review the rendered output for AWS, Azure, Google Cloud, or mixed diagrams: icons that failed to draw, labels, edges, boundaries and legibility. Use when exporting a diagram to PNG, SVG, PDF or JPG, inspecting a render, or troubleshooting an output that does not look right. | .apm/skills/drawio-render-export-and-review/SKILL.md |
| communication-matrix.md | Canonical skill | .apm/skills/drawio-visual-quality-and-preservation/references/communication-matrix.md |
| layout-modes.md | Canonical skill | .apm/skills/drawio-visual-quality-and-preservation/references/layout-modes.md |
| visual-corrections.md | Canonical skill | .apm/skills/drawio-visual-quality-and-preservation/references/visual-corrections.md |
| check_visual.py | Canonical skill | .apm/skills/drawio-visual-quality-and-preservation/scripts/check_visual.py |
| SKILL.md | Canonical skill: Judge and correct how a Draw.io architecture diagram looks, for any provider, without redrawing it: choose the COMPACT, STANDARD or DETAILED layout mode, check icon proportions, spacing, alignment, connector routing, protocol labels, legends and the communication matrix, and fix each finding as a targeted edit. Use when choosing how dense a diagram should be, reviewing or improving the appearance of a diagram, correcting an icon, a label or a route, or producing a communication matrix. | .apm/skills/drawio-visual-quality-and-preservation/SKILL.md |
| edit-operations.md | Canonical skill | .apm/skills/drawio-xml-authoring/references/edit-operations.md |
| xml-structure.md | Canonical skill | .apm/skills/drawio-xml-authoring/references/xml-structure.md |
| edit_drawio.py | Canonical skill | .apm/skills/drawio-xml-authoring/scripts/edit_drawio.py |
| SKILL.md | Canonical skill: Write and edit native Draw.io XML for any provider: the file structure, stable cell IDs, and targeted edits that change one cell and leave every other byte of an existing diagram alone, with connectors, waypoints, parents, pages and layers preserved. Use when writing diagram XML by hand, changing, adding or removing cells in an existing diagram, or repairing a structural defect. | .apm/skills/drawio-xml-authoring/SKILL.md |
| apm.yml | APM manifest: name, version, targets. | apm.yml |
| capability-map.yml | Vendor compatibility metadata | compatibility/capability-map.yml |
| compatibility-matrix.yml | Vendor compatibility metadata | compatibility/compatibility-matrix.yml |
| tool-permissions.yml | Vendor compatibility metadata | compatibility/tool-permissions.yml |
| vendor-sources.yml | Vendor compatibility metadata | compatibility/vendor-sources.yml |
| DESCRIPTION.md | What the pack is for and who uses it. | DESCRIPTION.md |
| DESIGN_DECISIONS.md | Pack contract or inventory | docs/DESIGN_DECISIONS.md |
| PROMPT_INVENTORY.md | Pack contract or inventory | docs/PROMPT_INVENTORY.md |
| SOURCE_HASHES.md | Pack contract or inventory | docs/SOURCE_HASHES.md |
| SOURCE_TRACEABILITY.md | Pack contract or inventory | docs/SOURCE_TRACEABILITY.md |
| export-blocked-workflow.md | Worked example | examples/export-blocked-workflow.md |
| incremental-update-workflow.md | Worked example | examples/incremental-update-workflow.md |
| multi-region-pattern-workflow.md | Worked example | examples/multi-region-pattern-workflow.md |
| private-endpoint-review-workflow.md | Worked example | examples/private-endpoint-review-workflow.md |
| requirements-to-drawio-workflow.md | Worked example | examples/requirements-to-drawio-workflow.md |
| terraform-derived-diagram-workflow.md | Worked example | examples/terraform-derived-diagram-workflow.md |
| xml-repair-and-reflow-workflow.md | Worked example | examples/xml-repair-and-reflow-workflow.md |
| README.md | Hook helper script | hooks/README.md |
| LICENSE | License terms. | LICENSE |
| PORTABLE_AGENT_SKILL_PACK_AUTHORING_PROMPT.md | The master prompt this pack was built to. | PORTABLE_AGENT_SKILL_PACK_AUTHORING_PROMPT.md |
| README.md | How to install and use the pack. | README.md |
| azure-diagram-skeleton.drawio | Reusable template | templates/azure-diagram-skeleton.drawio |
| completion-report.md | Reusable template | templates/completion-report.md |
| diagram-brief.md | Reusable template | templates/diagram-brief.md |
| diagram-companion-report.md | Reusable template | templates/diagram-companion-report.md |
| diagram-review-findings.md | Reusable template | templates/diagram-review-findings.md |
| source-inventory.md | Reusable template | templates/source-inventory.md |
| capability-coverage.yml | Local test or recorded evidence | tests/capability-coverage.yml |
| minimal.drawio | Local test or recorded evidence | tests/fixtures/minimal.drawio |
| report-contract.yml | Local test or recorded evidence | tests/report-contract.yml |
| skill-coverage.yml | Local test or recorded evidence | tests/skill-coverage.yml |
| test_drawio_assets.py | Local test or recorded evidence | tests/test_drawio_assets.py |
| test_incremental_edit.py | Local test or recorded evidence | tests/test_incremental_edit.py |
| test_operation_routing.py | Local test or recorded evidence | tests/test_operation_routing.py |
| test_targeted_edit.py | Local test or recorded evidence | tests/test_targeted_edit.py |
| trigger-cases.yml | Local test or recorded evidence | tests/trigger-cases.yml |
| VALIDATION_REPORT.md | Executed checks and what remains unverified. | VALIDATION_REPORT.md |

## Build outputs (dist/, not committed)

- copilot-azure-expert-designer.zip: 40 files generated by `apm install --target copilot`
- claude-azure-expert-designer.zip: 40 files generated by `apm install --target claude`
- codex-azure-expert-designer.zip: 30 files generated by `apm install --target codex`
- kiro-azure-expert-designer.zip: 40 files generated by `apm install --target kiro`
- gemini-azure-expert-designer.zip: 38 files generated by `apm install --target gemini`
- agent-skills-azure-expert-designer.zip: 29 files generated by `apm install --target agent-skills`
- azure-expert-designer-canonical.zip, azure-expert-designer-prompt.zip, azure-expert-designer-validation.zip, azure-expert-designer-skills.zip, azure-expert-designer-full-pack.zip, SHA256SUMS.txt
