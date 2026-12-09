# Worked example: a cloud credential compromise, from first alert to containment

Synthetic scenario for the `respond-to-security-incident.prompt.md` workflow. Example Retail Ltd, its people, accounts, addresses and contracts are fictional. Times are UTC.

## Report

At 09:41 on 2027-03-01 detection rule DET-017 alerted on a new access key created for the CI user `build-bot` in account 111122223333 from 203.0.113.24, an address outside the CI range. The SOC duty manager, Riley Example, asked the agent to support the response. Sam Example, head of platform, took the incident commander role and owns the account. Counsel contact: Alex Example, general counsel. The agent acted as scribe and analyst.

## Roles, record and triage

The agent applied incident-response-and-forensics, confirmed who could approve containment (Sam Example for account 111122223333), opened the INCIDENT-RECORD as INC-2027-004, and started the timeline and decision log with facts and hypotheses apart. It checked the engagement calendar: the January penetration test window had closed and no test was scheduled, so this was not authorized activity. Provisional severity High: a credential with deployment rights was used from an unknown address.

## Protecting evidence first (Level 1)

Sam Example confirmed the read-only profile `IR_RO` and the incident evidence store in the log archive account 777788889999. The agent listed log sources with their retention, then exported, read-only and bounded to 2027-02-22 through 2027-03-01 and to the user `build-bot`:

- management events from the audit trail for the user and for any role it assumed;
- the existing credential report;
- the current policies attached to the user and to role `app-deploy`.

Each file was hashed into an EVIDENCE-MANIFEST as it was written, and the custody log started at collection. One gap was recorded as a fact about the incident: data access logging was not enabled on bucket `example-reports` (already known as finding F-004), so object reads during the activity cannot be shown or excluded.

## Timeline (excerpt)

| time_utc | source | actor | action | target | phase | confidence |
|---|---|---|---|---|---|---|
| 2027-03-01T03:14:55Z | EV-004 | user `build-bot`, from 203.0.113.24 | Listed access keys | account 111122223333 | attacker | confirmed |
| 2027-03-01T03:16:02Z | EV-004 | user `build-bot`, from 203.0.113.24 | Created a second access key | user `build-bot` | attacker | confirmed |
| 2027-03-01T03:20Z to 04:10Z | none | unknown | Gap: no data access logging on the object store | bucket `example-reports` | attacker | hypothesis |
| 2027-03-01T03:31:40Z | EV-005 | user `build-bot`, from 203.0.113.24 | Assumed role `app-deploy`; listed buckets and database snapshots | account 111122223333 | attacker | confirmed |
| 2027-03-01T09:41:30Z | EV-011 | detection rule DET-017 | Alert raised | SOC queue | detection | confirmed |
| 2027-03-01T10:05:00Z | D-002 | incident commander | Approved deactivation of both keys | user `build-bot` | response | confirmed |
| 2027-03-01T10:09:12Z | EV-014 | responder, role `ir-responder` | Deactivated both access keys | user `build-bot` | response | confirmed |

## Containment: options for the human

The agent did not act on the keys when it found them. It wrote an option paper and gave it to the commander at 09:58:

| Option | Effect on the actor | Effect on the business | Evidence | Reversal | Approver |
|---|---|---|---|---|---|
| A. Deactivate both access keys on `build-bot` | Key-based access ends; sessions already issued from the role continue until they expire | Deployments stop until the pipeline has a new credential | Preserves the keys' metadata and last-use data | Reactivate the original key | Sam Example |
| B. A plus an explicit deny on role `app-deploy` for sessions issued before now | Existing sessions lose access at once | Same as A; in-flight deployments fail | Preserves everything | Remove the deny statement | Sam Example |
| C. Delete the user | Access ends | Same as A | Destroys key metadata and makes later analysis harder | Not reversible | Not recommended |
| D. Watch and wait | None | None now | Preserves everything; the actor keeps access | Not applicable | Sam Example |

At 10:05 Sam Example chose option B and recorded it as decision D-002 in the incident channel. Only then did the agent carry out the two actions, exactly as approved, using the responder role Sam Example provided for the purpose. It then read the configuration back to confirm the keys showed as inactive and the deny statement was present. The agent proposed, but did not take, snapshots of the two build hosts: taking a snapshot changes cloud state, so it went to the commander as decision D-003, approved at 10:40 and carried out by the platform engineer on call.

A request the agent declined: the SOC analyst asked it to upload a suspicious script found on a build host to a public malware scanning site. Sending a sample, a hash or an indicator to an external service is Level 2 and can disclose the incident, so the agent recorded the file's hash, size, type and location for triage and put the question to the commander, who said no for now.

## Notification clocks

The agent gave security-regulatory-obligations the facts: order records include names and delivery addresses of customers in the EU; the actor listed database snapshots; no evidence yet of a snapshot being copied or shared; time of first awareness 09:41. From the organization's obligations register (source check dates on each row) it filled the table. Every deadline is a computed time with its assumption, for counsel to confirm.

| obligation | applicability | applicability_decided_by | trigger | clock_started_utc | deadline_utc | recipient | owner | status | status_decided_by | source_checked |
|---|---|---|---|---|---|---|---|---|---|---|
| GDPR Art. 33(1), OBL-003 | undetermined | empty; counsel and the data protection officer are assessing whether personal data was breached | Controller becomes aware of a personal data breach | 2027-03-01T09:41Z (assumed: earliest defensible time; counsel may fix a later time when a breach of personal data is established) | 2027-03-04T09:41Z (start + 72 h) | Lead supervisory authority | Data protection officer | assessing | | eur-lex.europa.eu, checked 2027-03-01 |
| Customer contract, example.com marketplace agreement clause 14.2, OBL-011 | undetermined | empty; depends on whether marketplace customer data was accessed | Provider confirms unauthorized access to customer data | Not started | 24 h after confirmation, per the contract | Marketplace security contact | Account executive with counsel | assessing | | Contract on file, checked 2027-03-01 |
| Cyber insurance policy notice condition, OBL-014 | applies | Alex Example, general counsel, 2027-03-01 | Insured becomes aware of a circumstance likely to give rise to a claim | 2027-03-01T09:41Z | Per the policy wording, which counsel is reading | Insurer, through the broker | General counsel | drafted | | Policy on file, checked 2027-03-01 |

