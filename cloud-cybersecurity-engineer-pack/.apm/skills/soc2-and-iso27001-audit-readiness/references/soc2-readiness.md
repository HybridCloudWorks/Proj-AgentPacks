# SOC 2 readiness

Identifiers follow the AICPA 2017 Trust Services Criteria with Revised Points of Focus (2022), the edition listed on aicpa-cima.com when checked on 2026-12-09. Confirm the current edition before citing. Criteria text is copyrighted: this file gives identifiers and paraphrased intent only.

## What a SOC 2 report is

- An examination by a licensed CPA firm, performed under AICPA attestation standards, of a service organization's system.
- Management of the service organization writes a system description and an assertion. The auditor (the service auditor) gives an opinion.
- The report is restricted-use: it is meant for customers and others with enough knowledge to understand it, usually shared under a non-disclosure agreement. A SOC 3 report is the general-use summary.
- There is no "SOC 2 certification" and no pass or fail. Readers read the opinion, the exceptions and management's responses.

## Type 1 and Type 2

| | Type 1 | Type 2 |
|---|---|---|
| Covers | Description and suitability of control design | Description, design, and operating effectiveness |
| Time | As of a specified date | Over a specified period |
| Evidence | One instance per control and design walkthroughs | Samples drawn across the whole period |
| Use | A first step, or when a customer accepts design only | What most customers expect each year |

The period is chosen by management with the auditor. Readers generally expect continuous coverage from year to year, so plan the first period and the renewals together.

## Trust services categories

| Category | Criteria series | Include when |
|---|---|---|
| Security | CC1 to CC9, the common criteria | Always. It is required for every SOC 2 report. |
| Availability | A1, in addition to the common criteria | The service makes uptime, capacity or recovery commitments. |
| Confidentiality | C1 | The service commits to protect information designated confidential. |
| Processing integrity | PI1 | Customers rely on processing being complete, valid, accurate and timely. |
| Privacy | P1 to P8 | The service organization collects and uses personal information and makes privacy commitments. |

Choose categories from the service commitments made to customers, not to make the report look larger. Each added category adds criteria, controls and testing.

## Common criteria

The first five series follow the COSO internal control framework; the last four are specific to the trust services criteria.

| Series | Topic | What an engineer usually owns |
|---|---|---|
| CC1 | Control environment | Little directly: conduct standards, oversight, structure, competence, accountability. |
| CC2 | Communication and information | Internal and external communication of security responsibilities, system changes and commitments. |
| CC3 | Risk assessment | Objectives, risk identification and analysis, fraud risk, assessment of change. |
| CC4 | Monitoring activities | Ongoing and separate evaluations, and communicating deficiencies. |
| CC5 | Control activities | Selecting controls, technology general controls, policies and procedures. |
| CC6 | Logical and physical access controls | Identity, authentication, authorization, provisioning and removal, network boundaries, encryption, transmission, malicious software prevention. |
| CC7 | System operations | Vulnerability detection, monitoring, anomaly evaluation, incident response and recovery. |
| CC8 | Change management | Authorization, design, testing, approval and deployment of changes. |
| CC9 | Risk mitigation | Business disruption risk, and vendor and business partner risk. |

## Points of focus

- Each criterion has points of focus: characteristics that help management design controls and help the auditor evaluate them.
- They are not requirements and not a checklist. Not every point applies to every organization, and a report does not need a control per point.
- The 2022 revision updated the points of focus without changing the criteria. Use the revised set.
- Use them in readiness to ask "have we considered this?" and record why a point is not relevant.

## System description

Management writes the description against the AICPA description criteria. Confirm the current edition of those criteria on aicpa-cima.com. It normally covers:

- the services provided and the principal service commitments and system requirements;
- the components of the system: infrastructure, software, people, procedures and data;
- the system boundaries and what is outside them;
- relevant aspects of the control environment, risk assessment, information and communication, monitoring and control activities;
- complementary user entity controls and complementary subservice organization controls;
- subservice organizations and how they are presented;
- system incidents in the period that meet the disclosure criteria;
- significant changes during the period (Type 2).

Readiness checks on the description:

- every statement is accurate for the entire period, not only today;
- every commitment in contracts, service level agreements and public security pages is reflected or deliberately excluded;
- the diagram, the asset inventory and the cloud accounts actually in use agree;
- nothing is described that is not done.

## Subservice organizations and user entities

- Subservice organization: a vendor whose controls are needed, with the service organization's own, to meet the criteria. A cloud infrastructure provider almost always is one.
- Carve-out method: the vendor's controls are excluded from the description and testing. The description states the controls the vendor is assumed to operate (complementary subservice organization controls), and management must show it monitors the vendor, usually by reviewing the vendor's own report.
- Inclusive method: the vendor's controls are described and tested as part of the report. It needs the vendor's cooperation and is uncommon for large cloud providers.
- Complementary user entity controls (CUECs): controls the service organization's customers must operate for the criteria to be met. List only those that are necessary, and make them specific.
- When the organization is itself the user of a vendor's report, map that report's CUECs into its own control inventory and evidence them.

## Bridge letters

- A bridge (or gap) letter is a letter from the service organization's management stating that no material changes occurred between the end of the last report period and a later date.
- It is management's representation, not auditor assurance, and usually covers no more than a few months.
- In the CONTROL-MAP treat it as `stated` evidence. It does not extend a report.

## Exceptions and the opinion

- An exception (deviation) is an instance where a control did not operate as described. The auditor lists exceptions with the test results; management may add a response.
- The auditor decides whether exceptions affect the opinion. Possible opinion forms are unmodified (often called unqualified), qualified, adverse, or a disclaimer.
- Readiness work estimates risk areas. It does not predict the opinion.
- For each likely exception prepare: what happened, how many instances out of the population, root cause, whether a compensating control operated, and what was changed.

## Evidence the auditor typically asks for, by area

Requests vary by firm. Follow the firm's list.

| Area | Population the auditor samples from | Evidence per sample |
|---|---|---|
| Access provisioning | New hires and access requests in the period | Request, approval, date granted |
| Access removal | Terminations in the period | Termination date, date access removed |
| Access review | Each scheduled review | Reviewer, scope, findings, corrections |
| Authentication | Configuration | Multi-factor and password policy settings |
| Change management | Production changes in the period | Ticket or pull request, review, test, approval, deployment |
| Vulnerability management | Scan cycles and findings | Scan reports, tickets, closure within policy time |
| Monitoring and incidents | Alerts and incidents in the period | Detection, triage, response, closure, review |
| Backup and recovery | Backup jobs and restore tests | Job status, test result |
| Risk assessment | The annual assessment | Method, results, treatment decisions |
| Vendor management | Critical vendors | Due diligence, report review, follow-up |
| Human resources | New hires | Screening, policy acknowledgement, training |
| Governance | Policies and meetings | Approved policies, review dates, meeting records |

Populations must be complete and system-generated where possible. An auditor will ask how completeness was established.
