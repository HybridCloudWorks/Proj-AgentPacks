# Cloud cybersecurity engineer completion report

Fill every field. Write "none" where a field has nothing to report; do not delete it. Text in angle brackets is a fill-in field. The field names and allowed values come from the `cloud-cybersecurity-engineer-contract` instruction and are listed in `tests/report-contract.yml`. A machine-readable report is a JSON object whose keys are the same field names, with `status` added.

## Status

`<one of: COMPLETE_VERIFIED, ASSESSMENT_READY_FOR_REVIEW, PREPARED_NOT_VERIFIED, ANALYSIS_ONLY, CHANGES_REQUIRED, BLOCKED_ON_HUMAN_DECISION>`

## outcome

<Two or three sentences: what was asked, what was done, the result. When required validation or testing could not be run, include this sentence exactly: "The security work is prepared, but completion is not verified.">

## engagement_scope

- `targets`: <exact networks, hostnames, URLs, accounts, subscriptions, projects, repositories or documents>
- `exclusions`: <explicit exclusions, or "none stated by the authorizer">
- `window`: <start and end with time zone, or "not applicable: no live system touched">
- `authorization_reference`: <letter, ticket or contract clause, its date and the named authorizer; or "none: Level 0 work on supplied files">

## acceptance_criteria

| id | criterion | status | evidence | evidence_level |
|---|---|---|---|---|
| AC-1 | <criterion> | <passed, failed or unverified> | <evidence item, file or check> | <stated, documented, static, configuration, tested or observed-over-time> |

## deliverables

- <path and name of each artifact, using the names ENGAGEMENT-SCOPE, FINDINGS-REGISTER, CONTROL-MAP, RISK-REGISTER, EVIDENCE-MANIFEST, REMEDIATION-REQUEST, ATTESTATION-PACKAGE, INCIDENT-RECORD where they apply>

## findings_summary

- Counts by severity: Critical <n>, High <n>, Medium <n>, Low <n>, Informational <n>
- Register location: <path to findings.json>
- Blocking findings: <id, title, asset and recommendation for each, or "none">

## control_conclusions

| control | conclusion | evidence | evidence_level |
|---|---|---|---|
| <control id and framework reference> | <Satisfied, Other Than Satisfied, Not Assessed or Not Applicable with reason> | <evidence reference> | <level> |

These are assessment conclusions for <named human> to accept. They are not a certification.

## risk_decisions

| risk | decision | owner | expiry |
|---|---|---|---|
| <risk id and short name> | <Proposed, Accepted, Mitigated, Transferred or Avoided> | <named owner> | <date, or "not applicable"> |

A decision stays Proposed until the named human records it.

## actions_on_systems

| target | action | approval | time | cleanup |
|---|---|---|---|---|
| <exact target> | <what was done> | <who approved, where recorded> | <UTC time> | <cleanup state and evidence> |

Normally none. Read-only inspection is listed under `checks`, not here.

## data_handling

- Sensitive data touched: <what, or "none">
- Evidence stored at: <location and who can read it>
- Redactions: <what was redacted and how>

## checks

| command | target | exit_code | status | evidence |
|---|---|---|---|---|
| <exact command or check> | <file, account or system> | <number, or "not run"> | <passed, failed or unverified> | <output file or summary line> |

A check that was not run is unverified, and so is any criterion that rests on it.

## independent_review

<Who reviewed (for example the security-control-reviewer specialist or a named second person) and what they reviewed; or why no independent review took place.>

## assumptions

- <each assumption, including proposed acceptance criteria not yet confirmed>

## unverified

- <everything not checked, and why>

## remaining_risks

- <what the reader should know before relying on the result>

## rollback

<How to undo anything that was changed, or "nothing to roll back: no system or shared file was changed".>

## followups

- <next action, owner and date; decisions needed from named humans>

## Rules

- COMPLETE_VERIFIED needs every criterion and every check passed with recorded evidence and nothing unverified.
- ASSESSMENT_READY_FOR_REVIEW needs a complete deliverable, no failed check and a named human who accepts or signs.
- A static check, a scanner result or a document never proves how a live control operates.
- Never write that an organization is compliant, certified or has passed an audit. Report control conclusions, the evidence and its level.
- No secret value, credential, token or unredacted personal data anywhere in the report: location and type only.
