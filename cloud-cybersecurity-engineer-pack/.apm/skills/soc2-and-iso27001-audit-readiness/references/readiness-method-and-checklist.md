# Readiness method, checklist and auditor request handling

One method serves both a SOC 2 examination and an ISO/IEC 27001 certification audit. The differences are noted where they matter.

## How the two audits differ

| Aspect | SOC 2 | ISO/IEC 27001 |
|---|---|---|
| Who issues | A licensed CPA firm | An accredited certification body |
| Result | A report with an opinion, test results and exceptions | A certificate for a scope, with an audit report to the organization |
| What is assessed | A described system against trust services criteria | A management system against clauses 4 to 10, with controls from risk treatment |
| Control set | Designed by management to meet the criteria | Determined by risk treatment, compared with Annex A |
| Time | A date (Type 1) or a period (Type 2) | Point-in-time audits across a multi-year cycle |
| Reader | Customers, under restricted use | Anyone can be shown the certificate |
| Key document | System description and management's assertion | Statement of Applicability |

One control inventory can serve both. The mapping work belongs to control-framework-mapping.

## Readiness phases

1. Scope and drivers: who needs what, by when, for which services.
2. Control inventory with owners: one owner per control, a frequency, and mapped references.
3. Design assessment: would each control meet its objective if it operated?
4. Evidence calendar: what evidence each control produces, when, and where it is stored.
5. Walkthroughs: one real instance per control, traced end to end with the owner.
6. Sample testing: drawn from complete populations, the way the auditor will.
7. Readiness report: gaps, remediation, and a go or delay recommendation for the audit owner to decide.
8. Fieldwork support: request log, evidence review, consistent answers.
9. Close-out: exceptions or nonconformities, corrective actions, lessons for the next cycle.

## Readiness checklist

Tick an item only when the evidence beside it is in hand, and record the evidence level it reaches. A statement by the control owner alone is `stated` and leaves the item open. "Period" means the SOC 2 examination period or the ISO audit cycle in scope.

### Scope and governance

| Item | Evidence needed | Level it should reach |
|---|---|---|
| Drivers, deadlines and the audit owner are named | The customer or contract requirement that drives the audit, the target date, and the audit owner's appointment | `documented` |
| Scope is written: services, systems, cloud accounts, locations, teams, exclusions | The approved scope document, reconciled to a current inventory export of the accounts, subscriptions or projects named | `documented`, with `configuration` for the reconciliation |
| SOC 2: categories, type and period agreed with the firm | The engagement letter or the firm's written confirmation | `documented` |
| ISO: scope statement includes interfaces and dependencies; top management commitment is evidenced | The scope statement, the approved information security policy and management review minutes | `documented` |
| The audit firm or certification body is engaged and its licence or accreditation has been checked by the audit owner | The audit owner's dated record of the check against the licensing or accreditation body's public listing, with URL | `documented` |
| Current editions of the criteria and standards are confirmed and recorded | The version log with issuer URL and check date per document | `documented` |

### Control inventory

| Item | Evidence needed | Level it should reach |
|---|---|---|
| Every control has one owner, a description of what is done, a frequency and an evidence source | The CONTROL-MAP or control inventory with no empty owner, frequency or evidence field | `static` |
| Every in-scope criterion and Annex A control is mapped or excluded with a justification | The coverage output of the control map check, and the exclusion justifications | `static` |
| Subservice organizations and critical vendors are listed with their reports, and their expected customer controls are in the inventory | The vendor list, each current report with its period, and the mapped complementary controls | `documented` |
| Policies are approved, current and consistent with practice | Approval and review dates per policy, and for consistency one walkthrough per policy area that matches the text | `documented`, with `observed-over-time` for practice |

### Risk and management system

| Item | Evidence needed | Level it should reach |
|---|---|---|
| The risk assessment is current, uses defined criteria and covers the scope | The dated risk assessment, its criteria, and the RISK-REGISTER covering every in-scope system | `documented` |
| The treatment plan has owners and dates, and residual risks are accepted by risk owners | The treatment plan and each acceptance record with the named risk owner and expiry | `documented` |
| ISO: the Statement of Applicability is versioned, approved and consistent with the treatment plan | The approved version, and a cross-check that every treated risk's controls appear as applicable | `documented` |
| ISO: internal audit and management review are complete, with records | The internal audit programme, report and nonconformities; management review minutes with the required inputs and decisions | `documented` |
| Corrective actions from earlier audits are closed or on plan | The corrective action log with closure evidence per item | `observed-over-time` |

### Operating evidence

Each item needs a complete population from the source system for the period, the sample drawn from it, and the record for each sampled item.

