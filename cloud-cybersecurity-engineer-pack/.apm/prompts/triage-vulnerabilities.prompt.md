---
description: "Triage and prioritize scanner output or a newly exploited vulnerability, set due dates from the SLA and prepare remediation and exception requests"
agent: cloud-cybersecurity-engineer
---

# Triage vulnerabilities

## Inputs

- Scanner output for hosts, cloud resources, container images, dependencies or IaC, with tool, version, target and run time; or a specific CVE or advisory.
- The asset inventory with owners, exposure and criticality.
- The remediation SLA table and the exception policy, with their source. Without one, the skill's example table is used and labelled as an example.
- Existing exceptions and risk acceptances.
- Whether a new scan is wanted, and the signed rules of engagement, standing or per engagement, that cover it.

## Workflow

1. Level 0. Apply vulnerability-management-operations to ingest and deduplicate the results and to state coverage: which assets were scanned, partially scanned or missed.
2. Level 0. Prioritize each record with CVSS (version, vector and score), EPSS (value, percentile and date), CISA Known Exploited Vulnerabilities status, an SSVC or equivalent decision, exposure and asset criticality. Retrieve EPSS and KEV data at use time and record the date. A base score never replaces the environmental judgment.
3. Level 0 or Level 1. Confirm the affected component with the matching skill: host-and-workload-hardening for operating systems and images, container-and-kubernetes-security for images and clusters, software-supply-chain-and-pipeline-security for dependencies and reachability. Reads of live configuration are Level 1 for named targets with the provided read-only identity.
4. Level 0. Set a due date per record from the SLA table and name its source. For an actively exploited vulnerability, write the emergency handling steps and interim mitigations for the owner to decide.
5. Level 0. Apply security-risk-assessment-and-treatment to draft exception requests with owner, approver, compensating controls and expiry for a risk decision.
6. Level 1. Apply security-findings-and-reporting to record formal findings for systemic gaps, SLA breaches on exploited vulnerabilities and missing coverage, validate the register, and draft one REMEDIATION-REQUEST per owner.

## Where this stops for authorization

Reading existing scanner results is passive. Launching an authenticated or network vulnerability scan against live systems is active testing: it needs signed rules of engagement, standing or per engagement, that the user supplies, and is not run otherwise. Patching, changing a configuration, isolating a host and installing an agent or scanner are Level 2 and belong to the owner. An exception is drafted, never granted, by the pack. Sending indicators or hashes to an external service is Level 2.

## Expected output

The prioritized vulnerability list with due dates and SLA source, the coverage report, REMEDIATION-REQUEST documents, exception requests ready for a risk decision, the metrics summary with definitions, findings in the contract's finding format, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
