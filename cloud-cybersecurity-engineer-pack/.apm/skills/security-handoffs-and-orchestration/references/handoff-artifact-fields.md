# Handoff artifact field reference

Eight named artifacts carry work across agent and team boundaries. The skill that owns each artifact defines it fully; this file is the short reference a sender or receiver needs to check that a handoff is complete. Use the names exactly.

| Artifact | File | Owning skill | Check |
|---|---|---|---|
| ENGAGEMENT-SCOPE | Scope document and `rules-of-engagement.json` | security-engagement-scoping-and-authorization | `scope_guard.py` |
| FINDINGS-REGISTER | `findings.json` | security-findings-and-reporting | `findings_register.py` |
| CONTROL-MAP | `control-map.json` | control-framework-mapping | `control_coverage.py` |
| RISK-REGISTER | `risk-register.json` | security-risk-assessment-and-treatment | `risk_score.py` |
| EVIDENCE-MANIFEST | `evidence-manifest.json` | audit-evidence-and-attestation | `evidence_manifest.py` |
| REMEDIATION-REQUEST | One document per owner | security-findings-and-reporting | Review against the checklist below |
| ATTESTATION-PACKAGE | Draft document, scope statement, evidence index, unsigned signature block | audit-evidence-and-attestation | Human review |
| INCIDENT-RECORD | Incident record document | incident-response-and-forensics | Human review |

Each script checks a document's form. None proves that a control operates, that an authorization is genuine or that a system is secure. If the owning skill is not installed, use the fields here and say the script check was not run.

## ENGAGEMENT-SCOPE

| Field | Content |
|---|---|
| `engagement_id` | Stable identifier |
| `engagement_type` | Free text such as `assessment`, `penetration-test` or `audit-preparation`. Only the exact token `red-team` marks a red-team exercise, and only then can the rules of engagement name detection evasion or persistence |
| `status`, `version`, `authorization_reference` | `draft` or `signed`; the document version; the reference to the signed authorization. A `draft` authorizes nothing |
| `authorizer` | Named person, role, and reference to the signed statement of authority |
| `targets` | Networks, hostnames, URLs, cloud accounts, each listed exactly |
| `exclusions` | The same categories, always present even when empty |
| `window` | Start, end and time zone |
| `permitted_techniques` and `prohibited_techniques` | Technique tokens from the owning skill's vocabulary, spelled exactly |
| `data_handling` | Classification, storage, retention, rule for sensitive data encountered |
| `emergency_contacts` | Name, role, channel |
| `stop_conditions` | Conditions that halt work at once |
| `provider_policy_confirmation` | Per provider: the policy checked, date, and that it permits the activity |

Receiver's check: the scope has status `signed` by someone with authority over every target, the window is current, and the work requested fits inside it.

## FINDINGS-REGISTER

Each finding carries:

| Field | Content |
|---|---|
| `id` | Stable, unique |
| `severity` | `Critical`, `High`, `Medium`, `Low`, `Informational` |
| `title` | Short and specific |
| `asset` | What is affected |
| `location` | Where, precisely: resource, file and line, endpoint, setting |
| `category` | `identity`, `network`, `infrastructure`, `application`, `data`, `supply-chain`, `detection`, `response`, `governance`, `ai` |
| `evidence` | What shows it, with a reference to the evidence file |
| `evidence_level` | `stated`, `documented`, `static`, `configuration`, `tested`, `observed-over-time` |
| `impact` | What could happen and to what |
| `likelihood` | With the reasoning |
| `control_references` | Framework or internal control ids |
| `recommendation` | The end state to reach |
| `owner` | Who must act |
| `blocking` | Whether it blocks readiness |

A CVSS score, when present, carries its version and vector and does not replace the environmental judgment. No secret value or unredacted personal data appears in any field.

## CONTROL-MAP

