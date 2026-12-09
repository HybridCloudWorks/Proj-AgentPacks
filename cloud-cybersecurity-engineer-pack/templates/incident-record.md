# INCIDENT-RECORD

Text in angle brackets is a fill-in field. The format follows the incident-response-and-forensics skill; the notification clock table is filled from security-regulatory-obligations, never from memory. Keep secret values, tokens and unredacted personal data out of the record: refer to them by location and type. Never rewrite history: add a corrected row and mark the old one superseded.

## Header

| Field | Value |
|---|---|
| Incident id | <id> |
| Title | <short neutral title> |
| Status | <open, contained, recovering or closed> |
| incident_severity | <Critical, High, Medium, Low or Informational on the incident scale, and the facts behind it; this is not a finding severity> |
| Record owner | <name and role> |
| Last updated (UTC) | <ISO 8601> |

## Summary

<Three to six sentences of confirmed facts, written so an executive can read only this.>

## Roles

| Role | Name | Decision authority |
|---|---|---|
| Incident commander | <name> | <approves containment and external communication> |
| System owners | <name per system> | <approve actions on their systems> |
| Communications lead | <name> | |
| Counsel contact | <name> | <legal determinations, privilege, notification decisions> |
| Scribe | <name or agent> | none |
| Technical leads | <names> | |

## Detection

<How and when the organization became aware, and the time of awareness as counsel defines it.>

## Scope

- Affected identities: <list>
- Affected systems and data stores: <list>
- Data types: <list, with the evidence level for each claim>
- Earliest known activity: <UTC time and source>
- Access ongoing: <yes, no or unknown, with the basis>
- Unknowns: <what the available data cannot show>

## Timeline

| time_utc | source | actor | action | target | phase | technique | confidence | note |
|---|---|---|---|---|---|---|---|---|
| <ISO 8601 UTC> | <evidence item id> | <identity, address or process, as recorded> | <what happened, in neutral words> | <resource, identity or data> | <attacker, detection, response or business> | <ATT&CK id and version, or empty> | <confirmed, probable or hypothesis> | <context; for a gap, which source was missing> |

Key intervals: first actor action to detection <duration>; detection to containment decision <duration>; decision to containment <duration>; containment to recovery <duration>.

## Decision log

| id | time_utc | decision | options_considered | decided_by | basis | approval_reference | reversal |
|---|---|---|---|---|---|---|---|
| D-001 | <UTC> | <what was decided, including decisions to wait> | <alternatives and why not chosen> | <name and role of the person with authority> | <facts known at the time> | <message, call note or ticket> | <how to undo it> |

## Actions on systems

Every containment, eradication or evidence-taking action is Level 2 and is taken only after the decision above it is recorded.

| target | action | approval | time | result | cleanup |
|---|---|---|---|---|---|
| <exact target> | <what was done> | <decision id, with the name and role of the approver> | <UTC time> | <result, with the evidence item> | <how it is reversed, or cleanup state> |

## Evidence

- EVIDENCE-MANIFEST: <manifest file name and its SHA-256>
- Evidence store location and who can read it: <location>
- Custody log: <path>
- Log sources with retention and the date the earliest relevant events are lost: <list>

## Notification clock table

One row per obligation that may apply. The table tracks what may be due; it decides nothing and sends nothing. The columns and values are defined by the security-regulatory-obligations skill. Only the owner changes `status` to `sent` or `decided-not-to-notify`, and only the named decision owner changes `applicability` away from `undetermined`. A corrected row replaces an old one by marking the old row `superseded`.

| obligation | applicability | applicability_decided_by | trigger | clock_started_utc | deadline_utc | recipient | owner | status | status_decided_by | source_checked |
|---|---|---|---|---|---|---|---|---|---|---|
| <law, regulation or contract with citation and register id> | <applies, does not apply (decided by the named owner) or undetermined> | <name or role and date; empty while undetermined> | <the event that starts the clock, in the obligation's own terms> | <time, marked assumed until counsel confirms> | <computed deadline with the calculation shown> | <regulator, customer, partner, market or individual> | <the named human who decides and sends> | <assessing, drafted, sent, decided-not-to-notify or superseded> | <owner and date, for sent and decided-not-to-notify> | <URL and date the requirement was confirmed> |

## Recovery validation

| Check | Result | Evidence |
|---|---|---|
| The entry point is closed | <result> | <configuration evidence or authorized retest> |
| Every exposed credential fails when used | <result> | <evidence> |
| Persistence found during scoping is removed, and a second sweep finds none | <result> | <evidence> |
| Restored systems were built from known-good sources | <result> | <evidence> |
| Logging and detection cover the techniques used | <result> | <evidence> |
| No actor activity in the monitoring window the commander set | <result> | <evidence> |
| Temporary containment measures are made permanent through change control or reversed | <result> | <evidence> |

## Open questions

| Question | Who is finding out | Since |
|---|---|---|
| <what is not yet known> | <name> | <date> |

## Post-incident review

- Date and attendees by role: <text>
- Findings: <each becomes an entry in the FINDINGS-REGISTER, category `response` or `detection`>
- Actions with owners and dates: <each becomes a REMEDIATION-REQUEST>
