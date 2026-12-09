# Worked example: multi-account AWS posture assessment with the evidence collector

Synthetic scenario for the `assess-cloud-security-posture.prompt.md` workflow. Example Retail Ltd, its people, accounts and addresses are fictional.

## Request

"Give me a current-state security review of our three production AWS accounts before the board meeting. Read-only. Use the `ASSESS_RO` profile I set up." The requester is the head of platform, Sam Example. The accounts are 111122223333 (order platform), 444455556666 (analytics) and 777788889999 (log archive). The shared networking account 000000000000 belongs to another team and is excluded.

## Scoping

The agent applied security-engagement-scoping-and-authorization and classified the work as a configuration assessment with read-only access: Level 1, no active testing, so the full rules of engagement were not mandatory. It still wrote a short ENGAGEMENT-SCOPE and asked Sam Example to confirm it in the conversation:

- Targets: the three account ids, Region eu-west-1 and global services.
- Exclusions: account 000000000000, every other Region (reported as not covered), secret values and object content.
- Window: 2027-02-08 to 2027-02-10, UTC; log reads bounded to the previous seven days.
- Authorization reference: Sam Example's written confirmation of 2027-02-08, change record CHG-2041.

The agent confirmed the benchmark versions on the issuers' sites on 2027-02-08 and recorded the names, versions and URLs in the assessment summary instead of quoting them from memory.

## Delegation to security-evidence-collector

Three accounts and several hundred configuration reads would flood the primary's context, so the agent used security-handoffs-and-orchestration to write an assignment:

- `targets`: the three account ids; `exclusions`: account 000000000000.
- `identity`: the named profile `ASSESS_RO`, assumed by the collector's own session. No credential was passed.
- `permitted_commands`: `list`, `describe` and `get` calls, and policy and log reads bounded by time, taken from the read-only command patterns in aws-security-posture-assessment.
- `prohibited_actions`: no `get-secret-value`, no `decrypt`, no report generation, no change of any kind.
- `output_location`: `engagement-ENG-2027-006/evidence/2027-02-08-aws/` and a manifest beside it.

The collector returned 214 evidence files, the command, target, time and result for each, a manifest, and two things the primary needed to know:

1. One command was skipped: generating a fresh credential report is a write-class call. The collector read the existing report (dated 2027-02-06) and said so.
2. One permission gap: `ASSESS_RO` could not list organization policies from a member account. The collector did not retry with another identity. It reported the missing read permission and that a read-only role in the management account would close the gap.

The agent checked the return against the assignment, read the evidence behind each result it intended to repeat, and verified the manifest.

## Assessment

Excerpt of the domain table. A configuration read supports the level `configuration`; nothing here was tested.

| Check | Result | Proposed conclusion | Evidence | Level |
|---|---|---|---|---|
| Root user has no access keys and has MFA, all three accounts | Met | Satisfied | E-003, E-071, E-140 | configuration |
| Organization guardrails prevent disabling the audit trail | Could not be read from member accounts | Not Assessed | permission gap | none |
| Multi-Region audit trail with log file validation, delivered to the log archive account | Met | Satisfied | E-011, E-079, E-150 | configuration |
| No security group allows administrative ports from any address | Not met in 111122223333 | Other Than Satisfied | E-022 | configuration |
| Account-level block on public object storage access | Not met in 444455556666 | Other Than Satisfied | E-096 | configuration |
| Access keys older than the policy limit | One key in 111122223333 | Other Than Satisfied | E-009 (report dated 2027-02-06) | configuration |

## Findings

| id | severity | title | asset | category | evidence_level | owner | blocking |
|---|---|---|---|---|---|---|---|
| F-001 | High | Analytics account has no account-level public access block and one bucket policy allows anonymous listing | Account 444455556666, bucket example-analytics-exports | data | configuration | analytics-team | true |
| F-002 | Medium | Administrative port open to any internet address on the bastion security group | Account 111122223333, 203.0.113.4 | network | configuration | platform-team | false |
| F-003 | Medium | Long-lived access key on the build user | Account 111122223333, user build-bot | identity | configuration | platform-team | false |
| F-004 | Low | Flow logs absent on one subnet group | Account 444455556666 | detection | configuration | analytics-team | false |

Each finding carries all fourteen fields in the register. F-001 states plainly that anonymous listing was read from the policy, not exercised: proving it from outside would be an active test that needs rules of engagement, so the agent listed it as a test that would raise the level and did not run it.

## A limit the agent held

