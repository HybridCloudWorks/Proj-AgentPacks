---
description: "Review workforce, privileged and workload identity across cloud providers, the identity provider and CI/CD, and plan the access review"
agent: cloud-cybersecurity-engineer
---

# Review identity and access

## Inputs

- The identity systems in scope: the SaaS identity provider, each cloud account, tenant or project, and the CI/CD system.
- Exports (users, groups, role assignments, policies, credential and last-use reports, conditional access rules), or the read-only identity to use for live reads.
- The joiner, mover and leaver process, the privileged access process and the break-glass procedure, as documents.
- The frameworks or auditor requests the review must answer, if any.
- The owners of the identity platform and of each privileged role.

## Workflow

1. Level 0. Apply identity-and-privileged-access-security to build the identity inventory by type (workforce, privileged, workload, machine, external) with owners and unknowns.
2. Level 1. Read provider-specific identity configuration with the matching skill for each target: aws-security-posture-assessment, azure-security-posture-assessment or google-cloud-security-posture-assessment. Use only the named targets and the provided read-only identity, and bound log reads by time.
3. Level 0. Work through the review checklist: federation, phishing-resistant MFA and conditional access, standing privilege, workload federation in place of long-lived keys, unused permissions, cross-account and cross-tenant trust, break-glass accounts, service account and key hygiene. Give each item its evidence reference, evidence level and a proposed conclusion.
4. Level 0. Write the privileged access and workload identity target state with a sequenced roadmap.
5. Level 0. Apply security-operations-cadence to plan the access review: populations, reviewers, frequency looked up per framework, and the evidence each run produces.
6. Level 1. Apply security-findings-and-reporting to write findings (category `identity`, or `governance` and `supply-chain` where they fit), validate the register and draft one REMEDIATION-REQUEST per owner.

## Where this stops for authorization

Nothing is changed: no user disabled, no key deactivated, no role or policy edited, no session revoked. Each of those is Level 2 and belongs to the identity owner. The long-lived credential register holds identifiers and metadata only; never read or record a secret value. Credential testing of any kind is active testing that needs rules of engagement. Never grant a privilege to the identity the agent runs as.

## Expected output

The identity inventory, review results with evidence levels and proposed conclusions, the target state and roadmap, the access review plan, the long-lived credential register, findings in the contract's finding format, REMEDIATION-REQUEST drafts, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
