# Notification clock table

The incident-response-and-forensics skill keeps this table inside the INCIDENT-RECORD. This skill supplies the rows. The table tracks what may be due, to whom and by when; it decides nothing and sends nothing.

## Fields

| Field | Content |
|---|---|
| `obligation` | The law, regulation or contract, with the citation and the register id |
| `applicability` | `applies`, `does not apply` (decided by the named owner) or `undetermined`, copied from the register row. The agent never sets `does not apply` |
| `applicability_decided_by` | Name or role, and date; empty while `undetermined` |
| `trigger` | The event that starts the clock, in the obligation's own terms |
| `clock_started_utc` | When that event occurred, as counsel determines; mark it `assumed` until confirmed |
| `deadline_utc` | The computed deadline, with the calculation shown |
| `recipient` | Regulator, customer, partner, market or individual |
| `owner` | The named human who decides and sends |
| `status` | `assessing`, `drafted`, `sent`, `decided-not-to-notify` or `superseded` |
| `status_decided_by` | The owner and the date, required for `sent` and `decided-not-to-notify`; empty otherwise |
| `source_checked` | URL and date the requirement was confirmed |

Optional columns when useful: `stage` (early warning, initial, intermediate, final), `content_due` (what that stage must contain), `sent_utc` and `acknowledgement` (filled by the owner after sending).

## Example with invented facts

All names, times and facts are fictional.

| obligation | applicability | applicability_decided_by | trigger | clock_started_utc | deadline_utc | recipient | owner | status | status_decided_by | source_checked |
|---|---|---|---|---|---|---|---|---|---|---|
| GDPR Art. 33(1), OBL-003 | undetermined | empty; the data protection officer is assessing risk to individuals | Controller becomes aware of a personal data breach | 2026-03-02T09:40Z (assumed: triage confirmed personal data access) | 2026-03-05T09:40Z (start + 72 h) | Lead supervisory authority | Data protection officer | assessing | | eur-lex.europa.eu, 2026-03-02 |
| Customer contract, example.com MSA clause 14.2, OBL-011 | applies | Counsel, 2026-03-02 | Provider confirms unauthorized access to customer data | 2026-03-02T09:40Z | 2026-03-03T09:40Z (start + 24 h, per contract) | Customer security contact | Account executive with counsel | drafted | | Contract on file, 2026-03-02 |
| SEC Form 8-K Item 1.05, OBL-007 | undetermined | empty; the disclosure committee is convened | Registrant determines the incident is material | Not started | Four business days after determination | Market, by filing | General counsel | assessing | | sec.gov, 2026-03-02 |

## Rules for filling it

1. Add a row for every register entry whose trigger could be met by the incident's facts, including `undetermined` ones. Leaving a row out is a decision; make it visible instead.
2. Copy the trigger from the register. Different words start different clocks: awareness, discovery, reasonable belief, classification as major, determination of materiality.
3. Record the start time with its basis. If the moment of awareness is debatable, show the earliest defensible time and the alternative, and let counsel choose. Plan to the earliest.
4. Compute deadlines in UTC and show the arithmetic. For business-day periods, name the calendar used. Keep the recipient's local time in a note when the filing channel uses it.
5. Give each staged report its own row or stage column. An early warning does not discharge the later report.
6. Only the owner changes `status` to `sent` or `decided-not-to-notify`, with their name and the date in `status_decided_by`, and the decision log in the incident record carries the matching entry. Only the named decision owner changes `applicability` away from `undetermined`. The agent proposes neither.
7. Update rows when facts change: new data types, new jurisdictions, a higher count of affected people. Add a corrected row and set the old row's `status` to `superseded` rather than overwriting it.
8. Re-check the source for any row carried over from the register if the register's check date is more than a few weeks old, or if a watch item applied to it.
9. Keep personal data and privileged advice out of the table. Reference the document that holds them.

## Facts the decision owners will ask for

- What happened, in two sentences, and current confidence.
- When the organization first had enough information to be "aware", and who knew.
- Systems, data categories and approximate number of records and people affected, by country and US state.
- Whether data was accessed, copied, altered, encrypted or lost, and the evidence level for each claim.
- Whether the incident is contained, and what remains unknown.
- Operational and financial effect so far.
- What has already been communicated, to whom, and when.

Give each fact its evidence level and the EVIDENCE-MANIFEST reference. Say "unknown" where it is unknown.

## What this table never does
- It never records that an obligation does not apply, or that no notification is needed, on the agent's judgment. Those values appear only with a named owner and a date.

- It does not state that a notification is or is not legally required.
- It does not contain the text of a filing.
- It does not record a notification as sent unless the owner confirms it.
