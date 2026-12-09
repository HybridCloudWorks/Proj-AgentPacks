# VALIDATION_REPORT

Pack: cloud-cybersecurity-engineer 1.0.0
Standard: agent-pack-prompt v2.3
Validated: 2026-12-09
Status: PASS

Checks: 354  Passed: 354  Failed: 0  Skipped: 0

## Scope

4 agents, 31 skills, 3 instruction files, 20 prompts; targets copilot, claude, codex, kiro, gemini, agent-skills.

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
| structural | apm.yml name equals the pack folder name without -pack | pass | cloud-cybersecurity-engineer vs cloud-cybersecurity-engineer-pack |
| structural | apm.yml targets are valid APM targets | pass | targets: ['copilot', 'claude', 'codex', 'kiro', 'gemini', 'agent-skills'] |
| structural | at least one agent | pass |  |
| structural | agent cloud-cybersecurity-engineer: name and description present | pass |  |
| structural | agent cloud-cybersecurity-engineer: file name equals name | pass |  |
| structural | agent cloud-cybersecurity-engineer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent cloud-cybersecurity-engineer: every frontmatter line is a key: value pair | pass |  |
| structural | agent cloud-cybersecurity-engineer: frontmatter is a YAML mapping | pass |  |
| structural | agent cloud-cybersecurity-engineer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent cloud-cybersecurity-engineer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent cloud-cybersecurity-engineer: disallowedTools matches the declared intent | pass |  |
| structural | agent cloud-cybersecurity-engineer: description within 1024 characters | pass |  |
| structural | agent cloud-cybersecurity-engineer: body within 300 lines | pass |  |
| structural | agent penetration-test-operator: name and description present | pass |  |
| structural | agent penetration-test-operator: file name equals name | pass |  |
| structural | agent penetration-test-operator: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent penetration-test-operator: every frontmatter line is a key: value pair | pass |  |
| structural | agent penetration-test-operator: frontmatter is a YAML mapping | pass |  |
| structural | agent penetration-test-operator: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent penetration-test-operator: intent uses known words, with inherit only on its own | pass |  |
| structural | agent penetration-test-operator: handoff is not undone by another intent | pass |  |
| structural | agent penetration-test-operator: disallowedTools matches the declared intent | pass |  |
| structural | agent penetration-test-operator: a limited agent sets no field that widens it | pass |  |
| structural | agent penetration-test-operator: description within 1024 characters | pass |  |
| structural | agent penetration-test-operator: body within 300 lines | pass |  |
| structural | agent security-control-reviewer: name and description present | pass |  |
| structural | agent security-control-reviewer: file name equals name | pass |  |
| structural | agent security-control-reviewer: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent security-control-reviewer: every frontmatter line is a key: value pair | pass |  |
| structural | agent security-control-reviewer: frontmatter is a YAML mapping | pass |  |
| structural | agent security-control-reviewer: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent security-control-reviewer: intent uses known words, with inherit only on its own | pass |  |
| structural | agent security-control-reviewer: disallowedTools matches the declared intent | pass |  |
| structural | agent security-control-reviewer: read-only description and read-only intent go together | pass |  |
| structural | agent security-control-reviewer: a limited agent sets no field that widens it | pass |  |
| structural | agent security-control-reviewer: description within 1024 characters | pass |  |
| structural | agent security-control-reviewer: body within 300 lines | pass |  |
| structural | agent security-evidence-collector: name and description present | pass |  |
| structural | agent security-evidence-collector: file name equals name | pass |  |
| structural | agent security-evidence-collector: no tools field (declared in compatibility/tool-permissions.yml) | pass |  |
| structural | agent security-evidence-collector: every frontmatter line is a key: value pair | pass |  |
| structural | agent security-evidence-collector: frontmatter is a YAML mapping | pass |  |
| structural | agent security-evidence-collector: intent declared in compatibility/tool-permissions.yml | pass |  |
| structural | agent security-evidence-collector: intent uses known words, with inherit only on its own | pass |  |
| structural | agent security-evidence-collector: handoff is not undone by another intent | pass |  |
| structural | agent security-evidence-collector: disallowedTools matches the declared intent | pass |  |
| structural | agent security-evidence-collector: a limited agent sets no field that widens it | pass |  |
| structural | agent security-evidence-collector: description within 1024 characters | pass |  |
| structural | agent security-evidence-collector: body within 300 lines | pass |  |
| structural | exactly one user-invocable primary agent | pass | user-invocable agents: 1 |
| structural | tool-permissions.yml covers every agent | pass | missing: [] |
| structural | at least one skill | pass |  |
| structural | skill ai-and-agent-security-assessment: SKILL.md with name equal to folder | pass |  |
| structural | skill ai-and-agent-security-assessment: description within 1024 characters | pass |  |
| structural | skill api-security-assessment: SKILL.md with name equal to folder | pass |  |
| structural | skill api-security-assessment: description within 1024 characters | pass |  |
| structural | skill application-security-assessment: SKILL.md with name equal to folder | pass |  |
| structural | skill application-security-assessment: description within 1024 characters | pass |  |
| structural | skill audit-evidence-and-attestation: SKILL.md with name equal to folder | pass |  |
| structural | skill audit-evidence-and-attestation: description within 1024 characters | pass |  |
| structural | skill aws-security-posture-assessment: SKILL.md with name equal to folder | pass |  |
| structural | skill aws-security-posture-assessment: description within 1024 characters | pass |  |
| structural | skill azure-security-posture-assessment: SKILL.md with name equal to folder | pass |  |
| structural | skill azure-security-posture-assessment: description within 1024 characters | pass |  |
| structural | skill container-and-kubernetes-security: SKILL.md with name equal to folder | pass |  |
| structural | skill container-and-kubernetes-security: description within 1024 characters | pass |  |
| structural | skill control-framework-mapping: SKILL.md with name equal to folder | pass |  |
| structural | skill control-framework-mapping: description within 1024 characters | pass |  |
| structural | skill data-protection-and-cryptography: SKILL.md with name equal to folder | pass |  |
| structural | skill data-protection-and-cryptography: description within 1024 characters | pass |  |
| structural | skill fedramp-rmf-and-cmmc-authorization: SKILL.md with name equal to folder | pass |  |
| structural | skill fedramp-rmf-and-cmmc-authorization: description within 1024 characters | pass |  |
| structural | skill google-cloud-security-posture-assessment: SKILL.md with name equal to folder | pass |  |
| structural | skill google-cloud-security-posture-assessment: description within 1024 characters | pass |  |
| structural | skill hipaa-security-compliance: SKILL.md with name equal to folder | pass |  |
| structural | skill hipaa-security-compliance: description within 1024 characters | pass |  |
| structural | skill host-and-workload-hardening: SKILL.md with name equal to folder | pass |  |
| structural | skill host-and-workload-hardening: description within 1024 characters | pass |  |
| structural | skill identity-and-privileged-access-security: SKILL.md with name equal to folder | pass |  |
| structural | skill identity-and-privileged-access-security: description within 1024 characters | pass |  |
| structural | skill incident-response-and-forensics: SKILL.md with name equal to folder | pass |  |
| structural | skill incident-response-and-forensics: description within 1024 characters | pass |  |
| structural | skill network-security-assessment: SKILL.md with name equal to folder | pass |  |
| structural | skill network-security-assessment: description within 1024 characters | pass |  |
| structural | skill pci-dss-compliance: SKILL.md with name equal to folder | pass |  |
| structural | skill pci-dss-compliance: description within 1024 characters | pass |  |
| structural | skill penetration-testing-methodology: SKILL.md with name equal to folder | pass |  |
| structural | skill penetration-testing-methodology: description within 1024 characters | pass |  |
| structural | skill security-architecture-and-zero-trust: SKILL.md with name equal to folder | pass |  |
| structural | skill security-architecture-and-zero-trust: description within 1024 characters | pass |  |
| structural | skill security-engagement-scoping-and-authorization: SKILL.md with name equal to folder | pass |  |
| structural | skill security-engagement-scoping-and-authorization: description within 1024 characters | pass |  |
| structural | skill security-findings-and-reporting: SKILL.md with name equal to folder | pass |  |
| structural | skill security-findings-and-reporting: description within 1024 characters | pass |  |
| structural | skill security-handoffs-and-orchestration: SKILL.md with name equal to folder | pass |  |
| structural | skill security-handoffs-and-orchestration: description within 1024 characters | pass |  |
| structural | skill security-monitoring-and-detection-engineering: SKILL.md with name equal to folder | pass |  |
| structural | skill security-monitoring-and-detection-engineering: description within 1024 characters | pass |  |
| structural | skill security-operations-cadence: SKILL.md with name equal to folder | pass |  |
| structural | skill security-operations-cadence: description within 1024 characters | pass |  |
| structural | skill security-regulatory-obligations: SKILL.md with name equal to folder | pass |  |
| structural | skill security-regulatory-obligations: description within 1024 characters | pass |  |
| structural | skill security-risk-assessment-and-treatment: SKILL.md with name equal to folder | pass |  |
| structural | skill security-risk-assessment-and-treatment: description within 1024 characters | pass |  |
| structural | skill soc2-and-iso27001-audit-readiness: SKILL.md with name equal to folder | pass |  |
| structural | skill soc2-and-iso27001-audit-readiness: description within 1024 characters | pass |  |
| structural | skill software-supply-chain-and-pipeline-security: SKILL.md with name equal to folder | pass |  |
| structural | skill software-supply-chain-and-pipeline-security: description within 1024 characters | pass |  |
| structural | skill third-party-and-vendor-risk: SKILL.md with name equal to folder | pass |  |
| structural | skill third-party-and-vendor-risk: description within 1024 characters | pass |  |
| structural | skill threat-modeling-and-attack-path-analysis: SKILL.md with name equal to folder | pass |  |
| structural | skill threat-modeling-and-attack-path-analysis: description within 1024 characters | pass |  |
| structural | skill vulnerability-management-operations: SKILL.md with name equal to folder | pass |  |
| structural | skill vulnerability-management-operations: description within 1024 characters | pass |  |
| structural | instruction cloud-cybersecurity-engineer-contract.instructions.md: description and applyTo | pass |  |
| structural | instruction security-engagement-scope-files.instructions.md: description and applyTo | pass |  |
| structural | instruction security-evidence-files.instructions.md: description and applyTo | pass |  |
| structural | prompt assess-ai-system-security.prompt.md: description | pass |  |
| structural | prompt assess-application-security.prompt.md: description | pass |  |
| structural | prompt assess-cloud-security-posture.prompt.md: description | pass |  |
| structural | prompt assess-compliance-readiness.prompt.md: description | pass |  |
| structural | prompt assess-network-security.prompt.md: description | pass |  |
| structural | prompt assess-security-risk.prompt.md: description | pass |  |
| structural | prompt assess-vendor-security.prompt.md: description | pass |  |
| structural | prompt build-threat-model.prompt.md: description | pass |  |
| structural | prompt map-controls-to-framework.prompt.md: description | pass |  |
| structural | prompt plan-penetration-test.prompt.md: description | pass |  |
| structural | prompt prepare-audit-evidence-package.prompt.md: description | pass |  |
| structural | prompt report-penetration-test.prompt.md: description | pass |  |
| structural | prompt respond-to-security-incident.prompt.md: description | pass |  |
| structural | prompt review-detection-coverage.prompt.md: description | pass |  |
| structural | prompt review-identity-and-access.prompt.md: description | pass |  |
| structural | prompt review-pipeline-and-supply-chain-security.prompt.md: description | pass |  |
| structural | prompt review-security-architecture.prompt.md: description | pass |  |
| structural | prompt run-security-operations-review.prompt.md: description | pass |  |
| structural | prompt scope-security-engagement.prompt.md: description | pass |  |
| structural | prompt triage-vulnerabilities.prompt.md: description | pass |  |
| structural | authoring prompt is version 2.2 or later | pass |  |
| structural | installed content .apm/agents/cloud-cybersecurity-engineer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/agents/penetration-test-operator.agent.md: references only installed things | pass |  |
| structural | installed content .apm/agents/security-control-reviewer.agent.md: references only installed things | pass |  |
| structural | installed content .apm/agents/security-evidence-collector.agent.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/cloud-cybersecurity-engineer-contract.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/security-engagement-scope-files.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/instructions/security-evidence-files.instructions.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/assess-ai-system-security.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/assess-application-security.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/assess-cloud-security-posture.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/assess-compliance-readiness.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/assess-network-security.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/assess-security-risk.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/assess-vendor-security.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/build-threat-model.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/map-controls-to-framework.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/plan-penetration-test.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/prepare-audit-evidence-package.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/report-penetration-test.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/respond-to-security-incident.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-detection-coverage.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-identity-and-access.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-pipeline-and-supply-chain-security.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/review-security-architecture.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/run-security-operations-review.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/scope-security-engagement.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/prompts/triage-vulnerabilities.prompt.md: references only installed things | pass |  |
| structural | installed content .apm/skills/ai-and-agent-security-assessment/references/agent-and-tool-control-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/ai-and-agent-security-assessment/references/framework-mapping-and-test-planning.md: references only installed things | pass |  |
| structural | installed content .apm/skills/ai-and-agent-security-assessment/references/llm-and-agent-risk-coverage.md: references only installed things | pass |  |
| structural | installed content .apm/skills/ai-and-agent-security-assessment/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/api-security-assessment/references/api-top10-coverage.md: references only installed things | pass |  |
| structural | installed content .apm/skills/api-security-assessment/references/token-and-protocol-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/api-security-assessment/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/application-security-assessment/references/asvs-coverage-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/application-security-assessment/references/code-review-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/application-security-assessment/references/scanner-triage-and-dynamic-test-planning.md: references only installed things | pass |  |
| structural | installed content .apm/skills/application-security-assessment/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/audit-evidence-and-attestation/references/attestation-package.md: references only installed things | pass |  |
| structural | installed content .apm/skills/audit-evidence-and-attestation/references/chain-of-custody-and-storage.md: references only installed things | pass |  |
| structural | installed content .apm/skills/audit-evidence-and-attestation/references/evidence-requests-and-quality.md: references only installed things | pass |  |
| structural | installed content .apm/skills/audit-evidence-and-attestation/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/aws-security-posture-assessment/references/posture-checklist-by-domain.md: references only installed things | pass |  |
| structural | installed content .apm/skills/aws-security-posture-assessment/references/read-only-evidence-commands.md: references only installed things | pass |  |
| structural | installed content .apm/skills/aws-security-posture-assessment/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/azure-security-posture-assessment/references/posture-checklist-by-domain.md: references only installed things | pass |  |
| structural | installed content .apm/skills/azure-security-posture-assessment/references/read-only-evidence-commands.md: references only installed things | pass |  |
| structural | installed content .apm/skills/azure-security-posture-assessment/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/container-and-kubernetes-security/references/cluster-review-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/container-and-kubernetes-security/references/read-only-cluster-commands.md: references only installed things | pass |  |
| structural | installed content .apm/skills/container-and-kubernetes-security/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/control-framework-mapping/references/control-map-fields.md: references only installed things | pass |  |
| structural | installed content .apm/skills/control-framework-mapping/references/crosswalks-and-inheritance.md: references only installed things | pass |  |
| structural | installed content .apm/skills/control-framework-mapping/references/framework-structures.md: references only installed things | pass |  |
| structural | installed content .apm/skills/control-framework-mapping/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/data-protection-and-cryptography/references/data-protection-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/data-protection-and-cryptography/references/post-quantum-migration-planning.md: references only installed things | pass |  |
| structural | installed content .apm/skills/data-protection-and-cryptography/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/fedramp-rmf-and-cmmc-authorization/references/cui-sp800-171-and-cmmc.md: references only installed things | pass |  |
| structural | installed content .apm/skills/fedramp-rmf-and-cmmc-authorization/references/fedramp-program-state.md: references only installed things | pass |  |
| structural | installed content .apm/skills/fedramp-rmf-and-cmmc-authorization/references/rmf-steps-and-artifacts.md: references only installed things | pass |  |
| structural | installed content .apm/skills/fedramp-rmf-and-cmmc-authorization/references/ssp-and-poam-drafting.md: references only installed things | pass |  |
| structural | installed content .apm/skills/fedramp-rmf-and-cmmc-authorization/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-security-posture-assessment/references/posture-checklist-by-domain.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-security-posture-assessment/references/read-only-evidence-commands.md: references only installed things | pass |  |
| structural | installed content .apm/skills/google-cloud-security-posture-assessment/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/hipaa-security-compliance/references/breach-clocks-and-rule-status.md: references only installed things | pass |  |
| structural | installed content .apm/skills/hipaa-security-compliance/references/risk-analysis-and-baa.md: references only installed things | pass |  |
| structural | installed content .apm/skills/hipaa-security-compliance/references/security-rule-evidence.md: references only installed things | pass |  |
| structural | installed content .apm/skills/hipaa-security-compliance/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/host-and-workload-hardening/references/hardening-evidence-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/host-and-workload-hardening/references/os-and-serverless-baseline-checks.md: references only installed things | pass |  |
| structural | installed content .apm/skills/host-and-workload-hardening/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/identity-and-privileged-access-security/references/identity-review-checklist-and-evidence.md: references only installed things | pass |  |
| structural | installed content .apm/skills/identity-and-privileged-access-security/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/incident-response-and-forensics/references/cloud-evidence-and-preservation.md: references only installed things | pass |  |
| structural | installed content .apm/skills/incident-response-and-forensics/references/severity-and-decision-matrix.md: references only installed things | pass |  |
| structural | installed content .apm/skills/incident-response-and-forensics/references/tabletop-exercise-method.md: references only installed things | pass |  |
| structural | installed content .apm/skills/incident-response-and-forensics/references/timeline-and-incident-record.md: references only installed things | pass |  |
| structural | installed content .apm/skills/incident-response-and-forensics/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/network-security-assessment/references/network-review-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/network-security-assessment/references/read-only-network-commands.md: references only installed things | pass |  |
| structural | installed content .apm/skills/network-security-assessment/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/pci-dss-compliance/references/requirements-and-evidence.md: references only installed things | pass |  |
| structural | installed content .apm/skills/pci-dss-compliance/references/scoping-and-scope-reduction.md: references only installed things | pass |  |
| structural | installed content .apm/skills/pci-dss-compliance/references/validation-and-testing-cadence.md: references only installed things | pass |  |
| structural | installed content .apm/skills/pci-dss-compliance/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/penetration-testing-methodology/references/cleanup-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/penetration-testing-methodology/references/cloud-provider-testing-policies.md: references only installed things | pass |  |
| structural | installed content .apm/skills/penetration-testing-methodology/references/test-case-catalog.md: references only installed things | pass |  |
| structural | installed content .apm/skills/penetration-testing-methodology/references/test-plan-and-execution-log.md: references only installed things | pass |  |
| structural | installed content .apm/skills/penetration-testing-methodology/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-architecture-and-zero-trust/references/secure-design-review-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-architecture-and-zero-trust/references/zero-trust-maturity-worksheet.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-architecture-and-zero-trust/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-engagement-scoping-and-authorization/references/provider-testing-policies.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-engagement-scoping-and-authorization/references/rules-of-engagement-fields.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-engagement-scoping-and-authorization/references/scoping-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-engagement-scoping-and-authorization/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-findings-and-reporting/references/finding-writing-and-severity.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-findings-and-reporting/references/findings-register-format.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-findings-and-reporting/references/remediation-request-and-retest.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-findings-and-reporting/references/report-set-and-quality-checks.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-findings-and-reporting/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-handoffs-and-orchestration/references/engagement-state.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-handoffs-and-orchestration/references/handoff-artifact-fields.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-handoffs-and-orchestration/references/inbound-and-return-formats.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-handoffs-and-orchestration/references/specialist-assignments.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-handoffs-and-orchestration/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-monitoring-and-detection-engineering/references/detection-record-and-metrics.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-monitoring-and-detection-engineering/references/high-value-cloud-detections.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-monitoring-and-detection-engineering/references/log-source-coverage.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-monitoring-and-detection-engineering/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-operations-cadence/references/evidence-register.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-operations-cadence/references/operations-calendar.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-operations-cadence/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-regulatory-obligations/references/applicability-method.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-regulatory-obligations/references/notification-clock-table.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-regulatory-obligations/references/obligation-summaries.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-regulatory-obligations/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-risk-assessment-and-treatment/references/risk-matrix-and-scales.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-risk-assessment-and-treatment/references/risk-register-format.md: references only installed things | pass |  |
| structural | installed content .apm/skills/security-risk-assessment-and-treatment/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/soc2-and-iso27001-audit-readiness/references/iso27001-readiness.md: references only installed things | pass |  |
| structural | installed content .apm/skills/soc2-and-iso27001-audit-readiness/references/readiness-method-and-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/soc2-and-iso27001-audit-readiness/references/soc2-readiness.md: references only installed things | pass |  |
| structural | installed content .apm/skills/soc2-and-iso27001-audit-readiness/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/software-supply-chain-and-pipeline-security/references/iac-and-policy-gates.md: references only installed things | pass |  |
| structural | installed content .apm/skills/software-supply-chain-and-pipeline-security/references/pipeline-threat-checklist.md: references only installed things | pass |  |
| structural | installed content .apm/skills/software-supply-chain-and-pipeline-security/references/provenance-sbom-and-signing.md: references only installed things | pass |  |
| structural | installed content .apm/skills/software-supply-chain-and-pipeline-security/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/third-party-and-vendor-risk/references/contract-and-lifecycle.md: references only installed things | pass |  |
| structural | installed content .apm/skills/third-party-and-vendor-risk/references/evidence-review-checklists.md: references only installed things | pass |  |
| structural | installed content .apm/skills/third-party-and-vendor-risk/references/tiering-and-due-diligence.md: references only installed things | pass |  |
| structural | installed content .apm/skills/third-party-and-vendor-risk/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/threat-modeling-and-attack-path-analysis/references/cloud-attack-path-catalog.md: references only installed things | pass |  |
| structural | installed content .apm/skills/threat-modeling-and-attack-path-analysis/references/stride-and-dfd-catalog.md: references only installed things | pass |  |
| structural | installed content .apm/skills/threat-modeling-and-attack-path-analysis/references/threat-model-format.md: references only installed things | pass |  |
| structural | installed content .apm/skills/threat-modeling-and-attack-path-analysis/SKILL.md: references only installed things | pass |  |
| structural | installed content .apm/skills/vulnerability-management-operations/references/coverage-and-metrics.md: references only installed things | pass |  |
| structural | installed content .apm/skills/vulnerability-management-operations/references/example-sla-and-exception-policy.md: references only installed things | pass |  |
| structural | installed content .apm/skills/vulnerability-management-operations/references/prioritization-reference.md: references only installed things | pass |  |
| structural | installed content .apm/skills/vulnerability-management-operations/SKILL.md: references only installed things | pass |  |
| structural | pack doc README.md: describes the current layout | pass |  |
| structural | pack doc DESCRIPTION.md: describes the current layout | pass |  |
| structural | pack doc hooks/README.md: describes the current layout | pass |  |
| structural | pack doc docs/AGENT_INVENTORY.md: describes the current layout | pass |  |
| structural | pack doc docs/APPROVAL_MATRIX.md: describes the current layout | pass |  |
| structural | pack doc docs/FRAMEWORK_CURRENCY.md: describes the current layout | pass |  |
| structural | pack doc docs/HANDOFF_CONTRACT.md: describes the current layout | pass |  |
| structural | pack doc docs/INTEGRATION_CONTRACT.md: describes the current layout | pass |  |
| structural | pack doc docs/MAINTENANCE.md: describes the current layout | pass |  |
| structural | pack doc docs/PROMPT_INVENTORY.md: describes the current layout | pass |  |
| structural | pack doc docs/SKILL_INVENTORY.md: describes the current layout | pass |  |
| structural | pack doc docs/SOURCE_TRACEABILITY.md: describes the current layout | pass |  |
| structural | pack doc docs/TOOL_CATALOG.md: describes the current layout | pass |  |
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
| structural | tests/capability-coverage.yml names every skill exactly once | pass | 31 requirements for 31 skills |
| structural | tests/trigger-cases.yml refers only to skills the pack ships | pass |  |
| structural | tests/trigger-cases.yml prompt files exist | pass |  |
| structural | an always-on contract instruction exists (.apm/instructions/*contract*.instructions.md) | pass |  |
| structural | contract instruction states every short value listed in report-contract.yml | pass |  |
| structural | contract instruction states the fallback sentence | pass |  |
| structural | status names used in installed content are defined in report-contract.yml | pass |  |
| executable | pack unit tests (python -m unittest discover -s tests) | pass | OK |
| executable | apm compile --validate | pass | [*] All primitives validated successfully! |
| executable | apm install --target copilot,claude,codex,kiro,gemini,agent-skills succeeds | pass |  |
| executable | copilot: 4 agents generated | pass | found 4 |
| executable | claude: 4 agents generated | pass | found 4 |
| executable | codex: 4 agents generated | pass | found 4 |
| executable | kiro: 4 agents generated | pass | found 4 |
| executable | claude: penetration-test-operator keeps its tool limits after install | pass |  |
| executable | claude: security-control-reviewer keeps its tool limits after install | pass |  |
| executable | claude: security-evidence-collector keeps its tool limits after install | pass |  |
| executable | no hook files generated | pass |  |
| executable | claude: instructions generated as rules | pass | found 3 |
| executable | generated vendor files reference only installed things | pass |  |
