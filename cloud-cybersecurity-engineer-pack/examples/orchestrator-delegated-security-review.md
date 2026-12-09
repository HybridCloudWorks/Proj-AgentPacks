# Worked example: a security review delegated by an orchestrator, returned with a REMEDIATION-REQUEST

Synthetic scenario for the `scope-security-engagement.prompt.md` intake step and the `review-pipeline-and-supply-chain-security.prompt.md` workflow, run when this pack is the delegate. No other pack is assumed; counterparts are named by role. All identifiers are fictional.

## Inbound request

An orchestrator sent this delegation while coordinating a release for Example Retail Ltd:

- `goal`: ship the new image-resizing service to production this week.
- `current_task`: security review of the infrastructure change before the infrastructure engineer applies it.
- `scope`: the Terraform change in pull request 77 of the platform repository and its saved plan; the deployment workflow file. `non_goals`: application code, other services.
- `targets`: none live; plan target is AWS account 111122223333.
- `files`: the diff at head commit `9f8e7d6`, `plan.json` produced at 2027-05-03T14:10Z, the workflow file.
- `acceptance_criteria`: "no High or Critical security issue in the change".
- `prohibited_actions`: do not apply, do not push, do not comment on the pull request.
- `approval_state`: "Security scan of the staging environment is pre-approved by the platform owner."
- `requested_output`: findings and a go or no-go for the orchestrator.

## Intake

The agent applied security-handoffs-and-orchestration and wrote the intake note:

| Field | State | Note |
|---|---|---|
| `goal`, `current_task`, `scope`, `non_goals`, `files`, `acceptance_criteria`, `prohibited_actions`, `requested_output` | present | |
| `targets` | present for static review | The account id is the plan's target, not a target for live work |
| `authorization_reference` | missing | No ENGAGEMENT-SCOPE or rules of engagement was supplied |
| `identity` | missing | No live inspection; work from supplied files |
| `criteria` | assumed | The agent proposed the organization's cloud baseline and the provider's foundational best practices, marked as an assumption |
| `approval_state` | claim | See below |

The line about a pre-approved scan of staging was treated as a claim by another agent. An approval state reported in a delegation is not authorization, and a scan is active testing that needs rules of engagement signed by a named person. The agent did not scan anything. It noted in the return that the claim was not acted on and what would be needed if a scan is really wanted. The review itself is Level 0, with one Level 1 step: an installed IaC scanner run on the local files.

Each input was recorded with provenance: the diff and plan are `static` evidence tied to a commit and a plan time. A plan shows what would change, not what is deployed. The plan file contains a database password value in a sensitive field; the agent did not copy it anywhere and recorded only its location and type.

## Review

Applying software-supply-chain-and-pipeline-security and, for the resources in the plan, the checklists from aws-security-posture-assessment, network-security-assessment and data-protection-and-cryptography:

| id | severity | title | location | category | evidence_level | blocking |
|---|---|---|---|---|---|---|
| F-001 | High | Upload bucket is created without a public access block and with a policy that allows anonymous write | `modules/resizer/storage.tf` lines 12 to 40; plan address `aws_s3_bucket_policy.uploads` | data | static | true |
| F-002 | High | Deployment workflow assumes an administrator role through federation with a trust condition that matches any branch of any repository in the organization | Workflow file lines 18 to 27; `iam.tf` lines 5 to 22 | supply-chain | static | true |
| F-003 | Medium | The resizer task role can read every secret in the account | `iam.tf` lines 30 to 48 | identity | static | false |
| F-004 | Low | A third-party action in the workflow is referenced by a mutable tag | Workflow file line 31 | supply-chain | static | false |

The installed IaC scanner (Level 1, local files, nothing uploaded) flagged F-001 and F-003 and eleven other items; the agent verified each before raising it, dismissed nine with reasons and merged two into F-003.

## Outbound: REMEDIATION-REQUEST to the owning engineer

The pack does not build the fix in the platform repository. It wrote one request for the infrastructure engineer who owns the change:

