# Validation methods, approaches and recurring cadence

Confirm every interval and requirement number against the current standard in the PCI SSC document library. This file reflects v4.0.1 as checked on 2026-12-09.

## Who decides what

| Party | Role |
|---|---|
| PCI SSC | Writes the standard, the SAQs and the reporting templates; qualifies assessors and scanning vendors. It does not enforce compliance. |
| Payment brands and acquirers | Run the compliance programs: define merchant and service provider levels, say which validation method an entity must use, set deadlines, and accept or reject submissions. |
| QSA (Qualified Security Assessor) | An individual employed by a QSA company, qualified by PCI SSC to assess entities and produce a report on compliance. |
| ISA (Internal Security Assessor) | An employee of the assessed entity, qualified by PCI SSC, who can perform internal assessments where the brands and acquirer allow. |
| ASV (Approved Scanning Vendor) | A company approved by PCI SSC to perform the external vulnerability scans the standard requires. |
| The entity's executive officer | Signs the attestation of compliance. |

Never tell an entity its level or its required validation method. Ask what its acquirer or the brands have stated and record the source.

## Validation documents

- Report on Compliance (ROC): the detailed assessment report, written from the PCI SSC template, normally by a QSA.
- Self-Assessment Questionnaire (SAQ): a self-validation tool for eligible merchants and service providers. Each type has eligibility criteria; an entity that does not meet all criteria for a type cannot use it.
- Attestation of Compliance (AOC): the declaration of the result, accompanying a ROC or SAQ. It is what entities share with customers and acquirers.

### SAQ types in summary

Read the eligibility criteria in the current SAQ documents; this table is orientation only.

| SAQ | Broad situation |
|---|---|
| A | Card-not-present merchants that have fully outsourced account data functions to validated third parties and keep no electronic account data. |
| A-EP | E-commerce merchants that outsource payment processing but whose website can affect the security of the payment transaction. |
| B | Merchants using only imprint machines or standalone dial-out terminals, with no electronic storage. |
| B-IP | Merchants using only standalone, approved, IP-connected point-of-interaction terminals, with no electronic storage. |
| C | Merchants with payment application systems connected to the internet, with no electronic storage. |
| C-VT | Merchants that enter single transactions by keyboard into a provider's virtual terminal, with no electronic storage. |
| P2PE | Merchants using only hardware terminals in a validated, listed point-to-point encryption solution, with no electronic storage. |
| SPoC | Merchants using a listed software-based PIN entry solution on commercial devices, with no electronic storage. |
| D for merchants | Merchants that do not fit another type. |
| D for service providers | Service providers that the brands allow to self-assess. |

An SAQ type whose eligibility criteria the payment flows do not all meet is a common readiness finding. Compare each eligibility criterion to the actual payment flows and report each mismatch as "eligibility criterion not met; for the acquirer or QSA to decide". Never state which SAQ type the entity should use.

## Defined approach, compensating controls and customized approach

| Approach | When it applies | What the entity must produce |
|---|---|---|
| Defined approach | The default: implement the requirement as written and be tested with the defined testing procedures. | Normal evidence. |
| Compensating control | A legitimate, documented technical or business constraint prevents meeting a requirement as written. | A compensating control worksheet for each one, showing the constraint, the control, and that it meets the intent and rigor of the original; reviewed at least annually. Not a way to excuse a missed periodic activity. |
| Customized approach | A risk-mature entity meets the requirement's stated customized approach objective with a different control. Not every requirement allows it, and it is not available for self-assessment questionnaires. | A controls matrix, a targeted risk analysis for each customized control (12.3.2), evidence of testing and monitoring, and senior management approval. The assessor derives and performs the testing. |

## Targeted risk analysis

- Requirement 12.3.1: wherever the standard lets the entity set how often an activity happens, a documented targeted risk analysis supports the chosen frequency. It names the assets protected, the threats, the factors affecting likelihood and impact, and the resulting frequency, and is reviewed at least every 12 months.
- Requirement 12.3.2: a targeted risk analysis for each requirement met with the customized approach.
- PCI SSC publishes guidance and sample templates. Hand the analysis work to security-risk-assessment-and-treatment (its frequency-setting, targeted risk analysis method) and keep the result with the evidence.

## Recurring activities

The standard defines its timing words (for example what "quarterly" and "annually" mean and how "significant change" is understood). Read those definitions. Intervals below are the general pattern in v4.0.1.

| Activity | Requirement pointer | General interval | Handed to |
|---|---|---|---|
| Internal vulnerability scans, with rescans until high-risk and critical items are resolved; authenticated scanning | 11.3.1 and sub-requirements | At least once every three months and after significant change | vulnerability-management-operations |
| External vulnerability scans by an ASV, with passing results | 11.3.2 | At least once every three months and after significant change | vulnerability-management-operations tracks the reports, failing items and rescans; a human engages the ASV (Level 2) |
| External and internal penetration tests | 11.4.2, 11.4.3 | At least once every 12 months and after significant change | penetration-testing-methodology |
| Segmentation tests | 11.4.5, 11.4.6 | At least once every 12 months and after changes to segmentation; more often for service providers | penetration-testing-methodology |
| Payment page change and tamper detection | 11.6.1 | At the interval the standard sets or a targeted risk analysis supports | this skill: review the script inventory, the authorization and integrity method, and the alert and response records. Weaknesses found in page scripts inform application-security-assessment. |
| Wireless access point detection | 11.2 | At least once every three months | this skill, evidence review only; wireless testing is outside the pack |
| Network security control rule review | 1.2.7 | At least once every six months | network-security-assessment |
| Audit log review | 10.4 | Daily for the defined log sources, by automated mechanisms | security-monitoring-and-detection-engineering |
| User access review | 7.2.4 | At least once every six months | identity-and-privileged-access-security |
| Scope confirmation | 12.5.2 | At least once every 12 months and on significant change; more often for service providers | this skill |
| Service provider status monitoring | 12.8.4 | At least once every 12 months | third-party-and-vendor-risk |
| Security awareness training | 12.6 | On hire and at least once every 12 months | security-operations-cadence |
| Incident response plan review and test | 12.10.2 | At least once every 12 months | incident-response-and-forensics |
| Policy review | 12.1 | At least once every 12 months | security-operations-cadence |

Rules for cadence evidence:

- Keep the report for every period in the assessment window, including failed scans, the remediation, and the passing rescan.
- A scan or test performed after the due date leaves a gap for the missed period. Report it; never alter dates.
- "After significant change" means the change log must be read alongside the test history.
- Penetration and segmentation testers need organizational independence from the systems tested; they do not need to be a QSA or ASV.
- All scanning and testing is Level 2 active testing under rules of engagement, and must respect each cloud provider's testing policy.

## Readiness finding patterns

- Scope excludes the cloud management plane, CI/CD or identity provider.
- Account data in logs, support tickets, analytics stores or non-production copies.
- Segmentation asserted but never tested.
- A missing quarter of internal or external scans, or scans without rescans.
- Multi-factor authentication not applied to every path into the CDE.
- Service and application accounts with interactive login, shared credentials or no rotation.
- Payment page scripts without inventory or integrity control.
- Provider responsibility matrix absent or never reconciled to the entity's controls.
- Targeted risk analyses missing for entity-chosen frequencies.
- An SAQ eligibility criterion not met by the actual payment flow; for the acquirer or QSA to decide.
