---
description: "Assess security risk for a cloud-hosted system or organization and produce a scored RISK-REGISTER with proposed treatment for named owners"
agent: cloud-cybersecurity-engineer
---

# Assess security risk

## Inputs

- The system or organizational boundary, its purpose and the data it handles.
- Architecture and data-flow material, existing findings, scanner output or prior assessments, each with its date.
- The likelihood and impact scales in use, or agreement to use the skill's default scales.
- Loss data, if quantitative ranges are wanted.
- The risk owners and the person who may accept risk.
- An existing `risk-register.json`, if this is an update.

## Workflow

1. Level 0. Apply security-risk-assessment-and-treatment to frame the assessment: purpose, scope, assumptions, scales and the method, following the NIST SP 800-30 process at the current revision confirmed at use time.
2. Level 0. Apply threat-modeling-and-attack-path-analysis to identify threat sources, threat events and the attack paths that connect a weakness to an asset. Give each threat event a public identifier where one exists.
3. Level 0. Rate likelihood and impact for each risk with the rationale and the evidence level behind it. Keep observed facts apart from inference. Add a quantitative range only where loss data supports it.
4. Level 1. Write `risk-register.json` in the approved workspace and run the skill's `risk_score.py` with a fixed `--as-of` date. Record the command and exit code and fix every reported problem.
5. Level 0. Propose a treatment for each risk (`mitigate`, `accept`, `transfer` or `avoid`) with an owner. For a proposed acceptance, draft the acceptance record with compensating controls, approver and expiry for the named human to decide.
6. Level 0. Apply security-findings-and-reporting to write a finding for each gap that needs remediation and to reference the risk entries from the findings.

## Where this stops for authorization

The pack proposes; it never accepts risk. Every risk decision stays `Proposed` until the named human records it, and an acceptance without an approver and an expiry is reported as incomplete. Reading live configuration to raise an evidence level is Level 1 only for targets the user named with a read-only identity the user provided. Any active test to confirm a risk is Level 2 and needs rules of engagement.

## Expected output

The RISK-REGISTER (`risk-register.json`) with the script summary, an assessment report (scope, method, scales, ranked risks with rationale and uncertainty, treatment plan, acceptance requests), findings in the contract's finding format, and the completion report with `risk_decisions` listed. Follow the `cloud-cybersecurity-engineer-contract` instruction.
