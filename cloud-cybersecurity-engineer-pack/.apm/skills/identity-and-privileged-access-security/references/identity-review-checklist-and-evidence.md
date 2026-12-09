# Identity review checklist and evidence

For each item record: result, evidence reference (source, date, who collected it), evidence level, the control it maps to in the framework in use, and a proposed conclusion: `Satisfied`, `Other Than Satisfied`, `Not Assessed` or `Not Applicable` with reason.

How to read the evidence column: the first entry is the minimum that supports a statement about design; the entry marked "operating" is what shows the control worked over a period. Evidence levels, lowest to highest: `stated`, `documented`, `static`, `configuration`, `tested`, `observed-over-time`.

Never collect a password, key, token, recovery code or secret value as evidence. Identifiers, metadata, dates and counts are enough. Limit personal data to what the review needs.

## 1. Workforce identity and federation

| Item | Evidence needed | Level reached |
|---|---|---|
| One authoritative identity provider; every cloud console and CLI reached through single sign-on | Federation configuration per cloud organization or tenant; list of local users in each cloud | `configuration` (or `static` from an export) |
| No local cloud users besides documented emergency access | Local user listing reconciled with the emergency access register | `configuration` |
| Provisioning and deprovisioning are automated from the people source | Provisioning connector settings; operating: a sample of joiners and leavers with source date and account date | `configuration`; `observed-over-time` for the sample |
| Federation trust is protected and monitored | Signing certificate expiry, who can change federation or domain settings, alerts on change | `configuration` |
| External users are governed | Guest and partner listing with sponsor, last sign-in and expiry; cross-tenant or external collaboration settings | `configuration` |

## 2. Authentication strength

| Item | Evidence needed | Level reached |
|---|---|---|
| MFA is required for every human sign-in | Enforcing policy export; operating: sign-in summary for a period showing single-factor counts by application | `configuration`; `observed-over-time` |
| Administrators use phishing-resistant methods only | Authentication method policy for privileged groups; registered method types per administrator (types, not secrets) | `configuration` |
| Weak methods are not available as a fallback | Allowed method list; whether SMS, voice or email codes remain enabled, and for whom | `configuration` |
| Legacy protocols that bypass MFA are blocked | Blocking policy; operating: legacy-protocol sign-in counts for a period | `configuration`; `observed-over-time` |
| Enrolment and recovery are as strong as sign-in | Registration policy, recovery procedure, help desk identity verification script | `documented` plus `configuration` |
| Session lifetime and token protection suit the sensitivity | Session and token lifetime settings for administrative applications | `configuration` |

## 3. Conditional access

| Item | Evidence needed | Level reached |
|---|---|---|
| Policies are enforcing, not report-only | Policy list with state | `configuration` |
| Exclusions are few, named and reviewed | Excluded users, groups, applications and locations per policy, with the reason and review date | `configuration` plus `documented` |
| Administrative portals, CLIs and management APIs are covered | Policy scope showing those applications are included | `configuration` |
| Device and location conditions cannot be met trivially | Definition of trusted locations and compliant device | `configuration` |
| Risk-based conditions trigger a response where available | Risk policy settings; operating: sample of risky sign-ins and the outcome | `configuration`; `observed-over-time` |

## 4. Lifecycle (joiner, mover, leaver)

| Item | Evidence needed | Level reached |
|---|---|---|
| Access is granted by role with an approval record | Role or group model; operating: sample of new accounts with approval tickets | `documented`; `observed-over-time` |
| Movers lose access they no longer need | Operating: sample of role changes showing removal dates of old entitlements | `observed-over-time` |
| Leavers are disabled within the policy window everywhere | Operating: terminations for the period reconciled against disable dates in the directory, each cloud, SaaS and CI/CD | `observed-over-time` |
| Leaver credentials are revoked, not only the account | Evidence of session revocation, key and personal access token removal for sampled leavers | `observed-over-time` |
| No orphaned or dormant accounts | Accounts with no owner or no sign-in beyond the policy threshold | `configuration` |

## 5. Privileged access

| Item | Evidence needed | Level reached |
|---|---|---|
| Privileged holders are known for every plane | Listing of administrator-equivalent assignments for directory, cloud organization, accounts or subscriptions, billing, key management, logging and CI/CD | `configuration` |
| No standing privilege except emergency access | Active versus eligible assignment lists; permanent assignments with justification | `configuration` |
| Elevation is time-boxed, justified and approved for the highest tiers | Elevation settings (duration, approval, reason required); operating: sample of elevation records | `configuration`; `observed-over-time` |
| Rights are just-enough | Custom or scoped roles in use; count of broad built-in administrator roles | `configuration` |
| Administrators use separate accounts and hardened devices | Naming or attribute evidence of separate administrator accounts; device requirement in policy | `configuration` plus `documented` |
| Privileged sessions are recorded or fully logged | Session recording or command logging configuration; operating: sample of sessions matched to tickets | `configuration`; `observed-over-time` |
| Privileged role changes raise alerts | Alert rule definitions; operating: a sample alert and its handling | `configuration`; `observed-over-time` |

