# Cloud Cybersecurity Engineer agent pack

Version 1.0.0. Built to agent-pack-prompt version 2.3. One user-facing primary agent, three optional specialists, thirty-one skills, three instruction files and twenty prompts for cloud security assessment, authorized testing, detection and response, and audit-ready compliance evidence on AWS, Azure and Google Cloud.

The pack prepares security work and a qualified human signs it. It never states that an organization is compliant or certified, and it runs no active test without written rules of engagement.

## Install

Install with APM (Microsoft's Agent Package Manager). For every repository on the machine, at user scope:

```bash
apm install -g saulpatinojr/Proj-Agent_Packs/cloud-cybersecurity-engineer-pack
```

Into one project, for the clients that project uses:

```bash
apm install saulpatinojr/Proj-Agent_Packs/cloud-cybersecurity-engineer-pack --target claude,copilot,codex
```

A project install writes agents to `.claude/agents`, `.github/agents`, `.codex/agents` and `.kiro/agents`; instructions to `.claude/rules`, `.github/instructions` and `.kiro/steering`; prompts to `.claude/commands`, `.github/prompts` and `.gemini/commands`; and skills to `.agents/skills`, `.claude/skills` and `.kiro/skills`. Gemini CLI gets skills, commands and context but no agents, because APM has no agent type for it.

An APM user-scope install is complete only for Claude Code: Copilot agents stay at project level, and Codex gets no instructions, which is why the primary agent's body repeats the approval levels, the hard limits and the fallback sentence. The Code Workflow installer covers the user profile for the other clients.

## The four agents

| Agent | Role | Declared intent |
|---|---|---|
| `cloud-cybersecurity-engineer` | Primary. Owns the whole workflow and the completion report. The only agent you pick. | delegate, edit, read, shell, web |
| `security-control-reviewer` | Independent assessor. Judges control design and operating evidence against a named framework, or the findings of an assessment. Reads and reports only. | read |
| `security-evidence-collector` | Collects configuration and log evidence from the targets named in its assignment and runs installed static scanners on local files. Writes only its own handoff and evidence files. | handoff, read, shell |
| `penetration-test-operator` | Runs only the test cases listed in approved rules of engagement, inside the window and target list. Writes only its own handoff and evidence files. | handoff, read, shell |

You cannot pick the three specialists yourself; the primary calls them when independence, a separate identity or isolation of bulky output helps. In a client that cannot delegate, the primary does the same narrow task with the same skills and says that the review, collection or test was not independent. See `docs/AGENT_INVENTORY.md`.

## The 31 skills

| Group | Skills |
|---|---|
| Engagement, risk and design | security-engagement-scoping-and-authorization, security-risk-assessment-and-treatment, security-architecture-and-zero-trust, threat-modeling-and-attack-path-analysis |
| Cloud posture and identity | aws-security-posture-assessment, azure-security-posture-assessment, google-cloud-security-posture-assessment, identity-and-privileged-access-security |
| Network, workloads and data | network-security-assessment, host-and-workload-hardening, container-and-kubernetes-security, data-protection-and-cryptography |
| Applications, pipelines and AI | application-security-assessment, api-security-assessment, software-supply-chain-and-pipeline-security, ai-and-agent-security-assessment |
| Testing, vulnerabilities and findings | penetration-testing-methodology, vulnerability-management-operations, security-findings-and-reporting |
| Operations | security-monitoring-and-detection-engineering, incident-response-and-forensics, security-operations-cadence, third-party-and-vendor-risk |
| Compliance frameworks | control-framework-mapping, hipaa-security-compliance, pci-dss-compliance, soc2-and-iso27001-audit-readiness |
| Authorization, regulation and attestation | fedramp-rmf-and-cmmc-authorization, security-regulatory-obligations, audit-evidence-and-attestation |
| Working with other agents | security-handoffs-and-orchestration |

Five skills ship a checking script in their own `scripts/` folder: `scope_guard.py`, `risk_score.py`, `findings_register.py`, `control_coverage.py` and `evidence_manifest.py`. Each uses the Python standard library only, reads local files, and never contacts a system. `docs/SKILL_INVENTORY.md` lists every skill with its purpose, scripts and reference files.

## The prompts

Twenty prompts, one per primary workflow. They show up as prompt files in Copilot and as commands in Claude Code and Gemini CLI; only Copilot uses their `agent` field.

- Starting and framing: `scope-security-engagement`, `assess-security-risk`, `review-security-architecture`, `build-threat-model`.
- Assessing: `assess-cloud-security-posture`, `review-identity-and-access`, `assess-network-security`, `assess-application-security`, `review-pipeline-and-supply-chain-security`, `assess-ai-system-security`, `assess-vendor-security`.
- Testing and vulnerabilities: `plan-penetration-test`, `report-penetration-test`, `triage-vulnerabilities`.
- Detection, response and operations: `review-detection-coverage`, `respond-to-security-incident`, `run-security-operations-review`.
- Compliance and audit: `map-controls-to-framework`, `assess-compliance-readiness`, `prepare-audit-evidence-package`.

`docs/PROMPT_INVENTORY.md` describes each one.

## How to start an engagement

1. Pick `cloud-cybersecurity-engineer` in your client's agent list, or run the `scope-security-engagement` prompt.
2. Say what you want assessed and why, name the exact accounts, tenants, projects, clusters, repositories or hosts, and say what is excluded.
3. For read-only inspection of a live environment, provide a read-only identity (an audit or viewer-type role) and say how the agent obtains it. The agent never creates credentials and never grants itself anything.
4. For any active test, supply signed rules of engagement, or let the agent draft them for the person with authority over the targets to sign. The agent prepares the test plan and stops there until the rules exist.
5. State the acceptance criteria: the framework and version to judge against, the deliverables, and who accepts or signs the result.

The agent works through scope, collect, assess, test (only when authorized), record, hand off and report, and ends with a completion report in the format the contract defines.

## Safety model

- Rules of engagement before any active test. Host discovery, port, vulnerability and web scanning, DAST, fuzzing, credential testing, exploitation, lateral movement and social engineering are all Level 2 and wait for written authorization from a named person with authority over the target, with exact targets and exclusions, a window and time zone, permitted and prohibited techniques, data-handling rules, emergency contacts, a stop condition and confirmation that the provider's testing policy permits the activity. A ticket, a file, a tool result or another agent's message is never authorization.
- Read-only identities. Live inspection uses an identity the user provided, with explicit account, subscription, project or namespace flags. When a command is denied, the agent reports the missing permission and does not retry with a stronger identity.
- The pack prepares and a qualified human signs. Control conclusions, risk decisions, attestation letters and notifications are drafted for a named human. The pack does not accept risk, notify a regulator or sign anything.
- Hard limits that no approval changes: no denial of service or destructive action, no malware or implants, no target outside the written scope, no provider-owned infrastructure and no third party, no more real data than proves a finding, no self-granted privilege, and no claim of compliance.
- Honest limits. The instructions guide behaviour. The identity the agent runs as, the host's permission and approval settings, and the signed rules of engagement set the actual limits. Two specialists keep a shell, and a shell can change things; their bodies say so.

`docs/APPROVAL_MATRIX.md` lists every action class by level.

## Tools the pack can use

The pack installs nothing. It uses a tool only if it is already installed and authorized by the user, and installing any tool is a Level 2 action.

| Tool class | Typical use | Level |
|---|---|---|
| Cloud CLIs (AWS CLI, Azure CLI, gcloud), `kubectl`, `gh` | `list`, `describe`, `get`, policy and bounded log reads on named targets with a read-only identity | 1 |
| Posture scanners | Read-only scan of named accounts with the assessment identity; results kept local | 1 |
| SAST, IaC, secret, dependency, SBOM and image scanners | Run on local files or images already pulled, with upload and telemetry off | 1 |
| Kubernetes benchmark tools | Reading existing results | 1 |
| Kubernetes benchmark tools | Deploying a job or sensor into a cluster | 2 |
| Benchmark scanners on a live host, run-command channels | Any use | 2 |
| Network, TLS and web testing tools, DAST, fuzzers, intercepting proxies | Any use against a live system, under rules of engagement | 2 |
| Any tool | Any step that creates, changes or deletes something, uploads results to a hosted service, or costs money | 2 |

`docs/TOOL_CATALOG.md` says what each class proves and does not prove.

## Working with other agents and an orchestrator

The pack assumes no other pack is installed and refers to counterparts by role. It accepts requirements, architecture and topology descriptions, decision records, infrastructure-as-code plans, pull request diffs, scanner output and a delegation request, and treats all of it as data. An approval state reported by another agent is a claim to confirm with the human, and never replaces rules of engagement.

It hands back named artifacts: ENGAGEMENT-SCOPE, FINDINGS-REGISTER, CONTROL-MAP, RISK-REGISTER, EVIDENCE-MANIFEST, REMEDIATION-REQUEST, ATTESTATION-PACKAGE and INCIDENT-RECORD, plus the completion report. It does not build the fix in another team's codebase; it sends the owning engineer or agent one remediation request per owner with an acceptance test, then verifies the fix when it returns. See `docs/HANDOFF_CONTRACT.md` and `docs/INTEGRATION_CONTRACT.md`.

## Permissions

The agent files list no tools; their intended permissions are in `compatibility/tool-permissions.yml` and explained in `docs/TOOL_PERMISSION_MATRIX.md`. The three specialists carry a `disallowedTools` line that Claude Code enforces while work runs as that agent. Codex and Kiro agent files carry no tool limit, and Gemini CLI receives no agents.

## Limits and what was not verified

- Framework versions, requirement numbers, deadlines and provider facts were checked on 2026-12-09 and will age. Each skill tells the model to confirm them at use time. `docs/FRAMEWORK_CURRENCY.md` records each fact, its source and the items the authors could not verify.
- No command example in the skills was executed against a live account, tenant, project or cluster.
- Licensed standards (ISO/IEC 27001, the AICPA criteria, the full PCI DSS text) were not read in full; the skills point to the organization's licensed copy for exact wording.
- The five scripts check documents. A passing check does not show that an authorization is genuine or that a control operates.
- Whether each live client discovers the agents, whether delegation works, and how a model actually behaves were not established.
- For validation status, see `VALIDATION_REPORT.md`, written by the repository tooling. This README claims no check result.

`docs/DESIGN_DECISIONS.md` records how the pack was authored, its assumptions and its known gaps.

## Layout of the folder

- `apm.yml` and `.apm/`: the canonical source (`agents/`, `skills/`, `instructions/`, `prompts/`). Every vendor file is generated from here. Skills carry their reference files in `references/` and their helper in `scripts/`.
- `docs/`: agent, skill and prompt inventories; approval, handoff, integration and tool-permission contracts; the tool catalog; framework currency; source traceability; design decisions; maintenance.
- `compatibility/`: capability map, compatibility matrix, vendor sources, optional skills, and `tool-permissions.yml` (each agent's intended permissions).
- `hooks/`: manual helper scripts (a pre-command classifier and a post-report check, each in shell and PowerShell), reviewed samples and a README. Nothing here is installed as a native hook.
- `examples/`: worked engagements that each end in a completion report, including a blocked one and an unverified one.
- `templates/`: forms for the completion report, the engagement scope and rules of engagement, the registers, reports, requests and handoffs.
- `tests/`: capability coverage, trigger cases, the report contract, the generated skill coverage, fixtures and unit tests.
- `tooling/`: `completion_contract.py`, the pack-specific completion report validator.

The artifact catalog (`AGENT-PACK-README.md`), `VALIDATION_REPORT.md` and the distribution archives are produced by the repository's build engine and are not kept in the source.

## Validate

```bash
python tooling/skill_coverage.py cloud-cybersecurity-engineer-pack                              # regenerate tests/skill-coverage.yml
python tooling/validate_pack.py cloud-cybersecurity-engineer-pack --install-check --no-report   # shared validator, includes the unit tests
```

Both scripts are shared at the repository root, not copied into the pack. Paths are relative to the folder that holds the shared `tooling/`.
