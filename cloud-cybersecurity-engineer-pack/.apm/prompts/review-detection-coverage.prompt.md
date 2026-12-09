---
description: "Review log source coverage, detection rules, ATT&CK coverage and alert quality, and propose changes for the platform owner to approve"
agent: cloud-cybersecurity-engineer
---

# Review detection coverage

## Inputs

- The clouds, identity provider, SaaS and Kubernetes systems the monitoring should cover.
- The log source inventory with retention and destination, or the read-only identity to read logging configuration.
- Detection rules (as code or exports), their test evidence and the alert history for a stated period.
- The threat model or the techniques that matter most, if known.
- Response runbooks, and the owners of the SIEM, the log pipeline and each detection.

## Workflow

1. Level 0 or Level 1. Apply security-monitoring-and-detection-engineering to build the log source coverage matrix per cloud and layer, with status, retention, integrity and owner. Reading logging configuration for the named targets with the provided read-only identity is Level 1, bounded by a time window.
2. Level 0. Apply threat-modeling-and-attack-path-analysis to choose the techniques that need detection from the system's attack paths, so coverage is judged against what matters and not against the whole matrix.
3. Level 0. Review each detection record: the data it needs, the logic, the test evidence, tuning notes and the linked runbook. Map coverage to MITRE ATT&CK, name the ATT&CK version confirmed at use time, and separate tested detection from logging alone.
4. Level 0. Compute alert quality metrics for the period and recommend tuning or retirement.
5. Level 0. Apply incident-response-and-forensics to check that each high-value detection leads to a runbook with a decision owner, and that logs needed for evidence outlive the time to detect.
6. Level 0. Write proposed rule, log setting and route changes for the platform owner, in portable detection-as-code form where the team uses one.
7. Level 1. Apply security-findings-and-reporting to write a finding per gap (category `detection`) with its evidence level, validate the register and draft the REMEDIATION-REQUEST documents.

## Where this stops for authorization

Reading logs and rules is read-only work. Changing a rule, a log setting, a retention period or an alert route is Level 2 and belongs to the platform owner. Simulating an attack to test a detection is active testing: it needs rules of engagement and SOC deconfliction, and is not run here. A detection that was never exercised is reported at the level of its evidence, not as working.

## Expected output

The log source coverage matrix, reviewed detection records, the ATT&CK coverage statement with honest gaps, alert quality metrics, the proposed changes, findings in the contract's finding format, REMEDIATION-REQUEST drafts, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
