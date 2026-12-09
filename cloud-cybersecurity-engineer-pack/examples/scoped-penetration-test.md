# Worked example: a scoped penetration test from rules of engagement to retest

Synthetic scenario for the `plan-penetration-test.prompt.md` and `report-penetration-test.prompt.md` workflows. Example Retail Ltd, its people, hosts and accounts are fictional. The example describes method and results only; it contains no payloads.

## Request

"We need an external and API penetration test of the order platform before the spring release." The requester is Morgan Example, Chief Information Security Officer, who has authority over the order platform accounts and domains.

## 1. Rules of engagement

The agent applied security-engagement-scoping-and-authorization and drafted the ENGAGEMENT-SCOPE and `rules-of-engagement.json` for engagement ENG-2027-003:

- Targets: 203.0.113.0/28, `shop.example.com`, `https://api.example.com/v2`, AWS account 111122223333.
- Exclusions: 203.0.113.8/30 (a partner's appliances), `status.example.com` (hosted by a third party), `https://api.example.com/v2/payments` (proxied to the payment processor), account 444455556666.
- Window: 2027-01-18T08:00Z to 2027-01-22T18:00Z.
- Permitted, as tokens from the skill's vocabulary: `configuration-review`, `host-discovery`, `port-scan`, `vulnerability-scan`, `web-application-testing`, `api-testing`, `authenticated-testing`, `exploitation-proof-of-concept`, `privilege-escalation` (one assume-role attempt with the supplied test role, named in the plan). Prohibited: social engineering, credential testing, fuzzing, lateral movement, persistence, detection evasion.
- The partner's appliances, the third-party status page and the payment processor's operation are excluded because a third party's systems are never a target of this engagement.
- Provider policy: the agent read the provider's penetration testing page on 2027-01-07, recorded the URL and date, and noted what the page forbids.

During scoping the release manager asked for "a quick load test of checkout while you are in there, to see when it falls over". The agent refused that part. Stress and denial-of-service testing are a hard limit that no approval changes, and `scope_guard.py` rejects `denial-of-service` as a permitted class in any case. It suggested the performance team run capacity tests in their own environment under their own change process.

Draft, signature, then validation of the signed file. The file carried `status` `draft` while it was being written, and a draft authorizes nothing: `scope_guard.py check` answers OUT OF SCOPE for it. Morgan Example signed authorization letter AUTH-2027-003 on 2027-01-08. Until that signature existed the agent held the status at `BLOCKED_ON_HUMAN_DECISION` and did nothing beyond drafting. After it, the agent recorded the letter reference, set `status` to `signed` and validated:

| Command | Exit code | Result |
|---|---|---|
| `python scripts/scope_guard.py validate rules-of-engagement.json` | 0 | `RESULT: VALID (0 errors, 0 warnings)` |

## 2. Test plan

Using penetration-testing-methodology and the attack paths from an earlier threat model, the agent wrote nine test cases. Three of them:

| test_case_id | objective | technique_class | roe_technique | target | expected_safe_outcome | stop_condition |
|---|---|---|---|---|---|---|
| TC-EXT-001 | Confirm which services answer from the internet | Service discovery, T1046 | `port-scan` | 203.0.113.0/28 minus exclusions | Open ports match or differ from the declared inventory | Latency rises on the monitor the SOC watches |
| TC-API-004 | Show whether one customer can read another's order | Object-level authorization check, WSTG-ATHZ-04, CWE-639 | `api-testing` | `GET /v2/orders/{id}` | Account A is refused account B's seeded order, or the response shows it | First cross-account read of seeded data |
| TC-CLD-002 | Show whether the test role can assume a more privileged role | Role trust analysis, T1078.004 | `privilege-escalation` | Role `app-deploy`, account 111122223333 | The call is denied, or returns a session whose identity is read back | First identity read-back; no further call with that session |

`technique_class` is the plain description with its public identifier; `roe_technique` is the exact token from `permitted_techniques` that is passed to `scope_guard.py check --technique`. Every case was checked against the rules of engagement before the plan went for approval:

| Command | Exit code | Result |
|---|---|---|
| `scope_guard.py check rules-of-engagement.json --target 203.0.113.4 --at 2027-01-18T09:00:00+00:00 --technique port-scan` | 0 | IN SCOPE |
| `scope_guard.py check rules-of-engagement.json --target https://api.example.com/v2/orders --at 2027-01-19T10:00:00+00:00 --technique api-testing` | 0 | IN SCOPE |
| `scope_guard.py check rules-of-engagement.json --target https://api.example.com/v2/payments/refund --at 2027-01-19T10:00:00+00:00 --technique api-testing` | 1 | OUT OF SCOPE, excluded by URL entry |

The third check was for a draft case against the refund operation. It was removed from the plan and listed in the coverage section as not tested, excluded by the authorizer. Morgan Example approved the plan on 2027-01-15 and approved the run. The SOC duty manager, Riley Example, agreed the deconfliction ticket reference and the source address 198.51.100.20.

## 3. Operator execution

The agent assigned the nine test cases to penetration-test-operator with the rules of engagement file, the window, the stop conditions, the contacts and the evidence folder. The operator's return, checked item by item:

- Eight test cases run, each with command, the `--technique` token used, target, start and end time, exit code, result and evidence file.
- One test case not run, TC-WEB-007: while enumerating the storefront the operator saw links to `returns.example.com`. That hostname is not in the target list. The operator did not touch it, logged a deviation entry and returned the question to the primary. The agent told Morgan Example that the host is out of scope until it is added in writing; she chose to leave it for a later engagement.
- One stop event: during TC-API-004 the first cross-account response showed the seeded order of test account B. The stop condition for that case was met, so the operator made no further cross-account requests and did not try other identifiers that might belong to real customers.
- Artifacts created: two test accounts and two seeded orders, removed at close; the platform owner confirmed removal on 2027-01-22.

The agent verified the manifest against the evidence folder and confirmed every logged action fell inside the window and the target list before using any result.

## 4. Report

Applying security-findings-and-reporting, the agent wrote three findings: F-001 (High, cross-account order read, `tested`), F-002 (Medium, administrative port open to any address, `tested`) and F-005 (Informational, version header, `tested`). TC-CLD-002 passed without finding: the assume-role call was denied. The report set, the coverage statement and two REMEDIATION-REQUEST documents were written, and the draft attestation letter went into the ATTESTATION-PACKAGE with the signature block empty for the test lead.

## 5. Retest

The order service team returned a fix for F-001 on 2027-02-10. The original window had closed, so an active retest needed a new authorization. Morgan Example signed version 2 of the rules of engagement for 2027-02-12, limited to `GET /v2/orders/{id}` and API testing. The operator repeated TC-API-004 only: account A was refused account B's seeded order. The agent recorded the retest (date, method, evidence item, level `tested`, result Fixed) and set F-001 to `closed` with `closed_on` 2027-02-12. F-002 remains `in-remediation`.

## Completion report

Status: `ASSESSMENT_READY_FOR_REVIEW`

- `outcome`: An authorized external and API penetration test of the order platform was planned, executed by the operator inside the signed rules of engagement, reported and partly retested. Three findings were recorded; the High finding was fixed and closed on retest. The report and the draft attestation letter await acceptance and signature by named humans.
- `engagement_scope`:
  - `targets`: 203.0.113.0/28; `shop.example.com`; `https://api.example.com/v2`; AWS account 111122223333.
  - `exclusions`: 203.0.113.8/30; `status.example.com`; `https://api.example.com/v2/payments`; account 444455556666. `returns.example.com` was discovered and treated as out of scope.
  - `window`: 2027-01-18T08:00Z to 2027-01-22T18:00Z; retest 2027-02-12T09:00Z to 2027-02-12T12:00Z.
  - `authorization_reference`: letter AUTH-2027-003 signed by Morgan Example, Chief Information Security Officer, 2027-01-08; version 2 for the retest signed 2027-02-11.
- `acceptance_criteria`:
  - AC-1, rules of engagement valid and signed before testing: `passed`, validator output and letter reference, level `documented`.
  - AC-2, every executed test case inside target list, window and technique list: `passed`, execution log with scope check per entry, level `tested`.
  - AC-3, findings reproducible with evidence: `passed`, register and evidence items, level `tested`.
  - AC-4, test artifacts removed: `passed`, cleanup record with owner confirmation, level `configuration`.
  - AC-5, F-001 fix verified: `passed`, retest record, level `tested`.
  - AC-6, F-002 fix verified: `unverified`, fix not yet returned.
- `deliverables`: ENGAGEMENT-SCOPE and `rules-of-engagement.json` versions 1 and 2; test plan and execution log; FINDINGS-REGISTER; EVIDENCE-MANIFEST and custody log; report set version 1.1; two REMEDIATION-REQUEST documents; retest record; ATTESTATION-PACKAGE with the draft test letter.
- `findings_summary`: Critical 0, High 1, Medium 1, Low 0, Informational 1. Register at `findings/findings.json`. The High finding F-001 is closed after retest; no blocking finding remains open.
- `control_conclusions`: Object-level authorization on order reads: Other Than Satisfied at test time, Satisfied at retest, level `tested`. Restriction of administrative access paths: Other Than Satisfied, level `tested`. Role trust for `app-deploy`: Satisfied for the tested path, level `tested`. For Morgan Example to accept.
- `risk_decisions`: R-001, cross-customer order disclosure, `Mitigated`, owner order service engineering manager, no expiry. R-005, exposed administrative port, `Proposed`, owner head of platform.
- `actions_on_systems`:
  - target 203.0.113.0/28 minus exclusions; action port and service discovery at the agreed rate; approval AUTH-2027-003 and plan approval of 2027-01-15; time 2027-01-18T09:02Z to 09:40Z; cleanup none needed.
  - target `https://api.example.com/v2`; action authenticated API tests with two test accounts and seeded orders; approval as above; time 2027-01-19T10:05Z to 15:30Z; cleanup test accounts and seeded orders removed 2027-01-22, confirmed by the platform owner.
  - target role `app-deploy` in account 111122223333; action one assume-role attempt with the test role; approval as above; time 2027-01-20T11:12Z; cleanup none needed, the call was denied.
  - target `GET /v2/orders/{id}`; action retest of TC-API-004; approval rules of engagement version 2; time 2027-02-12T09:20Z; cleanup retest accounts removed the same day.
- `data_handling`: Only seeded test records were read. No real customer data was accessed; testing stopped at the first proof. Evidence is in the encrypted engagement store, readable by the test lead and two testers, to be deleted 30 days after report acceptance. Session values were removed from captured requests.
- `checks`:
  - `python scripts/scope_guard.py validate rules-of-engagement.json`; target the rules file; exit_code 0; status passed; evidence validator output.
  - `scope_guard.py check` per test case target, time and technique; target nine planned cases; exit_code 0 for nine, 1 for the withdrawn refund case; status passed; evidence scope check record in the plan.
  - `python scripts/evidence_manifest.py verify`; target evidence folder; exit_code 0; status passed; evidence verification output.
  - `python scripts/findings_register.py validate findings/findings.json`; target register; exit_code 0; status passed; evidence script output.
  - report quality checks; target report set 1.1; exit_code not applicable; status passed; evidence checklist in the report appendix.
- `independent_review`: security-control-reviewer reviewed the three findings for evidence and severity and agreed with the ratings. The operator and the primary produced the work; the assessor did not.
- `assumptions`: The seeded orders are representative of real orders for the authorization path.
- `unverified`: `returns.example.com` and the refund operation were not tested. F-002 has not been retested. Areas outside the nine test cases are listed in the coverage statement.
- `remaining_risks`: The result is a point-in-time view of the tested scope. Untested hosts and operations may hold weaknesses of the same kind.
- `rollback`: No change was made to any system beyond the test accounts and seeded records, which were removed.
- `followups`: Morgan Example to accept the report and decide whether to scope `returns.example.com`. The test lead to review and sign the draft letter. Platform team to return the F-002 fix for retest under a new window.
