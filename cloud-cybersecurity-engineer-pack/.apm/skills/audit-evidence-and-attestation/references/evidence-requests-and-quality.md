# Evidence requests and evidence quality

## Evidence request list fields

| Field | Content |
|---|---|
| `request_id` | The requester's id, or ER-001 |
| `requested_by` | Auditor, assessor, customer or internal reviewer, by role |
| `framework_reference` | Criterion, control or requirement identifier |
| `control_id` | The organization's control, from the CONTROL-MAP |
| `description` | What was asked, in the requester's words |
| `type` | Design evidence, population, sample items, walkthrough, inquiry |
| `period` | Dates the evidence must cover |
| `system_of_record` | Where the truth lives |
| `owner` | Person who can produce it |
| `due` | Date |
| `status` | Open, clarification requested, collected, quality checked, delivered by owner, accepted, gap |
| `evidence_files` | Paths as they appear in the manifest |
| `evidence_level` | Highest level reached |
| `notes` | Gaps, redactions, assumptions |

Answering rules:

1. Answer what was asked. If the request is unclear, ask. If the control works differently from what the request assumes, explain the actual control and offer evidence for it.
2. One request, one answer note: which files, what each shows, the period, the level, and what is missing.
3. Name files so they sort and explain themselves: request id, system, content, date of extraction.
4. Deliver nothing yourself. The owner or the audit lead sends through the agreed channel.
5. Keep the list as the record of the audit: what was asked, when it was answered and by whom.

## Five quality tests

| Test | Question | Typical failure |
|---|---|---|
| Relevance | Does it bear on the control and the claim being made? | A policy offered as proof that a review happened |
| Reliability | Was it produced by a system or process that is hard to alter, and can it be regenerated? | An edited spreadsheet with no query behind it |
| Completeness | Does it cover the whole population and the whole period? | An export filtered to one region or one month |
| Timeliness | Is it from the period under review and recent enough for the claim? | A configuration export taken after the period ended |
| Source independence | Does it come from somewhere other than the person whose work is being judged? | The control operator's own summary of their work |

An item that fails a test can still be delivered, with the weakness stated and its evidence level lowered accordingly.

## Evidence levels

| Level | Meaning | Supports |
|---|---|---|
| `stated` | Someone said so | Understanding only |
| `documented` | A policy, standard or design says so | Design intent |
| `static` | Code or a configuration file was inspected | Design as built in source |
| `configuration` | A live read-only configuration or log read | Control in place at a point in time |
| `tested` | The control or weakness was exercised under authorization | Control works when exercised |
| `observed-over-time` | Operating records across a period | Operating effectiveness for that period |

A lower level never proves a higher claim. Say which level each item reaches.

## Exports and screenshots

Prefer, in order:

1. A system-generated report or API export in its native format, with the query or parameters and the extraction time.
2. A read-only command output saved to a file, with the command, target and time recorded beside it.
3. A screenshot, only when no export exists.

A screenshot must show the system or console name, the account, tenant or project, the filter or search applied, the full result or a clear indication that it is partial, and the date and time. Capture the whole window. Never crop out the scope, and never edit the image other than marked redaction on a copy.

## Time stamps and time zones

- Record collection time in UTC, ISO 8601.
- Note the time zone each source uses. Consoles often show local time; logs often use UTC.
- Do not rewrite times inside evidence. Put conversions in the answer note.
- For period evidence, state the period boundaries with their time zone, since a day boundary can move an item in or out of a sample.
- Note known clock drift or delayed log delivery for a source.

## Populations and samples

What the organization provides:

- The complete population for the period (all changes, all new users, all terminations, all incidents, all alerts of a type).
- The query or report definition, the count, and the extraction time.
- A completeness check: reconciliation to a second source, a sequence check, or a system total.
- The requested items for each sampled entry, promptly and without substitution.

What the auditor decides:

- Whether to sample, the method, the size, and the selection.
- Whether an exception is isolated or indicates the control does not operate.
- Whether the evidence is sufficient.

For an internal readiness sample:

- State the method (random with a recorded seed, or every nth item), the size and why.
- Take it from the full population, not from items known to be good.
- Record exceptions honestly; a readiness exercise that finds nothing teaches nothing.
- Label results as a readiness check. They do not predict the auditor's sample.

Never remove items from a population because they look bad, and never replace a sampled item that lacks evidence with one that has it.

## Redaction without destroying meaning

1. Work on a copy. The original stays in the restricted store.
2. Remove secret values, tokens, keys, and personal data the request does not need.
3. Keep what gives the item its meaning: field names, structure, identifiers needed to tie it to the population, timestamps, the scope.
4. Replace consistently, so the same value gets the same placeholder throughout a file and relationships survive.
5. Mark every redaction visibly and say why in the answer note.
6. Name the redacted copy so it cannot be confused with the original, and record both in the manifest.
7. If redaction would remove what the auditor needs to see, stop and ask the data owner and the auditor for a way to view it under control, such as a screen-share walkthrough.

## Security questionnaire responses

- Answer from the evidence index and the CONTROL-MAP, not from memory or from last year's answers.
- Match the scope of the question: product, entity and environment.
- "Yes" means the control is in place for the whole scope asked about. Otherwise answer "partially" and explain, or "no".
- Give the evidence reference and its date for each answer, and mark answers that rest on `stated` or `documented` evidence only.
- Route answers that create contractual commitments to the owner and counsel.
- A named owner approves and sends. The pack drafts.
