# VALIDATION_REPORT

Pack: google-cloud-expert-designer 1.0.1
Standard: agent-pack-prompt v2.3
Validated: 2026-12-09
Status: PASS

Checks: 137  Passed: 137  Failed: 0  Skipped: 0

## Scope

1 agents, 10 skills, 1 instruction files, 8 prompts; targets copilot, claude, codex, kiro, gemini, agent-skills.

## Failed checks

- None

## Not established

- Agents appear and run in the VS Code agent pane for Claude Code, Codex, and GitHub Copilot.
- A user-profile install (Code Workflow installer, or `apm install -g`) behaves identically on Windows and macOS.
- Kiro and Antigravity IDE behaviour, and Gemini CLI behaviour, on a live install.
- Model behaviour of the agents when actually invoked; tests cover helper code and contracts only.
- Hook behaviour: hooks ship as helper scripts and samples; no native hook was installed or exercised.
- Tool limits outside Claude Code (2.1.178 or later): Codex and Kiro agent files carry none, and Copilot CLI 1.0.121 ignored disallowedTools with a warning (one run, 2026-12-08); Copilot in VS Code and on GitHub was not tried.
- Search on macOS, Linux and WSL: a limited agent without a shell gets no Glob or Grep there (documented, not run).

## Check inventory

