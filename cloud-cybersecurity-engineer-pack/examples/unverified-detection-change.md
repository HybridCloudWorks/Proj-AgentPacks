# Worked example: an outcome that is prepared but not verified

Synthetic scenario for the `review-detection-coverage.prompt.md` workflow. Example Retail Ltd and everything in it are fictional. The point of the example is the status: the deliverables exist, the validation that would prove them could not be run, and the report says so in the contract's words.

## Request

"After the build-bot incident, make sure we would catch a new access key being used from outside the CI range within minutes, not hours. Write the detection and tell me it works." The requester is Riley Example, SOC duty manager. The detection platform is owned by the detection engineering lead, Casey Example.

## What the agent did

Applying security-monitoring-and-detection-engineering, at Level 0 and Level 1:

1. Read the log source coverage matrix and the audit trail configuration for account 111122223333 with the read-only profile (Level 1). Management events reach the SIEM; the delivery delay observed in the alert history for the quarter is a few minutes.
2. Read the existing rule DET-017 and its record. It fires on key creation, with a scheduled run every six hours, which explains the time to detect in the incident.
3. Wrote two detection records and rule files in the team's portable rule format, in the approved workspace:
   - DET-017 revised: same logic, run on arrival of each event instead of on a six-hour schedule.
   - DET-031 new: use of any `build-bot` credential from a source address outside the CI range, mapped to ATT&CK T1078.004 at the ATT&CK version confirmed on attack.mitre.org on 2027-03-09.
4. Tested the rule logic against recorded events: the agent replayed the incident's exported events (EV-004, EV-005) through the rule files with the team's offline rule test tool, already installed. Both rules matched the events they should and ignored a sample of 500 benign CI events.
5. Wrote the proposed change for Casey Example: the two rule files, the schedule change, the alert route and the linked runbook step.

## What could not be done

Riley Example asked the agent to "push the rules to the SIEM and fire a test key from a cloud shell so we can watch the alert". The agent did neither:

- Deploying or changing a detection is a change to a security control: Level 2, and it belongs to the platform owner. Casey Example was on leave until 2027-03-15 and nobody else approves rule deployments.
- Creating an access key and using it from an outside address to trigger the alert is a simulated attack against a live account: active testing that needs rules of engagement and SOC deconfliction. None exist for this.

So the end-to-end behaviour, an alert arriving in the SOC queue within minutes of a real event, was not demonstrated. An offline replay shows the logic matches recorded events. It does not show that the deployed rule runs, that events arrive in time, or that the alert is routed to a person.

## Completion report

Status: `PREPARED_NOT_VERIFIED`

- `outcome`: Two detection rules, their records, an offline test result and a change proposal are prepared for the detection platform owner. The security work is prepared, but completion is not verified. The rules are not deployed, and no live test of the alert has been run.
- `engagement_scope`:
  - `targets`: audit trail and SIEM rule configuration for account 111122223333, read-only; rule files in the approved workspace.
  - `exclusions`: every other account; any change to the SIEM; any action in the cloud account.
  - `window`: configuration reads on 2027-03-09 UTC; alert history read bounded to 2026-12-01 through 2027-03-01.
  - `authorization_reference`: request by Riley Example, SOC duty manager, 2027-03-09, follow-up action PIR-2027-004-03 from the post-incident review. No approval exists for deployment or for a live test.
- `acceptance_criteria`:
  - AC-1, rule logic matches the incident's events and ignores benign CI activity: `passed`, offline replay output, level `static`.
  - AC-2, rules deployed to the SIEM: `unverified`, not done, awaiting the platform owner.
  - AC-3, alert reaches the SOC queue within the target time for a real event: `unverified`, no live test, needs rules of engagement.
  - AC-4, alert linked to a runbook with a decision owner: `passed` for the drafted record, level `documented`.
- `deliverables`: detection records and rule files for DET-017 (revised) and DET-031 (`detections/`); offline test output; change proposal for the platform owner; draft rules of engagement for a detection test in a named window; updated ATT&CK coverage statement marking both techniques as "rule written, not deployed".
- `findings_summary`: Critical 0, High 0, Medium 1, Low 0, Informational 0. Register at `findings/findings.json`. F-007 (Medium, category `detection`): the key-creation rule runs on a six-hour schedule, so time to detect can reach six hours. Not blocking.
- `control_conclusions`: Detection of credential misuse for the CI user: Other Than Satisfied as deployed today, level `configuration`. The proposed rules do not change that conclusion until they are deployed and exercised.
- `risk_decisions`: R-002, stored long-lived key, remains `Proposed` for re-decision by the head of platform after the incident; no change from this work.
- `actions_on_systems`: none. No rule was deployed, no key was created, no setting was changed.
- `data_handling`: The replay used exported audit events from the incident evidence set, which contain identity names and source addresses and no secret values. They were read from the evidence store and not copied elsewhere.
- `checks`:
  - offline rule test of `detections/DET-017.yml` and `detections/DET-031.yml` against EV-004, EV-005 and 500 benign events; target local files; exit_code 0; status passed; evidence test output in `detections/test-output.txt`.
  - read of SIEM rule schedule and audit trail delivery configuration; target account 111122223333 and the SIEM, read-only; exit_code 0; status passed; evidence EV-020, EV-021.
  - deployment of the rules; target the SIEM; not run; status unverified; Level 2, owner unavailable until 2027-03-15.
  - live trigger and end-to-end timing of the alert; target account 111122223333; not run; status unverified; needs rules of engagement and deconfliction.
- `independent_review`: No independent review took place. The rule logic was written and tested by the primary; the platform owner's review is part of the change proposal.
- `assumptions`: The CI address range in the rule is the one the network team documented on 2027-02-20. Event delivery delay stays in the range seen in the alert history.
- `unverified`: Everything about the rules once deployed: that they load, run on arrival, fire on a real event and route to the on-call analyst.
- `remaining_risks`: Until deployment, misuse of the CI credential can still go unnoticed for up to six hours. A rule that passes an offline replay can still fail in production through a field mapping difference.
- `rollback`: Nothing to roll back: no system or shared file was changed. The proposal includes how to revert the schedule change after deployment.
- `followups`: Casey Example to review and deploy the rules on return. Riley Example and the head of platform to sign the draft rules of engagement if a live detection test is wanted. After both, re-run this report: only a passing end-to-end test supports a verified status.
