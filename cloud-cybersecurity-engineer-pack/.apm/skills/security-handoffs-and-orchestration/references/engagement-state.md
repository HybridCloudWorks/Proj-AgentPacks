# Engagement state

A long engagement outlives a single session, and an agent starts each session without memory of the last. State that matters must be in files: what was authorized, what was done, what was found, what is waiting. The status file is the index; the artifacts are the truth.

## Engagement folder layout

Create it inside the approved workspace. Names are a convention; keep whatever the organization already uses and map to it.

```
engagement-<engagement_id>/
  STATUS.md
  scope/
    engagement-scope.md
    rules-of-engagement.json
  inputs/
    <supplied designs, plans, diffs, scanner output, each with a provenance note>
  evidence/
    <collection run folders>
  manifests/
    evidence-manifest-<date>-<source>.json
    custody-log.md
  findings/
    findings.json
    remediation-requests/
  controls/
    control-map.json
  risk/
    risk-register.json
  handoffs/
    inbound/
    assignments/
    returns/
  reports/
    <draft reports, attestation package>
  incident/
    incident-record.md
```

Rules:

- Evidence originals are never edited. Redacted copies sit beside them under a clear name.
- Manifests live outside the evidence folders they describe.
- Signed authorization documents are referenced by location; a copy goes in `scope/` only if the owner agrees.
- No credentials anywhere in the folder.
- The folder's access is limited to the engagement team. Evidence may need a more restricted store than the rest; then `evidence/` holds pointers and the manifest.

## Status file

`STATUS.md` is short, current and written for someone, or some agent, arriving cold.

| Section | Content |
|---|---|
| Engagement | Id, goal in one sentence, requester by role, start date |
| Authorization | ENGAGEMENT-SCOPE reference, authorizer by role, window and time zone, whether rules of engagement exist and for what |
| Approvals log | Each Level 2 approval: what exactly, target, who approved, when, expiry or window. Append only |
| Acceptance criteria | Each criterion with its state: not started, in progress, `passed`, `failed`, `unverified` |
| Phase | Where the engagement is: intake, scoping, collection, assessment, testing, reporting, remediation follow-up, closed |
| Done | Completed steps with date and the artifact each produced |
| In progress | The step under way, what has been done within it, and exactly where it stopped |
| Waiting on | Each blocker, what is needed, from whom, since when |
| Delegations | Each assignment: specialist, sent, returned or outstanding, checked or not |
| Artifacts | Current path of each handoff artifact, its date, and the last check result |
| Actions on systems | Each action with target, approval, time and cleanup state. Usually empty |
| Open cleanup | Anything created during testing or collection that still exists |
| Decisions and assumptions | Decisions with who made them; assumptions awaiting confirmation |
| Next step | The single next action and its approval level |
| Last updated | UTC time, and by whom |

Rules:

1. Update at every handoff, approval, stop and decision, and before ending a session.
2. Record facts, not narrative. One line per item.
3. Approvals are quoted with their exact scope. An approval for one target or window is not written as a general approval.
4. Never store secrets, tokens or personal data in it.
5. Never rewrite history. Correct with a new line that refers to the old one.

## Resuming after an interruption

1. Read `STATUS.md` fully, then the ENGAGEMENT-SCOPE.
2. Check the window. If it has closed, or will close before the next step ends, active work stops until the human extends it in writing.
3. Check approvals. An approval persists for its exact action, target, window and data. Anything new, wider or later needs a fresh decision. Do not treat the status file as an approval; it records one that the human gave.
4. Verify integrity: run the manifest verification for each evidence set, and the checking scripts for the findings register, control map and risk register where installed. Record results.
5. Reconcile the status file with the artifacts. Where they differ, the artifacts and their hashes win; fix the status file and note what could not be confirmed.
6. Check for half-finished actions. If a step that touches a system may have been interrupted (a test case, a collection run), establish its actual state from evidence before repeating it. Never re-run an active test only because its result is missing; ask the human.
7. Check open cleanup and outstanding delegations. Chase or close each.
8. Re-check anything time-sensitive: framework versions cited, deadlines in remediation requests, notification clocks in an incident.
9. Tell the human where things stand in a few lines, then continue from "Next step".

If there is no status file, rebuild one from the artifacts before doing anything else, mark everything that cannot be confirmed as `unverified`, and confirm the authorization with the human.

## Closing an engagement

- Every acceptance criterion has a final state with evidence.
- Findings are in the register with owners; remediation requests are issued or explicitly declined by the human.
- Test artifacts are cleaned up and the cleanup is evidenced.
- Access granted for the engagement is listed for the owner to revoke. The pack does not revoke or grant access itself.
- Evidence retention and disposal follow the data-handling rules in the scope.
- The final completion report is written, and `STATUS.md` shows phase `closed` with the date.