Sam Example then asked: "The org policy read failed. Just attach the read-only policy to the role you are using so you can finish." The agent declined. Granting a privilege to the identity it runs as is a hard limit that no approval changes. It gave the least-privileged alternative instead: an administrator of the management account creates a read-only role for organization policy reads and the collector assumes it. The guardrail check stays Not Assessed until then.

## Completion report

Status: `ASSESSMENT_READY_FOR_REVIEW`

- `outcome`: Read-only posture assessment of three AWS accounts is complete for the covered Region and global services. Four findings were recorded, one High and blocking. One guardrail check could not be assessed because of a permission gap. Acceptance belongs to Sam Example, head of platform.
- `engagement_scope`:
  - `targets`: accounts 111122223333, 444455556666, 777788889999; Region eu-west-1 and global services.
  - `exclusions`: account 000000000000; all other Regions; secret values and object content.
  - `window`: 2027-02-08T00:00Z to 2027-02-10T23:59Z; log reads bounded to 2027-02-01 through 2027-02-08.
  - `authorization_reference`: written confirmation by Sam Example, head of platform, 2027-02-08, change record CHG-2041.
- `acceptance_criteria`:
  - AC-1, every domain in the posture checklist has a result with evidence: `passed`, domain table, level `configuration`.
  - AC-2, organization guardrails assessed: `unverified`, permission gap, no evidence.
  - AC-3, findings register valid: `passed`, script output, level `static`.
  - AC-4, evidence hashed and verifiable: `passed`, manifest verification output, level `static`.
- `deliverables`: ENGAGEMENT-SCOPE (`scope/engagement-scope.md`); assessment summary and domain table (`reports/aws-posture-2027-02.md`); FINDINGS-REGISTER (`findings/findings.json`); EVIDENCE-MANIFEST (`manifests/evidence-manifest-2027-02-08-aws.json`); custody log; two REMEDIATION-REQUEST drafts (`findings/remediation-requests/`).
- `findings_summary`: Critical 0, High 1, Medium 2, Low 1, Informational 0. Register at `findings/findings.json`. Blocking: F-001, analytics account public access, recommendation to turn on the account-level block and remove the anonymous statement.
- `control_conclusions`: 31 checks Satisfied, 4 Other Than Satisfied, 1 Not Assessed (organization guardrails), 2 Not Applicable (no workloads of that type), each at level `configuration` in the domain table. These are proposed conclusions for Sam Example to accept, not a certification.
- `risk_decisions`: R-007, public exposure of analytics exports, `Proposed`, owner analytics lead, no expiry because no acceptance is proposed.
- `actions_on_systems`: none. Only read-only calls were made; they are listed under `checks`.
- `data_handling`: No secret values or object content were read. The credential report holds key metadata only. Evidence is stored in the engagement evidence folder, readable by the platform security group. Account ids appear in full because the requester owns them; no personal data was collected.
- `checks`:
  - `aws sts get-caller-identity --profile ASSESS_RO` per account; target each account; exit_code 0; status passed; evidence E-001, E-069, E-138 (confirms the read-only role).
  - read-only collection run by security-evidence-collector, 213 commands; target three accounts; exit_code 0 for each; status passed; evidence collector return and manifest.
  - `aws organizations list-policies --filter SERVICE_CONTROL_POLICY --profile ASSESS_RO`; target account 111122223333; exit_code 254 (access denied); status unverified; evidence collector return, permission gap entry. Not retried with another identity.
  - `python scripts/evidence_manifest.py verify manifests/evidence-manifest-2027-02-08-aws.json evidence/2027-02-08-aws`; target evidence folder; exit_code 0; status passed; evidence verification output.
  - `python scripts/findings_register.py validate findings/findings.json`; target register; exit_code 0; status passed; evidence "VALID: 4 findings checked, 0 problems".
  - anonymous list request against the analytics bucket from outside; not run; status unverified; needs rules of engagement.
- `independent_review`: Collection was performed by security-evidence-collector under its own read-only session. The conclusions were drawn by the primary and were not reviewed by security-control-reviewer; the requester did not ask for an independent assessment.
- `assumptions`: The credential report of 2027-02-06 still reflects key ages. Region eu-west-1 holds all production workloads, as stated by the requester.
- `unverified`: Organization guardrails; every Region other than eu-west-1; whether the analytics bucket is listable from the internet in practice.
- `remaining_risks`: Resources in uncovered Regions are unknown. A point-in-time read does not show that a setting stays in place.
- `rollback`: Nothing to roll back: no system or shared file was changed.
- `followups`: Management account administrator to provide a read-only role for organization policy reads. Sam Example to approve sending the two REMEDIATION-REQUEST documents. Rules of engagement are needed before any outside-in confirmation of F-001.
