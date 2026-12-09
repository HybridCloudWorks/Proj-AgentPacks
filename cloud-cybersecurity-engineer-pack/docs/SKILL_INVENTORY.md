# Skill inventory

Thirty-one skills in nine groups. Each row gives the skill's purpose, the helper script it ships (if any), its reference files, and the workflow prompt closest to it. `PROMPT_INVENTORY.md` is the authority on what each prompt does; the prompt column here is a pointer by topic.

Scripts are in the skill's `scripts/` folder and reference files in its `references/` folder, so both install with the skill.

## Engagement, risk and design

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| security-engagement-scoping-and-authorization | Define scope, exclusions, window, authority, provider testing policy and data handling, and produce the ENGAGEMENT-SCOPE and rules of engagement before any assessment or test. | `scope_guard.py` | provider-testing-policies, rules-of-engagement-fields, scoping-checklist | scope-security-engagement |
| security-risk-assessment-and-treatment | Identify threat sources and events, rate likelihood and impact, keep the RISK-REGISTER, and record treatment and acceptance with owner and expiry. | `risk_score.py` | risk-matrix-and-scales, risk-register-format | assess-security-risk |
| security-architecture-and-zero-trust | Review a design against secure-by-design principles and Zero Trust tenets, rate maturity per pillar with an evidence level, and set a target state and roadmap. | none | secure-design-review-checklist, zero-trust-maturity-worksheet | review-security-architecture |
| threat-modeling-and-attack-path-analysis | Build data-flow based threat models, abuse cases, attack trees and attack paths, map them to ATT&CK and ATLAS, and trace mitigations to controls. Analysis on paper only. | none | cloud-attack-path-catalog, stride-and-dfd-catalog, threat-model-format | build-threat-model |

## Cloud posture and identity

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| aws-security-posture-assessment | Assess organization, account, identity, network, data, logging and detection posture on AWS from read-only evidence. | none | posture-checklist-by-domain, read-only-evidence-commands | assess-cloud-security-posture |
| azure-security-posture-assessment | Assess tenant, management group, subscription, Entra ID, network, data, logging and Defender posture on Azure from read-only evidence. | none | posture-checklist-by-domain, read-only-evidence-commands | assess-cloud-security-posture |
| google-cloud-security-posture-assessment | Assess organization, folder, project, IAM, network, data, logging and Security Command Center posture on Google Cloud from read-only evidence. | none | posture-checklist-by-domain, read-only-evidence-commands | assess-cloud-security-posture |
| identity-and-privileged-access-security | Review workforce and workload identity, federation, phishing-resistant authentication, privileged access, entitlements and break-glass accounts. | none | identity-review-checklist-and-evidence | review-identity-and-access |

## Network, workloads and data

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| network-security-assessment | Review segmentation, exposure, firewall and security-group rules, DNS, TLS, remote access, DDoS readiness, hybrid links and egress control. | none | network-review-checklist, read-only-network-commands | assess-network-security |
| host-and-workload-hardening | Review operating system and VM baselines, patch posture, endpoint protection, image pipelines, drift and serverless function settings. | none | hardening-evidence-checklist, os-and-serverless-baseline-checks | assess-cloud-security-posture |
| container-and-kubernetes-security | Review image, registry, cluster, admission, workload, network policy, secrets and runtime security for Kubernetes and managed container services. | none | cluster-review-checklist, read-only-cluster-commands | assess-cloud-security-posture |
| data-protection-and-cryptography | Review classification, encryption at rest and in transit, key and secret management, tokenization, backup protection, cryptographic agility and post-quantum planning. | none | data-protection-checklist, post-quantum-migration-planning | assess-cloud-security-posture |

