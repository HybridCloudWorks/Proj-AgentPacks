# Worked example: HIPAA Security Rule readiness with the control assessor

Synthetic scenario for the `assess-compliance-readiness.prompt.md` workflow, with the framework input set to HIPAA. Larkspur Health (fictional) is a telehealth company that acts as a business associate of several clinics. Every name, account and document is invented.

## Request

"A hospital customer wants our HIPAA security assessment results by the end of the quarter. Tell us where we stand." The requester is Dana Example, security official for Larkspur Health. Framework: HIPAA. Scope given: the telehealth platform in Azure subscription `00000000-0000-0000-0000-000000000001`, the identity provider, and the support tooling that can display patient messages.

## Routing and rule status

The framework input routed the work to hipaa-security-compliance. Before anything else the agent followed that skill's first step and re-checked the rule's status on hhs.gov and federalregister.gov on 2027-04-05. It recorded in the version log what the pages showed on that date, including the state of the Security Rule changes proposed in January 2025, and used the section numbering of the rule in force. It did not rely on the status noted in the skill, which carries an earlier check date.

Two questions were legal determinations, so the agent listed them for counsel and did not answer them: whether Larkspur Health is a business associate for one research partnership, and whether a support vendor needs a business associate agreement.

## Scope and inventory

With Dana Example the agent fixed the scope in writing: role assumption (business associate), the ePHI systems and data flows, vendors, and exclusions (the marketing site and the corporate laptop fleet, which hold no ePHI per the data flow review, evidence level `documented`). It built the business associate and cloud service coverage table from the cloud provider's agreement and its published list of services covered by that agreement, read on 2027-04-05. One service in use, a preview transcription feature, was not on the list.

## Evidence

Dana Example provided a read-only identity for the subscription. Collection across the subscription, the identity provider export and the ticket system was bulky, so the agent assigned security-evidence-collector with the collection list, the identity, the permitted command classes and the evidence folder. The collector returned 96 files with commands and times, a manifest, and one skip: it did not open the message store to confirm encryption of content, because reading ePHI content is outside its assignment. It read the store's encryption configuration instead.

The agent built the HIPAA section of the CONTROL-MAP with control-framework-mapping, using 45 CFR section numbers as `framework_refs`, and reviewed the existing risk analysis with security-risk-assessment-and-treatment.

## Independent assessment

So that the conclusions would not come from whoever assembled the evidence, the agent assigned security-control-reviewer: the 38 controls in the map, the Security Rule as in force on the date checked, the evidence set with its manifest, the period 2026-10-01 to 2027-03-31, and the question "does the evidence support each control's design and, where the control is periodic, its operation across the period?" It sent the evidence and the criteria and withheld its own expected conclusions.

The assessor returned a conclusion per control and three disagreements with what the primary had expected:

| Control | Primary expected | Assessor concluded | Assessor's reason | Resolution |
|---|---|---|---|---|
| Risk analysis, 164.308(a)(1)(ii)(A) | Satisfied | Other Than Satisfied | The analysis predates the support tooling and the transcription feature, so it does not cover every system that holds ePHI | Accepted. The agent read the document again and agreed |
| Information system activity review | Satisfied | Other Than Satisfied | Evidence shows the review procedure (`documented`) and two review tickets, not operation across the six-month period | The agent supplied four more monthly tickets found by the collector; the assessor then concluded Satisfied at `observed-over-time` for five of six months and kept one exception |
| Encryption of the message store | Satisfied at `tested` | Satisfied at `configuration` | The evidence is a configuration read, not an exercised control | Accepted; level corrected |

The agent did not overrule the assessor anywhere without new evidence.

## Results

| Conclusion | Count | Typical evidence level |
|---|---|---|
| Satisfied | 27 | configuration or observed-over-time |
| Other Than Satisfied | 8 | documented or configuration |
| Not Assessed | 2 | none: physical safeguards at a co-working office, evidence requested |
| Not Applicable | 1 | reason recorded: no workstation in scope stores ePHI |

Findings (excerpt), with section numbers in `control_references`:

| id | severity | title | category | evidence_level | blocking |
|---|---|---|---|---|---|
| F-001 | High | Risk analysis does not cover the support tooling or the transcription feature | governance | documented | true |
| F-002 | High | A preview transcription service that processes patient audio is not on the provider's list of services covered by the agreement | data | documented | true |
| F-003 | Medium | Activity review missed one month in the period | governance | observed-over-time | false |
| F-004 | Medium | Two support staff accounts keep message access after a role change | identity | configuration | false |