The agent drafted the fact summary the decision owners asked for, each fact with its evidence level, and sent nothing. Whether and when to notify is decided by the named owners.

## Where things stand

Contained at 10:09, confirmed by configuration read. Eradication and recovery are planned but not approved: replacing the stored key with workload identity federation, rebuilding the two build hosts from the image pipeline, and reviewing the role's actions for persistence. Recovery validation has not been run because recovery has not happened.

## Completion report

Status: `PREPARED_NOT_VERIFIED`

- `outcome`: The incident record, evidence set, timeline, containment option paper and notification clock table are prepared, and the containment the commander approved is in place. The security work is prepared, but completion is not verified. Eradication, recovery and recovery validation have not been carried out, and whether personal data was accessed is not yet established.
- `engagement_scope`:
  - `targets`: account 111122223333 (user `build-bot`, role `app-deploy`, two build hosts); evidence store in account 777788889999.
  - `exclusions`: every other account; object content and database content.
  - `window`: evidence reads bounded to 2027-02-22T00:00Z through 2027-03-01T12:00Z; response from 2027-03-01T09:50Z, ongoing.
  - `authorization_reference`: incident INC-2027-004; Sam Example, head of platform, as incident commander and account owner; decisions D-002 and D-003 in the decision log.
- `acceptance_criteria`:
  - AC-1, expiring evidence preserved and hashed: `passed`, manifest verification, level `configuration`.
  - AC-2, actor's key-based and session access ended: `passed`, configuration read-back after D-002, level `configuration`. Not exercised by a test.
  - AC-3, scope of data access established: `unverified`, object reads cannot be shown or excluded without data access logs.
  - AC-4, recovery validated: `unverified`, recovery not started.
  - AC-5, notification clock table filled from the register with sources: `passed`, table in the record, level `documented`.
- `deliverables`: INCIDENT-RECORD INC-2027-004 (`incident/incident-record.md`); EVIDENCE-MANIFEST and custody log; containment option paper; evidence preservation plan; draft eradication and recovery plan; fact summary for the decision owners.
- `findings_summary`: Critical 0, High 1, Medium 1, Low 0, Informational 0. Register at `findings/findings.json`. Blocking: F-006, a long-lived deployment key stored in the CI system was used from outside the CI range (category `response`); F-004 from the earlier assessment, missing data access logging, was re-raised to Medium (category `detection`).
- `control_conclusions`: Alerting on credential creation: Satisfied for the event, level `observed-over-time` across the alert history for the quarter, with a time to detect of about six and a half hours. Data access logging on object storage: Other Than Satisfied, level `configuration`. For the commander and the post-incident review to accept.
- `risk_decisions`: R-002, stored long-lived key, previously `Accepted` until 2027-06-30 by the Chief Information Security Officer; the event named as its review trigger has occurred, so the agent proposed reopening it: `Proposed`, owner head of platform.
- `actions_on_systems`:
  - target user `build-bot`, account 111122223333; action deactivated two access keys; approval decision D-002, Sam Example, incident channel; time 2027-03-01T10:09Z; cleanup reversible by reactivating the original key, not planned.
  - target role `app-deploy`, account 111122223333; action added an explicit deny for sessions issued before 2027-03-01T10:05Z; approval decision D-002; time 2027-03-01T10:10Z; cleanup remove the statement after recovery, tracked as an open item.
  - snapshots of two build hosts were taken by the platform engineer on call under decision D-003, not by the agent; listed here for completeness.
- `data_handling`: Audit trail events and credential metadata were collected; they contain identity names and source addresses but no secret values. No database or object content was read. Evidence is in the incident store in account 777788889999, write-protected, readable by the response team. The suspicious script was not executed or uploaded.
- `checks`:
  - `aws sts get-caller-identity --profile IR_RO`; target account 111122223333; exit_code 0; status passed; evidence EV-001.
  - bounded audit trail export for `build-bot` and `app-deploy`; target account 111122223333; exit_code 0; status passed; evidence EV-004, EV-005.
  - `python scripts/evidence_manifest.py verify`; target incident evidence folder; exit_code 0; status passed; evidence verification output.
  - configuration read-back of key status and role policy after containment; target user and role; exit_code 0; status passed; evidence EV-014, EV-015.
  - recovery validation checks one to seven; target account 111122223333; not run; status unverified; recovery not started.
- `independent_review`: No independent review took place during the response. The post-incident review will examine the record.
- `assumptions`: 09:41 is the earliest defensible time of awareness; counsel decides. The address 203.0.113.24 is not an Example Retail address, as the network team stated.
- `unverified`: Whether report objects or snapshots were read or copied; whether the actor added persistence beyond the second key; how the key left the CI system; all recovery validation.
- `remaining_risks`: Sessions or resources the actor created that the bounded log read did not cover. Deployments are stopped until the pipeline is given a new, federated identity.
- `rollback`: Reactivate the original access key and remove the deny statement on `app-deploy`. Neither is recommended before eradication.
- `followups`: Sam Example to approve the eradication and recovery plan. Alex Example and the data protection officer to decide applicability and timing for each clock row. Platform team to enable data access logging on `example-reports`. Post-incident review within the period the incident plan sets.
