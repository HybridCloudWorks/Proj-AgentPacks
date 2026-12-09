---
description: "Turn penetration test results into a findings register, the report set, remediation requests, a retest plan and a draft attestation letter"
agent: cloud-cybersecurity-engineer
---

# Report a penetration test

## Inputs

- The signed ENGAGEMENT-SCOPE and `rules-of-engagement.json`.
- The approved test plan and the execution log.
- The operator's return: each test case run with command, target, start and end time, result and evidence, test cases not run and why, artifacts created with cleanup state, and any stop condition met.
- The evidence folder and its EVIDENCE-MANIFEST.
- The SLA table that sets due dates, with its source, and the owner of each affected asset.
- For a retest: the original findings and the fixes returned by owners.

## Workflow

1. Level 0. Apply security-handoffs-and-orchestration to check the operator's return against the assignment item by item: commands, targets and timestamps present, every action inside the window and target list, cleanup stated. An action outside the rules of engagement is an incident in the engagement: stop and tell the human.
2. Level 1. Apply audit-evidence-and-attestation to verify the EVIDENCE-MANIFEST against the evidence folder and record the result in the custody log.
3. Level 0. Apply penetration-testing-methodology to write the coverage statement (cases run, passed without finding, not run and why) and to confirm the cleanup record, listing anything that could not be removed.
4. Level 1. Apply security-findings-and-reporting to write each finding with its test case id, evidence reference and severity method. Use evidence level `tested` only where the weakness was exercised. Validate the register with the skill's `findings_register.py validate` and take summary counts from `findings_register.py summary`.
5. Level 0. Apply security-risk-assessment-and-treatment to raise or update RISK-REGISTER entries the findings touch, each `Proposed`.
6. Level 0. Assemble the report set: executive summary, scope and method, findings, control and risk view, remediation plan and appendices. Run every report quality check and record each as passed, failed or unverified.
7. Level 0. Write one REMEDIATION-REQUEST per owner and the retest plan, naming which findings need an active retest and the authorization that needs.
8. Level 0. Draft the test attestation letter and place it in the ATTESTATION-PACKAGE with the signature block empty for the named human.

## Where this stops for authorization

Reporting is document work. Sending the report, creating tickets or messaging owners is Level 2 with a recipient list the human approves. An active retest is Level 2 and needs rules of engagement that cover the retest date and target; a configuration read with the provided read-only identity is Level 1. The pack never signs the letter, never writes "secure", "compliant", "certified" or "passed", and includes no exploit code, payload strings or secret values.

## Expected output

The validated FINDINGS-REGISTER, the report set with version, date and distribution list, the coverage statement and cleanup record, REMEDIATION-REQUEST documents, the retest plan or retest records, the draft attestation letter, and the completion report. A complete report awaiting acceptance by a named human is `ASSESSMENT_READY_FOR_REVIEW`. Follow the `cloud-cybersecurity-engineer-contract` instruction.
