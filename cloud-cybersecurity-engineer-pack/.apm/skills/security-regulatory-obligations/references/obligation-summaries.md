# Obligation summaries

Each summary was checked on the issuer's own site on 2026-12-09. Laws, application dates and proposals move. Before using a row, open the source, confirm the status and the deadline, and record your own check date. Where this file and the source differ, the source wins.

These are summaries for engineers, not legal analysis. Applicability and the duty to notify are decided by counsel or the named officer.

## EU: GDPR, Regulation (EU) 2016/679

Source: `https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32016R0679`

| Article | Expectation | Clock and recipient |
|---|---|---|
| 32 | Controller and processor implement technical and organizational measures appropriate to the risk | Ongoing |
| 33(1) | Controller notifies a personal data breach unless it is unlikely to result in a risk to people | Without undue delay and, where feasible, within 72 hours of becoming aware; to the competent supervisory authority; reasons required if late |
| 33(2) | Processor notifies the controller | Without undue delay after becoming aware |
| 33(5) | Controller documents every breach, its effects and the remedial action | Ongoing record |
| 34 | Controller tells the affected people when the breach is likely to result in a high risk | Without undue delay |

- Status: no adopted amendment to these articles was recorded on EUR-Lex.
- Watch: the Commission's Digital Omnibus proposal, COM(2025) 837, would change the notification threshold and period and route notices through a single entry point. It was still in the legislative procedure when checked. A proposal is not law.
- Evidence expected: breach register, risk assessment for each breach, time of awareness with its basis, the notification and its acknowledgement, the security measures and their testing record.

## EU: NIS2, Directive (EU) 2022/2555

Source: `https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32022L2555`

