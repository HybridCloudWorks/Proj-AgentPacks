---
description: "Answer evidence requests and assemble a hashed evidence package and an unsigned attestation draft for a named human to review and sign"
agent: cloud-cybersecurity-engineer
---

# Prepare an audit evidence package

## Inputs

- The evidence request list from the auditor, assessor or customer, or the controls that need evidence.
- The framework or criteria with version, the scope and the period (or the as-of date for a point-in-time statement).
- The CONTROL-MAP and the control owners.
- The systems of record, and the read-only identity for collection.
- The document to draft, if any: management assertion, penetration test letter, control self-attestation, bridge letter or questionnaire responses.
- The named reviewer and the named signer with their role, and the evidence store with its access and retention rules.

## Workflow

1. Level 0. Apply audit-evidence-and-attestation to write the evidence request list with `request_id`, `framework_reference`, `control_id`, `type`, `period`, `system_of_record`, `owner`, `due` and `status`. Ask the requester when a request is unclear.
2. Level 0. Apply control-framework-mapping to tie each request to a control in the CONTROL-MAP, and soc2-and-iso27001-audit-readiness (or the framework skill in use) for what the auditor expects by way of populations, samples and period coverage.
3. Level 0. Apply security-operations-cadence to locate the period evidence that recurring tasks already produced, and to report on-time, late and missed runs honestly.
4. Level 1. Collect the remaining evidence read-only from the named targets. For bulky collection, apply security-handoffs-and-orchestration to assign security-evidence-collector. Save output in its native format with the command, target and time beside it.
5. Level 0. Apply the five quality tests (relevance, reliability, completeness, timeliness, source independence), state each item's evidence level, and redact on a marked copy without removing what gives the item meaning.
6. Level 1. Build the EVIDENCE-MANIFEST with the skill's `evidence_manifest.py build`, passing the recorded collection time in the required `--collected-at` and writing each build to a new dated manifest file, verify it with `evidence_manifest.py verify`, and record each manifest's own hash in the custody log.
7. Level 0. Draft the ATTESTATION-PACKAGE: cover note, scope statement, period, basis with version, method, statements each traced to indexed evidence, exceptions, limitations, evidence index and the signature block left empty.
8. Level 0. For an independent check of the draft against the evidence, assign security-control-reviewer. Then run the review checklist before handing the draft to the signer.

## Where this stops for authorization

The pack never signs, never types a name on the signature line, never applies a digital signature and never records a document as signed. It makes no absolute claim and does not state that the organization is compliant or certified. It delivers nothing itself: the owner or audit lead sends evidence through the agreed channel, which is Level 2. The auditor decides sampling and sufficiency. Disposing of evidence is Level 2 and needs the approver named in the custody log. If the signer is not identified or lacks authority, stop and say so.

## Expected output

The evidence request list with status and a gap list, the evidence folder with originals and marked redacted copies, the EVIDENCE-MANIFEST and its latest verification result, the custody log, the ATTESTATION-PACKAGE draft with an empty signature block, a note of what was not examined or not verified, and the completion report. A complete package awaiting signature by the named human is `ASSESSMENT_READY_FOR_REVIEW`. Follow the `cloud-cybersecurity-engineer-contract` instruction.
