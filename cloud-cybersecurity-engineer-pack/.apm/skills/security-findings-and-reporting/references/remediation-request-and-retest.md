# REMEDIATION-REQUEST, retest and closure

## REMEDIATION-REQUEST format

One request per owner. It is written for an engineer or another agent who has not read the report and must be able to act on it alone. It contains no secret values.

| Section | Content |
|---|---|
| Header | Request id, engagement id, date, requesting role, owner (team or role), contact for questions |
| Finding ids | Each finding covered, with title and severity |
| Context | Two or three sentences on what was found and why it matters, plus the asset and location for each finding |
| Required end state | The condition that must be true when done, stated so it can be checked: a configuration value, a permission removed, a version reached, a control in place. Describe the state, not the commands |
| Suggested approach | One practical way to reach the end state, and where the change belongs (the IaC module, the base image, the pipeline, the application code) |
| Acceptance test | How the fix will be verified, by whom, at which evidence level, and what result counts as pass |
| Constraints | What must not be broken or changed: availability windows, dependencies, controls that must stay on, data that must not be touched |
| Interim mitigation | What to do now if the fix needs time, and how that is verified |
| Deadline | Due date per finding, the severity it comes from and the SLA table used. An example table is labelled as an example |
| If the deadline cannot be met | How to request an exception or risk acceptance, who approves, and that it must carry an expiry |
| Return | What the owner sends back: change reference, date applied, environment, evidence of the new state |

### Example (illustrative)

- Request id: RR-2026-014-03. Owner: platform-team.
- Finding ids: F-001 (High), F-007 (Medium).
- Required end state: no bucket in account 000000000000 permits anonymous list or read; the account-level public access block is on; an organization guardrail prevents it being turned off.
- Suggested approach: change the storage module so the public access block is always set, then apply; add the guardrail at the organization level.
- Acceptance test: policy and account setting read with a read-only identity shows the end state (`configuration`); anonymous list request from outside is refused (`tested`, under the retest authorization).
- Constraints: the static website bucket listed in the scope exclusions is served through the content delivery network and must stay reachable that way.
- Deadline: F-001 by 2026-12-21, from High = 30 days in the client's SLA table of 2026-03.
- Return: pull request reference, apply date, and the configuration read.

### Rules

1. Ask for an end state the owner controls. If the cause sits with another team, address that team.
2. Group findings that one change fixes; split findings that different teams fix.
3. Never include a secret. If a credential must be rotated, name its location and type and ask for rotation and for confirmation that the old one is revoked.
4. The request is a document in the workspace until a human approves sending it. Creating a ticket, commenting on a pull request or messaging the owner is Level 2.
5. Drafting the fix itself in the approved workspace is allowed when the user asks. Applying it to a live system or another team's repository is the owner's action.

## Retest rules

1. Retest against the original finding: same asset, same location, same method, at the same or a higher evidence level than the original.
2. Check that the fix addresses the cause, not only the instance shown in the evidence. Sample other instances for a grouped finding.
3. Check that the fix did not open something new next to it, for example a permission moved rather than removed.
4. An active retest is Level 2 and needs rules of engagement that cover the date and the target. A configuration read with a read-only identity the user provided is Level 1.
5. Record for each retest: finding id, date, who retested, method, evidence item, evidence level, and the result.

| Retest result | Meaning | Register status (local tracking status) |
|---|---|---|
| Fixed | The weakness is no longer observable and the cause is addressed | `closed` |
| Partially fixed | Some instances or paths remain | `in-remediation`, with the remainder listed |
| Not fixed | The original observation repeats | `open`, original due date kept |
| Mitigated | A compensating control reduces the risk but the weakness remains | `in-remediation`, or `risk-accepted` once a named human accepts it with an expiry |
| Not retested | No authorization, access or time | `fixed-pending-retest` |

## Closure rules

A finding is closed only by one of these, each with a record:

1. Verified fix: retest result "Fixed", with evidence and level. `closed_on` is the retest date.
2. Risk acceptance: decision by the named risk owner, recorded in the RISK-REGISTER with an expiry. Status `risk-accepted` and `acceptance_expires` set. At expiry the finding reopens unless the decision is renewed with fresh evidence.
3. False positive: the reason and the evidence that disproves the finding. Status `false-positive`.
4. Asset retired: evidence that the asset no longer exists and that the cause is not shared with others.

Not grounds for closure: a closed ticket, a statement that it was fixed, a planned change, a deadline passing, or the finding becoming inconvenient.

## Tracking to closure

- Keep one register per engagement or one programme register with an engagement field. Do not keep parallel copies.
- Each cycle: run `findings_register.py summary` with the as-of date, report counts by severity and status, overdue items by owner, blocking items, and expired risk acceptances.
- Changes to severity, owner or due date are recorded with who changed them, when and why. The original values stay visible.
- A due date moves only through an approved exception. It is not edited to clear an overdue flag.
- Recurrence: a finding that returns after closure is reopened under its original id and counted, since it points at a cause the first fix missed.
- When all findings are closed or accepted, write a short closure note: what was fixed, what was accepted and until when, what was learned.
