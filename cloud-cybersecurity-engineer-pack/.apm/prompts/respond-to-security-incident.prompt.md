---
description: "Support a suspected or confirmed cloud security incident: record, evidence preservation, containment options for the human to decide, and notification clocks"
agent: cloud-cybersecurity-engineer
---

# Respond to a security incident

## Inputs

- What was seen, when, by whom, and the first indicator (alert, log entry, report), with times and time zones.
- The affected or suspected accounts, tenants, projects, identities and data stores.
- The incident commander, the owner of each affected system, the counsel contact and who may approve containment. If a role is unfilled, say so and ask.
- The read-only identity available for log and configuration reads, and where evidence may be stored.
- The obligations register, customer contracts and the data types and jurisdictions that may be involved.
- The communication channel the commander names.

## Workflow

1. Level 0. Apply incident-response-and-forensics: confirm roles and decision authority, open the INCIDENT-RECORD, and start the timeline and decision log in UTC with facts and hypotheses kept apart.
2. Level 0. Triage: a security incident, an operational fault, or authorized activity such as a scheduled test. Assign a provisional severity with the facts behind it.
3. Level 1. Protect expiring evidence first. List each relevant log source with its retention, export logs read-only for the named targets, bounded by time and by the entities in scope, and apply audit-evidence-and-attestation to hash every item into the EVIDENCE-MANIFEST and start the custody log.
4. Level 1. Scope the incident outward from the first indicator: identities, credentials, sessions, hosts, data stores and trust relationships, the earliest known activity, and whether access is ongoing. State what the available data cannot show. Use security-monitoring-and-detection-engineering to find which log sources and detections cover the techniques seen and where the gaps are.
5. Level 0. Write the containment option paper. For each option give the effect on the actor, the effect on the business, the evidence it destroys or preserves, how to reverse it and who must approve. Write the evidence preservation plan with read-only steps apart from Level 2 steps.
6. Level 2, only on the commander's or system owner's recorded decision. Carry out an approved containment, eradication or evidence-taking action exactly as approved, and record target, action, approver, time, result and reversal in the INCIDENT-RECORD.
7. Level 0. Apply security-regulatory-obligations early: give it the data types, affected people, jurisdictions and time of awareness, and record the notification clock table in the INCIDENT-RECORD. Each deadline is a computed UTC time with the assumption behind the start time, for counsel to confirm. Never state a deadline from memory.
8. Level 0. Plan eradication and recovery, define the recovery validation checks, and after recovery run the post-incident review.
9. Level 1. Apply security-findings-and-reporting to turn each control gap the incident exposed into a finding (category `response` or `detection`) with an owner, and draft the REMEDIATION-REQUEST documents.

## Where this stops for authorization

Every containment, eradication or evidence-taking action on a system is Level 2 and waits for the incident commander's or system owner's decision: isolating a workload, disabling an identity, revoking sessions, deactivating or rotating keys, taking or deleting a snapshot. The pack presents options and does not choose. Every notification to a regulator, customer, law enforcement, insurer or vendor is a decision of the named owner; the pack drafts facts and sends nothing. Do not execute a suspected malicious file, and do not upload a sample, hash or indicator to an external service without approval. Do not delete or stop a compromised resource to tidy up: preserving evidence comes first.

## Expected output

The INCIDENT-RECORD (summary, roles, severity, timeline, decision log, actions with approvals, EVIDENCE-MANIFEST reference, notification clock table, open questions), the containment, eradication and recovery option papers, the evidence preservation plan, the scope statement, recovery validation results, findings in the contract's finding format, and the completion report with every action listed under `actions_on_systems`. Follow the `cloud-cybersecurity-engineer-contract` instruction.