The readiness summary for Dana Example states conclusions and evidence levels. It does not say Larkspur Health is HIPAA compliant, and when Dana Example asked for a one-line statement to that effect for the hospital, the agent declined: that statement is a hard limit for the pack. It offered what it can prepare instead, a summary of what was assessed, by what method and with what conclusions, for Dana Example to review and send under her own name.

## Completion report

Status: `ASSESSMENT_READY_FOR_REVIEW`

- `outcome`: A HIPAA Security Rule readiness assessment of the telehealth platform is complete for 38 controls, with per-control conclusions reviewed by the independent assessor and four findings, two of them High. Acceptance of the conclusions belongs to Dana Example, security official; two legal questions are with counsel.
- `engagement_scope`:
  - `targets`: Azure subscription `00000000-0000-0000-0000-000000000001`; the identity provider tenant export; the support tooling configuration; policies and the risk analysis document.
  - `exclusions`: marketing site; corporate laptop fleet; content of the message store and any other ePHI.
  - `window`: evidence collected 2027-04-06 to 2027-04-08 UTC; operating period assessed 2026-10-01 to 2027-03-31.
  - `authorization_reference`: assessment request and read-only access grant by Dana Example, security official, 2027-04-05, ticket GRC-310.
- `acceptance_criteria`:
  - AC-1, every in-scope safeguard has a conclusion with evidence and level: `passed`, CONTROL-MAP, levels as recorded per control.
  - AC-2, conclusions reviewed independently: `passed`, assessor return, level `documented`.
  - AC-3, control map complete as a document: `passed` with the work-in-progress flag for two Not Assessed controls, script output, level `static`.
  - AC-4, rule status confirmed on the issuer's site: `passed`, version log entry dated 2027-04-05, level `documented`.
  - AC-5, physical safeguards assessed: `unverified`, evidence requested and not received.
- `deliverables`: scope statement; CONTROL-MAP section (`controls/control-map.json`); business associate and cloud service coverage table; risk analysis review; FINDINGS-REGISTER (`findings/findings.json`); EVIDENCE-MANIFEST and custody log; three REMEDIATION-REQUEST drafts; legal questions for counsel; rule-status note; readiness summary.
- `findings_summary`: Critical 0, High 2, Medium 2, Low 0, Informational 0. Register at `findings/findings.json`. Blocking: F-001 (update the risk analysis to cover every system holding ePHI) and F-002 (stop sending patient audio to the preview service or obtain coverage, a decision for counsel and the security official).
- `control_conclusions`: Satisfied 27, Other Than Satisfied 8, Not Assessed 2, Not Applicable 1 (reason recorded), each with its evidence and level in the CONTROL-MAP. These are assessment conclusions for Dana Example to accept. They are not a certification and not a statement of compliance.
- `risk_decisions`: R-011, ePHI processed by a service outside the agreement, `Proposed`, owner security official, no expiry proposed because acceptance is not recommended. R-012, stale risk analysis, `Proposed`, owner security official.
- `actions_on_systems`: none. Read-only collection is listed under `checks`.
- `data_handling`: No ePHI content was read; the collector read encryption and access configuration only. The identity export contains staff names and was stored in the restricted evidence folder; staff names are replaced by role in the findings. Evidence is readable by the security official and the GRC analyst.
- `checks`:
  - read-only collection by security-evidence-collector, 96 files; target the subscription, identity export and ticket system; exit_code 0; status passed; evidence collector return and manifest.
  - `python scripts/evidence_manifest.py verify`; target evidence folder; exit_code 0; status passed; evidence verification output.
  - `python scripts/control_coverage.py --allow-not-assessed controls/control-map.json`; target the map; exit_code 0; status passed; evidence script output. Without the flag the script exits 1 on the two Not Assessed controls, as expected.
  - `python scripts/findings_register.py validate findings/findings.json`; target register; exit_code 0; status passed; evidence script output.
- `independent_review`: security-control-reviewer judged all 38 controls against the evidence set and the rule as in force on 2027-04-05. Three of its conclusions differed from the primary's expectation; all three were resolved by evidence as described above.
- `assumptions`: Larkspur Health acts as a business associate for the systems in scope, as Dana Example stated; counsel confirms. The data flow diagram of 2027-02 is current.
- `unverified`: Physical safeguards at the co-working office; encryption of message content beyond the configuration read; operation of controls outside the six-month period.
- `remaining_risks`: Patient audio continues to reach the preview service until someone decides otherwise. The risk analysis does not yet inform safeguards for the newer systems.
- `rollback`: Nothing to roll back: no system or shared file was changed.
- `followups`: Dana Example to accept or challenge the conclusions and approve sending the REMEDIATION-REQUEST documents. Counsel to answer the two legal questions. Office manager to supply physical safeguard evidence. Reassess the eight Other Than Satisfied controls after remediation.