## Applications, pipelines and AI

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| application-security-assessment | Review design and code against OWASP ASVS and the Top 10, triage SAST, SCA and DAST results, and plan authenticated testing under rules of engagement. | none | asvs-coverage-checklist, code-review-checklist, scanner-triage-and-dynamic-test-planning | assess-application-security |
| api-security-assessment | Build the API inventory and review authentication, object and function level authorization, rate limits, schema validation and gateway controls against the OWASP API Security Top 10. | none | api-top10-coverage, token-and-protocol-checklist | assess-application-security |
| software-supply-chain-and-pipeline-security | Review source, build, artifact and deploy integrity, IaC scanning, CI/CD permissions and OIDC federation, SBOM, provenance and signing. | none | iac-and-policy-gates, pipeline-threat-checklist, provenance-sbom-and-signing | review-pipeline-and-supply-chain-security |
| ai-and-agent-security-assessment | Review prompt injection, data leakage, tool and MCP boundaries, model and data supply chain and human approval in AI systems and agents. | none | agent-and-tool-control-checklist, framework-mapping-and-test-planning, llm-and-agent-risk-coverage | assess-ai-system-security |

## Testing, vulnerabilities and findings

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| penetration-testing-methodology | Plan, authorize, execute and close an authorized penetration test: phases, test-case selection, safe execution rules, evidence and cleanup. Methodology only. | none | cleanup-checklist, cloud-provider-testing-policies, test-case-catalog, test-plan-and-execution-log | plan-penetration-test |
| vulnerability-management-operations | Run discovery, deduplication, prioritization (CVSS, EPSS, KEV, SSVC, exposure), SLAs, exceptions, fix verification and metrics. | none | coverage-and-metrics, example-sla-and-exception-policy, prioritization-reference | triage-vulnerabilities |
| security-findings-and-reporting | Write reproducible findings, rate severity, build executive and technical reports, write remediation requests, retest and close out. | `findings_register.py` | finding-writing-and-severity, findings-register-format, remediation-request-and-retest, report-set-and-quality-checks | report-penetration-test |

## Operations

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| security-monitoring-and-detection-engineering | Review log source coverage and retention, manage detections as code, map ATT&CK coverage, measure alert quality and link detections to response. | none | detection-record-and-metrics, high-value-cloud-detections, log-source-coverage | review-detection-coverage |
| incident-response-and-forensics | Support triage, scoping, containment options with approvals, cloud evidence preservation, timeline, recovery and lessons learned, in an INCIDENT-RECORD. | none | cloud-evidence-and-preservation, severity-and-decision-matrix, tabletop-exercise-method, timeline-and-incident-record | respond-to-security-incident |
| security-operations-cadence | Plan and evidence the daily, weekly, monthly, quarterly and annual security tasks with their owners, evidence and metrics. | none | evidence-register, operations-calendar | run-security-operations-review |
| third-party-and-vendor-risk | Tier vendors, review questionnaires and evidence, apply shared responsibility, check contract clauses, monitor and offboard. | none | contract-and-lifecycle, evidence-review-checklists, tiering-and-due-diligence | assess-vendor-security |

## Compliance frameworks

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| control-framework-mapping | Map obligation to control to evidence and maintain crosswalks across NIST CSF, SP 800-53, ISO/IEC 27001, CIS Controls and the CSA Cloud Controls Matrix. | `control_coverage.py` | control-map-fields, crosswalks-and-inheritance, framework-structures | map-controls-to-framework |
| hipaa-security-compliance | Assess readiness against the HIPAA Security Rule safeguards, risk analysis, business associate terms and breach rule clocks for ePHI in the cloud. | none | breach-clocks-and-rule-status, risk-analysis-and-baa, security-rule-evidence | assess-compliance-readiness |
| pci-dss-compliance | Assess PCI DSS scope and segmentation, the twelve requirements, the customized approach, SAQ and ROC evidence and the scan and test cadence. | none | requirements-and-evidence, scoping-and-scope-reduction, validation-and-testing-cadence | assess-compliance-readiness |
| soc2-and-iso27001-audit-readiness | Prepare for a SOC 2 examination or an ISO/IEC 27001 audit: criteria and Annex A readiness, Statement of Applicability, control narratives and period evidence. | none | iso27001-readiness, readiness-method-and-checklist, soc2-readiness | assess-compliance-readiness |

