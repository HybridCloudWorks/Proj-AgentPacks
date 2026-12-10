# VALIDATION_REPORT

Pack: apple-code-reviewer 2.0.1
Standard: agent-pack-prompt v2.3
Validated: 2026-12-09
Status: PASS

Checks: 131  Passed: 129  Failed: 0  Skipped: 2

## Scope

1 agents, 6 skills, 1 instruction files, 8 prompts; targets copilot, claude, codex, kiro, gemini, agent-skills.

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
| structural | apm.yml name equals the pack folder name without -pack | pass | apple-code-reviewer vs apple-code-reviewer-pack |
| structural | apm.yml targets are valid APM targets | pass | targets: ['copilot', 'claude', 'codex', 'kiro', 'gemini', 'agent-skills'] |
| structural | at least one agent | pass |  |
| structural | agent apple-code-reviewer: name and description present | pass |  |
| structural | agent apple-code-reviewer: file name equals name | pass |  |
| structural | agent apple-code-reviewer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent apple-code-reviewer: every frontmatter line is a key: value pair | pass |  |
| structural | agent apple-code-reviewer: frontmatter is a YAML mapping | pass |  |
| structural | agent apple-code-reviewer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent apple-code-reviewer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent apple-code-reviewer: disallowedTools matches the declared intent | pass |  |
| structural | agent apple-code-reviewer: read-only description and read-only intent go together | pass |  |
| structural | agent apple-code-reviewer: a read-only agent with a shell says its shell can change things | skipped | known gap: the body does not say it yet |
| structural | agent apple-code-reviewer: a limited agent sets no field that widens it | pass |  |
| structural | agent apple-code-reviewer: description within 1024 characters | pass |  |
| structural | agent apple-code-reviewer: body within 300 lines | pass |  |
| structural | exactly one user-invocable primary agent | pass | user-invocable agents: 1 |
| structural | tool-permissions.yml covers every agent | pass | missing: [] |
| structural | at least one skill | pass |  |
| structural | skill assess-apple-runtime-quality: SKILL.md with name equal to folder | pass |  |
| structural | skill assess-apple-runtime-quality: description within 1024 characters | pass |  |
| structural | skill assess-apple-security-privacy: SKILL.md with name equal to folder | pass |  |
| structural | skill assess-apple-security-privacy: description within 1024 characters | pass |  |
| structural | skill assess-apple-ui-accessibility: SKILL.md with name equal to folder | pass |  |
| structural | skill assess-apple-ui-accessibility: description within 1024 characters | pass |  |
| structural | skill inspect-swift-correctness: SKILL.md with name equal to folder | pass |  |
| structural | skill inspect-swift-correctness: description within 1024 characters | pass |  |
| structural | skill review-apple-code: SKILL.md with name equal to folder | pass |  |
| structural | skill review-apple-code: description within 1024 characters | pass |  |
| structural | skill verify-apple-build-tests: SKILL.md with name equal to folder | pass |  |
| structural | skill verify-apple-build-tests: description within 1024 characters | pass |  |
| structural | instruction apple-code-reviewer-contract.instructions.md: description and applyTo | pass |  |
| structural | prompt assess-apple-release-readiness.prompt.md: description | pass |  |
| structural | prompt audit-ai-generated-apple-code.prompt.md: description | pass |  |
| structural | prompt review-apple-pull-request.prompt.md: description | pass |  |
| structural | prompt review-apple-runtime-quality.prompt.md: description | pass |  |
| structural | prompt review-apple-security-privacy.prompt.md: description | pass |  |
| structural | prompt review-apple-ui-accessibility.prompt.md: description | pass |  |
| structural | prompt review-swift-correctness.prompt.md: description | pass |  |
| structural | prompt verify-apple-build-and-ci.prompt.md: description | pass |  |
| structural | authoring prompt is version 2.2 or later | pass |  |
| structural | installed content .apm/agents/apple-code-reviewer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/apple-code-reviewer-contract.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/assess-apple-release-readiness.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/audit-ai-generated-apple-code.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-apple-pull-request.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-apple-runtime-quality.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-apple-security-privacy.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-apple-ui-accessibility.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-swift-correctness.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/verify-apple-build-and-ci.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-runtime-quality/references/official-sources.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-runtime-quality/references/runtime-quality-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-runtime-quality/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-security-privacy/references/official-sources.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-security-privacy/references/security-privacy-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-security-privacy/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-ui-accessibility/references/official-sources.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-ui-accessibility/references/ui-accessibility-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/assess-apple-ui-accessibility/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/inspect-swift-correctness/references/official-sources.md: references only installed things | pass |  |
| structural | installed content .apm/skills/inspect-swift-correctness/references/swift-correctness-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/inspect-swift-correctness/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/review-apple-code/assets/review-report-template.md: references only installed things | pass |  |
| structural | installed content .apm/skills/review-apple-code/references/core-review-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/review-apple-code/references/repository-overrides.md: references only installed things | pass |  |
| structural | installed content .apm/skills/review-apple-code/references/severity-labels-routing.md: references only installed things | pass |  |
| structural | installed content .apm/skills/review-apple-code/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/verify-apple-build-tests/references/build-test-matrix.md: references only installed things | pass |  |
| structural | installed content .apm/skills/verify-apple-build-tests/references/official-sources.md: references only installed things | pass |  |
| structural | installed content .apm/skills/verify-apple-build-tests/SKILL.md: references only installed things | pass |  |
| structural | pack doc README.md: describes the current layout | pass |  |
| structural | pack doc DESCRIPTION.md: describes the current layout | pass |  |
| structural | pack doc hooks/README.md: describes the current layout | pass |  |
| structural | pack doc docs/PROMPT_INVENTORY.md: describes the current layout | pass |  |
| structural | pack doc docs/SOURCE_TRACEABILITY.md: describes the current layout | pass |  |
| structural | pack doc compatibility/capability-map.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/compatibility-matrix.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/tool-permissions.yml: describes the current layout | pass |  |
| structural | pack doc compatibility/vendor-sources.yml: describes the current layout | pass |  |
| structural | tests/skill-coverage.yml lists exactly the shipped skills | pass | missing: [] extra: [] |
| structural | tests/skill-coverage.yml has an activation statement for every skill | pass |  |
| structural | tests/capability-coverage.yml refers only to skills the pack ships | pass |  |
| structural | tests/capability-coverage.yml prompt files exist | pass |  |
| structural | tests/capability-coverage.yml names every skill exactly once | pass | 6 requirements for 6 skills |
| structural | tests/trigger-cases.yml refers only to skills the pack ships | pass |  |
| structural | tests/trigger-cases.yml prompt files exist | pass |  |
| structural | an always-on contract instruction exists (.apm/instructions/*contract*.instructions.md) | pass |  |
| structural | contract instruction states every short value listed in report-contract.yml | pass |  |
| structural | status names used in installed content are defined in report-contract.yml | pass |  |
| executable | pack unit tests | skipped | no test_*.py in tests/ |
| executable | apm compile --validate | pass | [*] All primitives validated successfully! |
| executable | apm install --target copilot,claude,codex,kiro,gemini,agent-skills succeeds | pass |  |
| executable | copilot: 1 agents generated | pass | found 1 |
| executable | claude: 1 agents generated | pass | found 1 |
| executable | codex: 1 agents generated | pass | found 1 |
| executable | kiro: 1 agents generated | pass | found 1 |
| executable | claude: apple-code-reviewer keeps its tool limits after install | pass |  |
| executable | no hook files generated | pass |  |
| executable | claude: instructions generated as rules | pass | found 1 |
| executable | generated vendor files reference only installed things | pass |  |
