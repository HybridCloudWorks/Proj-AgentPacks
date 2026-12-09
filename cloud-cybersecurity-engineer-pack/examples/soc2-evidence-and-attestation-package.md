# Worked example: SOC 2 evidence and a management assertion draft for human signature

Synthetic scenario for the `prepare-audit-evidence-package.prompt.md` workflow. Example Retail Ltd, its auditor (called "the audit firm" here), people and systems are fictional.

## Request

"Our SOC 2 Type 2 fieldwork starts in two weeks. The auditor sent 42 evidence requests for the security category, period 2026-07-01 to 2026-12-31. Get the evidence together and draft the management assertion for Morgan to sign." The requester is the GRC lead, Jamie Example. The signer is Morgan Example, Chief Information Security Officer; Jamie Example confirmed in writing that the board delegated this signature to that role.

## Evidence request list

The agent applied audit-evidence-and-attestation and wrote the list with one row per request, then used control-framework-mapping to tie each to a control in the existing CONTROL-MAP and soc2-and-iso27001-audit-readiness for what a period-of-time examination expects. It confirmed on the issuer's site on 2027-01-11 which edition of the trust services criteria the audit firm's request list cites, and recorded the source and date.

Three rows from the list:

| request_id | framework_reference | control_id | type | period | system_of_record | owner | status | evidence_level |
|---|---|---|---|---|---|---|---|---|
| ER-007 | Logical access, new user provisioning | CTL-ACC-01 | Population, then sample items | 2026-07-01 to 2026-12-31 | Identity provider and ticket system | Identity platform lead | quality checked | observed-over-time |
| ER-019 | Change management, production deployments | CTL-CHG-02 | Population | 2026-07-01 to 2026-12-31 | Source control and pipeline | Head of platform | quality checked | observed-over-time |
| ER-031 | Backup restore testing | CTL-BKP-02 | Sample items | 2026-07-01 to 2026-12-31 | Ticket system | Database lead | gap | documented |

Two requests were unclear, so the agent drafted clarification questions for Jamie Example to send to the audit firm. It sent nothing itself.

## Collection and quality

security-operations-cadence pointed to period evidence the recurring tasks had already produced: quarterly access review records and monthly patch reports. The remaining items were collected read-only by security-evidence-collector under the audit read-only role, in native export formats with the query, count and extraction time beside each file.

The agent applied the five quality tests to each item and recorded weaknesses instead of hiding them:

- ER-007: the population export came from the identity provider (212 new users), reconciled to the HR system total (212). Passed all five tests.
- ER-019: the deployment list was first supplied as a spreadsheet edited by the release manager. It failed reliability and source independence. The collector regenerated it from the pipeline's API with the query recorded, and the regenerated export replaced it; the spreadsheet stays in the folder marked superseded.
- ER-031: the restore test for the third quarter has a ticket; the fourth quarter test did not happen. The agent recorded a gap. When the database lead offered to run a restore now and date the record in December, the agent refused to prepare it: evidence from after the period cannot show operation in the period, and backdating a record would falsify evidence. The missed run is reported as an exception.

Samples: the audit firm chooses its own. For Jamie Example's internal readiness check the agent drew 25 of the 212 new users with a recorded random seed and labelled the result a readiness check that does not predict the auditor's sample. One of the 25 had access granted a day before the approval ticket was closed; it is recorded as an exception.

Redaction was done on marked copies: personal email addresses were replaced consistently so rows still tie to the population.

## Manifest and custody

| Command | Exit code | Result |
|---|---|---|
| `python scripts/evidence_manifest.py build evidence/soc2-2026H2 --collector "security-evidence-collector" --source "Example Retail audit read-only role, SOC 2 period 2026-07-01 to 2026-12-31" --collected-at 2027-01-13T16:00:00Z -o manifests/evidence-manifest-2027-01-13-soc2.json` | 0 | 187 files listed |
| `python scripts/evidence_manifest.py verify manifests/evidence-manifest-2027-01-13-soc2.json evidence/soc2-2026H2` | 0 | Folder matches the manifest |

The manifest's own SHA-256 went into the custody log. A match shows the files are unchanged since hashing; it does not show that a control operates.

## ATTESTATION-PACKAGE

The agent drafted the management assertion with the cover note, scope statement, period, basis, method, statements, exceptions, limitations and evidence index. Wording followed the skill's rules. The statement about controls reads, for the signer to adopt or change: "Management asserts that the controls described in section 3 were designed and operated as described throughout the period 2026-07-01 to 2026-12-31, except as noted in section 5." Section 5 lists the missed fourth-quarter restore test and the provisioning exception. The draft does not say the organization is SOC 2 compliant, uses no auditor's language as its own verdict, and states that the audit firm's report is the firm's alone.

