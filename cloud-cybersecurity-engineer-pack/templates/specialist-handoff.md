# Specialist assignment

Use one section below per assignment. Text in angle brackets is a fill-in field. The fields come from the `cloud-cybersecurity-engineer-contract` instruction and the security-handoffs-and-orchestration skill. The specialist sees only what the assignment contains, so send the minimum it needs, with secrets and personal data removed. An approval state written here records a decision the human gave; it does not create one. No specialist approves its own scope expansion or any Level 2 step.

## Fields common to every assignment

| Field | Value |
|---|---|
| `goal` and `current_task` | <the engagement's purpose and this specific piece> |
| `scope` and `non_goals` | <what is in and out for this assignment> |
| `targets` and `exclusions` | <exact identifiers> |
| `authorization_reference` | <ENGAGEMENT-SCOPE id; for tests, the rules of engagement file> |
| `identity` | <which identity to use and how it is obtained; never the credential itself> |
| `verified_facts` and `assumptions` | <each labelled> |
| `files_and_evidence` | <paths in scope, with the manifest where one exists> |
| `criteria` | <framework and version, policy, or test-case list> |
| `acceptance_criteria` | <what a complete return contains> |
| `permitted_commands` | <command classes or the exact list> |
| `output_location` | <where handoff and evidence files go> |
| `prohibited_actions` | <specific to this assignment, in addition to the standing limits> |
| `approval_state` | <what the human has approved, with scope and time> |
| `requested_output` | <the return fields for the specialist, below> |

## security-control-reviewer

Independent, read-only judgment. Send the evidence and the criteria, not the conclusion you expect.

Assignment adds:

- Controls or findings to judge: <list>
- Framework and version to judge against: <framework, version, date confirmed>
- Evidence set with its manifest, and the period it should cover: <paths, manifest hash, period>
- Specific questions: <for example whether the evidence supports operation across the period>

Requested return:

- Findings in the finding format (`id`, `severity`, `title`, `asset`, `location`, `category`, `evidence`, `evidence_level`, `impact`, `likelihood`, `control_references`, `recommendation`, `owner`, `blocking`).
- A conclusion per control: `Satisfied`, `Other Than Satisfied`, `Not Assessed` or `Not Applicable` with reason, each with the evidence relied on and its evidence level.
- What it could not examine and why.
- A recommendation, risks, limits and the next action.

May not: edit any file, run any command, collect its own evidence, judge work it produced, widen the control set or the scope, or state that an organization is compliant, certified or has passed.

## security-evidence-collector

Read-only collection under its own identity. Level 1 inspection and already-installed local static scanners only.

Assignment adds:

- Collection list: <what to read, from which accounts, tenants, projects, clusters or repositories, for which time range>
- Read-only identity and how it is assumed: <role or profile name; no credential>
- Permitted command classes: <list, describe, get, bounded policy and log reads; named local static scanners>
- Evidence folder, manifest name and data-handling rules: <paths and rules>

Requested return:

- Each evidence item with the exact command, target, time and result.
- An EVIDENCE-MANIFEST with a SHA-256 per file, collector, time and source.
- Commands skipped and why.
- Gaps caused by missing permissions, with the permission that was missing.
- Risks, limits and the next action.

May not: change any system, setting, identity or log configuration; read secret values or the content of regulated data stores; install tools or upload anything; retry a denied command with another identity; write outside its own handoff and evidence files.

## penetration-test-operator

Executes only the listed test cases under signed rules of engagement. Do not send this assignment unless the rules of engagement are signed, the window is open and the human approved this run.

Assignment adds:

- Rules of engagement file and the human's approval of this run: <path, authorization reference, who approved and when>
- Test cases to execute: <ids, each with target, technique class, the exact technique token from the rules of engagement's `permitted_techniques` (`roe_technique`) and rate limit>
- Window with time zone, stop conditions and emergency contacts: <copied from the rules of engagement>
- Data-handling rule for anything sensitive encountered: <rule>
- Cleanup expectations for every artifact created: <expectations>
- Scope check record: <each test case checked with `scope_guard.py check`, including `--technique` with the `roe_technique` token, command and exit code>

Requested return:

- Each test case run with command, target, start and end time, exit code, result and evidence.
- Test cases not run and why.
- Every artifact created (accounts, files, tokens, resources) with its cleanup state.
- Any stop condition met, and when testing stopped.
- An evidence manifest, risks, limits and the next action.

May not: run a test case, target or technique the rules of engagement do not list, or act outside the window; perform denial-of-service or destructive actions, deploy malware or persistence, or evade detection, except that persistence or detection evasion is possible only in a red-team engagement whose rules of engagement name it; touch provider-owned shared infrastructure or any third party; take more real data than the minimum that proves a finding; continue after a stop condition, signs of target instability, real sensitive data or evidence of a prior compromise; use web access, delegation or external tool servers; change its own scope.

## Checking the return

- [ ] Every requested item is answered or explained.
- [ ] Commands, targets and timestamps are present for every evidence item and test case.
- [ ] The manifest verifies against the evidence folder.
- [ ] Every action falls inside the assignment and, for tests, inside the window and the target list.
- [ ] The evidence behind each conclusion to be repeated was read.
- [ ] Cleanup states are confirmed; anything left behind is an open item with an owner.
- [ ] Skips and gaps are recorded under `unverified` in the completion report.

When the client cannot delegate, the primary performs the same narrow task under the same limits and records under `independent_review` that no independent specialist was used.
