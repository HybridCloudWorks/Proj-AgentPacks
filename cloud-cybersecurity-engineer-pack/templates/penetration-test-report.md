# Penetration test report

Text in angle brackets is a fill-in field. The report set follows the security-findings-and-reporting skill. Never write "secure", "compliant", "certified" or "passed": write what was tested and what was found. No exploit code, payload strings, secret values or unredacted personal data.

| Field | Value |
|---|---|
| Engagement id | <id> |
| Version and date | <version, date> |
| Classification | <classification> |
| Distribution list | <named recipients approved by the human> |
| Status | Draft until accepted by <named human and role> |

## 1. Executive summary

- What was assessed, why, when and under whose authorization: <text>
- The overall picture in three to five sentences: <text>
- Counts by severity, from `findings_register.py summary`: Critical <n>, High <n>, Medium <n>, Low <n>, Informational <n>
- The findings or themes that matter most, as business impact: <text>
- What works well, where evidence supports it: <text>
- Decisions needed from the reader: <resources, risk decisions, deadlines>
- Limits: <what was not assessed; this is a point-in-time view>

## 2. Scope and method

- Targets and explicit exclusions, copied from ENGAGEMENT-SCOPE: <text>
- Window, time zone, source addresses and identities used: <text>
- Authorization reference and provider policy check, with dates: <text>
- Method: <standards followed with their versions confirmed at use time, test type, tools by class, knowledge level>
- Evidence levels used and what each means: `stated`, `documented`, `static`, `configuration`, `tested`, `observed-over-time`
- Severity method, and the SLA table that sets due dates with its source: <text>
- Constraints met during the work: <access not granted, time lost, systems unavailable>
- Deviations from the plan and stop events: <text, or "none">

## 3. Findings

Ordered by severity, then by owner. Each finding in the full format.

### <id>: <title>

| Field | Value |
|---|---|
| `id` | <F-001> |
| `severity` | <Critical, High, Medium, Low or Informational> |
| `title` | <short and specific> |
| `asset` | <what is affected> |
| `location` | <resource, file and line, endpoint or setting> |
| `category` | <identity, network, infrastructure, application, data, supply-chain, detection, response, governance or ai> |
| `evidence` | <what shows it, with the test case id and evidence item; location and type of any secret, never its value> |
| `evidence_level` | <`tested` only where the weakness was exercised> |
| `impact` | <what could happen and to what> |
| `likelihood` | <with the reasoning> |
| `control_references` | <framework or internal control ids> |
| `recommendation` | <the end state to reach> |
| `owner` | <who must act> |
| `blocking` | <true or false> |
| CVSS, if used | <version, vector and score; it does not replace the environmental judgment> |
| Reproduction method | <the method at the level a peer could repeat it; no payloads> |
| Due date | <date and the SLA source> |

Observations and positive results: <separate list>

## 4. Control and risk view

| finding | framework and version | control | conclusion supported | evidence_level |
|---|---|---|---|---|
| <id> | <framework> | <control id> | <Satisfied, Other Than Satisfied, Not Assessed or Not Applicable with reason> | <level> |

- Themes and root causes: <text>
- Risks raised or changed, with RISK-REGISTER references and proposed treatment: <text>
- Existing risk acceptances the findings touch, and whether they have expired: <text>

Conclusions are for a human to accept. They are not a certification.

## 5. Remediation plan

One section per owner; each becomes a REMEDIATION-REQUEST.

| owner | finding ids | required end state | acceptance test | due date and SLA source |
|---|---|---|---|---|
| <team> | <ids> | <checkable condition> | <method, evidence level, pass condition> | <date, source> |

- Sequencing: <fixes that break attack chains first>
- Interim mitigations and how each is verified: <text>
- Retest plan: <which findings need an active retest and what authorization that needs>

## 6. Appendices

- Coverage statement: <test cases run, passed without finding, not run and why>
- Cleanup record: <each artifact created, its cleanup state, owner confirmation, and anything that could not be removed>
- Evidence index: <items by id and hash, referring to the EVIDENCE-MANIFEST>
- Test plan and execution log references: <paths and hashes>
- Tool list with versions and the dates of rule or signature sets: <list>
- Definitions of severity and evidence levels; glossary; change history

## 7. Quality checks before release

Record each as passed, failed or unverified. A check that was not run is unverified.

| check | status | evidence |
|---|---|---|
| Every statement of fact traces to a finding or an evidence item | <status> | <note> |
| Every finding names its evidence level, and the level matches how the evidence was obtained | <status> | <note> |
| `findings_register.py validate` exits 0 on the final register | <status> | <command and exit code> |
| Summary counts equal `findings_register.py summary` output | <status> | <command and exit code> |
| Scope, exclusions, window and authorization are stated | <status> | <note> |
| Negative results and untested areas are stated with reasons | <status> | <note> |
| No secret, credential, token or unredacted personal data, including screenshots and appendices | <status> | <note> |
| No exploit code or payload strings | <status> | <note> |
| No statement that the organization is compliant, certified, secure or has passed an audit | <status> | <note> |
| A second person or the security-control-reviewer specialist reviewed a sample of findings | <status> | <who, or "review was not independent"> |
| Owners had the chance to check the factual accuracy of their findings | <status> | <note> |

## 8. Draft attestation letter

Prepared separately in the ATTESTATION-PACKAGE with the signature block empty for <named human and role>. The pack never signs it. Sending this report to anyone is a Level 2 action that the human approves, with the recipient list.
