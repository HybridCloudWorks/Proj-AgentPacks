# Obligations register

Text in angle brackets is a fill-in field. The format follows the security-regulatory-obligations skill. This register records what may apply and what each obligation expects; it gives no legal advice. Applicability on a legal question is decided by counsel or a named officer, and stays `undetermined` until they decide. A row without `source_url` and `source_checked` is a draft and is labelled so. Copy or closely paraphrase `trigger` and `deadline` from the source with the article number; never fill them from memory.

| Field | Value |
|---|---|
| Organization or system | <legal entity and system> |
| Register version and date | <version, date> |
| Facts screened | <sector, geography, data types, entity type, contracts, each with its evidence level> |
| Legal decision owner | <name and role> |
| Next review | <date, and the changes that force an earlier review> |

## Register

One row per obligation and legal entity. Do not merge two laws into one row because their deadlines match.

| id | obligation | citation | source_url | source_checked | status_in_force | jurisdiction | binds | screening_basis | applicability | applicability_decided_by | requirement_type | trigger | clock_start | deadline | recipient | content_expected | evidence_expected | owner | legal_decision_owner | related_controls | national_variation | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OBL-001 | <short name> | <instrument, article or section, and any implementing act> | <the issuer's page> | <date the page was read> | <in force, applies from (date), proposed or suspended, as the source states> | <country, state or supranational> | <the legal entity and role> | <which screening answers made it a candidate> | <applies, does not apply or undetermined> | <name or role and date; empty while undetermined> | <security measures, incident reporting, breach notification, disclosure, testing or governance> | <the event that creates the duty, in the source's terms> | <what starts the deadline> | <the period, and any staged reports> | <authority, customer, individual or market> | <what the report or control must contain> | <what shows the duty was met> | <internal person accountable> | <who decides applicability and whether to notify> | <CONTROL-MAP references> | <known differences, or "confirm per jurisdiction"> | <pending amendments, overlaps, assumptions> |

## Applicability summary

- Applies by decision: <ids, with who decided and when>
- Undetermined, and who must decide: <ids>
- Does not apply, by decision of the named owner: <ids, with who decided and when>

## Deadline summary

| Event type | Obligations triggered | Tightest clock | Recipient | Owner |
|---|---|---|---|---|
| <incident, personal data breach, vulnerability, recurring report> | <ids> | <period and trigger, from the source> | <recipient> | <owner> |

Contractual clocks are recorded as carefully as statutory ones; they are often shorter.

## Watch list

| Item | Source | Expected change | Checked on |
|---|---|---|---|
| <proposal or dated change that will alter the register> | <issuer's page> | <what would change> | <date> |

Proposals are not obligations. They stay here until the issuer's site shows them in force.
