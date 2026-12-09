# FedRAMP program state

Everything in this file was read on fedramp.gov on 2026-12-09. The programme was rebuilt during 2025 and 2026 and is still moving: dates slip, pilots open and legacy items retire. Before you rely on any statement here, open the page named beside it. If the live page differs, the live page wins.

Start at `https://www.fedramp.gov/2026/` (the Consolidated Rules for 2026) and `https://www.fedramp.gov/2026/timeline/`.

## Vocabulary changed

The 2026 rules rename long-standing terms. Older documents, contracts and reference material still use the left column.

| Earlier term | 2026 rules term |
|---|---|
| FedRAMP authorization | FedRAMP Certification |
| Impact levels Low, Moderate, High | Certification Class A, B, C, D |
| System security plan | Certification Package Overview and Security Decision Record |
| Continuous monitoring | Ongoing Certification |
| Authorization boundary | Minimum Assessment Scope |
| POA&M | A list of accepted weaknesses and vulnerability reports (the rules page states POA&Ms were eliminated) |
| Third-party assessment organization (3PAO) | FedRAMP Recognized independent assessment service |

Sources: `https://www.fedramp.gov/2026/providers/updating/changes/` and `https://www.fedramp.gov/2026/definitions/`. An agency still issues its own authorization to operate under the RMF; the FedRAMP result is an input to that decision, not a replacement for it.

The pack's hard limit still applies under the new wording. The pack never states that the system under assessment is certified or authorized. A public marketplace listing may be quoted with its URL and date, attributed to the listing.

## Classes

- The site says there is no direct correlation between class and impact level. As guidance it describes Class B as meeting most Low needs, Class C most Low and Moderate needs, Class D most use cases, and Class A most non-sensitive use cases. Source: `https://www.fedramp.gov/2026/providers/start/class/`.
- An agency decides which class it needs for its data. The pack does not.

## Types and paths

| Type | Basis | Path | Sponsor |
|---|---|---|---|
| 20x | Key Security Indicators with automated validation | Program Certification | No agency sponsor needed |
| Rev5 (described as legacy) | NIST SP 800-53 Rev. 5 control lists per class | Agency Certification; Program path only in limited closeout cases | Agency generally required for Classes B and C, required for Class D |

Source: `https://www.fedramp.gov/2026/providers/start/path/`. Rev5 is not offered for Class A.

Dates seen on the timeline page (re-check each):

- Consolidated Rules for 2026 launched 24 June 2026; optional early adoption from 4 July 2026; mandatory for all stakeholders from 1 January 2027.
- FedRAMP Ready became legacy on 28 July 2026, with removal of the legacy status stated for 31 December 2027.
- 20x opened for Class A on 3 August 2026 and for Classes B and C on 31 August 2026. Class D under 20x is in development, stated as available by August 2027.
- End of new Rev5 certifications: 11 June 2027. Existing Rev5 certifications stated to remain active until at least 31 December 2028.

Not confirmed on the site: an explicit statement of what replaced the Joint Authorization Board. Do not describe a JAB path as available; check the path page.

## 20x and Key Security Indicators

- A Key Security Indicator is an outcome statement, mapped to SP 800-53 controls, that the provider shows it meets, largely through automated checks.
- Themes listed: cybersecurity education; change management; cloud native architecture; identity and access management; incident response; monitoring, logging and auditing; policy and inventory; recovery planning; supply chain risk; service configuration. Source: `https://www.fedramp.gov/2026/reference/key-security-indicators/`.
- The number of automated validation methods expected per indicator rises with the class. Read the class-specific page for the exact rule; the tiers were not confirmed per class in this check.
- Class A expects a recent prior report under an approved alternative framework. Check the certification reference page for the current list.

## Assessors

- Assessors must hold accreditation from the American Association for Laboratory Accreditation under its cybersecurity inspection body programme. Source: `https://www.fedramp.gov/2026/reference/fedramp-recognition/`.
- Their role differs by path; on the Program path the assessor's deliverables are no longer the classic assessment plan and report. Read `https://www.fedramp.gov/2026/assessors/updating/changes/` before planning assessor work.

## Machine-readable packages

- The rules require machine-readable information as JSON documents valid against FedRAMP's schemas wherever a rule supplies a schema. OSCAL is described as optional in some cases, not as the required format.
- The Security Decision Record is required in both human-readable and JSON form. FedRAMP states it no longer supplies Word and Excel templates.
- Rev5 deadlines are set per ruleset. On the check date some rulesets were already mandatory (AFC, SCG, MKT during 2026; VDR and VER from 7 December 2026 with grace to 7 March 2027). Most others become mandatory for new certifications on 1 January 2027, with ongoing-certification dates through 1 August 2027. Grace periods end on fixed dates up to 1 February 2028, or at the first independent assessment after the ruleset's date. Read the table at https://www.fedramp.gov/2026/providers/updating/deadlines/rev5/; do not summarise it from memory.
- Earlier proposals (for example RFC-0024) carried different dates and scope. Treat any OSCAL deadline quoted from memory or from older material as superseded until checked.

## Ongoing Certification deliverables

| Deliverable | Frequency seen | Notes |
|---|---|---|
| Ongoing Certification Report | Every 3 months | All classes |
| Quarterly review with agencies | Every 3 months | Required or recommended by class; not Class A |
| Vulnerability reporting | At least monthly | Long-unresolved items become accepted vulnerabilities after a stated period |
| Vulnerability detection | Cadence depends on resource type and on 20x or Rev5 | Read the class page for exact intervals |
| Significant change notification | Before or after the change by change type | Routine recurring changes need none |
| Independent assessment | At least once a year | 20x covers the indicators; Rev5 covers a listed control set |
| Certification data sharing | Continuous | A trust centre is permitted or required by class |

Sources: `https://www.fedramp.gov/2026/reference/collaborative-continuous-monitoring/` and the class pages under `https://www.fedramp.gov/2026/providers/`.

## What to produce for a FedRAMP readiness review

1. The type, class and path the provider intends, and the page that says it is open.
2. The Minimum Assessment Scope with every external service and its status.
3. For Rev5: the class control list with responsibility and conclusion per control. For 20x: each indicator with its validation methods, which are automated, and the evidence each emits.
4. The machine-readable documents required, and whether each validates against the published schema (a check the provider's team runs; the pack does not submit).
5. The ongoing deliverable calendar with owners.
6. Deadlines that apply to this provider, each with URL and check date.
