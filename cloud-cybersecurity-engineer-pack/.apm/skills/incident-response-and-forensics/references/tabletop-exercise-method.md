# Tabletop exercise method

A tabletop exercise is a discussion-based test of the incident response plan. People talk through a scenario; nothing is run against a system. Preparing, facilitating notes for and recording the exercise is Level 0 and Level 1 work. An exercise that touches a live system (a test alert fired in production, a credential disabled to see what happens, a restore) is not a tabletop: it is Level 2 and is planned under its owning skill.

## When to run one

- At the interval the incident response plan or the governing framework sets. Confirm the interval in the framework's current text; do not state it from memory.
- After a material change: a new cloud provider or region, a new identity provider, a reorganized on-call rota, a new regulated data type, a new notification obligation.
- After an incident whose review showed that people did not know their role.

## Plan fields

| Field | Content |
|---|---|
| `exercise_id` | Stable id, for example TTX-2026-02 |
| `objectives` | Two to four, each testable: for example "the commander can name who approves isolating a production workload" |
| `plan_version` | The version and date of the incident response plan being exercised |
| `scenario` | A realistic chain for this environment, taken from the threat model or a past incident; no real incident data, no real personal data |
| `participants` | By role: incident commander, system owners, security operations, communications, counsel, executive sponsor, the provider or vendor contact when the plan relies on one |
| `facilitator` and `scribe` | Named; the scribe is not a participant |
| `injects` | The timed facts handed to participants, in order, each with the decision it is meant to force |
| `expected_actions` | For each inject, what the plan says should happen and who should do it |
| `out_of_bounds` | What will not be done: no system is touched, no external party is contacted, no real notification is sent |
| `date_and_duration` | When, and how long |

## Scenario building

1. Start from a path the threat model already holds, or from a pattern checklist in `references/severity-and-decision-matrix.md` (credential or key compromise, ransomware and data extortion, business email compromise, cloud account takeover).
2. Write five to eight injects. Include at least one that removes something the plan assumes: the commander is unreachable, the log needed for scoping was never enabled, the chat channel is suspected of being read by the actor.
3. Include one inject that raises a notification question, so the hand-over of facts to security-regulatory-obligations is exercised. The exercise tests that the question reaches the named decision owner; it does not rehearse a legal answer.
4. Include one inject that needs a containment decision with a business cost, so the decision authority table is exercised.
5. Keep technique detail at the level of ATT&CK technique ids. An exercise needs decisions, not attack instructions.

## Running it

1. State the rules: discussion only, no system is touched, the plan is being tested and the people are not.
2. Hand out one inject at a time. After each, ask: what do you know, what do you decide, who has the authority, where is that written, what evidence would you want first.
3. The scribe records, per inject: the time, who answered, the decision, the plan section relied on, and every moment someone did not know who decides or where something is.
4. Do not correct participants during play. Record the gap and move on.
5. Close with a short debrief while memory is fresh: what worked, what was unclear, what was missing from the plan.

## Record

| Field | Content |
|---|---|
| `exercise_id`, date, duration | From the plan |
| `attendance` | Roles present and roles absent; an absent decision owner is itself a result |
| `objective_results` | Each objective: `met`, `not met` or `not assessed`, with the observation behind it |
| `inject_log` | Per inject: expected action, observed action, time to decision, gap |
| `gaps` | Each gap, with the plan section or control it concerns |
| `actions` | Each with an owner and a date |
| `plan_changes_proposed` | Section, change, reason |

## What happens to the results

- Every gap becomes a finding in the finding format, category `response` or `detection`, with `evidence_level` `observed-over-time` when the record is kept across exercises and `documented` for a single record. Hand them to security-findings-and-reporting.
- The dated record is the evidence that the plan was tested. Give its location to security-operations-cadence for the evidence register, and to audit-evidence-and-attestation when a package needs it.
- A tabletop shows that people know the plan. It does not show that a technical control works: detection, isolation and restore are verified by their own tests under their own skills.
- Proposed plan changes go to the plan's owner. The pack drafts the change; the owner approves it.
