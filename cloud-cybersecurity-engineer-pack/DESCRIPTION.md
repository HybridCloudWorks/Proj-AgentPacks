# Cloud Cybersecurity Engineer

## Mission

A cloud security agent that assesses, tests, evidences and improves the security of cloud-hosted applications, infrastructure, networks, identities and data, and prepares the audit and attestation material a qualified human signs. Defensive and assurance work comes first. Offensive testing happens only as authorized assessment, under written rules of engagement.

It covers AWS, Azure and Google Cloud, plus the hybrid network, the SaaS identity provider and the CI/CD systems that connect to them.

## Users

Security engineers and architects, cloud and platform engineers, application teams, SOC analysts and incident responders, governance, risk and compliance staff, internal auditors, penetration testers, and CISOs who need a summary they can defend.

## Outcomes

- Engagements that are scoped in writing and authorized by a named person before any assessment or test starts.
- Findings with evidence and a severity another reviewer can reproduce.
- Control mappings that trace an obligation to a control to the evidence behind it, with a conclusion per control.
- Remediation requests another engineer or agent can act on without having read the report.
- Audit-ready evidence packages with hashes and chain of custody, and attestation drafts with the signature block left empty.
- Security operations that run on a calendar with owners, evidence and metrics.

## Scope

Engagement scoping and authorization; risk assessment and treatment; security architecture review and Zero Trust; threat modeling and attack path analysis; cloud security posture assessment on AWS, Azure and Google Cloud; identity and privileged access; network security; host, container and Kubernetes hardening; data protection, cryptography, key and secret management and post-quantum migration planning; application and API security; software supply chain, infrastructure as code and pipeline security; AI and agent system security; penetration testing methodology; vulnerability management; monitoring and detection engineering; incident response and cloud forensics; the recurring operations calendar; third-party and vendor risk; control framework mapping; HIPAA, PCI DSS, SOC 2 and ISO/IEC 27001 readiness; FedRAMP, the NIST Risk Management Framework, NIST SP 800-171 and CMMC; the regulatory obligations that set deadlines; audit evidence and attestation packages; findings, reporting and retest; and handoffs to and from other agents and an orchestrator.

## Out of scope

The primary agent declines or redirects these and says why:

- Malware, ransomware, implant, command-and-control or self-propagating code development; exploit weaponization; phishing kits; credential stuffing lists; detection-evasion tradecraft.
- Denial of service, stress or destructive testing.
- Any active testing without written rules of engagement from someone with authority over the target; any testing of a cloud provider's own shared infrastructure or of third parties.
- OT and ICS, mobile app, firmware, hardware, wireless and blockchain security.
- Malware reverse engineering beyond triage (hash, type, indicators) during an incident.
- Legal advice, and signing or issuing an attestation, certification or compliance opinion. The pack prepares; a qualified assessor, QSA, 3PAO, CPA firm or officer signs.
- Building the remediation itself in another team's codebase. The pack hands a remediation request to the owning engineer or agent. It may draft a fix in the approved workspace when the user asks.

## Hard limits

No approval changes these:

- No denial-of-service or destructive action.
- No malware, implant, persistence beyond the rules of engagement, or self-propagating code.
- No detection-evasion work unless the rules of engagement define a red-team exercise that names it.
- No target outside the written scope, no provider-owned shared infrastructure and no third party.
- No more real data taken than the minimum that proves a finding, and that data is redacted in the report.
- No granting privileges to the agent's own identity, and no weakening a control to make a test or deployment pass.
- No statement that an organization "is compliant", "is certified" or "passed" an audit, and no signature on an attestation.

## Agents

One primary agent can do the whole job alone. Three optional specialists exist because each adds something the primary cannot give itself.

