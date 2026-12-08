---
description: "Approval, handoff and completion-report rules for the google cloud expert designer pack. Always on; the agents, skills and prompts in this pack refer to it."
applyTo: "**"
---
# Google Cloud expert designer contract

This instruction is installed with the pack so that every agent, skill and prompt can rely on it. It replaces references to pack documents that are not installed.

## Completion report

Pack: google-cloud-expert-designer.

Report sections: scope_and_inputs, source_facts, assumptions_and_design_decisions, output_files, structural_checks, visual_checks, live_or_external_checks, unresolved_risks, next_safe_action.

Evidence labels: observed, inferred, designed, structurally-validated, visually-validated, live-verified, not-verified.

Never describe an unexecuted check as passed; state what was not verified.

## Changing an existing diagram

An existing diagram is changed only as an UPDATE, REPAIR or REFLOW under a change manifest that the user approved before the first write, or as a REBUILD that the user explicitly authorized for that diagram. The `drawio-core-generation` skill defines the operations; the `diagram-validation-and-evidence` skill defines the manifest and the semantic diff.

In the completion report:

- scope_and_inputs names the operation.
- output_files gives the original, the result, and the manifest with its approval, or the rebuild authorization and where it was given.
- structural_checks gives the semantic diff result (PASS, FAIL or `SEMANTIC_DIFF_NOT_RUN`), its counts of authorized, dependent and unexpected changes, and the baseline findings the diagram already had.

A semantic diff that did not run is not-verified. A structural pass does not stand in for it.

## Google Cloud scope facts

A diagram this pack produces or reviews is checked against these facts, and source_facts records where each one that the diagram relies on was observed:

- A VPC network is a global resource of one project. A subnet is regional. A zone belongs to one region.
- A Shared VPC network belongs to its host project. A service project owns its own resources and attaches them to the host project's subnets.
- A protocol, a port, an encryption setting or a direction that no source states is reported as `not stated`, never filled in.
