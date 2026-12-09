# Test plan and execution log format

Two documents: the plan, approved before testing, and the log, written during it. Keep both in the approved workspace. Neither contains a secret value, a credential or unredacted personal data.

## Test plan

### Header

| Field | Content |
|---|---|
| Engagement id | The id used in ENGAGEMENT-SCOPE |
| Authorization reference | Document name, signer, role, date signed |
| Test type | External, internal, cloud configuration and identity, web application, API, container and Kubernetes, assumed breach, purple team, red team |
| Objective | The question the test answers, in business terms |
| Window | Start and end with time zone, blackout periods |
| Knowledge level and starting position | For example partial knowledge, external; or assumed breach from a named test identity |
| Source addresses and identities | Where testing comes from and which test accounts are used |
| Rate limits | Requests per second, concurrent connections, scanner intensity setting |
| Method references | Standard and version for each id used (WSTG version, ATT&CK version) |
| Provider policy check | Provider, page, date read, result |
| Contacts | Emergency contact, SOC deconfliction contact, test lead |
| Global stop conditions | Instability, real sensitive data, signs of prior compromise, doubt about scope |

### Test case table

One row per test case. A case that cannot be given a safe outcome and a stop condition is not ready to run.

| Field | Meaning |
|---|---|
| `test_case_id` | Stable id, for example `TC-EXT-004`. Used in the log, the evidence names and the findings |
| `objective` | What this case shows, tied to the engagement objective |
| `technique_class` | Plain description of the class of technique, with the ATT&CK technique id, and a WSTG id or CWE where one applies |
| `roe_technique` | Exact token from `permitted_techniques` in the rules of engagement, passed to `scope_guard.py check --technique`. The vocabulary is defined by security-engagement-scoping-and-authorization |
| `target` | Exact host, URL, API operation, cloud resource or identity. Must appear in the target list |
| `precondition` | What must be true first: an earlier case passed, a test account exists, the SOC was told |
| `method` | The approach and the tool class, at the level a peer could repeat it. No payloads |
| `expected_safe_outcome` | What success looks like without harm, for example "a read of the marker object succeeds" |
| `stop_condition` | When to halt this case: first proof obtained, error rate rises, unexpected data appears |
| `evidence_to_capture` | Request and response pair, screenshot, configuration read, log entry, each redacted |
| `approval` | Level 2, covered by which clause of the rules of engagement |

### Example rows

| test_case_id | objective | technique_class | roe_technique | target | precondition | method | expected_safe_outcome | stop_condition | evidence_to_capture | approval |
|---|---|---|---|---|---|---|---|---|---|---|
| TC-EXT-001 | Confirm which services answer from the internet | Service discovery, T1046 | `port-scan` | 203.0.113.0/28 | SOC informed, window open | Network mapper at the agreed rate, service detection only | List of open ports matches or differs from the declared inventory | Packet loss or latency rises on the monitor the client watches | Scan output with timestamps and rate setting | Level 2, rules of engagement section 7, `port-scan` |
| TC-WEB-012 | Show whether one user can read another user's record | Object-level authorization check, WSTG-ATHZ-04, CWE-639 | `api-testing` | `GET /api/orders/{id}` on app.example.com | Two test accounts A and B, each with one seeded order | Intercepting proxy; account A requests the identifier of account B's seeded order | Account A is refused account B's seeded order, or the response shows it | First successful cross-account read of seeded data | Request and response for both accounts, identifiers of seeded records only | Level 2, rules of engagement section 7, `api-testing` |
| TC-CLD-007 | Show whether the test role can assume a more privileged role | Role trust and permission analysis, T1078.004, T1548 | `privilege-escalation` | Role `app-deploy` in account 000000000000 | Read-only policy export reviewed | Provider command line with the issued test identity; one assume-role call, then one caller-identity read | The assume-role call is denied, or returns a session whose identity is then read back | First successful identity read-back; no further call with that session | The policy documents, the call result and the caller-identity output, session values removed | Level 2, rules of engagement section 7, `privilege-escalation` |

### Coverage section

List the catalog areas chosen, the areas left out and why (not applicable, out of scope, no time, blocked by a prohibition). This becomes the coverage statement in the report.

## Execution log

Append-only, one entry per action, written as the action happens. Corrections are new entries that point to the entry they correct.

| Field | Meaning |
|---|---|
| `seq` | Running number |
| `time_utc` | Start of the action, ISO 8601 timestamp in UTC |
| `end_time_utc` | End of the action, ISO 8601 timestamp in UTC |
| `operator` | Who or which agent acted |
| `source_address` | Address the action came from |
| `identity` | Test account or role used, by name, never the credential |
| `test_case_id` | The planned case this belongs to |
| `target` | Exact target |
| `technique` | The `roe_technique` token passed to `scope_guard.py check --technique` for this action |
| `scope_check` | Result of the scope check for this target, time and technique: the `RESULT` line and the exit code of `scope_guard.py check` |
| `command_or_action` | The command line or the manual action, with secret values replaced by their location and type |
| `exit_code` | Exit code of the command; `n/a` for a manual action |
| `result` | What happened, in one line |
| `evidence_ref` | File name in the evidence set |
| `artifact_created` | Anything left on the target: account, file, rule, token, resource, with its identifier |
| `deviation` | Empty, or what differed from the plan and who was told |

### Deviation and stop entries

A stop is logged as its own entry with the stop condition met, the time the emergency contact was notified, who was reached, and the instruction received. Testing resumes only after an entry recording written permission to resume.

### Closing entries

- Time testing ended and the last action taken.
- Cleanup performed, by artifact, with verification (see the cleanup checklist).
- Hash of the final log file, recorded in the EVIDENCE-MANIFEST.

## Draft attestation letter outline

For a named human to review, correct and sign. Leave the signature block empty.

1. Parties: who commissioned the test and who performed it.
2. Scope statement: targets and exclusions, copied from ENGAGEMENT-SCOPE.
3. Dates of testing and of any retest.
4. Method: test type, standards followed with versions, knowledge level.
5. Summary of results: count of findings by severity at the end of testing and after retest. No finding detail.
6. Limitations: what was not tested, constraints that reduced depth, and that the result describes a point in time.
7. Statement that the letter is not a certification and gives no assurance beyond the scope and dates stated.
8. Signature block: name, role, organization, date. Empty.
