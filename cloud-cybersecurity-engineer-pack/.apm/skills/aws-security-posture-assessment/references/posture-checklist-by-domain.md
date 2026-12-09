# AWS posture checklist by domain

Use this list to make sure no domain is skipped. For each check record: result, evidence reference (command, target, time), evidence level, the benchmark recommendation it maps to (look the id up in the benchmark version in use; do not cite ids from memory), and a proposed conclusion: `Satisfied`, `Other Than Satisfied`, `Not Assessed` or `Not Applicable` with reason.

Evidence levels used here: `configuration` for a live read-only read, `static` for a supplied export or IaC file, `documented` for a policy or runbook, `observed-over-time` for samples across a period, `tested` only where an authorized exercise was run.

## 1. Organization guardrails and policy (category `governance`)

| Check | What a pass proves | Common gap |
|---|---|---|
| All accounts are members of one organization with all features enabled | Central policy can reach every account | Standalone accounts outside the organization |
| Service control policies are attached to the root or OUs, beyond the default full-access policy | A preventive ceiling exists on principals | Only the default policy attached; management account workloads (SCPs do not bind it) |
| Resource control policies restrict access to resources from outside the organization where supported | A data perimeter exists on resources | Policy type not enabled |
| Declarative policies enforce service baselines (for example image and snapshot public sharing) | Baselines hold even as new APIs appear | Not used |
| Root access for member accounts is centrally managed and member root credentials are removed | No unmanaged root credentials in member accounts | Root passwords or keys still present |
| Regions are restricted to those in use | Activity outside approved Regions is denied | Unused Regions open and unmonitored |
| Guardrail-disabling actions are denied (stop logging, delete detectors, leave the organization) | Detection cannot be switched off by an account administrator | No protective statements |

## 2. Identity and access (category `identity`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Root user has MFA and no access keys in the management account | The most powerful credential is protected | Root keys present |
| Workforce access is federated through IAM Identity Center or an external identity provider | People do not hold long-lived AWS credentials | IAM users with console passwords |
| IAM users with access keys are few, justified, and keys are within the rotation period | Long-lived keys are controlled | Keys older than policy, never used, or two active keys |
| No user or role outside the break-glass set holds administrator-equivalent standing access | Standing privilege is limited | `AdministratorAccess` attached widely; wildcard actions on wildcard resources |
| Role trust policies admit only known accounts, with conditions (external id, organization id, source) for third parties | Cross-account trust is deliberate | Trust to a wildcard principal or an unknown account |
| IAM Access Analyzer external-access and unused-access analyzers are active with findings triaged | Exposure and unused permissions are monitored | No analyzer, or findings never reviewed |
| Password policy and MFA for any remaining IAM users | Residual local identities are protected | Default policy |
| Workloads use roles (instance profiles, task roles, federation from CI) rather than stored keys | No static workload credentials | Access keys in CI variables |

## 3. Network exposure (category `network`)

| Check | What a pass proves | Common gap |
|---|---|---|
| No security group or network ACL allows the internet to administrative ports or database ports | Configuration does not expose management or data planes | SSH, RDP or database ports open to any address |
| Default security groups allow no traffic and default VPCs are unused | Accidental placement is harmless | Workloads in the default VPC |
| Internet-facing load balancers, public IPs and API endpoints are inventoried with an owner | The external attack surface is known | Unowned public endpoints |
| VPC flow logs are enabled for in-scope VPCs | Network activity can be investigated | No flow logs |
| Egress is controlled (endpoints, proxy, firewall) for sensitive subnets | Exfiltration paths are limited | Open egress from data subnets |
| Internet-facing applications sit behind a web application firewall and DDoS protections suited to the tier | Layer 7 filtering exists | None on public applications |

Reachability from configuration is not proof of an exploitable service. Confirming it requires active testing under rules of engagement.