| Item | Evidence needed | Level it should reach |
|---|---|---|
| Access provisioning, removal and review evidence exists for the whole period | Joiner, mover and leaver populations from the HR system by record id, matching access tickets with approval, removal timestamps, and each periodic review record with its reviewer | `observed-over-time` |
| Production changes show review, testing and approval | The change population from the deployment or source control system, and per sampled change the review, test result and approval by someone other than the author | `observed-over-time` |
| Vulnerability scans, findings and remediation timelines are recorded | Scan reports for each interval in the period, the finding records with dates opened and closed, and exceptions with approver and expiry | `observed-over-time` |
| Monitoring alerts and incidents show detection, response and closure | The alert and incident populations from the ticketing or SIEM system and per sampled item the triage, response and closure record | `observed-over-time` |
| Backups run and restore tests are recorded | Backup job history for the period and the dated restore test records with result | `observed-over-time` |
| Vendor reviews, training, screening and policy acknowledgements are recorded | Vendor review records; training completion against the staff population; screening confirmation per sampled hire by record id; acknowledgement records. HR record content is Level 2: use ids and redacted extracts from the record owner | `observed-over-time` |
| Populations can be generated from the source system and shown to be complete | The query or export definition, the run date, the row count, and a reconciliation to an independent count | `configuration` |

### Description and communication

| Item | Evidence needed | Level it should reach |
|---|---|---|
| SOC 2: the system description is accurate for the whole period and matches contracts and public statements | The draft description compared line by line with the inventory, the architecture record, customer contract commitments and the public security page, with differences listed | `documented` |
| Complementary user entity controls are specific and necessary | Each one traced to the control or criterion that depends on it | `documented` |
| Staff who will be interviewed know their control and where its evidence is | The walkthrough record per control owner | `stated`; this item is preparation, not control evidence |

## Evidence calendar

One row per control:

| Field | Content |
|---|---|
| Control id and owner | From the control inventory |
| Frequency | Per event, daily, weekly, monthly, quarterly, annual |
| Evidence produced | The record that shows it happened, and the system it comes from |
| Due dates | Each date in the period or cycle |
| Storage location | Where the evidence is kept, with access limits |
| Status | Produced, late, missing |
| Period coverage | The first and last date evidence exists for |

Rules:

- A control that runs quarterly needs every quarter in the period. One missing instance is a deviation.
- Collect at the time of performance. Evidence reconstructed later is weaker and must be labelled with its real collection date.
- Prefer system-generated records with timestamps over screenshots, and screenshots that show the system, date and user over cropped ones.
- The recurring tasks themselves are scheduled through security-operations-cadence.

## Sampling expectations

The auditor decides sample sizes. Expect, in general:

- larger samples for controls that run more often, and larger again when risk is higher or deviations appear;
- one instance, or a walkthrough, for automated controls whose configuration is shown not to have changed in the period, supported by change management evidence;
- samples drawn by the auditor from a population the organization provides, with proof that the population is complete;
- for ISO audits, sampling of sites, processes, people and records rather than fixed statistical samples.

Detailed sampling method, population completeness tests and chain of custody are in audit-evidence-and-attestation.

## Auditor request protocol

1. One person owns the request log. Every request gets an id, the date received, the control or criterion, the owner, the due date and the status.
2. Clarify before collecting: which period, which population, which fields, what format.
3. The control owner produces the evidence from the source system. Record how it was generated (query, report name, filters, time, who ran it).
4. Review before sending: correct period, complete population, no secrets, tokens, customer content or unnecessary personal data. Redact visibly and note what was redacted.
5. Send only through the agreed channel, after approval. Sending evidence to an auditor is a Level 2 action.
6. Answer the question asked. Do not volunteer conclusions, and do not describe a control as working beyond what the evidence shows.
7. If the evidence shows a deviation, provide it as it is, with context. Never substitute a different sample, re-run a control to cover a gap, or change dates.
8. Record every item sent in the EVIDENCE-MANIFEST with its hash, so the same file can be shown again.
9. Keep interviews factual: staff describe what they do, not what the policy says they should do, and say "I will check" when unsure.
10. Track open items to closure and keep the log for the next cycle.

## Readiness report outline

- Scope, drivers, audit dates and the auditor.
- Editions of the criteria and standards used, with date checked.
- Method: what was reviewed, walked through and sampled, and what was not.
- Summary of conclusions by criteria series or clause and Annex A theme, with evidence levels.
- Gaps by type: design, implementation, operating, evidence.
- Dependencies: subservice organizations, vendors, their reports and expected customer controls.
- Remediation plan with owners and dates, marked "before period start", "during period" or "before fieldwork".
- Items that could become exceptions or nonconformities, without predicting the auditor's judgment.
- Decisions needed from the audit owner.
- A statement that this is a readiness assessment and not an audit opinion, report or certificate.