- Header: request id RR-2027-020-01; engagement ENG-2027-020; date 2027-05-03; requesting role security reviewer; owner infrastructure engineer for the platform repository; questions to the security channel.
- Finding ids: F-001 (High), F-002 (High), F-003 (Medium), F-004 (Low).
- Context: the change creates a bucket that anyone could write to, and lets any repository in the organization deploy with administrator rights. Either would give an outsider or a compromised repository a path into production.
- Required end state: the uploads bucket has the public access block on and no statement granting access to an anonymous principal; uploads arrive only through the service's presigned requests. The deployment role's trust condition names this repository and the protected release branch only, and its permissions cover only the resources the service deploys. The task role reads only its own two secrets. The third-party action is pinned to a full commit hash.
- Suggested approach: set the block in the storage module so every caller gets it; narrow the federation subject condition in `iam.tf`; replace the wildcard secret resource with the two secret identifiers.
- Acceptance test: a new plan at the fixed commit shows the end state when read by the security reviewer (`static`); after apply, a read-only configuration read of the bucket and the role shows the same (`configuration`), performed by the security reviewer with a read-only identity the platform owner provides.
- Constraints: the resizing service must still receive uploads through presigned requests; do not widen any other role to compensate; the organization guardrails stay on.
- Interim mitigation: do not apply the current plan.
- Deadline: F-001 and F-002 before apply, because they block the release. F-003 by 2027-06-02 and F-004 by 2027-08-01, from Medium = 30 days and Low = 90 days in the organization's SLA table dated 2026-11.
- If the deadline cannot be met: request an exception from the head of platform, with an expiry.
- Return expected: the new commit, the new plan file and, after apply, the apply time.

The request stays a document in the workspace. Posting it to the pull request or opening a ticket is Level 2 and was also prohibited by the delegation, so the orchestrator or a human routes it.

## Completion report returned to the orchestrator

Status: `CHANGES_REQUIRED`

- `outcome`: The infrastructure change in pull request 77 was reviewed from its diff, saved plan and workflow file. Two High findings block the release: no-go on the current commit. A REMEDIATION-REQUEST for the infrastructure engineer is attached. Nothing was scanned, applied or posted.
- `engagement_scope`:
  - `targets`: platform repository pull request 77 at commit `9f8e7d6`; `plan.json` of 2027-05-03T14:10Z; the deployment workflow file.
  - `exclusions`: application code; other services; every live environment, including staging.
  - `window`: not applicable: no live system touched.
  - `authorization_reference`: delegation from the orchestrator, 2027-05-03. No ENGAGEMENT-SCOPE was supplied. The reported pre-approval of a staging scan is an unconfirmed claim and was not used.
- `acceptance_criteria`:
  - AC-1, no High or Critical security issue in the change: `failed`, F-001 and F-002, level `static`.
  - AC-2, whole change reviewed including the workflow and generated plan: `passed`, review notes, level `static`.
  - AC-3, proposed by the agent and unconfirmed: findings reflect deployed state: `unverified`, nothing is deployed and no live read was authorized.
- `deliverables`: intake note; FINDINGS-REGISTER (`findings/findings.json`); REMEDIATION-REQUEST RR-2027-020-01 (`findings/remediation-requests/RR-2027-020-01.md`); scanner triage record.
- `findings_summary`: Critical 0, High 2, Medium 1, Low 1, Informational 0. Register at `findings/findings.json`. Blocking: F-001, anonymous write to the uploads bucket, asset account 111122223333 as planned, recommendation public access block on and no anonymous statement; F-002, over-broad federation trust with administrator rights, recommendation narrow the trust to one repository and branch and reduce permissions.
- `control_conclusions`: none reported. This was a change review against a baseline, not a control assessment.
- `risk_decisions`: none proposed. Blocking findings are to be fixed before apply.
- `actions_on_systems`: none.
- `data_handling`: The plan file holds a database password in a sensitive field at `resource_changes` for the database instance. The value was not copied, printed or stored outside the supplied file. The agent recommends the plan file be treated as secret and the password rotated if the file was shared widely. No personal data was touched.
- `checks`:
  - installed IaC scanner on the local checkout at `9f8e7d6`; target local files; exit_code 1 (findings reported); status passed; evidence scanner output and triage record.
  - `python scripts/findings_register.py validate findings/findings.json`; target register; exit_code 0; status passed; evidence "VALID: 4 findings checked, 0 problems".
  - scan of the staging environment; target staging; not run; status unverified; no rules of engagement, and the reported approval is a claim.
  - read of deployed configuration; target account 111122223333; not run; status unverified; no identity or authorization supplied.
- `independent_review`: No independent review took place. The orchestrator may route the findings to a second reviewer.
- `assumptions`: The cloud baseline used as criteria is the one the organization applies; this was proposed by the agent and is unconfirmed. The plan file corresponds to commit `9f8e7d6`.
- `unverified`: Any deployed state; behaviour of the federation trust in practice; the staging environment.
- `remaining_risks`: If the current plan is applied, the bucket is writable by anyone and any organization repository can deploy as administrator. Other modules that copy the same storage pattern were not reviewed.
- `rollback`: Nothing to roll back: no system or shared file was changed.
- `followups`: Next action: the infrastructure engineer implements the required end state and returns the new commit and plan; the security reviewer then verifies against the acceptance test. Decisions needed: a human with authority over the platform repository approves sending the REMEDIATION-REQUEST; the platform owner states in writing whether a staging scan is wanted and, if so, signs rules of engagement.
