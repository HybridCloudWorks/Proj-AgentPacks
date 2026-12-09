# Timeline format and INCIDENT-RECORD

## INCIDENT-RECORD sections

| Section | Content |
|---|---|
| Header | Incident id, title, status (`open`, `contained`, `recovering`, `closed`), `incident_severity` with the facts behind it, record owner, last updated (UTC) |
| Summary | Three to six sentences of confirmed facts, written so an executive can read only this |
| Roles | Incident commander, system owners, communications lead, counsel contact, scribe, technical leads |
| Detection | How and when the organization became aware, and the time of awareness as counsel defines it |
| Scope | Affected identities, systems, data stores and data types; earliest known activity; whether access is ongoing; unknowns |
| Timeline | The table below |
| Decision log | The table below |
| Actions on systems | The table below: `target`, `action`, `approval`, `time`, `result`, `cleanup` |
| Evidence | Reference to the EVIDENCE-MANIFEST and the evidence store location |
| Notification clock table | The columns below, defined by and filled from security-regulatory-obligations |
| Recovery validation | Each check, result and evidence |
| Open questions | What is not yet known and who is finding out |
| Post-incident review | Date, attendees by role, findings, actions with owners and dates |

Keep secret values, tokens and unredacted personal data out of the record. Refer to them by location and type.

## Timeline

One row per event. Use UTC in ISO 8601 and keep the original time and zone of the source when it differs.

| Field | Content |
|---|---|
| `time_utc` | Event time, for example `2026-12-09T14:32:07Z` |
| `source` | Log or evidence item id from the manifest |
| `actor` | Identity, address or process, as recorded |
| `action` | What happened, in neutral words |
| `target` | Resource, identity or data affected |
| `phase` | `attacker`, `detection`, `response` or `business` |
| `technique` | ATT&CK id when it helps, with the ATT&CK version, otherwise empty |
| `confidence` | `confirmed` (direct evidence), `probable` (consistent evidence), `hypothesis` |
| `note` | Context, and for a gap: which source was missing |

Example rows with fabricated values:

| time_utc | source | actor | action | target | phase | confidence |
|---|---|---|---|---|---|---|
| 2026-12-01T03:14:55Z | EV-004 | user `build-bot`, from 203.0.113.24 | Listed access keys | account 000000000000 | attacker | confirmed |
| 2026-12-01T03:16:02Z | EV-004 | user `build-bot`, from 203.0.113.24 | Created a new access key | user `build-bot` | attacker | confirmed |
| 2026-12-01T03:20:00Z to 04:10:00Z | none | unknown | Gap: data access logging not enabled on the object store | bucket `example-reports` | attacker | hypothesis |
| 2026-12-01T09:41:30Z | EV-011 | detection rule DET-017 | Alert raised | SOC queue | detection | confirmed |
| 2026-12-01T10:05:00Z | decision D-002 | incident commander | Approved deactivation of both keys | user `build-bot` | response | confirmed |

Rules for the timeline:

1. Add rows as evidence arrives; never rewrite history, add a corrected row and mark the old one superseded.
2. Record gaps as rows. A missing log is a fact about the incident.
3. Normalize clocks. Note any source with known drift or delayed delivery.
4. Separate attacker actions from responder actions, so responder activity is not later mistaken for the actor's.
5. Derive the key intervals from it: first actor action to detection, detection to containment decision, decision to containment, containment to recovery.

## Decision log

| Field | Content |
|---|---|
| `id` | D-001, D-002 |
| `time_utc` | When the decision was made |
| `decision` | What was decided, including decisions to wait or not to act |
| `options_considered` | The alternatives and why they were not chosen |
| `decided_by` | Name and role of the person with authority |
| `basis` | The facts known at the time |
| `approval_reference` | Where the approval is recorded (message, call note, ticket) |
| `reversal` | How to undo it |

## Actions on systems

One row per action taken on a system. Every row is Level 2 and follows a decision in the log above.

| Field | Content |
|---|---|
| `target` | The exact resource, identity or key acted on |
| `action` | What was done |
| `approval` | The decision id, with the name and role of the person who approved |
| `time` | When it ran, UTC |
| `result` | What happened, with the evidence item that shows it |
| `cleanup` | How it is reversed, or the cleanup state of anything created |

## Notification clock table

The columns, their allowed values and the rules for filling them are defined by security-regulatory-obligations. This record only holds the table; it is filled from that skill's obligations analysis, never from memory. One row per obligation that may apply.

Columns: `obligation`, `applicability`, `applicability_decided_by`, `trigger`, `clock_started_utc`, `deadline_utc`, `recipient`, `owner`, `status`, `status_decided_by`, `source_checked`.

## Recovery validation checks

1. The entry point is closed, shown by configuration evidence or an authorized retest.
2. Every exposed credential fails when used, shown by a test or by provider last-used data after rotation.
3. Persistence found during scoping is removed, and a second sweep finds none.
4. Restored systems were built from known-good sources and their data restore points predate the intrusion.
5. Logging and detection cover the techniques used, with at least a historical test.
6. No actor activity appears in the monitoring window the commander set after recovery.
7. Temporary containment measures are either made permanent through change control or reversed.

## Post-incident review questions

- What was the first actor action, and what would have detected it sooner?
- Which control was expected to prevent this, and why did it not?
- Where did response wait: for access, for a decision, for a contact, for evidence?
- What evidence was missing, and which log setting or retention would have supplied it?
- Which actions are needed, who owns each, and by when? Each becomes a finding and a remediation request.
