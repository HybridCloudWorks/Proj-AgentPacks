---
description: "Review a cloud or hybrid design against secure-by-design principles and Zero Trust, with a maturity assessment, target state and findings"
agent: cloud-cybersecurity-engineer
---

# Review a security architecture

## Inputs

- The design documents, diagrams, topology, decision records and requirements to review, with versions and dates.
- IaC source or plans and configuration exports, when the review should rest on more than documents.
- For a live estate: the exact accounts, tenants or projects and the read-only identity to use.
- The questions that matter most (a new system, a major change, a Zero Trust maturity score, a roadmap).
- The system owner and the architect who will receive the results.

## Workflow

1. Level 0. Apply security-architecture-and-zero-trust: reconstruct the architecture from the supplied material, mark every assumption, identify trust boundaries and implicit trust, and review the design against the secure-by-design checklist and the Zero Trust tenets. Confirm the current published versions of NIST SP 800-207 and the CISA Zero Trust Maturity Model before citing them.
2. Level 0. Apply threat-modeling-and-attack-path-analysis where a boundary or data flow needs a structured view of how it could be attacked.
3. Level 0 or Level 1. Go deeper per pillar with the matching skill: identity-and-privileged-access-security for identities and privileged access, network-security-assessment for segmentation and exposure, data-protection-and-cryptography for data, keys and secrets. Reading live configuration is Level 1 and only for named targets with the provided read-only identity.
4. Level 0. Rate maturity per pillar and function with the evidence and its level. A design document supports `documented` and nothing higher.
5. Level 0. Write the target state and a sequenced roadmap with owners, exit criteria and dependencies.
6. Level 0. Apply security-findings-and-reporting to write findings and to prepare one REMEDIATION-REQUEST per owner. Record design decisions that carry accepted risk as proposed entries for the RISK-REGISTER.

## Where this stops for authorization

This is a review: it changes no design in another team's repository and no setting in a live system. Any active test that would raise an evidence level to `tested` is Level 2 and needs rules of engagement. Posting comments on a pull request, opening tickets and sending the review are Level 2 and wait for the human.

## Expected output

The architecture review report, the maturity table with evidence levels, the target state and roadmap, findings in the contract's finding format, questions and missing evidence listed apart from conclusions, and the completion report. A review with no deliverable changed and no system touched is reported as `ANALYSIS_ONLY`. Follow the `cloud-cybersecurity-engineer-contract` instruction.
