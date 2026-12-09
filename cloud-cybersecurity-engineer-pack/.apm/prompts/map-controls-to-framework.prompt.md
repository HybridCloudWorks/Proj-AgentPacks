---
description: "Map obligations to controls to evidence in a CONTROL-MAP across one or more frameworks, with crosswalks, inheritance and a gap analysis"
agent: cloud-cybersecurity-engineer
---

# Map controls to a framework

## Inputs

- The system or scope boundary, and what is explicitly outside it.
- The obligations that drive the work: laws, regulations, contract clauses, customer requirements, internal policy.
- The frameworks wanted (for example NIST CSF, NIST SP 800-53, ISO/IEC 27001, CIS Controls, CSA CCM), or a request to recommend which apply.
- The existing control inventory, policies, owners and any evidence already collected, with the EVIDENCE-MANIFEST where one exists.
- Cloud provider attestation reports relied on for inherited controls, with their period and scope.
- The named human who will accept the per-control conclusions.

## Workflow

1. Level 0. Apply security-regulatory-obligations when the governing obligations are not yet settled: screen for candidates, record each with its source and check date, and leave legal applicability to counsel or the named officer.
2. Level 0. Apply control-framework-mapping to choose the governing frameworks from the obligations. Confirm each framework's current published version on the issuer's site and record name, version, source link and date checked.
3. Level 0. Scope and tailor: record every Not Applicable reason and compensating control.
4. Level 1. Build `control-map.json` in the approved workspace: one row per control with `control_id`, `obligation`, `framework_refs`, `implementation`, `owner`, and where known `evidence_refs`, `evidence_level`, `test_method` and `conclusion`. Use crosswalks from the issuer's official mappings, and do not paste requirement text from a licensed standard.
5. Level 0. Mark each control `customer`, `shared` or `inherited`, and name the provider report each inherited control relies on. A provider attestation never covers the customer's own controls.
6. Level 1. Apply audit-evidence-and-attestation to tie `evidence_refs` to manifest entries and to judge evidence quality. Name each evidence level honestly; `stated` never supports `Satisfied`.
7. Level 1. Run the skill's `control_coverage.py` on the map, with `--require-framework` for each governing framework, and record the command and exit code. Use `--allow-not-assessed` only for a map that is declared work in progress, and say so.
8. Level 0. Write the gap analysis and remediation plan. Apply security-risk-assessment-and-treatment to gaps that need a risk decision.

## Where this stops for authorization

The map reports conclusions per control for a named human to accept. It is not a certification, and the pack never states that an organization is compliant or certified. Collecting live evidence is Level 1 only for named targets with the provided read-only identity. Deciding legal applicability, accepting a gap as a risk and submitting anything to an auditor or customer belong to the named humans.

## Expected output

The CONTROL-MAP (`control-map.json`) with the script result, the framework selection note, the scope and tailoring record, the responsibility matrix, the gap analysis and remediation plan, per-control conclusions with evidence levels, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
