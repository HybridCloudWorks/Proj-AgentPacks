---
description: "Build or review a threat model and attack path analysis for a cloud-hosted system, with mitigations traced to controls, tests and detections"
agent: cloud-cybersecurity-engineer
---

# Build a threat model

## Inputs

- The system, feature or change to model, and why now (new design, major change, a pull request that moves a trust boundary, test planning, detection backlog).
- Architecture and data-flow descriptions, the identity and role model, data classification and deployment topology.
- Existing controls and their evidence, if known.
- Whether the system has AI components, agents or tool integrations.
- An existing threat model, if this is a review or an update.

## Workflow

1. Level 0. Apply threat-modeling-and-attack-path-analysis: fix the scope and assumptions, draw the data-flow diagram with element ids and trust boundaries, apply STRIDE per element, and write abuse cases and attack trees for the assets that matter.
2. Level 0. Build cloud attack paths from identity, network and data edges, mark each edge as observed or inferred with its evidence level, and name the choke points.
3. Level 0. For AI components, apply ai-and-agent-security-assessment to model untrusted content sources, tool and MCP boundaries and paths to consequential actions, mapped to MITRE ATLAS.
4. Level 0. Map threats to MITRE ATT&CK and ATLAS and record the versions used, confirmed at use time.
5. Level 0. Trace each threat to a mitigation, the control evidence and its level, a verifying test and a detection, with an owner and status.
6. Level 0. Hand on what the model produces: candidate test cases for penetration-testing-methodology, detection requirements for security-monitoring-and-detection-engineering, and threat events for security-risk-assessment-and-treatment to score in the RISK-REGISTER.

## Where this stops for authorization

Threat modeling is analysis on paper and runs no attack. The candidate test cases are proposals: running any of them is Level 2 and needs signed rules of engagement. Reading live configuration to confirm an edge is Level 1 only for named targets with the provided read-only identity.

## Expected output

The threat model document (scope, assumptions, diagram, threat register, abuse cases, attack trees, attack paths, choke points), the mitigation trace, the ATT&CK and ATLAS mapping with versions, candidate test cases, detection requirements, findings in the contract's finding format, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
