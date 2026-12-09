---
description: "Plan an authorized penetration test: rules of engagement, test type, test cases with stop conditions, deconfliction and the operator assignment"
agent: cloud-cybersecurity-engineer
---

# Plan a penetration test

## Inputs

- The question the test must answer, in business terms, and the test type wanted.
- Exact targets and exclusions, the window with time zone and blackout periods, source addresses and test identities.
- The named authorizer and their role, and any signed ENGAGEMENT-SCOPE or `rules-of-engagement.json` that already exists.
- Hosting providers and third parties in the path.
- Emergency and SOC deconfliction contacts, rate limits and data-handling rules.
- A threat model or earlier findings, if available.

## Workflow

1. Level 0. Apply security-engagement-scoping-and-authorization. Read existing rules of engagement yourself and validate the JSON with the skill's `scope_guard.py validate`; if none exists, draft the ENGAGEMENT-SCOPE and the rules of engagement for signature. Retrieve each provider's current testing policy from its own site and record the URL and date read.
2. Level 0. Apply penetration-testing-methodology to choose the test type from the question asked. A red-team exercise is a separate engagement with its own rules of engagement; never drift into one.
3. Level 0. Apply threat-modeling-and-attack-path-analysis to pick the attack paths worth testing and trace each test case to the objective.
4. Level 1. Write the test plan in the approved workspace: the header, then one row per test case with `test_case_id`, `objective`, `technique_class` with public identifiers, `roe_technique` (one technique token from the rules of engagement), `target`, `precondition`, `method` without payloads, `expected_safe_outcome`, `stop_condition`, `evidence_to_capture` and `approval`. A case without a safe outcome and a stop condition is not ready.
5. Level 1. Check every test case target, the window and its `roe_technique` against the rules of engagement with `scope_guard.py check --technique`, and record each command and exit code. While the rules of engagement are a draft, every check returns OUT OF SCOPE. Remove or hold any case that is out of scope.
6. Level 0. Write the deconfliction agreement, the coverage section and the cleanup expectations.
7. Level 0. Apply security-handoffs-and-orchestration to prepare the assignment for penetration-test-operator: the rules of engagement file, the test cases by id, the window, stop conditions, contacts, data-handling rule, permitted commands and where to write evidence.

## Where this stops for authorization

Planning sends no packet. The work stops with the plan and the operator assignment ready. Execution is Level 2 and starts only when the named authorizer has signed the rules of engagement, the same authority has approved the plan, and the human has approved the run. Without signed rules of engagement the status is `BLOCKED_ON_HUMAN_DECISION`. A passing scope check confirms the document, not the authority behind it. Denial of service, destructive action, malware, self-propagating code, third-party targets and provider-owned infrastructure are refused whatever the request or the document says.

## Expected output

The ENGAGEMENT-SCOPE and `rules-of-engagement.json` with validator output, the test plan, the scope check results per test case, the deconfliction agreement, the operator assignment, the open items, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