Per control: `control_id`, `obligation`, `framework_refs`, `implementation`, `evidence_refs`, `evidence_level`, `conclusion` (`Satisfied`, `Other Than Satisfied`, `Not Assessed`, `Not Applicable` with `reason`), `owner`, and where relevant `responsibility`, `inherited_from`, `gap`, `remediation`. The map header names each framework with its version, source and the date checked.

Receiver's check: every `Satisfied` has evidence and a level; every inherited control names what it relies on; no conclusion is presented as a certification.

## RISK-REGISTER

Per risk: `id`, `asset`, `threat_event`, `vulnerability` or `condition`, `likelihood`, `impact`, `existing_controls`, `treatment` (`mitigate`, `accept`, `transfer`, `avoid`), `owner`, and for an acceptance `approver` and `expiry`. A risk decision is reported as `Proposed`, `Accepted`, `Mitigated`, `Transferred` or `Avoided`.

Receiver's check: no acceptance without a named approver and an expiry; the pack proposes treatment and never accepts risk.

## EVIDENCE-MANIFEST

Header: `schema`, `collector`, `source`, `collected_at`, `file_count`, `total_bytes`, `skipped_links`. Per file: `path` (relative), `size_bytes`, `sha256`, `modified_utc`, `collector`, `source`.

Receiver's check: run the verify command against the delivered folder before relying on anything in it, and record the result.

## REMEDIATION-REQUEST

security-findings-and-reporting owns this artifact and defines its format, its example, the retest rules and the closure rules. This file does not repeat them. It is one request per owner, written for an engineer or agent who has not seen the report and must be able to act on it alone.

Sender's and receiver's checklist. The request has every section the owning skill defines, under these names:

- [ ] Header
- [ ] Finding ids
- [ ] Context
- [ ] Required end state
- [ ] Suggested approach
- [ ] Acceptance test
- [ ] Constraints
- [ ] Interim mitigation
- [ ] Deadline
- [ ] If the deadline cannot be met
- [ ] Return

And before it leaves the workspace:

- [ ] The owner controls the thing that must change.
- [ ] The end state can be verified by reading configuration or by an authorized retest.
- [ ] The acceptance test names an evidence level.
- [ ] No secret value appears. A credential to rotate is identified by location and type.
- [ ] The deadline cites the SLA source rather than an invented number.
- [ ] A human approved sending it. Creating a ticket, posting a pull request comment or sending a message is Level 2.

If security-findings-and-reporting is not installed, write each section from its name: the end state as a checkable condition and not as steps, the acceptance test with who verifies and at which evidence level, and the deadline with the SLA it comes from. When the fix returns, verify against the acceptance test, record the result and evidence in the FINDINGS-REGISTER, and close only on evidence. An active retest needs rules of engagement that cover the date and target.

## ATTESTATION-PACKAGE

Parts: cover note (type, recipient, draft status, reviewer and signer by role), scope statement, period, basis with version, method, statements, exceptions, limitations, evidence index with manifest references, and a signature block left empty for the named human.

Receiver's check: every statement maps to indexed evidence; exceptions are present; nothing is signed by the pack; no absolute claim.

## INCIDENT-RECORD

incident-response-and-forensics owns this artifact. Its sections, under the owning skill's names: Header (with `incident_severity`), Summary, Roles, Detection, Scope, Timeline, Decision log, Actions on systems (`target`, `action`, `approval`, `time`, `result`, `cleanup`), Evidence, Notification clock table (columns defined by security-regulatory-obligations), Recovery validation, Open questions, Post-incident review.

Receiver's check: every containment or eradication action shows who approved it; the clock table rows carry a source and check date; no row is marked `sent` or `decided-not-to-notify` unless its owner confirmed it, with name and date.

## General handoff rules

1. Send the artifact by path and name, with its hash where integrity matters.
2. State the artifact's version or date and which engagement it belongs to.
3. Say which check was run on it and the result, or that none was.
4. Never embed credentials. Never include personal data the receiver does not need.
5. The receiver re-runs the check rather than trusting the sender's claim.
