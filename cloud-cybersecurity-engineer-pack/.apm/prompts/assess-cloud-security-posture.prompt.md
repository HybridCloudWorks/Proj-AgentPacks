---
description: "Assess the security posture of named AWS accounts, Azure subscriptions or Google Cloud projects with read-only evidence and an evidence manifest"
agent: cloud-cybersecurity-engineer
---

# Assess cloud security posture

## Inputs

- The provider and the exact organization, accounts, tenant, management groups, subscriptions, folders or projects in scope, and what is excluded.
- The read-only identity to use and how it is obtained. Never accept a pasted credential or key file.
- The benchmark or baseline to measure against, or agreement to use the provider baseline and the CIS benchmark at the current version confirmed at use time.
- The time range for log reads, and Regions or locations to cover.
- Supplied configuration exports or posture tool findings, when no live access is given.
- Who authorized the assessment, and where evidence is to be stored.

## Workflow

1. Level 0. Apply security-engagement-scoping-and-authorization to record the ENGAGEMENT-SCOPE for a read-only configuration assessment: targets, exclusions, window, authorization reference and data-handling rules.
2. Level 1. Collect evidence with the provider skill that matches each target: aws-security-posture-assessment, azure-security-posture-assessment or google-cloud-security-posture-assessment. Run only `list`, `describe`, `get` and bounded policy and log reads against the named targets. For many accounts or bulky output, use security-handoffs-and-orchestration to assign the collection to security-evidence-collector with the read-only identity, the command classes and the evidence folder.
3. Level 1. Go deeper where the domain table calls for it: identity-and-privileged-access-security, network-security-assessment, data-protection-and-cryptography, host-and-workload-hardening, container-and-kubernetes-security and security-monitoring-and-detection-engineering. Each stays read-only.
4. Level 1. Apply audit-evidence-and-attestation to build and verify the EVIDENCE-MANIFEST with a SHA-256 hash per file, and start the custody log.
5. Level 0. Record each check with its result, a proposed control conclusion, the evidence reference and its level. A configuration read supports `configuration`, never `tested`.
6. Level 1. Apply security-findings-and-reporting to write the FINDINGS-REGISTER, validate it with the skill's `findings_register.py`, and draft one REMEDIATION-REQUEST per owner.

## Where this stops for authorization

No setting, identity, policy or log configuration is changed. When a read is denied, report the missing permission and the least-privileged read grant that would supply it; do not retry with a stronger identity and never grant a role to the identity in use. Commands that are not read-only are listed as proposed and not run. Reading secret values or the content of regulated data stores, enabling a posture service, port or vulnerability scanning, sending findings to an external service and opening tickets are Level 2 and wait for the human; scanning also needs rules of engagement.

## Expected output

The assessment summary, the domain table with proposed conclusions and evidence levels, the FINDINGS-REGISTER, the EVIDENCE-MANIFEST with its verification result, the permission-gap list, the commands proposed but not run, REMEDIATION-REQUEST drafts, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
