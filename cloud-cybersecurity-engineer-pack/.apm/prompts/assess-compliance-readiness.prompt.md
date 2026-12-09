---
description: "Assess readiness against a named framework (HIPAA, PCI DSS, SOC 2, ISO/IEC 27001, FedRAMP, NIST RMF, CMMC or an obligations register) for a named human to accept"
agent: cloud-cybersecurity-engineer
---

# Assess compliance readiness

## Inputs

- **The framework.** One of: HIPAA, PCI DSS, SOC 2, ISO/IEC 27001, FedRAMP, NIST RMF, CMMC, or a regulatory obligations register. Ask if it was not given; do not guess.
- The system, service, legal entity, environments and cloud accounts in scope, and explicit exclusions.
- For SOC 2: the categories, Type 1 or Type 2, and the period. For PCI DSS: the payment flows and where account data lives. For HIPAA: the entity's role and where ePHI lives. For FedRAMP, NIST RMF or CMMC: the categorization or level sought and the agency or contract driver.
- The control inventory, policies, prior assessments and evidence collected, with the EVIDENCE-MANIFEST where one exists.
- The read-only identity for live evidence, if any.
- The named human who accepts the result (security official, assessment owner, audit owner, system owner or authorizing official) and the assessor or auditor, if engaged.

## Workflow

1. Level 0. Route to the skill that matches the framework input:
   - HIPAA: hipaa-security-compliance.
   - PCI DSS: pci-dss-compliance.
   - SOC 2 or ISO/IEC 27001: soc2-and-iso27001-audit-readiness.
   - FedRAMP, NIST RMF or CMMC: fedramp-rmf-and-cmmc-authorization.
   - A regulatory obligations register, or a question of which rules apply: security-regulatory-obligations.
   For more than one framework, run each skill and keep one control set.
2. Level 0. Confirm the current published version and status of the framework on the issuing body's site before citing any requirement number, and record the source and the date checked.
3. Level 0. Fix the scope in writing with the routed skill, including provider responsibility and what is inherited.
4. Level 1. Apply control-framework-mapping to build or update the CONTROL-MAP section for the framework and run the skill's `control_coverage.py`.
5. Level 1. Gather or check evidence. For bulky or multi-account collection, apply security-handoffs-and-orchestration to assign security-evidence-collector. Apply audit-evidence-and-attestation to build and verify the EVIDENCE-MANIFEST and to judge evidence quality.
6. Level 0. Apply security-risk-assessment-and-treatment where the framework expects a documented risk analysis, and review the one that exists.
7. Level 0. For an independent judgment, assign security-control-reviewer the controls, the framework and version, the evidence set with its manifest and the period. Send the evidence and the criteria, not the expected answer. If the client cannot delegate, do the review in a separate pass and report that it was not independent.
8. Level 1. Apply security-findings-and-reporting to write readiness findings with requirement or section numbers in `control_references`, validate the register and draft one REMEDIATION-REQUEST per owner.
9. Level 0. Write the readiness summary for the accepting human: conclusions per control (`Satisfied`, `Other Than Satisfied`, `Not Assessed`, `Not Applicable` with reason), the evidence level of each, the gaps and the decisions that belong to named humans.

## Where this stops for authorization

The result is a readiness assessment. The pack never states that an organization is compliant, certified, authorized or has passed, never signs an attestation, and gives no legal advice: legal determinations go to counsel. Acceptance belongs to the named human and the opinion to the assessor, QSA, 3PAO, CPA firm, certification body or authorizing official. Segmentation testing, scanning and any other active test needs rules of engagement. Sending evidence to an auditor or assessor is the owner's Level 2 action.

## Expected output

The scope statement, the CONTROL-MAP section with the script result, per-control conclusions with evidence levels, the framework-specific outputs of the routed skill, the FINDINGS-REGISTER, REMEDIATION-REQUEST drafts, the version log with dates checked, the list of decisions for named humans, and the completion report. A complete assessment with no failed check is `ASSESSMENT_READY_FOR_REVIEW` at best; blocking gaps give `CHANGES_REQUIRED`. Follow the `cloud-cybersecurity-engineer-contract` instruction.