The signature block is empty:

```
Signed: ______________________________

Name:   Morgan Example
Role:   Chief Information Security Officer
For:    Example Retail Ltd
Date:   ______________
```

The printed name identifies who is to sign; nothing is on the signature line and the draft marking is on every page. security-control-reviewer then checked the draft against the evidence index and returned one finding: statement S-4 claimed quarterly restore tests "throughout the period" while the exceptions section said one was missed. The agent narrowed S-4 to match the evidence.

## Completion report

Status: `ASSESSMENT_READY_FOR_REVIEW`

- `outcome`: Evidence for 42 auditor requests was collected, quality checked and hashed, with three gaps and two exceptions stated. A management assertion draft with an evidence index is ready for Morgan Example to review and sign. Nothing was sent to the audit firm.
- `engagement_scope`:
  - `targets`: the order platform's identity provider, ticket system, source control and pipeline, and AWS accounts 111122223333 and 777788889999, through the audit read-only role.
  - `exclusions`: corporate IT; customer data content; any system outside the SOC 2 system description.
  - `window`: collection 2027-01-11 to 2027-01-13 UTC; evidence period 2026-07-01 to 2026-12-31.
  - `authorization_reference`: request and access grant by Jamie Example, GRC lead, 2027-01-11, ticket GRC-455; signer authority confirmed in the same ticket.
- `acceptance_criteria`:
  - AC-1, every request has an answer note or a stated gap: `passed`, evidence request list, level `documented`.
  - AC-2, every delivered file is in a verified manifest: `passed`, verify output, level `static`.
  - AC-3, every statement in the assertion traces to indexed evidence: `passed`, assessor review, level `documented`.
  - AC-4, signature block empty and draft marking present: `passed`, review checklist, level `documented`.
  - AC-5, the two unclear requests answered: `unverified`, clarification not yet sent by the GRC lead.
- `deliverables`: evidence request list with answer notes and gap list; evidence folder with originals and marked redacted copies; EVIDENCE-MANIFEST (`manifests/evidence-manifest-2027-01-13-soc2.json`) and custody log; ATTESTATION-PACKAGE draft (`reports/management-assertion-draft-v2.md`); readiness sample record; clarification questions for the audit firm.
- `findings_summary`: Critical 0, High 0, Medium 2, Low 1, Informational 0. Register at `findings/findings.json`. No blocking finding. The two Medium findings are the missed restore test and the provisioning approval exception; the Low finding is that the deployment list was kept by hand until it was regenerated from the pipeline.
- `control_conclusions`: Of 31 controls with requests, 27 Satisfied at `observed-over-time`, 3 Other Than Satisfied (CTL-BKP-02 at `documented`, two more with period gaps), 1 Not Assessed pending the clarification. These are readiness conclusions for Jamie Example to accept. The opinion on the controls belongs to the audit firm.
- `risk_decisions`: none proposed. The exceptions are reported, not accepted.
- `actions_on_systems`: none. Read-only exports are listed under `checks`.
- `data_handling`: Population exports contain staff names and work email addresses. Originals are in the restricted evidence store, readable by the GRC lead and the audit lead; redacted copies replace personal email addresses consistently. No customer data and no secret values were collected.
- `checks`:
  - `python scripts/evidence_manifest.py build ...`; target `evidence/soc2-2026H2`; exit_code 0; status passed; evidence manifest with 187 files.
  - `python scripts/evidence_manifest.py verify ...`; target the same folder; exit_code 0; status passed; evidence verify output.
  - `python scripts/control_coverage.py --allow-not-assessed controls/control-map.json`; target the map; exit_code 0; status passed; evidence script output; the flag is used because one control awaits the auditor's clarification.
  - review checklist before handing to the signer; target the draft; exit_code not applicable; status passed; evidence completed checklist in the package.
- `independent_review`: security-control-reviewer compared the assertion draft with the evidence index and raised one wording finding, which was corrected. The collector and the primary produced the package; the assessor did not.
- `assumptions`: The audit firm's request list is final. The system description version 4 is the one under examination.
- `unverified`: The two requests awaiting clarification; how the auditor will sample and judge the exceptions; anything outside the 42 requests.
- `remaining_risks`: The auditor may treat the missed restore test as an exception in the report. The readiness sample does not predict the auditor's selection.
- `rollback`: Nothing to roll back: no system or shared file was changed.
- `followups`: Morgan Example to review, amend and sign the assertion, or return it. Jamie Example to send the clarification questions and to deliver evidence through the agreed channel. Database lead to schedule restore tests so the next period has all four.