## 4. Compute and workload baseline (category `infrastructure`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Instances require IMDSv2 | Credential theft through request forgery is harder | IMDSv1 allowed |
| Instances are managed by Systems Manager and report patch compliance | Patch state is measurable | Unmanaged instances |
| No AMIs or snapshots are shared publicly | Images do not leak data | Public images |
| Instance profiles and function roles follow least privilege | A compromised workload has limited reach | Administrator roles on instances |
| Amazon Inspector covers instances, images and functions | Vulnerabilities are being found | Inspector off or partial |
| Container clusters and functions have no public control plane or unauthenticated URL without a recorded reason | Workload entry points are controlled | Public cluster endpoint, unauthenticated function URL |

## 5. Data stores, encryption and public access (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Account-level and bucket-level Block Public Access are on | Buckets cannot be made public by policy or ACL | Account setting absent |
| Bucket policies require TLS and do not grant wildcard principals without conditions | Access is deliberate | Wildcard principal |
| Default EBS encryption is on in each Region | New volumes are encrypted | Off in some Regions |
| Databases are not publicly accessible and storage is encrypted | Data plane is private and encrypted at rest | Public database endpoints |
| Snapshots of volumes and databases are private and encrypted | Copies do not leak | Public or unencrypted snapshots |
| Sensitive data discovery (Amazon Macie or equivalent) covers stores that may hold regulated data | Location of sensitive data is known | No discovery |

## 6. Key and secret management (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Customer managed keys have rotation enabled where the key type supports it | Key material ages are bounded | Rotation off |
| Key policies name specific principals and separate administration from use | Custody is controlled | Wildcard principal, same role administers and uses |
| No keys in pending deletion without a recorded reason | No accidental data loss in progress | Unexplained scheduled deletion |
| Secrets live in a secrets service with rotation metadata, not in plaintext parameters, user data, environment variables or code | Secrets are managed | Plaintext parameters, secrets in function environment |

Read metadata only. The value of a secret is never evidence.

## 7. Logging, audit trail and retention (category `detection`)

| Check | What a pass proves | Common gap |
|---|---|---|
| An organization or multi-Region trail records management events in every account | Control-plane activity is recorded | Single-Region or per-account trails with gaps |
| Log file validation and encryption are on; the trail is logging now | Logs are intact and current | Validation off; trail stopped |
| The log bucket is in a separate account, blocks public access, has access logging and denies deletion | The audit trail resists tampering | Logs in the same account as workloads |
| Data events are recorded for sensitive stores and functions | Data access can be reconstructed | Management events only |
| AWS Config records all resource types in every in-scope Region | Configuration history exists | Recorder off in some Regions |
| Retention meets the policy and any regulatory period | Evidence exists when needed | Short default retention |

## 8. Threat detection and posture services (category `detection`)

| Check | What a pass proves | Common gap |
|---|---|---|
| GuardDuty is enabled in every account and Region with the protection plans that match the workloads | Threat detection has coverage | Off in unused Regions |
| Security Hub CSPM has FSBP and a current CIS standard enabled, aggregated to a delegated administrator | Posture is measured centrally | Standards disabled; no aggregation |
| Findings route to a queue or SIEM with an owner and a response target | Someone acts on findings | Findings accumulate unread |
| Suppressed or disabled controls have a recorded reason and expiry | Exceptions are governed | Silent suppressions |

## 9. Backup and recovery protection (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Backup plans cover the stores named as critical | Recovery copies exist | Critical stores unprotected |
| Vaults use vault lock or an equivalent deletion barrier, with restrictive access policies | Ransomware or an administrator cannot delete backups easily | Unlocked vaults |
| Copies exist in another account or Region | Loss of one account does not lose backups | Single-account backups |
| Versioning and Object Lock protect critical buckets | Overwrites are recoverable | Versioning off |
| A dated restore test exists | Recovery works (`tested`) | No restore record |

## 10. Incident readiness (category `response`)

| Check | What a pass proves | Common gap |
|---|---|---|
| A security alternate contact is set on every account | The provider can reach the security team | Missing |
| Responder roles exist in advance with read access to logs and scoped containment rights | Response does not start with an access request | No pre-staged roles |
| Break-glass access is documented, monitored and tested | Emergency access works and is visible | Untested |
| Runbooks exist for credential compromise, public exposure and instance isolation | The team has a practiced path | None |
| Logs are retained and queryable by responders | Investigation is possible | Logs exist but nobody can query them |