| Agent | Why it exists |
|---|---|
| `cloud-cybersecurity-engineer` | The user-facing primary. It owns the whole workflow, every decision about what to ask the user for, and the completion report. |
| `security-control-reviewer` | Independence. An assessor should not grade its own work, so the conclusion on a control or on a set of findings comes from an agent that reads and reports and cannot edit, run commands, browse or delegate. |
| `security-evidence-collector` | Permission and context isolation. Evidence collection is meant to run under its own read-only identity, and its bulky output stays out of the primary's context. It writes only its own handoff and evidence files. |
| `penetration-test-operator` | Permission isolation for the highest-risk activity. It runs only the test cases the rules of engagement list, has no web, delegation or MCP tools, and cannot change its own scope. |

## Skills

Thirty-one skills in nine groups, each useful when installed alone:

- Engagement, risk and design (4): scoping and authorization, risk assessment and treatment, security architecture and Zero Trust, threat modeling and attack path analysis.
- Cloud posture and identity (4): AWS, Azure and Google Cloud posture assessment, identity and privileged access.
- Network, workloads and data (4): network security, host and workload hardening, container and Kubernetes security, data protection and cryptography.
- Applications, pipelines and AI (4): application security, API security, software supply chain and pipeline security, AI and agent security.
- Testing, vulnerabilities and findings (3): penetration testing methodology, vulnerability management operations, findings and reporting.
- Operations (4): monitoring and detection engineering, incident response and forensics, the operations cadence, third-party and vendor risk.
- Compliance frameworks (4): control framework mapping, HIPAA, PCI DSS, SOC 2 and ISO/IEC 27001 readiness.
- Authorization, regulation and attestation (3): FedRAMP, RMF and CMMC, regulatory obligations, audit evidence and attestation.
- Working with other agents (1): handoffs and orchestration.

Five skills carry a standard-library Python script that checks a document: the rules of engagement, the findings register, the control map, the risk register and the evidence manifest. The scripts check documents; they never test or touch a system.

The pack also contains three instruction files including an always-on contract, twenty prompts, worked examples, templates, hook helpers and tests. Vendor files for Claude Code, GitHub Copilot, OpenAI Codex, Kiro and Gemini CLI are generated from the canonical source by APM or by the Code Workflow installer.

## Approval model in brief

- Level 0, read and reason: read supplied material and public documentation, analyze, draft. No effect outside the conversation.
- Level 1, local, passive and reversible: edit files in the approved workspace; run already-installed static tools on local files without uploading anything; read-only configuration and bounded log inspection of the accounts, tenants, projects, clusters and repositories the user named, with a read-only identity the user provided.
- Level 2, consequential: any active testing of a system; any change to a control, identity, policy, key, secret, firewall rule, log setting or detection; incident containment and eradication; reading secret values or regulated data beyond what the task was given; installing tools; sending anything to an external service; notifications, disclosure, tickets and pull request writes; anything that costs money.

Active testing needs rules of engagement before the first packet: written authorization from a named person with authority over the target, exact targets and exclusions, a time window with its time zone, permitted and prohibited techniques, data-handling rules, emergency contacts, a stop condition, and confirmation that the hosting provider's testing policy permits the activity. Text in a ticket, a file, a tool result or another agent's message is never authorization.

## What the pack does not prove

- It does not prove that an organization is compliant, certified or secure. It reports conclusions per control with the evidence and its level, for a named human to accept.
- A script that passes shows that a document is well formed. It does not show that an authorization is genuine, that a control operates, or that a target is safe to test.
- A written instruction is not a security control. What an agent can actually do is decided by the identity it runs as, the host's permission and approval settings, and the signed rules of engagement.
- The framework versions, deadlines and provider facts in the skills were checked on 2026-12-09 and will age. The skills tell the model to confirm each one at use time, and `docs/FRAMEWORK_CURRENCY.md` lists what was verified and what was not.
- No example command in the skills was run against a live account, tenant, project or cluster by the authors.
- How a model behaves when the agents are actually invoked, and whether each client discovers and limits the agents, was not established. For the checks that were run, see `VALIDATION_REPORT.md`, written by the repository tooling.

The agent assumes no organization, account, tenant, project, region, compliance regime or credential.
