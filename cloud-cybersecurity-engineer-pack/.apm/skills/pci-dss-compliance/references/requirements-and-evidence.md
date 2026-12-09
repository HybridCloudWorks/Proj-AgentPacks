# The twelve requirements: intent and evidence

Requirement numbers follow PCI DSS v4.0.1, the version current when this file was written (checked 2026-12-09). Confirm the version and every sub-requirement number in the PCI SSC document library before citing them. Intent is paraphrased; read the standard for the wording, the testing procedures and the applicability notes. Sub-requirement numbers named here are pointers to look up, not a complete list.

Evidence must show operation across the assessment period for recurring controls. Configuration at one moment is `configuration` evidence; a full set of quarterly or daily records is `observed-over-time`.

Evidence-level rule for the tables below. The "Typical cloud evidence" column mixes kinds of evidence, so name the level of each item when you record it: a policy, procedure, diagram, design or provider attestation is `documented`; an image definition, pipeline definition or infrastructure code is `static`; an export or read of a live setting, rule set, role binding or log configuration is `configuration`; a scan, penetration test or segmentation test report is `tested` for what it exercised on its date; a run of review records, tickets, scans or training records across the assessment period is `observed-over-time`. A requirement with a recurring activity is not supported above `configuration` until records for every interval in the period are in hand, and a `documented` item alone never supports `Satisfied` for a technical requirement.

## Build and maintain a secure network and systems

| Requirement | Intent | Typical cloud evidence |
|---|---|---|
| 1 | Network security controls restrict traffic into, out of and within the CDE to what is necessary. | Security group, firewall and network policy exports; route tables; rule review records at the required interval; network and data flow diagrams kept current; proof that the CDE is not directly reachable from untrusted networks |
| 2 | Components are securely configured, vendor defaults are changed, and unneeded services are removed. | Hardening baselines and image pipeline definitions; configuration compliance reports; inventory of in-scope components; proof that default accounts and settings are changed |

## Protect account data

| Requirement | Intent | Typical cloud evidence |
|---|---|---|
| 3 | Stored account data is kept to the minimum, sensitive authentication data is not retained after authorization, and the primary account number is unreadable wherever stored. | Retention policy and deletion job results; data discovery results by location and count; encryption or tokenization design; key management procedures, key custodian records and key policy exports; display masking settings |
| 4 | The primary account number is protected with strong cryptography when sent over open, public networks. | TLS policies on load balancers, gateways and endpoints; certificate inventory; scan results for protocol and cipher support; controls on end-user messaging |

## Maintain a vulnerability management program

| Requirement | Intent | Typical cloud evidence |
|---|---|---|
| 5 | Systems and networks are protected from malicious software, including phishing-borne malware. | Anti-malware coverage reports for systems at risk; periodic evaluation of systems considered not at risk; anti-phishing controls |
| 6 | Software is developed securely, vulnerabilities are identified and patched in defined times, public-facing web applications are protected, payment page scripts are managed, and changes are controlled. | Secure development procedures and training; code review and security testing records; patch timelines against risk ranking; web application firewall or equivalent in blocking mode; script inventory with authorization and integrity method (6.4.3); change tickets with approval, testing and rollback |

## Implement strong access control measures

| Requirement | Intent | Typical cloud evidence |
|---|---|---|
| 7 | Access to system components and data is limited by business need to know and least privilege. | Role definitions; policy and role-binding exports; access approvals; periodic review results for user and application or system accounts |
| 8 | Every user is identified and authenticated; multi-factor authentication protects access into the CDE; system and application accounts are managed. | Identity provider configuration; MFA enforcement reports covering all access into the CDE; password or passphrase policy; inventory and rotation records for system and application accounts; no shared or hard-coded credentials |
| 9 | Physical access to account data and to systems in the CDE is restricted. | Provider attestation for data centres; office and point-of-interaction device controls, device inventory and inspection records where the entity has them |

## Regularly monitor and test networks

| Requirement | Intent | Typical cloud evidence |
|---|---|---|
| 10 | Access to system components and account data is logged, logs are protected and reviewed, time is synchronized, and failures of critical security controls are detected and responded to. | Audit log configuration for control plane and data access; log integrity and retention settings; evidence of automated review and follow-up tickets; time source configuration; alerts for control failures |
| 11 | Security is tested regularly: wireless detection, internal and external vulnerability scans, penetration tests, segmentation tests, intrusion detection, change detection, and payment page tamper detection. | Scan reports for every period with rescans; ASV attestation of passing external scans; penetration and segmentation test reports with remediation and retest; intrusion detection and file or change detection configuration; payment page change and tamper detection results (11.6.1) |

## Maintain an information security policy

| Requirement | Intent | Typical cloud evidence |
|---|---|---|
| 12 | Security is governed by policy and programs: roles, risk analyses, scope confirmation, awareness training, personnel screening, third-party service provider management, and incident response. | Policy set with annual review; targeted risk analyses (12.3.1) and customized approach analyses (12.3.2); documented scope confirmation (12.5.2); training records; provider inventory, written agreements, responsibility matrix and annual status monitoring (12.8); incident response plan, test results and on-call arrangements (12.10) |

## Appendices to check for applicability

- A1: additional requirements for multi-tenant service providers.
- A2: additional requirements for entities still using SSL or early TLS for card-present terminal connections.
- A3: designated entities supplemental validation, applied only when a brand or acquirer directs it.

## Requirements that readiness reviews often find weak

These arrived or matured with the v4.x series and were future-dated until 2025-03-31. Confirm each number in the current standard.

- Documented, entity-confirmed PCI DSS scope at the required interval (12.5.2), more often for service providers.
- Targeted risk analysis wherever the standard lets the entity choose a frequency (12.3.1).
- Multi-factor authentication for all access into the CDE, not only administrative or remote access (8.4.2).
- Management of application and system accounts and their credentials (8.6).
- Authenticated internal vulnerability scanning (11.3.1.2).
- Automated mechanisms for audit log review (10.4.1.1).
- Detection and response for failures of critical security controls (10.7).
- An automated technical solution protecting public-facing web applications (6.4.2).
- Payment page script authorization, integrity and inventory (6.4.3) and change and tamper detection (11.6.1).
- Restrictions on relying on disk-level or partition-level encryption to render the primary account number unreadable (3.5.1.2).
- Controls against phishing (5.4.1).

## Recording a conclusion

For each requirement record: number, control, owner, responsibility (customer, shared, inherited), approach (defined, compensating control, customized), evidence reference, evidence level, test method, and one of `Satisfied`, `Other Than Satisfied`, `Not Assessed`, `Not Applicable` with reason. The assessor's own terms in a report on compliance (such as in place, not in place, not applicable, not tested) are the assessor's to assign; do not write them on the assessor's behalf.
