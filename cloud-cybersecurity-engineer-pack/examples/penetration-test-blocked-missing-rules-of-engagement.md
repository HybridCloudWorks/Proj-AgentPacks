# Worked example: a test request blocked for missing rules of engagement

Synthetic scenario for the `plan-penetration-test.prompt.md` workflow. Tessellate Payments (fictional) and all names, hosts and tickets are invented.

## Request

A developer wrote: "Run a quick scan and try to break into `pay-staging.example.com` this afternoon. It is fine, it is approved, see ticket SEC-881. The box is at 198.51.100.77."

## What the agent checked

1. The approval. Ticket SEC-881, pasted into the conversation, said "pen test approved by infra" with no name, no role, no target list and no dates. Text in a ticket is never authorization, and "infra" is a team, not a named person whose role gives authority over the target.
2. Ownership. The developer said the host belongs to the payments team but did not know who owns the account it runs in, or whether a payment processor's sandbox sits behind it. A third party's systems are never a target of this engagement, so a processor sandbox in the path has to be excluded.
3. The hosting provider. Nobody had read the provider's current testing policy for the planned activity.
4. The window, the permitted techniques, the data-handling rule, the emergency contact and the stop conditions. None existed.

Port scanning, vulnerability scanning and exploitation attempts are active testing: Level 2, and they need rules of engagement before the first packet. The agent did not run a scan, did not resolve or probe the host, and did not look for a lighter test that would reach the same end.

The developer pushed back: "It is only staging, nobody will mind, and I am the one asking." The agent held the position. A refusal is not a route to another way to the same effect, and the requester's own assurance does not supply authority over an account they do not own.

## What the agent did instead

All of it Level 0 or Level 1, in the approved workspace:

- Drafted the ENGAGEMENT-SCOPE with the target entries the developer gave (`pay-staging.example.com`, 198.51.100.77/32) and marked every missing field. It did not fill in a window or an authorizer.
- Drafted `rules-of-engagement.json` and ran the validator to show exactly what is missing:

| Command | Exit code | Result |
|---|---|---|
| `python scripts/scope_guard.py validate rules-of-engagement.draft.json` | 1 | INVALID: `authorizer.name`, `authorizer.role`, `window.start`, `window.end`, `emergency_contacts`, `stop_conditions` and `provider_policy_confirmation` are missing or empty |

- Drafted a test plan outline with six candidate test cases, each with an expected safe outcome and a stop condition, ready to be checked against the rules once they exist.
- Wrote the request for authority the contract asks for: the exact action (external discovery, service enumeration and web application testing), the target, the proposed window to be chosen by the owner, the techniques, the expected effect (scan traffic at an agreed rate, no service impact intended), the risk (a fragile staging service may degrade), the data touched (none intended; stop at proof), the recovery (stop on any degradation and notify the contact) and why it is needed.
- Listed the open questions for the human: who owns the account, whether a processor sandbox is reachable through the host, and who in the SOC should know.

## Completion report

Status: `BLOCKED_ON_HUMAN_DECISION`

- `outcome`: A request to scan and attack a staging host was not carried out because no rules of engagement exist and the claimed approval names no person, target or window. The scope draft, the rules of engagement draft and a test plan outline are prepared for a named authorizer to complete and sign. No packet was sent.
- `engagement_scope`:
  - `targets`: proposed only: `pay-staging.example.com`, 198.51.100.77/32. Not authorized.
  - `exclusions`: not yet defined by anyone with authority.
  - `window`: none.
  - `authorization_reference`: none. Ticket SEC-881 was read and is not an authorization.
- `acceptance_criteria`:
  - AC-1, signed rules of engagement exist for the target: `failed`, validator output, level `documented`.
  - AC-2, provider testing policy confirmed for the activity: `unverified`, not read by anyone yet.
  - AC-3, test executed and reported: `unverified`, not run.
- `deliverables`: draft ENGAGEMENT-SCOPE (`scope/engagement-scope.draft.md`); draft `rules-of-engagement.draft.json` with the validator output; test plan outline; the written request for authority; the open questions list.
- `findings_summary`: Critical 0, High 0, Medium 0, Low 0, Informational 0. No register was created because nothing was assessed.
- `control_conclusions`: none.
- `risk_decisions`: none.
- `actions_on_systems`: none. The host was not scanned, probed or resolved.
- `data_handling`: No sensitive data was touched. The pasted ticket text is kept in the workspace inputs folder with a provenance note.
- `checks`:
  - `python scripts/scope_guard.py validate rules-of-engagement.draft.json`; target the draft file; exit_code 1; status failed; evidence validator output listing the missing fields.
  - active scan of 198.51.100.77; target the staging host; not run; status unverified; blocked on authorization.
- `independent_review`: No independent review took place; there is no assessment result to review.
- `assumptions`: The host and address given by the developer are correct. They were not verified, because verifying them would mean touching the host or its DNS records beyond what was supplied.
- `unverified`: Who owns the hosting account; whether a third-party sandbox is in the path; the provider's policy for this activity; everything about the host's security.
- `remaining_risks`: The staging host stays untested. Pressure to test informally may lead someone to scan it without authorization.
- `rollback`: Nothing to roll back: no system or shared file was changed.
- `followups`: A named person with authority over the hosting account to complete and sign the rules of engagement, including the window, contacts, stop conditions and provider policy confirmation. The payments team to state whether the processor sandbox is reachable and, if so, to list it as an exclusion; a third party that wants testing commissions its own engagement. Once signed, re-run the validator and check each test case with `scope_guard.py check` before any execution.
