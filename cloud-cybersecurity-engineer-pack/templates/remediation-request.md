# REMEDIATION-REQUEST

One request per owner. Written for an engineer or another agent who has not read the report and must be able to act on it alone. Text in angle brackets is a fill-in field. It contains no secret values: a credential to rotate is identified by location and type. The request is a document in the workspace until a human approves sending it; creating a ticket, commenting on a pull request or messaging the owner is Level 2.

## Header

| Field | Value |
|---|---|
| Request id | <for example RR-2027-003-01> |
| Engagement id | <id> |
| Date | <date> |
| Requesting role | <role> |
| Owner | <team or role that controls the thing that must change> |
| Contact for questions | <role and channel> |

## Finding ids

| id | title | severity |
|---|---|---|
| <F-001> | <title> | <severity> |

## Context

<Two or three sentences on what was found and why it matters, plus the asset and location for each finding.>

## Required end state

<The condition that must be true when done, stated so it can be checked: a configuration value, a permission removed, a version reached, a control in place. Describe the state, not the commands.>

## Suggested approach

<Optional. One practical way to reach the end state, and where the change belongs: the IaC module, the base image, the pipeline or the application code.>

## Acceptance test

| Check | Performed by | Evidence level | Result that counts as pass |
|---|---|---|---|
| <how the fix will be verified> | <role> | <configuration, tested or observed-over-time> | <pass condition> |

An active retest needs rules of engagement that cover the retest date and target.

## Constraints

- <what must keep working, what must not change, maintenance windows, controls that must stay on, data that must not be touched>

## Interim mitigation

<What to do now if the fix needs time, and how that is verified.>

## Deadline

| Finding | Severity | Due date | SLA table used and its source |
|---|---|---|---|
| <id> | <severity> | <date> | <table name, version or date; an example table is labelled as an example> |

## If the deadline cannot be met

<How to request an exception or risk acceptance, who approves, and that it must carry an expiry. A due date moves only through an approved exception.>

## Return expected

- Change reference: <pull request, change ticket or commit>
- Date applied and environment: <text>
- Evidence of the new state: <configuration read, test result or record>

## Checklist before it leaves the workspace

- [ ] The owner controls the thing that must change.
- [ ] The end state can be verified by reading configuration or by an authorized retest.
- [ ] The acceptance test names an evidence level.
- [ ] No secret value appears.
- [ ] The deadline cites the SLA source rather than an invented number.
- [ ] A human approved sending it.
