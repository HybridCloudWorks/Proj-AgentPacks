# Drafting plan sections and POA&M entries

Drafts are for the system owner to correct and approve. Mark every page as a draft and never fill a signature or approval field.

## Plan sections to draft

| Section | Content | Common weakness |
|---|---|---|
| System identification | Name, identifier, owner, security officer, authorizing official, operational status | Roles left as team names instead of people |
| Purpose and description | What the system does, for whom | Marketing language instead of function |
| Information types and categorization | Types, impact per objective, overall level, approver | Types missing for logs, backups and support data |
| Boundary and environment | Components, locations, regions, accounts, networks, data flows | Management plane, CI/CD and security tooling left out |
| Interconnections and external services | Each connection, direction, data, protection, agreement, status of the other side | Software-as-a-service tools used by operators omitted |
| Users and privileges | Roles, privilege levels, internal and external | Service identities omitted |
| Control implementation | One statement per control or requirement | Restating the control text |
| Inheritance and responsibility | `inherited`, `shared` or `customer` per control (the RMF's common, hybrid and system-specific), with the providing party | Claiming inheritance for services outside the provider's scope |
| Attachments | Policies, inventory, configuration baselines, incident and contingency plans, rules of behaviour | Out-of-date attachments |

Under the FedRAMP 2026 rules the equivalent documents have different names and required machine-readable forms. Use the names and schemas on the programme site for a FedRAMP package, and this table as a content checklist.

## Implementation statement pattern

Write each statement so an assessor can test it without asking a question first.

- **Responsibility:** `inherited`, `shared` or `customer` (the CONTROL-MAP values; the RMF calls a customer control system-specific), and from whom.
- **Who:** the role that performs or owns the control.
- **What and how:** the mechanism, named concretely (service, setting, process, tool).
- **Frequency or trigger:** continuous, on change, daily, quarterly.
- **Parameters:** the organization-defined values chosen.
- **Evidence:** where the proof lives and what form it takes (export, log query, ticket sample).
- **Status:** implemented, partially implemented, planned, alternative, not applicable (with reason).

Example shape, with invented values:

> AC-2 (shared). The platform identity team manages workforce accounts in the corporate identity provider; cloud console access is federated and no local console users exist. Accounts are created from an approved access request, reviewed quarterly by the system owner and disabled within one business day of a termination record. Evidence: identity provider export of users and group membership, the quarterly review record, a sample of access tickets for the period. Inherited portion: physical and hypervisor account management, per the provider's responsibility matrix for the services in the boundary. Status: implemented.

Rules:

- Describe the present. Anything not yet true is `planned` and gets a POA&M entry.
- One statement, one control. Cross-reference instead of repeating.
- If two teams give different answers about how a control works, record both and raise it; do not pick one.
- Do not paste licensed or lengthy control text. Cite the identifier.

## Inheritance and the customer responsibility matrix

1. Obtain the provider's current matrix for the authorization that covers the services and regions in use. Record its version and date.
2. For every control record `inherited` (the matrix says provider), `customer` or `shared`, as the matrix says.
3. For shared controls, write the customer portion as its own statement with its own evidence.
4. For `inherited` controls, cite the matrix entry. Do not describe how the provider implements it.
5. List every service in the architecture against the provider's authorized service list. A service not on the list contributes no inherited controls and is a finding.
6. Repeat the exercise for each external service provider in the boundary (identity, logging, ticketing, CI/CD, monitoring).
7. Re-check when a new service or region is adopted; inheritance is not permanent.

## POA&M entry fields

These fields serve an RMF or CMMC POA&M. For a FedRAMP package under the 2026 rules, use them as a working list only and produce the accepted-weakness and vulnerability reporting the rules define (POA&M under legacy Rev5).

| Field | Content |
|---|---|
| `id` | Stable identifier, never reused |
| `weakness` | What is wrong, in one or two sentences |
| `source` | Assessment, scan, incident, audit or self-identified, with date |
| `control_reference` | Control or requirement identifier |
| `finding_id` | Link to the FINDINGS-REGISTER entry |
| `asset_scope` | Affected components |
| `risk_rating` | Original rating, and adjusted rating with justification if any |
| `planned_action` | What will be done |
| `milestones` | Dated steps |
| `resources` | People, budget or tooling needed |
| `owner` | A named person |
| `scheduled_completion` | Date, checked against the regime's maximum |
| `status` | Open, in progress, delayed (with reason), completed pending verification, closed |
| `deviation` | Risk adjustment, false positive or operational requirement, with approver |
| `closure_evidence` | What proves the fix, and the retest result |

Rules:

- An entry closes only on evidence that the weakness is gone, at `configuration` level or higher.
- Changing a date needs a recorded reason and the approver's name. Never overwrite the original date.
- A risk acceptance is a decision by the authorizing official or the equivalent named owner, with an expiry. Record it as a risk decision, not as a closed entry.
- Check the regime before deferring anything: CMMC forbids deferring listed requirements and caps closure at 180 days; FedRAMP's 2026 rules replace the classic POA&M with accepted-weakness and vulnerability reporting rules.

## Readiness checklist before an assessor arrives

Tick an item only when the evidence beside it is in hand, and record the evidence level it reaches. An item supported by a statement alone stays open.

| Item | Evidence that supports a tick | Level it should reach |
|---|---|---|
| Roles named and aware: system owner, security officer, authorizing official or agency contact, affirming official where relevant | The appointment or role assignment record for each named person, and their acknowledgement | `documented` |
| Categorization approved and dated | The categorization with information types and the approver's dated approval | `documented` |
| Boundary matches the deployed environment | A current inventory export from each account, subscription or project, compared line by line with the boundary description | `configuration` |
| Every control has responsibility, statement, status and evidence location | The CONTROL-MAP, with no control missing from the selected baseline | `static` |
| Inherited controls cite the current provider matrix; every service is on the provider's authorized list | The provider matrix with its version and date, and the list of services in use from a configuration export | `documented` for the matrix, `configuration` for the service list |
| Policies and procedures are approved, dated and within their review period | Each document's approval record and last review date | `documented` |
| Evidence covers the assessment period, not only the present configuration | Dated records sampled from across the period (tickets, review records, log extracts) | `observed-over-time` |
| Scans are authenticated, current and cover the whole inventory | Scan reports showing authenticated status and date, reconciled to the inventory export | `configuration` |
| Incident response and contingency plans have a test record | The dated exercise or test record with participants, result and follow-up actions | `observed-over-time` |
| POA&M entries (or FedRAMP accepted-weakness entries) have owners, dates and control references; nothing forbidden is deferred | The entry list checked against the regime's deferral rule, with the rule's URL and check date | `documented` |
| Open decisions are listed with the person who must make each | The decision list with a named owner per row | `documented` |
| A version log lists every publication and rule relied on | The log with URL and check date per row | `documented` |