## Authorization, regulation and attestation

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| fedramp-rmf-and-cmmc-authorization | Prepare RMF steps and artifacts, baselines, the system security plan, weakness tracking and continuous monitoring for FedRAMP and CMMC assessment. | none | cui-sp800-171-and-cmmc, fedramp-program-state, rmf-steps-and-artifacts, ssp-and-poam-drafting | assess-compliance-readiness |
| security-regulatory-obligations | Work out which security and incident-reporting obligations may apply, their deadlines and the evidence each expects, in an obligations register. | none | applicability-method, notification-clock-table, obligation-summaries | assess-compliance-readiness |
| audit-evidence-and-attestation | Answer evidence requests, sample, keep chain of custody, build and verify the EVIDENCE-MANIFEST, and draft attestations for human signature. | `evidence_manifest.py` | attestation-package, chain-of-custody-and-storage, evidence-requests-and-quality | prepare-audit-evidence-package |

## Working with other agents

| Skill | Purpose | Script | Reference files | Closest prompt |
|---|---|---|---|---|
| security-handoffs-and-orchestration | Receive work from an orchestrator or another agent, delegate to the three specialists, write remediation requests and return results in a fixed format. | none | engagement-state, handoff-artifact-fields, inbound-and-return-formats, specialist-assignments | scope-security-engagement |

## Scripts

Five scripts, all Python standard library only, with `argparse`, no network access and no import-time I/O. Exit code 0 means pass, 1 means findings or differences, 2 means a usage or input error. They check documents; they never test or touch a system. Run each with `--help` for its exact arguments.

| Script | Skill | Subcommands or arguments | What it checks |
|---|---|---|---|
| `scope_guard.py` | security-engagement-scoping-and-authorization | `validate`, `check` (`--target`, `--at`, `--technique`) | That `rules-of-engagement.json` has every required field in a valid form, including a `status` of `draft` or `signed`, and whether one target is in scope at a given time. Nothing is in scope while the status is `draft`. Anything ambiguous is out of scope: an unknown key in `targets` or `exclusions`, a listed network with host bits set, an IPv4-mapped IPv6 form, and a hostname or address that a URL exclusion covers in part |
| `risk_score.py` | security-risk-assessment-and-treatment | a register path, `--as-of`, `--json` | Required fields in `risk-register.json`, the level from a fixed 5x5 matrix, accepted risks that are expired or lack an approver, and a `decision` that does not fit its treatment. An empty `--as-of` is a usage error |
| `findings_register.py` | security-findings-and-reporting | `validate`, `summary`, each with `--allow-empty` | Required fields, allowed severity, category and evidence-level values, unique ids and obvious secret patterns in `findings.json`; due dates from a severity-to-days SLA table. A register with no findings is a problem unless `--allow-empty` is given. A value that matches a secret pattern is never printed. A finding whose risk acceptance has expired, or has no valid expiry date, is not settled and can be overdue. A register larger than 20 MiB is unreadable input |
| `control_coverage.py` | control-framework-mapping | a control map path, `--format`, `--allow-not-assessed`, `--require-framework` | Evidence behind every Satisfied conclusion, reasons for Not Applicable, gaps for Other Than Satisfied and missing owners in `control-map.json`. A placeholder such as `TBD` or `n/a` counts as missing, and `test_method` takes only `examine`, `interview` or `test` |
| `evidence_manifest.py` | audit-evidence-and-attestation | `build` (`--collector`, `--source`, `--collected-at`, `-o`, `--force`), `verify` | Builds a manifest with path, size, SHA-256 and modification time per file, and compares a folder with a manifest. `build` needs the collection time from the caller and never replaces an existing manifest without `--force`. `verify` checks the manifest header and reports a link or special file added or removed since the build as a difference |

## What every skill contains

Each `SKILL.md` has the same ten sections in the same order: purpose and activation, scope and exclusions, inputs, dependencies and tools, workflow, output, validation, failure handling and escalation, permissions and guardrails, and connection to the pack. The last section says what the skill hands to which other skill, by name.

Every skill carries its own approval guardrail so it stays safe when installed alone: it restates the approval levels it depends on and says to treat every active test and control change as needing explicit approval when the contract instruction is not installed.

Every skill that cites a framework, standard, regulation or provider fact tells the model to confirm the current version on the issuing body's site at use time. `FRAMEWORK_CURRENCY.md` records what the authors verified on 2026-12-09.

The skills describe how the model should work. Whether a given model run follows them is a behavioural question that only testing in a real client answers.

Totals: 31 skills, 5 scripts, 85 reference files.
