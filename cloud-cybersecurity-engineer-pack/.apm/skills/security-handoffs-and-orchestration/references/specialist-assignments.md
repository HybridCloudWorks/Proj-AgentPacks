# Specialist assignments

The primary agent may delegate to three specialists. Each sees only what the assignment contains. The primary stays accountable for the result.

## When to delegate

| Specialist | Delegate when | Keep with the primary when |
|---|---|---|
| `security-control-reviewer` | A conclusion needs independence: control design or operating evidence judged against a named framework, or a review of findings or an attestation draft the primary produced | The primary is still gathering facts, or there is nothing yet to judge |
| `security-evidence-collector` | Read-only collection is bulky, spans many accounts or needs a narrower identity than the primary's session | A handful of reads the primary can do and record itself |
| `penetration-test-operator` | Approved test cases under signed rules of engagement need to run with isolated permissions | No rules of engagement exist, the window is closed, or the work is planning and analysis |

Do not delegate to avoid a decision that belongs to the human, and do not delegate the whole engagement to one specialist.

## Fields common to every assignment

| Field | Content |
|---|---|
| `goal` and `current_task` | The engagement's purpose and this specific piece |
| `scope` and `non_goals` | What is in and out for this assignment |
| `targets` and `exclusions` | Exact identifiers |
| `authorization_reference` | ENGAGEMENT-SCOPE id; for tests, the rules of engagement file |
| `identity` | Which identity to use and how it is obtained; never the credential itself |
| `verified_facts` and `assumptions` | Each labelled |
| `files_and_evidence` | Paths in scope, with the manifest where one exists |
| `criteria` | Framework and version, policy, or test-case list |
| `acceptance_criteria` | What a complete return contains |
| `permitted_commands` | Command classes or the exact list |
| `output_location` | Where handoff and evidence files go |
| `prohibited_actions` | Specific to this assignment, in addition to the standing limits |
| `approval_state` | What the human has approved, with scope and time |
| `requested_output` | The return fields below |

Remove secrets and personal data before sending. Send evidence and criteria, not the answer you expect.

## security-control-reviewer

Assignment adds:

- The controls or findings to judge, and the framework and version to judge against.
- The evidence set with its manifest, and the period it should cover.
- The specific questions, for example whether evidence supports operation across the period.

Returns:

- Findings in the finding format.
- A conclusion per control: `Satisfied`, `Other Than Satisfied`, `Not Assessed` or `Not Applicable` with reason, each with the evidence relied on and its evidence level.
- What it could not examine and why.
- A recommendation, risks, limits and the next action.

May not:

- Edit any file, run any command or collect its own evidence.
- Judge work it produced.
- State that an organization is compliant, certified or has passed. Its conclusions are for a human to accept.
- Widen the control set or the scope.

## security-evidence-collector

Assignment adds:

- The collection list: what to read, from which accounts, tenants, projects, clusters or repositories, for which time range.
- The read-only identity and how it is assumed.
- Permitted command classes (list, describe, get, bounded policy and log reads) and permitted local static scanners that are already installed.
- The evidence folder, the manifest name, and data-handling rules.

Returns:

- Each evidence item with the exact command, target, time and result.
- An EVIDENCE-MANIFEST with a SHA-256 per file, collector, time and source.
- Commands skipped and why.
- Gaps caused by missing permissions, with the permission that was missing.
- Risks, limits and the next action.

May not:

- Change any system, setting, identity or log configuration.
- Read secret values or the content of regulated data stores.
- Run anything beyond Level 1 inspection and local static scanners.
- Install tools, upload anything, or retry a denied command with another identity.
- Write outside its own handoff and evidence files.

## penetration-test-operator

Assignment adds:

- The rules of engagement file and confirmation that the human approved this run.
- The test cases to execute, by id, with target, technique class and any rate limit.
- The window with time zone, stop conditions and emergency contacts.
- The data-handling rule for anything sensitive encountered.
- Cleanup expectations for every artifact created.

Returns:

- Each test case run with command, target, start and end time, result and evidence.
- Test cases not run and why.
- Every artifact created (accounts, files, tokens, resources) with its cleanup state.
- Any stop condition met, and when testing stopped.
- An evidence manifest, risks, limits and the next action.

May not:

- Run a test case, target or technique the rules of engagement do not list, or act outside the window.
- Perform denial-of-service or destructive actions, deploy malware or persistence, or evade detection, except as a named red-team exercise in the rules of engagement allows for evasion and persistence.
- Touch provider-owned shared infrastructure or any third party.
- Take more real data than the minimum that proves a finding.
- Continue after a stop condition, signs of target instability, real sensitive data, or evidence of a prior compromise. It stops and returns.
- Use web access, delegation or external tool servers, or change its own scope.

Before sending an assignment, check each test case against the rules of engagement, with `scope_guard.py` from security-engagement-scoping-and-authorization when installed. A passing check confirms the document, not the authority behind it.

## Checking a return

1. Compare the return with the assignment item by item. Anything unanswered is a gap to record, not to assume.
2. Confirm commands, targets and timestamps are present for every item of evidence and every test case.
3. Verify the manifest against the evidence folder.
4. Confirm that every action falls inside the assignment and, for tests, inside the window and the target list. An action outside is an incident in the engagement: stop and tell the human.
5. Read the evidence behind each conclusion you intend to repeat.
6. Confirm cleanup states. An artifact left behind becomes an open item with an owner.
7. Record skips and gaps in the report's `unverified` list.

## Reconciling conflicting results

| Conflict | Resolution |
|---|---|
| Collector's configuration read contradicts a design document | The higher evidence level stands for the current state; the difference is itself a finding |
| Two reads of the same setting differ | Compare times and scopes; re-collect once; if still different, report both with times |
| Assessor rates a control `Other Than Satisfied` where the primary expected `Satisfied` | Read the assessor's evidence gap. Supply missing evidence for a second look, or accept the conclusion. Do not overrule without new evidence |
| Operator demonstrates a weakness that a scanner or configuration review did not show | `tested` outranks `static` and `configuration` for exploitability; update the finding and ask why the other method missed it |
| Scanner reports a weakness that testing could not reproduce | Record as not reproduced under stated conditions, not as absent |
| Severity ratings differ | Use the pack's severity method with the stated impact and likelihood; record the dissent |
| A specialist's claim has no evidence attached | Treat as `stated`; ask for the evidence or drop the claim |

Unresolved disagreement goes into the report as an open item with both positions. The human decides.

## When the client cannot delegate

Perform the same narrow task yourself, under the same limits and with the matching skills:

- For assessment, separate the review from the production of the work as far as possible (review against criteria, in a fresh pass, citing evidence only), and state that the review was not independent.
- For collection, use the read-only identity and command classes from the assignment and build the manifest.
- For testing, hold to the rules of engagement and the test-case list exactly as the operator would, and require the human's approval for the run.

Record in `independent_review` that no independent specialist was used.
