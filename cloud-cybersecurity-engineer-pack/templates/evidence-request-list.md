# Evidence request list

Text in angle brackets is a fill-in field. The format follows the audit-evidence-and-attestation skill. The list is the record of the audit: what was asked, when it was answered and by whom. The pack delivers nothing itself: the owner or the audit lead sends through the agreed channel.

| Field | Value |
|---|---|
| Audit or assessment | <name, framework and version confirmed at use time> |
| Scope and period | <scope; period start and end with time zone> |
| Requester | <auditor, assessor, customer or internal reviewer, by role> |
| Audit lead | <name and role> |
| Evidence store | <location, access and retention rule> |

## Requests

| request_id | requested_by | framework_reference | control_id | description | type | period | system_of_record | owner | due | status | evidence_files | evidence_level | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <ER-001> | <role> | <criterion, control or requirement identifier> | <control from the CONTROL-MAP> | <what was asked, in the requester's words> | <design evidence, population, sample items, walkthrough or inquiry> | <dates the evidence must cover> | <where the truth lives> | <person who can produce it> | <date> | <open, clarification requested, collected, quality checked, delivered by owner, accepted or gap> | <paths as they appear in the manifest> | <highest level reached> | <gaps, redactions, assumptions> |

## Answer note per request

One request, one answer note.

- Request: <request_id>
- Files and what each shows: <list>
- Period covered and time zone of the source: <text>
- Evidence level reached: <level>
- Query or report definition, count and extraction time, for a population: <text>
- Completeness check: <reconciliation to a second source, sequence check or system total>
- Redactions and why: <text>
- What is missing: <text>

## Quality tests

| request_id | Relevance | Reliability | Completeness | Timeliness | Source independence | Weakness stated to requester |
|---|---|---|---|---|---|---|
| <id> | <pass or the weakness> | | | | | <text, or "none"> |

An item that fails a test can still be delivered, with the weakness stated and its evidence level lowered accordingly.

## Gap list

| request_id | control_id | Gap | Owner | Next step |
|---|---|---|---|---|
| <id> | <control> | <what is missing or failing> | <owner> | <action and date> |

## Rules

- Answer what was asked; if the request is unclear, ask.
- The auditor decides sampling, selection and sufficiency. Never remove items from a population because they look bad, and never replace a sampled item that lacks evidence with one that has it.
- Prefer a system export with its query and extraction time to a screenshot.
- Every delivered file is listed in the EVIDENCE-MANIFEST with its SHA-256, and the manifest's own hash is recorded in the custody log.
