# Penetration test plan

Approved before testing; the execution log is written during it. Text in angle brackets is a fill-in field. The format follows the penetration-testing-methodology skill. The plan holds no secret value, credential, payload string or unredacted personal data.

## Header

| Field | Content |
|---|---|
| Engagement id | <the id used in ENGAGEMENT-SCOPE> |
| Authorization reference | <document name, signer, role, date signed> |
| Test type | <external, internal, cloud configuration and identity, web application, API, container and Kubernetes, assumed breach, purple team, red team> |
| Objective | <the question the test answers, in business terms> |
| Window | <start and end with time zone, blackout periods> |
| Knowledge level and starting position | <for example partial knowledge, external> |
| Source addresses and identities | <where testing comes from and which test accounts are used, by name> |
| Rate limits | <requests per second, concurrent connections, scanner intensity setting> |
| Method references | <standard and version for each id used, confirmed at use time> |
| Provider policy check | <provider, page, date read, result> |
| Contacts | <emergency contact, SOC deconfliction contact, test lead> |
| Global stop conditions | <instability, real sensitive data, signs of prior compromise, doubt about scope> |

## Deconfliction agreement

- SOC contact and hours covered: <name, role, hours>
- How a responder verifies an alert is the test: <verification phrase or ticket reference>
- Escalation path if the contact cannot be reached: <path>
- Start, pause and end notices each day go to: <contact>

Real incident handling is never suspended because a test is running.

## Test case table

One row per test case. A case without a safe outcome and a stop condition is not ready to run.

| test_case_id | objective | technique_class | roe_technique | target | precondition | method | expected_safe_outcome | stop_condition | evidence_to_capture | approval |
|---|---|---|---|---|---|---|---|---|---|---|
| <TC-EXT-001> | <what this case shows> | <class with ATT&CK id, and WSTG id or CWE where one applies> | <exact token from `permitted_techniques`, for example `port-scan`> | <exact target from the target list> | <what must be true first> | <approach and tool class; no payloads> | <what success looks like without harm> | <when to halt this case> | <request and response, configuration read, log entry, each redacted> | <Level 2, covered by which clause of the rules of engagement> |

## Scope check record

Each test case target, time and `roe_technique` token was checked against the signed `rules-of-engagement.json` (`status` is `signed`) with `scope_guard.py check`. A draft file answers OUT OF SCOPE for every target.

| test_case_id | command | exit_code | result |
|---|---|---|---|
| <id> | <`scope_guard.py check rules-of-engagement.json --target ... --at ... --technique <roe_technique>`> | <0, 1 or 2> | <in scope, or out of scope and the case is held> |

## Coverage section

- Catalog areas chosen: <areas>
- Areas left out and why: <not applicable, out of scope, no time, blocked by a prohibition>

## Cleanup expectations

| Artifact class | How it is identified | Who removes it | How removal is verified |
|---|---|---|---|
| <test accounts, files, rules, tokens, resources> | <naming or tag convention> | <role> | <configuration read or owner confirmation> |

## Execution log format

Append-only, one entry per action, written as the action happens.

| seq | time_utc | end_time_utc | operator | source_address | identity | test_case_id | target | technique | scope_check | command_or_action | exit_code | result | evidence_ref | artifact_created | deviation |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <n> | <start, ISO 8601 UTC> | <end, ISO 8601 UTC> | <who or which agent> | <address> | <test account or role, by name> | <id> | <exact target> | <the `roe_technique` token checked> | <result and exit code of the scope check> | <command or action, secret values replaced by location and type> | <exit code, or n/a for a manual action> | <one line> | <evidence file> | <anything left on the target, or empty> | <empty, or what differed and who was told> |

A stop is its own entry: the stop condition met, the time the emergency contact was notified, who was reached and the instruction received. Testing resumes only after an entry that records written permission to resume.

## Approval of this plan

```
Approved: ______________________________

Name:   <the same authority that signs the rules of engagement>
Role:   <role>
Date:   ______________
```