- A directive: each member state transposes it, and scope, registration, authorities, penalties and reporting channels vary by country. The directive required measures to be adopted by 17 October 2024 and applied from 18 October 2024. Transposition was late in several states; in July 2026 the Commission referred four of them to the Court of Justice (source: https://ec.europa.eu/commission/presscorner/detail/en/ip_26_1499). Check the national law for each country of establishment. Tracker: `https://digital-strategy.ec.europa.eu/en/policies/nis-transposition`.
- Article 21: risk-management measures on an all-hazards basis, covering at least risk analysis and security policies, incident handling, business continuity, supply chain security, security in acquisition and development, assessment of effectiveness, cyber hygiene and training, cryptography, human resources security and access control, and multi-factor authentication.
- Article 20: management bodies approve and oversee the measures.
- Article 23, significant incidents, to the CSIRT or the competent authority:

| Stage | Deadline |
|---|---|
| Early warning | Within 24 hours of becoming aware |
| Incident notification | Within 72 hours of becoming aware (24 hours for trust service providers) |
| Intermediate report | On request |
| Final report | No later than one month after the incident notification |

- Essential and important entities differ mainly in supervision and penalties.
- Implementing Regulation (EU) 2024/2690 sets detailed measures and significance thresholds for DNS, TLD, cloud, data centre, content delivery, managed service, managed security service, online marketplace, search engine, social network and trust service providers.
- Watch: the Digital Omnibus proposal (single entry point) and a January 2026 proposal for targeted amendments, neither adopted when checked.
- Evidence expected: the risk-management measures and their approval by management, supplier assessments, incident classification records, the reports and their timestamps.

## EU: DORA, Regulation (EU) 2022/2554

Source: `https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32022R2554`

- Applies from 17 January 2025 to EU financial entities of many types and, for oversight, to ICT third-party service providers.
- Major ICT-related incidents are reported to the competent authority. Time limits are set by Delegated Regulation (EU) 2025/301, with templates in Implementing Regulation (EU) 2025/302:

| Stage | Deadline |
|---|---|
| Initial notification | Within 4 hours of classifying the incident as major, and no later than 24 hours after becoming aware |
| Intermediate report | Within 72 hours of the initial notification |
| Final report | Within one month of the latest intermediate report |

- Other duties an engineer meets: the ICT risk management framework, a register of information on all ICT service contracts, contract clauses for ICT providers, resilience testing, and threat-led penetration testing at least every three years for identified entities.
- The European Supervisory Authorities designate critical ICT third-party providers; the first list was published in November 2025.
- A cloud customer that is a financial entity will ask its providers for evidence and contract terms that follow from DORA. A provider to financial entities should expect those requests.
- Evidence expected: incident classification with timestamps, the reports, the register of information, test reports, contract clauses.

## EU: Cyber Resilience Act, Regulation (EU) 2024/2847

Sources: `https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R2847`, `https://digital-strategy.ec.europa.eu/en/policies/cra-reporting`

| Date | What applies |
|---|---|
| 10 December 2024 | Entry into force |
| 11 June 2026 | Conformity assessment body provisions |
| 11 September 2026 | Article 14 reporting obligations for manufacturers |
| 11 December 2027 | The regulation in full |

Article 14 reporting, sent at the same time to the coordinating CSIRT and to ENISA through the single reporting platform, which the Commission and ENISA describe as operational since 11 September 2026:

| Event | Early warning | Notification | Final report |
|---|---|---|---|
| Actively exploited vulnerability in the product | 24 hours from awareness | 72 hours | 14 days after a corrective or mitigating measure is available |
| Severe incident affecting the product's security | 24 hours from awareness | 72 hours | One month after the incident notification |

- Binds manufacturers of products with digital elements, with duties for importers and distributors. Whether a cloud-delivered service is in scope depends on how it relates to a product; that is a legal question.
- Evidence expected: vulnerability handling process, software bill of materials, the reports with timestamps, security update records.

## US: SEC cybersecurity disclosure rules

Sources: `https://www.sec.gov/rules-regulations/2023/07/s7-09-22` and the SEC's small entity compliance guide for the rule.

- Adopted July 2023, effective 5 September 2023. No amendment or rescission was found when checked.
- Form 8-K Item 1.05: disclose a material cybersecurity incident within four business days of determining that it is material. The determination is to be made without unreasonable delay after discovery. The clock starts at the materiality determination, not at detection.
- A delay is possible only if the US Attorney General determines that disclosure poses a substantial risk to national security or public safety and tells the Commission in writing.
- Regulation S-K Item 106: annual disclosure in Form 10-K of risk management, strategy and governance for cybersecurity. Foreign private issuers disclose in Form 20-F and furnish Form 6-K for incidents they disclose elsewhere.
- Materiality is decided by the registrant's disclosure process with counsel. Engineers supply facts: scope, data, operational effect, cost, containment status and confidence.
- Evidence expected: the timeline of discovery, escalation and determination; the facts given to the disclosure committee; the process described in the annual disclosure actually operating.

## US: CIRCIA

Source: `https://www.cisa.gov/topics/cyber-threats-and-advisories/information-sharing/cyber-incident-reporting-critical-infrastructure-act-2022-circia`

- Status when checked: **no final rule had been published.** CISA's page states that organizations are not required to submit reports under CIRCIA until the final rule takes effect, and that work on the final rule continues. The proposed rule was published on 4 April 2024.
- What the statute will require of covered entities once the rule is effective: report a covered cyber incident to CISA within 72 hours of reasonably believing it occurred, and a ransom payment within 24 hours of making it.
- Who is a covered entity will be defined by the final rule. Check the CISA page and the Federal Register before stating either scope or dates.
- Voluntary reporting to CISA is possible today, and other sector rules may already require a report. Both are decisions for counsel.

## US: HIPAA Breach Notification Rule

Source: `https://www.hhs.gov/hipaa/for-professionals/breach-notification/index.html`

- Individuals: without unreasonable delay and no later than 60 days after discovery.
- HHS: for breaches affecting 500 or more people, without unreasonable delay and within 60 days; for smaller breaches, within 60 days after the end of the calendar year of discovery.
- Media: for a breach affecting more than 500 residents of a state or jurisdiction.
- Business associates notify the covered entity without unreasonable delay and within 60 days of discovery; contracts usually set a shorter period.
- The proposed update to the Security Rule published in January 2025 had not been finalized when checked.
- Safeguards, risk analysis and breach risk assessment are covered in hipaa-security-compliance. Use that skill for detail.

## PCI DSS as a contractual obligation

- PCI DSS binds through contracts with acquirers, processors and card brands, not through statute. The contract and the brand's rules set validation type, reporting dates and incident duties.
- A suspected compromise of account data usually triggers immediate notice to the acquirer or brands and may require a forensic investigator from the council's approved list. Read the contract and the brand's current rules.
- Requirements, scoping and validation evidence are covered in pci-dss-compliance. Confirm the current standard version on `https://www.pcisecuritystandards.org/`.

## US: GLBA Safeguards Rule, 16 CFR Part 314

Source: `https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-314`

- Binds financial institutions under FTC jurisdiction, a category wider than it sounds (for example non-bank lenders, finance companies, collection agencies and tax preparers).
- Requires a written information security programme with a designated qualified individual, a written risk assessment, safeguards including access control, encryption and multi-factor authentication, testing, service provider oversight, a written incident response plan and an annual written report to the board. Some elements are relaxed for institutions holding information on fewer than 5,000 consumers.
- Notification: an event involving the information of at least 500 consumers is notified to the FTC as soon as possible and no later than 30 days after discovery. In effect since 13 May 2024.

## US state breach notification and privacy laws

- Every state, the District of Columbia and several territories have a breach notification law, according to the FTC's breach response guidance. They differ in the definition of personal information, the harm threshold, the deadline, the content, and whether the attorney general or another agency must be told.
- A growing number of states have comprehensive privacy laws with security duties. Some states also have sector or data-type rules.
- Treat this as a class that needs counsel. The pack's job is to supply the count of affected residents per state, the data elements involved and the discovery timeline, and to list the states as `undetermined` rows until counsel fills them.

## Sector regulators

- Financial, securities, insurance, energy, communications, transport and health regulators publish their own incident reporting and security rules, often with short clocks. One example: the SEC's Regulation S-P amendments require covered firms to notify affected customers as soon as practicable and no later than 30 days after becoming aware; the compliance dates for larger and smaller firms have both passed.
- Ask which regulators supervise each legal entity, then retrieve each regulator's current rule. Do not carry a deadline from one regulator to another.

## Defence and federal contracts

Source for the row below: `https://www.acquisition.gov/dfars/252.204-7012-safeguarding-covered-defense-information-and-cyber-incident-reporting.` (clause dated MAY 2024, read 2026-12-09). The clause text in the contract governs; confirm its date there.

| Paragraph of DFARS 252.204-7012 | Expectation | Clock and recipient |
|---|---|---|
| (a), "rapidly report" | Definition used by paragraph (c) | Within 72 hours of discovery of any cyber incident |
| (c)(1) | On discovering a cyber incident that affects a covered contractor information system, the covered defense information on it, or the ability to provide operationally critical support: review for evidence of compromise, and rapidly report | To DoD at https://dibnet.dod.mil, with the elements that site requires; a DoD-approved medium assurance certificate is needed to report |
| (d) | Malicious software isolated in connection with a reported incident is submitted as DoD Cyber Crime Center or the contracting officer instructs | Not to the contracting officer |
| (e) | Preserve and protect images of all known affected systems and relevant monitoring and packet capture data | At least 90 days from submission of the report |
| (m) | Flow the clause down to subcontractors handling covered defense information; a subcontractor gives the incident report number to the prime | As soon as practicable |

- The clause applies only where the contract contains it. Whether information is covered defense information, and whether an event is a cyber incident under the clause, are for the contracting officer and counsel.
- Submitting the report and submitting malicious software are Level 2 actions by the contractor's named person. The pack supplies the facts and the clock row.
- Other contract clauses can set their own reporting duties and periods. List each in the register with its clause number, read its text, and let the contracting officer or counsel confirm. Readiness against the clause's security requirements is covered in fedramp-rmf-and-cmmc-authorization.
