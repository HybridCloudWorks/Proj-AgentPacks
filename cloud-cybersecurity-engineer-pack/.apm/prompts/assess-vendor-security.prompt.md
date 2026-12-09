---
description: "Assess the security risk of a vendor, SaaS provider or integration from its evidence, contract terms and delegated access, for the business owner to decide"
agent: cloud-cybersecurity-engineer
---

# Assess vendor security

## Inputs

- The vendor, the service, why it is being assessed (onboarding, renewal, a vendor breach, offboarding) and the business owner.
- The data the vendor will hold or reach, the access it is given and the criticality of the service.
- The vendor's evidence: questionnaire answers, SOC 2 report, ISO certificate with its scope statement, penetration test summary, each with issuer, period and date.
- The contract or draft security terms.
- The integration details: OAuth grants, API keys by location and type, marketplace apps.
- The obligations register, when regulated data or a regulated sector is involved.

## Workflow

1. Level 0. Apply third-party-and-vendor-risk to tier the vendor by data and access, and to set the depth of due diligence the tier calls for.
2. Level 0. Read the evidence critically: for a SOC 2 report its scope, period, exceptions, complementary user entity controls and subservice organizations; for an ISO certificate its scope statement and currency; for a test summary its scope and date. Record each item's evidence level: `stated` for questionnaire answers, `documented` for audit reports and certificates.
3. Level 0. Write the shared responsibility split, and apply control-framework-mapping to map each complementary user entity control to the organization's own control in the CONTROL-MAP. A vendor's attestation does not cover the customer's controls.
4. Level 0. Apply security-regulatory-obligations to identify duties that flow down to the vendor (notification periods, data location, subprocessor terms) and to check the contract's security clauses against them, for counsel and the business owner.
5. Level 0 or Level 1. Inventory the integration and delegated access, and flag over-scoped and unused grants. Reading grant configuration is Level 1 with the provided read-only identity.
6. Level 0. Note fourth-party concentration, reassessment triggers and, for offboarding, data return and access removal steps for the owner.
7. Level 0. Apply security-risk-assessment-and-treatment to record residual risk as `Proposed` entries for the business owner's decision.
8. Level 1. Apply security-findings-and-reporting to write findings (category `governance` or `supply-chain`, with the vendor as `asset` and the document and page as `location`) and validate the register.

## Where this stops for authorization

Sending a questionnaire, an evidence request or any message to a vendor is Level 2: the draft is prepared and a human sends it. Testing a vendor's systems is third-party testing and is refused unless the vendor itself gives written permission in rules of engagement. Revoking a grant or rotating a key belongs to the integration owner. The onboarding decision and any risk acceptance belong to the business owner; contract questions go to counsel.

## Expected output

The vendor tier and due diligence record, the shared responsibility split and control mapping, the contract security term review, the integration and delegated-access inventory, findings in the contract's finding format, proposed RISK-REGISTER entries, the draft questionnaire or follow-up message, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