## 6. Workload and machine identity

| Item | Evidence needed | Level reached |
|---|---|---|
| Workloads use platform-issued short-lived credentials | Inventory of workloads with identity type (attached role, managed identity, attached service account) | `configuration` |
| CI/CD authenticates by federation, not stored secrets | Federation trust configuration with conditions on repository, branch or environment and audience; CI secret names showing no cloud keys | `configuration` or `static` |
| Federation trust conditions are specific | The trust policy or attribute condition text for each pool or provider | `configuration` |
| Workload identities are least privilege and one per workload | Role assignments per workload identity; shared identities flagged | `configuration` |
| Human users cannot casually impersonate workload identities | Who holds impersonation, pass-role or token creation rights | `configuration` |

## 7. Service account and key hygiene

| Item | Evidence needed | Level reached |
|---|---|---|
| Every long-lived credential is on a register with an owner | Register reconciled against provider listings of access keys, service account keys, client secrets and certificates | `configuration` |
| Keys are within the rotation period | Creation date per key against policy | `configuration` |
| Unused keys are removed | Last-used date per key; keys never used | `configuration` |
| Creation of new long-lived keys is prevented or controlled | Organization-level guardrail or policy that blocks key creation, with exceptions | `configuration` |
| Secrets are stored in a secrets service, not in code, images, variables or tickets | Secret scanner results on repositories; secret store inventory (names and metadata only) | `static` |
| Personal access tokens and deploy keys in source control and CI are governed | Token listing with scope, owner and expiry | `configuration` |

## 8. Entitlements and unused permissions

| Item | Evidence needed | Level reached |
|---|---|---|
| Unused roles and permissions are identified | Last-accessed data, analyzer or recommender output for the review window | `configuration` |
| Wildcard and administrator-equivalent grants are justified | Listing of such grants with owner and reason | `configuration` plus `documented` |
| Privilege-escalation capable permissions are limited | Who can change policy, pass roles, create credentials or impersonate | `configuration` |
| Separation of duties holds | Conflicting-duty matrix and a check of holders against it | `documented` plus `configuration` |
| Findings from entitlement analysis are acted on | Operating: trend of unused access findings and closed items | `observed-over-time` |

## 9. Cross-account and cross-tenant trust

| Item | Evidence needed | Level reached |
|---|---|---|
| Every inbound trust is inventoried with an owner and reason | Role trust policies, external identity pools, cross-tenant settings, delegated administration, third-party integrations | `configuration` plus `documented` |
| Third-party trust has confused-deputy protection | Conditions in the trust (external id, organization or source restrictions) | `configuration` |
| Outbound trust and application consents are reviewed | Consent grants and application permissions with scope and who granted them | `configuration` |
| Trusts are reviewed on a schedule and removed when the relationship ends | Review record; offboarding evidence for an ended vendor | `observed-over-time` |

## 10. Break-glass

| Item | Evidence needed | Level reached |
|---|---|---|
| Emergency accounts exist, are few and independent of federation | Account listing and authentication path | `configuration` |
| Strong authentication with factors stored separately | Procedure and custody record (not the factors) | `documented` |
| Exclusion from conditional access is deliberate and narrow | Policy exclusions naming only these accounts | `configuration` |
| Every use raises an alert | Alert rule; operating: last alert and its handling | `configuration`; `observed-over-time` |
| Access is tested on a schedule | Dated test record with result (running the test itself is Level 2) | `tested` |

## 11. Access review cadence and evidence

| Item | Evidence needed | Level reached |
|---|---|---|
| Review populations, reviewers and frequency are defined by risk | Access review procedure; the framework requirement it was set against | `documented` |
| The reviewed population is complete and accurate | System-generated listing with source, query or report parameters and extraction date | `configuration` |
| Reviewers decide with enough context and are independent | Reviewer assignments; fields shown to reviewers (entitlement, last use, risk flags) | `documented` plus `configuration` |
| Reviews happen on schedule | Operating: campaign records for each period with start, end and completion rate | `observed-over-time` |
| Revocations are carried out | Operating: for each revoke decision, the ticket and the after-state showing removal | `observed-over-time` |
| Exceptions carry an owner and expiry | Exception register entries | `documented` |

## Suggested starting cadence

Set the cadence from the organization's policy and the frameworks it answers to; confirm any mandated frequency in the framework's current text. Where nothing is mandated, a common starting point is: privileged and emergency access, quarterly; service accounts, keys and cross-boundary trust, quarterly to semi-annually; standard workforce access to sensitive systems, semi-annually; all other access, annually; plus event-driven review on role change, reorganization, vendor offboarding and after an incident. Record the chosen cadence and its rationale so that security-operations-cadence can schedule it.
