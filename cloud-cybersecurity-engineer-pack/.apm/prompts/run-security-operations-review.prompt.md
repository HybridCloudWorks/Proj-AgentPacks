---
description: "Run or audit the recurring security operations cycle: calendar, access reviews, vulnerability SLAs, expiries, exceptions, vendor reviews and metrics"
agent: cloud-cybersecurity-engineer
---

# Run a security operations review

## Inputs

- The cycle to review (weekly, monthly, quarterly or annual) and its dates.
- The operations calendar, if one exists, with task owners.
- The inputs for the cycle: open findings and vulnerability data, access review populations, key, secret and certificate expiry reports, the exception and risk acceptance registers, alert quality data, backup and logging health, the vendor inventory.
- The frameworks that set required frequencies.
- The read-only identity for any live reads, and where period evidence is stored.

## Workflow

1. Level 0. Apply security-operations-cadence to build or audit the calendar: each task with its frequency, owner, input, output evidence, metric and obligation id. Look up required frequencies per framework at the version confirmed at use time; do not assume them.
2. Level 0 or Level 1. Run the cycle's reviews with the matching skill, each read-only:
   - vulnerability-management-operations for the critical vulnerability and CISA KEV watch, patch and SLA reporting, and expiring exceptions;
   - identity-and-privileged-access-security for access reviews, privileged activity and long-lived credentials;
   - security-monitoring-and-detection-engineering for alert queue health, logging health and detection tuning;
   - third-party-and-vendor-risk for vendor reviews falling due and reassessment triggers.
3. Level 0. Write a review record per task run, with exceptions and decisions, and update the evidence register for the period. Report on-time, late and missed runs as they were; a missed run is not backfilled.
4. Level 0. Review change requests for security impact and state conditions.
5. Level 0. Produce the leadership metrics summary with definitions.
6. Level 1. Apply security-findings-and-reporting to raise findings (category `governance`, or the category of the underlying weakness), run the skill's `findings_register.py summary` with the as-of date for overdue items and expired risk acceptances, and draft REMEDIATION-REQUEST documents.

## Where this stops for authorization

The review reads and records. Removing access, rotating a key or secret, renewing a certificate, changing a detection or a firewall rule, and sending a questionnaire or any message to a vendor are Level 2 and belong to the task owner. A due date moves only through an approved exception; it is never edited to clear an overdue flag. Access review decisions are made by the named reviewers, not by the pack.

## Expected output

The operations calendar, the evidence register and completeness report for the period, review records, change request reviews, the leadership metrics summary, findings and REMEDIATION-REQUEST drafts, the findings status summary, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
