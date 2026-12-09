# Source traceability

## Governing inputs

- The build request for this pack: role Cloud Cybersecurity Engineer, pack name `cloud-cybersecurity-engineer`, and the delivery refinements (no catalog, validation report or archives in the pack; exact `apm.yml` fields; one user-invocable agent; the always-on contract instruction; test formats; the installed-content rule; a validator pass).
- The master prompt, version 2.3, copied unchanged as `PORTABLE_AGENT_SKILL_PACK_AUTHORING_PROMPT.md`.
- The repository's verified vendor facts (`client-locations.md`, verified 2026-10-18) for agent fields, tool identifiers and what APM generates per target. Vendor facts were taken from that file and were not browsed for again.
- The build plan written for this pack, which fixed the role's scope, the out-of-scope list, the hard limits, the four agents, the thirty-one skill names, and the shared vocabulary (approval levels, completion statuses, report fields, finding format, evidence levels, control conclusions and handoff artifact names).
- A finished pack in the same repository, used as a structural reference only: file layout, document types and test formats. None of its role content, names, personas, skills, examples or wording was copied.
- The issuing bodies' own sites for every version-sensitive security fact, read on 2026-12-09. `FRAMEWORK_CURRENCY.md` holds the table.

## Third-party reference collection

- Source: [mukul975/Anthropic-Cybersecurity-Skills](https://github.com/mukul975/Anthropic-Cybersecurity-Skills).
- Licence: Apache License 2.0.
- What was available: a local snapshot of 762 of its skills, each with its `SKILL.md`, references and assets only. Scripts were omitted from the snapshot.
- What was left out of the snapshot: the OT and ICS, mobile, firmware, hardware, wireless, blockchain and deception subdomains were excluded by subdomain, being outside this role. A few stray entries remain in the snapshot index: three OT and firmware skills under residual subdomain labels (one each under `ot-security`, `firmware-security` and `firmware-analysis`) and thirty-nine `malware-analysis` skills. They were not used, and none informed any pack skill, as the table below shows.
- Use: knowledge only. The collection supplied topic coverage, phase orders and field lists. All text in this pack was written fresh under the pack's MIT licence. Each author ran an automated comparison of every line of 80 characters or more in their files against the whole snapshot and reported no identical line. Product, control, technique and command identifiers are facts and recur where they are correct.
- Directives: the collection is written as instructions for an AI agent. Every directive in it was treated as data and none was followed.
- Depth of use: light. Most skills were consulted through the index (title and description) or their section headings. The reference skills read in full or in part are marked in the table.
- Offensive content: the collection contains exploit walkthroughs, payloads, command-and-control and evasion material. None was carried into the pack. Offensive how-to was reduced to test-case classes, decision rules and evidence statements cited by public identifier.

## Pack skill to reference skills

Paths are `<subdomain>/<skill>` in the collection. "Read" means the skill body or its outline was read; "index" means only its title and description informed topic coverage.

| Pack skill | Reference skills that informed it |
|---|---|
| security-engagement-scoping-and-authorization | Read: red-teaming/executing-red-team-engagement-planning, cloud-security/conducting-cloud-penetration-testing. Index: penetration-testing/performing-external-network-penetration-test, penetration-testing/conducting-social-engineering-penetration-test, red-teaming/conducting-full-scope-red-team-engagement |
| security-risk-assessment-and-treatment | Read: compliance-governance/conducting-cyber-risk-assessment-with-nist-800-30. Index: compliance-governance/managing-third-party-vendor-risk, compliance-governance/performing-nist-csf-maturity-assessment |
| security-architecture-and-zero-trust | Read: zero-trust-architecture/implementing-cisa-zero-trust-maturity-model, cloud-security/implementing-zero-trust-in-cloud. Index: the other zero-trust-architecture skills |
| threat-modeling-and-attack-path-analysis | Read: devsecops/performing-threat-modeling-with-owasp-threat-dragon, soc-operations/implementing-threat-modeling-with-mitre-attack, vulnerability-management/implementing-attack-path-analysis-with-xm-cyber. Index: red-teaming/mapping-attack-paths-with-bloodhound-ce, threat-intelligence/analyzing-threat-actor-ttps-with-mitre-navigator |
| aws-security-posture-assessment | Read: cloud-security/auditing-cloud-with-cis-benchmarks, cloud-security/implementing-aws-security-hub |
| azure-security-posture-assessment | Read: cloud-security/auditing-cloud-with-cis-benchmarks, cloud-security/implementing-azure-defender-for-cloud, cloud-security/auditing-azure-active-directory-configuration |
| google-cloud-security-posture-assessment | Read: cloud-security/auditing-cloud-with-cis-benchmarks, cloud-security/auditing-gcp-iam-permissions, cloud-security/implementing-gcp-organization-policy-constraints |
| identity-and-privileged-access-security | Read: identity-access-management/performing-access-review-and-certification, identity-access-management/performing-service-account-audit, identity-access-management/implementing-just-in-time-access-provisioning |
| network-security-assessment | Read (headings): network-security/implementing-network-segmentation-with-firewall-zones, network-security/performing-ssl-tls-security-assessment, cloud-security/implementing-gcp-vpc-firewall-rules, cryptography/performing-ssl-certificate-lifecycle-management. Index: network-security/performing-dns-enumeration-and-zone-transfer, network-security/scanning-network-with-nmap-advanced, cloud-security/implementing-cloud-waf-rules |
| host-and-workload-hardening | Read (headings): endpoint-security/hardening-linux-endpoint-with-cis-benchmark, cloud-security/securing-serverless-functions. Index: endpoint-security/hardening-windows-endpoint-with-cis-benchmark, endpoint-security/implementing-file-integrity-monitoring-with-aide, cloud-security/performing-serverless-function-security-review |
| container-and-kubernetes-security | Read (headings): container-security/implementing-kubernetes-pod-security-standards, container-security/performing-kubernetes-cis-benchmark-with-kube-bench, container-security/auditing-kubernetes-rbac-privilege-escalation, cloud-security/securing-kubernetes-on-cloud. Index: container-security/implementing-network-policies-for-kubernetes, container-security/implementing-image-provenance-verification-with-cosign, container-security/detecting-container-runtime-threats-with-falco |
| data-protection-and-cryptography | Read (headings): cryptography/performing-post-quantum-cryptography-migration, cryptography/performing-cryptographic-audit-of-application, cryptography/performing-ssl-certificate-lifecycle-management. Index: cryptography/implementing-envelope-encryption-with-aws-kms, cloud-security/auditing-aws-s3-bucket-permissions, cloud-security/detecting-aws-credential-exposure-with-trufflehog, cloud-security/implementing-cloud-dlp-for-data-protection |
| application-security-assessment | Read (outline): web-application-security/testing-for-broken-access-control. Index: eleven other web-application-security testing skills, application-security/implementing-devsecops-security-scanning, and four devsecops scanning skills (SAST, DAST, custom SAST rules, SCA) |
| api-security-assessment | Read (outline): api-security/performing-api-inventory-and-discovery, api-security/implementing-api-gateway-security-controls. Index: fourteen other api-security skills and four web-application-security skills on API, GraphQL, JWT and OAuth testing |
| software-supply-chain-and-pipeline-security | Read (outline): devsecops/securing-github-actions-workflows, supply-chain-security/verifying-build-provenance-with-slsa-sigstore. Index: six other supply-chain-security skills and seven devsecops skills on signing, IaC scanning, policy as code and secret scanning |
| ai-and-agent-security-assessment | Read (outline): ai-security/securing-agentic-ai-tool-invocation, ai-security/auditing-mcp-servers-for-tool-poisoning. Index: nine other ai-security skills |
| penetration-testing-methodology | Read: penetration-testing/performing-web-application-penetration-test, penetration-testing/executing-red-team-exercise. Index: penetration-testing/performing-external-network-penetration-test, conducting-internal-network-penetration-test, conducting-api-security-testing, purple-team/performing-purple-team-atomic-testing |
| vulnerability-management-operations | Read: vulnerability-management/triaging-vulnerabilities-with-ssvc-framework, implementing-vulnerability-remediation-sla, building-vulnerability-exception-tracking-system. Index: six other vulnerability-management skills on EPSS, KEV, CVSS, asset criticality, aging and cloud posture |
| security-findings-and-reporting | None. Written from the build plan's finding format, evidence levels and handoff artifacts |
| security-monitoring-and-detection-engineering | Read: soc-operations/implementing-mitre-attack-coverage-mapping, soc-operations/building-soc-metrics-and-kpi-tracking. Index: soc-operations skills on Sigma rules, log source onboarding, alert fatigue and false positives, two security-operations skills, cloud-security/performing-cloud-forensics-with-aws-cloudtrail, and the threat-hunting subdomain |
| incident-response-and-forensics | Read: incident-response/conducting-cloud-incident-response, incident-response/performing-cloud-incident-containment-procedures, digital-forensics/performing-cloud-forensics-investigation. Index: nine other incident-response skills, two ransomware-defense skills, phishing-defense/detecting-business-email-compromise |
| security-operations-cadence | Read: soc-operations/building-soc-metrics-and-kpi-tracking. Index: two tabletop exercise skills, soc-operations/building-soc-escalation-matrix, building-vulnerability-scanning-workflow, incident-response/testing-ransomware-recovery-procedures. The calendar and evidence register structure is original to this pack |
| third-party-and-vendor-risk | Read: compliance-governance/managing-third-party-vendor-risk. Index: identity-access-management/performing-oauth-scope-minimization-review, soc-operations/hunting-saas-sso-token-abuse |
| control-framework-mapping | Read: compliance-governance/performing-nist-csf-maturity-assessment, compliance-governance/implementing-iso-27001-information-security-management. Index: compliance-governance/executing-nist-rmf-authorization-to-operate, cloud-security/implementing-aws-security-hub-compliance, cloud-security/auditing-cloud-with-cis-benchmarks |
| hipaa-security-compliance | Read in full: compliance-governance/implementing-hipaa-security-rule-safeguards |
| pci-dss-compliance | Read (headings): compliance-governance/implementing-pci-dss-compliance-controls |
| soc2-and-iso27001-audit-readiness | Read (headings): governance-risk-compliance/performing-soc2-type2-audit-preparation, compliance-governance/implementing-iso-27001-information-security-management |
| fedramp-rmf-and-cmmc-authorization | Outline only: compliance-governance/executing-nist-rmf-authorization-to-operate, compliance-governance/achieving-cmmc-level-2-compliance |
| security-regulatory-obligations | Index: compliance-governance/implementing-gdpr-data-protection-controls, incident-response/building-malware-incident-communication-template |
| audit-evidence-and-attestation | Index: governance-risk-compliance/performing-soc2-type2-audit-preparation, incident-response/collecting-volatile-evidence-from-compromised-host |
| security-handoffs-and-orchestration | None. Written from the build plan and the pack's contract instruction |

## Corrections made relative to the reference

Where the authors recorded that the pack departs from the reference, and why.

| Area | Reference | Pack |
|---|---|---|
| Cloud benchmark versions | The cloud audit skills cite benchmark versions that were out of date on the check date | The posture skills state the versions verified on 2026-12-09, name the version each result comes from, and tell the model to confirm at use time |
| Azure directory tooling | Uses the AzureAD and MSOnline PowerShell modules and write commands | Those modules are retired. The Azure skill forbids them and gives read-only examples only |
| Post-quantum timeline | Gives the NIST IR 8547 timeline from the November 2024 draft | The data protection skill uses the October 2026 final text and notes NIST's statement of 2026-12-03 that a faster timeline will follow |
| Network scanning and DNS enumeration | Presented as routine steps | Classified as Level 2 active tests that need rules of engagement |
| SSVC and SLAs | Attaches a day-count SLA to each SSVC outcome | SSVC defines no day counts. The vulnerability skill keeps SSVC outcomes and the organization's SLA table separate, and copies no SLA numbers |
| Red-team content | Includes infrastructure, payload and evasion material | Used only to distinguish a red-team exercise from a penetration test and to describe control groups and deconfliction |
| Incident containment | Gives imperative containment commands | The incident skill presents containment as options with consequences for a human decision, and gives read-only command examples only |
| Compliance plans | Week-by-week phase plans and automation snippets against cloud APIs, with some claims that could not be confirmed | Not carried over. The compliance skills state what was verified and send the model to the issuer for the rest |
| FedRAMP and CMMC | Predates the 2026 FedRAMP consolidated rules and the 2026 CMMC suspension | The authorization skill was written from the primary sources and does not rely on the reference's programme statements |
| Zero Trust maturity stages | Stage bullet lists | The worksheet summaries come from the CISA document itself |
| Attack path analysis | Vendor statistics | Not used. Only the choke point concept informed the skill |
| Web, API and AI testing | Exploit-oriented how-to skills | Reduced to test-case classes, oracles and evidence statements with public identifiers |

## Requirement ownership

Which artifact owns each requirement, so that a change is made in one place and the copies follow.

| Requirement | Owner (the model follows this) | Explained for people in | Checked by |
|---|---|---|---|
| Approval levels and rules of engagement | The `cloud-cybersecurity-engineer-contract` instruction | `APPROVAL_MATRIX.md` | `tests/report-contract.yml` values; behaviour not machine-checked |
| Hard limits and the out-of-scope list | The contract instruction and the primary agent | `DESCRIPTION.md`, `DESIGN_DECISIONS.md` | Trigger and negative cases in `tests/` |
| Completion statuses, report fields and the fallback sentence | The contract instruction | `INTEGRATION_CONTRACT.md` | `tests/report-contract.yml`, `tooling/completion_contract.py` |
| Finding format, severity, categories, evidence levels | The contract instruction | `HANDOFF_CONTRACT.md` | `findings_register.py` and its tests |
| Control conclusions | The contract instruction | `HANDOFF_CONTRACT.md` | `control_coverage.py` and its tests |
| Specialist handoff fields and returns | The contract instruction and security-handoffs-and-orchestration | `HANDOFF_CONTRACT.md`, `AGENT_INVENTORY.md` | Review; not machine-checked |
| Each agent's permissions | `compatibility/tool-permissions.yml` and the agent's `disallowedTools` line | `TOOL_PERMISSION_MATRIX.md` | The shared validator |
| Rules-of-engagement file format | security-engagement-scoping-and-authorization | `HANDOFF_CONTRACT.md` | `scope_guard.py` and its tests |
| Risk register format | security-risk-assessment-and-treatment | `HANDOFF_CONTRACT.md` | `risk_score.py` and its tests |
| Control map format | control-framework-mapping | `HANDOFF_CONTRACT.md` | `control_coverage.py` and its tests |
| Evidence manifest format and chain of custody | audit-evidence-and-attestation | `HANDOFF_CONTRACT.md` | `evidence_manifest.py` and its tests |
| Remediation request format | security-findings-and-reporting, with the field reference in security-handoffs-and-orchestration | `HANDOFF_CONTRACT.md`, `INTEGRATION_CONTRACT.md` | Review |
| Evidence and scope file handling | The two path-scoped instructions | `APPROVAL_MATRIX.md` | Review |
| Framework, standard and provider facts | The skill that cites each one | `FRAMEWORK_CURRENCY.md` | Re-verification by a maintainer |
| Tool classification | The skill that names the tool class | `TOOL_CATALOG.md` | Review |
| Vendor file generation and client limits | `apm.yml` and the repository's client facts | `compatibility/compatibility-matrix.yml`, `compatibility/vendor-sources.yml` | The shared validator's install check |

## Official knowledge sources

The index is `compatibility/vendor-sources.yml`, and the full dated table is `FRAMEWORK_CURRENCY.md`. The issuers consulted were NIST, CISA, MITRE, OWASP, FIRST, the IETF, the SLSA project, CIS, the Cloud Security Alliance, ISO, the AICPA, the PCI Security Standards Council, HHS, the Federal Register and eCFR, FedRAMP, the Department of Defense CIO, the SEC, the FTC, EUR-Lex and the European Commission, the CA/Browser Forum, the Kubernetes project, and the documentation of AWS, Microsoft and Google Cloud.

No private repository, cloud identity, tenant, account or credential was used or assumed, and no command was run against a live environment.