| Kind | Check | Result | Detail |
|---|---|---|---|
| structural | required artifact apm.yml | pass |  |
| structural | required artifact DESCRIPTION.md | pass |  |
| structural | required artifact README.md | pass |  |
| structural | required artifact LICENSE | pass |  |
| structural | required artifact PORTABLE_AGENT_SKILL_PACK_AUTHORING_PROMPT.md | pass |  |
| structural | required artifact docs (contains at least one file) | pass |  |
| structural | required artifact compatibility (contains at least one file) | pass |  |
| structural | required artifact examples (contains at least one file) | pass |  |
| structural | required artifact templates (contains at least one file) | pass |  |
| structural | required artifact hooks/README.md | pass |  |
| structural | required artifact tests (contains at least one file) | pass |  |
| structural | required artifact .apm/agents (contains at least one file) | pass |  |
| structural | required artifact .apm/skills (contains at least one file) | pass |  |
| structural | required artifact .apm/instructions (contains at least one file) | pass |  |
| structural | required artifact .apm/prompts (contains at least one file) | pass |  |
| structural | no stale folder targets/ | pass |  |
| structural | no stale folder claude-code/ | pass |  |
| structural | no stale folder gemini-cli/ | pass |  |
| structural | no stale folder github-copilot/ | pass |  |
| structural | no stale folder openai-codex/ | pass |  |
| structural | no stale folder instructions/ | pass |  |
| structural | no stale folder prompts/ | pass |  |
| structural | no __pycache__ or .pyc outside tests/ and tooling/ | pass |  |
| structural | no archives at pack root | pass |  |
| structural | no native hook JSON for APM to deploy | pass | native hooks would carry repository-relative commands; hooks ship as helper scripts and samples |
| structural | no per-pack copy of tooling/validate_pack.py (shared tooling lives at the repository root) | pass |  |
| structural | no per-pack copy of tooling/build_pack.py (shared tooling lives at the repository root) | pass |  |
| structural | apm.yml uses only APM-defined fields | pass |  |
| structural | apm.yml has name and version | pass |  |
| structural | apm.yml version is semantic | pass |  |
| structural | apm.yml name equals the pack folder name without -pack | pass | google-cloud-expert-designer vs google-cloud-expert-designer-pack |
| structural | apm.yml targets are valid APM targets | pass | targets: ['copilot', 'claude', 'codex', 'kiro', 'gemini', 'agent-skills'] |
| structural | at least one agent | pass |  |
| structural | agent google-cloud-expert-designer: name and description present | pass |  |
| structural | agent google-cloud-expert-designer: file name equals name | pass |  |
| structural | agent google-cloud-expert-designer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent google-cloud-expert-designer: every frontmatter line is a key: value pair | pass |  |
| structural | agent google-cloud-expert-designer: frontmatter is a YAML mapping | pass |  |
| structural | agent google-cloud-expert-designer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent google-cloud-expert-designer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent google-cloud-expert-designer: disallowedTools matches the declared intent | pass |  |
| structural | agent google-cloud-expert-designer: description within 1024 characters | pass |  |
| structural | agent google-cloud-expert-designer: body within 300 lines | pass |  |
| structural | exactly one user-invocable primary agent | pass | user-invocable agents: 1 |
| structural | tool-permissions.yml covers every agent | pass | missing: [] |
| structural | at least one skill | pass |  |
| structural | skill diagram-validation-and-evidence: SKILL.md with name equal to folder | pass |  |
| structural | skill diagram-validation-and-evidence: description within 1024 characters | pass |  |
| structural | skill drawio-core-generation: SKILL.md with name equal to folder | pass |  |
| structural | skill drawio-core-generation: description within 1024 characters | pass |  |
| structural | skill drawio-render-export-and-review: SKILL.md with name equal to folder | pass |  |
| structural | skill drawio-render-export-and-review: description within 1024 characters | pass |  |
| structural | skill drawio-visual-quality-and-preservation: SKILL.md with name equal to folder | pass |  |
| structural | skill drawio-visual-quality-and-preservation: description within 1024 characters | pass |  |
| structural | skill drawio-xml-authoring: SKILL.md with name equal to folder | pass |  |
| structural | skill drawio-xml-authoring: description within 1024 characters | pass |  |
| structural | skill google-cloud-architecture-design: SKILL.md with name equal to folder | pass |  |
| structural | skill google-cloud-architecture-design: description within 1024 characters | pass |  |
| structural | skill google-cloud-architecture-patterns: SKILL.md with name equal to folder | pass |  |
| structural | skill google-cloud-architecture-patterns: description within 1024 characters | pass |  |
| structural | skill google-cloud-icons-and-visual-language: SKILL.md with name equal to folder | pass |  |
| structural | skill google-cloud-icons-and-visual-language: description within 1024 characters | pass |  |
| structural | skill google-cloud-layout-and-composition: SKILL.md with name equal to folder | pass |  |
| structural | skill google-cloud-layout-and-composition: description within 1024 characters | pass |  |
| structural | skill google-cloud-xml-authoring: SKILL.md with name equal to folder | pass |  |
| structural | skill google-cloud-xml-authoring: description within 1024 characters | pass |  |
| structural | instruction google-cloud-expert-designer-contract.instructions.md: description and applyTo | pass |  |
| structural | prompt derive-google-cloud-diagram-from-infrastructure.prompt.md: description | pass |  |
| structural | prompt design-google-cloud-diagram.prompt.md: description | pass |  |
| structural | prompt export-google-cloud-diagram.prompt.md: description | pass |  |
| structural | prompt model-google-cloud-architecture-pattern.prompt.md: description | pass |  |
| structural | prompt reflow-google-cloud-diagram-layout.prompt.md: description | pass |  |
| structural | prompt repair-google-cloud-drawio-xml.prompt.md: description | pass |  |
| structural | prompt review-google-cloud-diagram.prompt.md: description | pass |  |
| structural | prompt update-google-cloud-diagram.prompt.md: description | pass |  |
| structural | authoring prompt is version 2.2 or later | pass |  |
| structural | installed content .apm/agents/google-cloud-expert-designer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/google-cloud-expert-designer-contract.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/derive-google-cloud-diagram-from-infrastructure.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/design-google-cloud-diagram.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/export-google-cloud-diagram.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/model-google-cloud-architecture-pattern.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/reflow-google-cloud-diagram-layout.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/repair-google-cloud-drawio-xml.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-google-cloud-diagram.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/update-google-cloud-diagram.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/skills/diagram-validation-and-evidence/references/change-manifest.md: references only installed things | pass |  |
| structural | installed content .apm/skills/diagram-validation-and-evidence/references/provider-checks.md: references only installed things | pass |  |
| structural | installed content .apm/skills/diagram-validation-and-evidence/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-core-generation/references/providers.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-core-generation/references/upstream-routing.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-core-generation/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-render-export-and-review/references/export-cli.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-render-export-and-review/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-visual-quality-and-preservation/references/communication-matrix.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-visual-quality-and-preservation/references/layout-modes.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-visual-quality-and-preservation/references/visual-corrections.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-visual-quality-and-preservation/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-xml-authoring/references/edit-operations.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-xml-authoring/references/xml-structure.md: references only installed things | pass |  |
| structural | installed content .apm/skills/drawio-xml-authoring/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-architecture-design/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-architecture-patterns/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-icons-and-visual-language/references/google-cloud-visual-rules.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-icons-and-visual-language/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-layout-and-composition/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-xml-authoring/references/google-cloud-xml-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-xml-authoring/SKILL.md: references only installed things | pass |  |
| structural | pack doc README.md: describes the current layout | pass |  |
| structural | pack doc DESCRIPTION.md: describes the current layout | pass |  |
| structural | pack doc hooks/README.md: describes the current layout | pass |  |
| structural | pack doc docs/PROMPT_INVENTORY.md: describes the current layout | pass |  |
| structural | pack doc docs/SOURCE_HASHES.md: describes the current layout | pass |  |
| structural | pack doc docs/SOURCE_TRACEABILITY.md: describes the current layout | pass |  |
| structural | pack doc compatibility/capability-map.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/compatibility-matrix.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/tool-permissions.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/vendor-sources.yml: describes the current layout | pass |  |
| structural | tests/skill-coverage.yml lists exactly the shipped skills | pass | missing: [] extra: [] |
| structural | tests/skill-coverage.yml has an activation statement for every skill | pass |  |
| structural | tests/capability-coverage.yml refers only to skills the pack ships | pass |  |
| structural | tests/capability-coverage.yml prompt files exist | pass |  |
| structural | tests/trigger-cases.yml refers only to skills the pack ships | pass |  |
| structural | tests/trigger-cases.yml prompt files exist | pass |  |
| structural | an always-on contract instruction exists (.apm/instructions/*contract*.instructions.md) | pass |  |
| structural | contract instruction states every short value listed in report-contract.yml | pass |  |
| structural | status names used in installed content are defined in report-contract.yml | pass |  |
| executable | pack unit tests (python -m unittest discover -s tests) | pass | OK |
| executable | apm compile --validate | pass | [*] All primitives validated successfully! |
| executable | apm install --target copilot,claude,codex,kiro,gemini,agent-skills succeeds | pass |  |
| executable | copilot: 1 agents generated | pass | found 1 |
| executable | claude: 1 agents generated | pass | found 1 |
| executable | codex: 1 agents generated | pass | found 1 |
| executable | kiro: 1 agents generated | pass | found 1 |
| executable | no hook files generated | pass |  |
| executable | claude: instructions generated as rules | pass | found 1 |
| executable | generated vendor files reference only installed things | pass |  |
