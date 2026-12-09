---
description: "Assess cloud and hybrid network security: segmentation, exposure, rule review, DNS, TLS, remote access and egress control"
agent: cloud-cybersecurity-engineer
---

# Assess network security

## Inputs

- The network design, zone model and the question to answer (what is reachable from the internet, between zones, or into a compliance scope).
- Rule exports (security groups, network ACLs, firewall policies, routes, private endpoints, peering and transit), or the exact targets and the read-only identity for live reads.
- Hybrid links, remote access paths, DNS zones and public endpoints.
- Whether any active check (host discovery, port scan, TLS scan) is wanted, and the rules of engagement that would cover it.

## Workflow

1. Level 0. Apply network-security-assessment to build the zone and flow model from the supplied material, marking each element observed or inferred.
2. Level 1. Read rules, routes and logging settings for the named targets with the provided read-only identity. Build the exposure inventory: public addresses, names, listeners and the path that reaches each.
3. Level 0. Review rules for issue classes (any-source administrative access, over-broad ranges, unused rules, missing egress control, shadowed rules) and state effective reachability, not the rule in isolation.
4. Level 0. Review DNS, TLS configuration and certificate lifecycle, remote access, web application firewall and DDoS readiness, and flow, firewall and DNS logging coverage.
5. Level 0. List the active tests that would raise an evidence level from `configuration` to `tested`, each marked as needing rules of engagement.
6. Level 2, only when requested. Use security-engagement-scoping-and-authorization to confirm signed rules of engagement cover the target, time and technique, then plan the active checks with penetration-testing-methodology and run each only after the skill's `scope_guard.py check` returns in scope.
7. Level 1. Apply security-findings-and-reporting to write findings (category `network`), validate the register and draft one REMEDIATION-REQUEST per owner.

## Where this stops for authorization

Configuration review is passive. Host discovery, port scanning and TLS scanning of a live endpoint are active tests: without signed rules of engagement that list the target, window and technique, step 6 is not run and the status for that part is `BLOCKED_ON_HUMAN_DECISION`. Denial-of-service and stress testing are refused under any approval; DDoS readiness is reviewed from configuration and documents only. No firewall rule, route or log setting is changed.

## Expected output

The zone and flow model, the exposure inventory, the rule review table, the logging coverage table, findings in the contract's finding format, the list of active tests not run and why, REMEDIATION-REQUEST drafts, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
