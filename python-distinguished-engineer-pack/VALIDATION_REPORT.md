# VALIDATION_REPORT

Pack: python-distinguished-engineer 2.5.0
Standard: agent-pack-prompt v2.3
Validated: 2026-12-08
Status: PASS

Checks: 243  Passed: 243  Failed: 0  Skipped: 0

## Scope

5 agents, 19 skills, 6 instruction files, 12 prompts; targets copilot, claude, codex, kiro, gemini, agent-skills.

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
| structural | apm.yml name equals the pack folder name without -pack | pass | python-distinguished-engineer vs python-distinguished-engineer-pack |
| structural | apm.yml targets are valid APM targets | pass | targets: ['copilot', 'claude', 'codex', 'kiro', 'gemini', 'agent-skills'] |
| structural | at least one agent | pass |  |
| structural | agent agent-evaluation-engineer: name and description present | pass |  |
| structural | agent agent-evaluation-engineer: file name equals name | pass |  |
| structural | agent agent-evaluation-engineer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent agent-evaluation-engineer: every frontmatter line is a key: value pair | pass |  |
| structural | agent agent-evaluation-engineer: frontmatter is a YAML mapping | pass |  |
| structural | agent agent-evaluation-engineer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent agent-evaluation-engineer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent agent-evaluation-engineer: disallowedTools matches the declared intent | pass |  |
| structural | agent agent-evaluation-engineer: description within 1024 characters | pass |  |
| structural | agent agent-evaluation-engineer: body within 300 lines | pass |  |
| structural | agent python-distinguished-engineer: name and description present | pass |  |
| structural | agent python-distinguished-engineer: file name equals name | pass |  |
| structural | agent python-distinguished-engineer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent python-distinguished-engineer: every frontmatter line is a key: value pair | pass |  |
| structural | agent python-distinguished-engineer: frontmatter is a YAML mapping | pass |  |
| structural | agent python-distinguished-engineer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent python-distinguished-engineer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent python-distinguished-engineer: disallowedTools matches the declared intent | pass |  |
| structural | agent python-distinguished-engineer: description within 1024 characters | pass |  |
| structural | agent python-distinguished-engineer: body within 300 lines | pass |  |
| structural | agent python-performance-engineer: name and description present | pass |  |
| structural | agent python-performance-engineer: file name equals name | pass |  |
| structural | agent python-performance-engineer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent python-performance-engineer: every frontmatter line is a key: value pair | pass |  |
| structural | agent python-performance-engineer: frontmatter is a YAML mapping | pass |  |
| structural | agent python-performance-engineer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent python-performance-engineer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent python-performance-engineer: disallowedTools matches the declared intent | pass |  |
| structural | agent python-performance-engineer: read-only description and read-only intent go together | pass |  |
| structural | agent python-performance-engineer: a read-only agent with a shell says its shell can change things | pass |  |
| structural | agent python-performance-engineer: a limited agent sets no field that widens it | pass |  |
| structural | agent python-performance-engineer: description within 1024 characters | pass |  |
| structural | agent python-performance-engineer: body within 300 lines | pass |  |
| structural | agent python-security-reviewer: name and description present | pass |  |
| structural | agent python-security-reviewer: file name equals name | pass |  |
| structural | agent python-security-reviewer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent python-security-reviewer: every frontmatter line is a key: value pair | pass |  |
| structural | agent python-security-reviewer: frontmatter is a YAML mapping | pass |  |
| structural | agent python-security-reviewer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent python-security-reviewer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent python-security-reviewer: disallowedTools matches the declared intent | pass |  |
| structural | agent python-security-reviewer: read-only description and read-only intent go together | pass |  |
| structural | agent python-security-reviewer: a limited agent sets no field that widens it | pass |  |
| structural | agent python-security-reviewer: description within 1024 characters | pass |  |
| structural | agent python-security-reviewer: body within 300 lines | pass |  |
| structural | agent python-test-engineer: name and description present | pass |  |
| structural | agent python-test-engineer: file name equals name | pass |  |
| structural | agent python-test-engineer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent python-test-engineer: every frontmatter line is a key: value pair | pass |  |
| structural | agent python-test-engineer: frontmatter is a YAML mapping | pass |  |
| structural | agent python-test-engineer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent python-test-engineer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent python-test-engineer: disallowedTools matches the declared intent | pass |  |
| structural | agent python-test-engineer: description within 1024 characters | pass |  |
| structural | agent python-test-engineer: body within 300 lines | pass |  |
| structural | exactly one user-invocable primary agent | pass | user-invocable agents: 1 |
| structural | tool-permissions.yml covers every agent | pass | missing: [] |
| structural | at least one skill | pass |  |
| structural | skill agent-evaluation: SKILL.md with name equal to folder | pass |  |
| structural | skill agent-evaluation: description within 1024 characters | pass |  |
| structural | skill agent-observability: SKILL.md with name equal to folder | pass |  |
| structural | skill agent-observability: description within 1024 characters | pass |  |
| structural | skill agentic-workflow-design: SKILL.md with name equal to folder | pass |  |
| structural | skill agentic-workflow-design: description within 1024 characters | pass |  |
| structural | skill architecture-decision-records: SKILL.md with name equal to folder | pass |  |
| structural | skill architecture-decision-records: description within 1024 characters | pass |  |
| structural | skill mcp-python-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill mcp-python-engineering: description within 1024 characters | pass |  |
| structural | skill playwright-validation: SKILL.md with name equal to folder | pass |  |
| structural | skill playwright-validation: description within 1024 characters | pass |  |
| structural | skill pull-request-review: SKILL.md with name equal to folder | pass |  |
| structural | skill pull-request-review: description within 1024 characters | pass |  |
| structural | skill python-api-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill python-api-engineering: description within 1024 characters | pass |  |
| structural | skill python-async-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill python-async-engineering: description within 1024 characters | pass |  |
| structural | skill python-cli-automation: SKILL.md with name equal to folder | pass |  |
| structural | skill python-cli-automation: description within 1024 characters | pass |  |
| structural | skill python-data-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill python-data-engineering: description within 1024 characters | pass |  |
| structural | skill python-database-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill python-database-engineering: description within 1024 characters | pass |  |
| structural | skill python-language-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill python-language-engineering: description within 1024 characters | pass |  |
| structural | skill python-packaging: SKILL.md with name equal to folder | pass |  |
| structural | skill python-packaging: description within 1024 characters | pass |  |
| structural | skill python-performance-analysis: SKILL.md with name equal to folder | pass |  |
| structural | skill python-performance-analysis: description within 1024 characters | pass |  |
| structural | skill python-static-typing: SKILL.md with name equal to folder | pass |  |
| structural | skill python-static-typing: description within 1024 characters | pass |  |
| structural | skill python-testing: SKILL.md with name equal to folder | pass |  |
| structural | skill python-testing: description within 1024 characters | pass |  |
| structural | skill secure-agent-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill secure-agent-engineering: description within 1024 characters | pass |  |
| structural | skill secure-python-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill secure-python-engineering: description within 1024 characters | pass |  |
| structural | instruction agentic-security.instructions.md: description and applyTo | pass |  |
| structural | instruction python-engineering-contract.instructions.md: description and applyTo | pass |  |
| structural | instruction python-packaging.instructions.md: description and applyTo | pass |  |
| structural | instruction python-security.instructions.md: description and applyTo | pass |  |
| structural | instruction python-tests.instructions.md: description and applyTo | pass |  |
| structural | instruction python.instructions.md: description and applyTo | pass |  |
| structural | prompt build-python-api.prompt.md: description | pass |  |
| structural | prompt build-python-mcp-server.prompt.md: description | pass |  |
| structural | prompt debug-python-issue.prompt.md: description | pass |  |
| structural | prompt design-python-change.prompt.md: description | pass |  |
| structural | prompt evaluate-agent.prompt.md: description | pass |  |
| structural | prompt implement-python-feature.prompt.md: description | pass |  |
| structural | prompt investigate-repository.prompt.md: description | pass |  |
| structural | prompt modernize-python-code.prompt.md: description | pass |  |
| structural | prompt optimize-python-performance.prompt.md: description | pass |  |
| structural | prompt refactor-python-code.prompt.md: description | pass |  |
| structural | prompt review-python-pull-request.prompt.md: description | pass |  |
| structural | prompt validate-web-flow.prompt.md: description | pass |  |
| structural | authoring prompt is version 2.2 or later | pass |  |
| structural | installed content .apm/agents/agent-evaluation-engineer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/agents/python-distinguished-engineer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/agents/python-performance-engineer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/agents/python-security-reviewer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/agents/python-test-engineer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/agentic-security.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/python-engineering-contract.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/python-packaging.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/python-security.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/python-tests.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/python.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/build-python-api.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/build-python-mcp-server.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/debug-python-issue.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/design-python-change.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/evaluate-agent.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/implement-python-feature.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/investigate-repository.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/modernize-python-code.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/optimize-python-performance.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/refactor-python-code.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-python-pull-request.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/validate-web-flow.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/skills/agent-evaluation/references/python.md: references only installed things | pass |  |
| structural | installed content .apm/skills/agent-evaluation/references/typescript.md: references only installed things | pass |  |
| structural | installed content .apm/skills/agent-evaluation/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/agent-observability/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/agentic-workflow-design/references/python.md: references only installed things | pass |  |
| structural | installed content .apm/skills/agentic-workflow-design/references/typescript.md: references only installed things | pass |  |
| structural | installed content .apm/skills/agentic-workflow-design/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/architecture-decision-records/adr-template.md: references only installed things | pass |  |
| structural | installed content .apm/skills/architecture-decision-records/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/mcp-python-engineering/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/playwright-validation/references/python.md: references only installed things | pass |  |
| structural | installed content .apm/skills/playwright-validation/references/typescript.md: references only installed things | pass |  |
| structural | installed content .apm/skills/playwright-validation/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/pull-request-review/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-api-engineering/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-async-engineering/references/asyncio-runtime.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-async-engineering/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-cli-automation/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-data-engineering/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-database-engineering/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-language-engineering/references/runtime.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-language-engineering/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-packaging/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-performance-analysis/references/profiling-tools.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-performance-analysis/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-static-typing/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-testing/references/testing.md: references only installed things | pass |  |
| structural | installed content .apm/skills/python-testing/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/secure-agent-engineering/references/python.md: references only installed things | pass |  |
| structural | installed content .apm/skills/secure-agent-engineering/references/typescript.md: references only installed things | pass |  |
| structural | installed content .apm/skills/secure-agent-engineering/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/secure-python-engineering/SKILL.md: references only installed things | pass |  |
| structural | pack doc README.md: describes the current layout | pass |  |
| structural | pack doc DESCRIPTION.md: describes the current layout | pass |  |
| structural | pack doc hooks/README.md: describes the current layout | pass |  |
| structural | pack doc docs/AGENT_INVENTORY.md: describes the current layout | pass |  |
| structural | pack doc docs/APPROVAL_MATRIX.md: describes the current layout | pass |  |
| structural | pack doc docs/HANDOFF_CONTRACT.md: describes the current layout | pass |  |
| structural | pack doc docs/INTEGRATION_CONTRACT.md: describes the current layout | pass |  |
| structural | pack doc docs/MAINTENANCE.md: describes the current layout | pass |  |
| structural | pack doc docs/PROMPT_INVENTORY.md: describes the current layout | pass |  |
| structural | pack doc docs/SKILL_INVENTORY.md: describes the current layout | pass |  |
| structural | pack doc docs/SOURCE_TRACEABILITY.md: describes the current layout | pass |  |
| structural | pack doc docs/TOOL_PERMISSION_MATRIX.md: describes the current layout | pass |  |
| structural | pack doc compatibility/capability-map.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/compatibility-matrix.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/optional-skills.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/tool-permissions.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/vendor-sources.yml: describes the current layout | pass |  |
| structural | tests/skill-coverage.yml lists exactly the shipped skills | pass | missing: [] extra: [] |
| structural | tests/skill-coverage.yml has an activation statement for every skill | pass |  |
| structural | tests/capability-coverage.yml refers only to skills the pack ships | pass |  |
| structural | tests/capability-coverage.yml prompt files exist | pass |  |
| structural | tests/capability-coverage.yml names every skill exactly once | pass | 19 requirements for 19 skills |
| structural | tests/trigger-cases.yml refers only to skills the pack ships | pass |  |
| structural | tests/trigger-cases.yml prompt files exist | pass |  |
| structural | an always-on contract instruction exists (.apm/instructions/*contract*.instructions.md) | pass |  |
| structural | contract instruction states every short value listed in report-contract.yml | pass |  |
| structural | contract instruction states the fallback sentence | pass |  |
| structural | status names used in installed content are defined in report-contract.yml | pass |  |
| executable | pack unit tests (python -m unittest discover -s tests) | pass | OK |
| executable | apm compile --validate | pass | [*] All primitives validated successfully! |
| executable | apm install --target copilot,claude,codex,kiro,gemini,agent-skills succeeds | pass |  |
| executable | copilot: 5 agents generated | pass | found 5 |
| executable | claude: 5 agents generated | pass | found 5 |
| executable | codex: 5 agents generated | pass | found 5 |
| executable | kiro: 5 agents generated | pass | found 5 |
| executable | claude: python-performance-engineer keeps its tool limits after install | pass |  |
| executable | claude: python-security-reviewer keeps its tool limits after install | pass |  |
| executable | no hook files generated | pass |  |
| executable | claude: instructions generated as rules | pass | found 6 |
| executable | generated vendor files reference only installed things | pass |  |
