# Azure posture checklist by domain

Use this list to make sure no domain is skipped. For each check record: result, evidence reference (command, target, time), evidence level, the benchmark control it maps to (look the id up in the benchmark version in use; do not cite ids from memory), and a proposed conclusion: `Satisfied`, `Other Than Satisfied`, `Not Assessed` or `Not Applicable` with reason.

Evidence levels used here: `configuration` for a live read-only read, `static` for a supplied export or IaC file, `documented` for a policy or runbook, `observed-over-time` for samples across a period, `tested` only where an authorized exercise was run.

Azure has two authorization planes. Azure role-based access control governs resources; Microsoft Entra roles govern the directory. Check both, and record which plane each gap belongs to.

## 1. Organization guardrails and policy (category `governance`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Every subscription sits under a management group below the tenant root, none directly under the root by accident | Inherited policy and access reach every subscription | Orphan subscriptions |
| A security baseline initiative is assigned at a high management group with enforcement on | A preventive or detective baseline applies everywhere | Assigned per subscription, or `DoNotEnforce` |
| Deny-effect policies cover the highest-risk settings (public network access, allowed locations, required encryption) | Bad configurations are blocked, not just reported | Audit-only policies |
| Policy exemptions have an owner, reason and expiry | Exceptions are governed | Permanent exemptions |
| Resource locks protect logging, key and backup resources | Accidental deletion is harder | No locks |
| Subscription creation and movement between tenants are restricted | New subscriptions cannot escape governance | Any user can create or transfer |

## 2. Identity and access (category `identity`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Conditional Access requires MFA for all users and phishing-resistant methods for administrators | Authentication strength matches privilege | Policies in report-only; broad exclusions |
| Legacy authentication is blocked | Password-only protocols cannot be used | No blocking policy |
| Privileged directory roles are eligible through Privileged Identity Management, with approval and time limits | No standing directory privilege beyond emergency accounts | Permanent Global Administrators |
| Global Administrator count is small, cloud-only accounts, none used for daily work | Tenant-wide privilege is contained | Synced or mailbox-enabled administrator accounts |
| `Owner` and `User Access Administrator` are rare, scoped low and assigned to groups | Resource privilege is contained | Owner at management group for individuals or service principals |
| Guest users are reviewed and restricted; cross-tenant access settings are deliberate | External access is controlled | Guests with privileged roles |
| Service principals and app registrations have owners, expiring credentials and least-privilege API permissions | Workload identities are governed | Long-lived client secrets; tenant-wide application permissions |
| Workloads use managed identities or workload identity federation instead of client secrets | No static workload credentials | Secrets in pipelines |
| User consent to applications is restricted | Users cannot grant broad access to unknown apps | Open consent |
| Classic administrator roles are absent | No legacy privilege path | Residual co-administrators |

## 3. Network exposure (category `network`)

| Check | What a pass proves | Common gap |
|---|---|---|
| No network security group allows the internet to administrative or database ports | Configuration does not expose management or data planes | SSH, RDP or database ports from any source |
| Public IP addresses and internet-facing gateways are inventoried with an owner | The external attack surface is known | Unattached or unowned public addresses |
| Platform services use private endpoints or restricted firewalls with public network access disabled where possible | Data-plane endpoints are not internet-reachable | Public access left at default |
| Administrative access uses a bastion service or just-in-time access, not direct public exposure | Management paths are controlled | Direct RDP or SSH |
| Egress passes through a firewall or equivalent for sensitive networks | Exfiltration paths are limited | Default outbound access |
| Flow logging and traffic analytics cover in-scope networks | Network activity can be investigated | None |
| Internet-facing applications sit behind a web application firewall and DDoS protection suited to the tier | Layer 7 and volumetric protections exist | None on public applications |

Reachability from configuration is not proof of an exploitable service. Confirming it requires active testing under rules of engagement.

## 4. Compute and workload baseline (category `infrastructure`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Virtual machines use trusted launch with secure boot and vTPM where supported | Boot integrity protections are on | Standard security type |
| Machines report update compliance and endpoint protection | Patch and protection state is measurable | Unmanaged machines |
| Disks are encrypted at host or with platform encryption, with no public disk access | Data at rest on disks is protected | Disk export access open |
| Machines and apps use managed identities with least privilege | A compromised workload has limited reach | Contributor on a subscription for a workload identity |
| App Service and Functions require HTTPS, a current minimum TLS version and authentication where needed | Web workloads meet the baseline | HTTP allowed, old TLS |
| Defender for Servers and vulnerability assessment cover machines | Vulnerabilities are being found | Plan off |
| Managed Kubernetes clusters use private or authorized-IP API access and directory-integrated authorization | Cluster control plane is controlled | Public API server with local accounts |

## 5. Data stores, encryption and public access (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Storage accounts disallow anonymous blob access | Containers cannot be made public | Allowed at account level |
| Shared key access is disabled in favour of directory authorization where workloads allow | Access is attributable | Shared keys and long-lived SAS tokens in use |
| Secure transfer is required and minimum TLS is current | Data in transit is protected | Old TLS accepted |
| Database servers disable public network access or restrict firewalls tightly, with no allow-all rule | Data plane is private | Rule covering all addresses; allow all Azure services |
| Database auditing, threat protection and directory-only authentication are on | Access is recorded and attributable | Local SQL logins only |
| Customer-managed keys are used where policy requires them | Key custody meets the requirement | Requirement exists but platform keys used |

## 6. Key and secret management (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Vaults use the RBAC authorization model | Data-plane access is governed like other access | Legacy access policies with broad grants |
| Soft delete and purge protection are on | Keys and secrets cannot be destroyed immediately | Purge protection off |
| Vault network access is restricted | The vault is not internet-reachable | Default allow |
| Keys, secrets and certificates have expiry and rotation | Lifecycles are bounded | No expiry |
| Vault diagnostic logs are exported | Access to secrets is recorded | No diagnostics |
| No secrets in app settings, deployment parameters, automation variables or code | Secrets are managed | Plaintext settings |

Read metadata only. The value of a secret is never evidence.

## 7. Logging, audit trail and retention (category `detection`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Every subscription exports its activity log to a central workspace or archive | Control-plane activity is recorded centrally | Default platform retention only |
| Entra sign-in and audit logs are exported | Identity activity outlives the default retention | Not exported |
| Diagnostic settings exist for Key Vault, storage, network security and databases | Data-plane and network events are recorded | Missing on sensitive resources |
| The log destination is in a separate subscription with restricted access and immutability or locks | The audit trail resists tampering | Logs beside workloads |
| Retention meets the policy and any regulatory period | Evidence exists when needed | Short workspace retention |

## 8. Threat detection and posture services (category `detection`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Defender plans matching the workloads are on for every in-scope subscription | Threat detection has coverage | Free tier on production subscriptions |
| The provider baseline and a current CIS standard are assigned in regulatory compliance | Posture is measured against named benchmarks | Default only |
| Alerts export continuously to the SIEM and security contacts are set | Someone receives alerts | Email to a departed employee |
| Entra ID Protection risk policies are configured where licensed | Risky sign-ins trigger a response | Detection without policy |
| Dismissed recommendations and exemptions have a reason and expiry | Exceptions are governed | Silent dismissals |

## 9. Backup and recovery protection (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Critical machines, databases and file shares are protected items | Recovery copies exist | Critical stores unprotected |
| Vaults use soft delete, immutability and multi-user authorization for destructive operations | An administrator or attacker cannot delete backups easily | Soft delete disabled |
| Vault redundancy matches the recovery objective | Regional loss is survivable | Locally redundant only |
| Storage accounts with critical data use versioning, soft delete and point-in-time restore | Overwrites are recoverable | Off |
| A dated restore test exists | Recovery works (`tested`) | No restore record |

## 10. Incident readiness (category `response`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Security contacts are set for every subscription | Alerts reach the security team | Missing |
| Two emergency access accounts exist, cloud-only, excluded from Conditional Access deliberately, with monitored sign-ins | The tenant can be recovered and misuse is visible | None, or unmonitored |
| Responder roles are pre-assigned or eligible with read access to logs and scoped containment rights | Response does not start with an access request | No pre-staged access |
| Runbooks exist for account compromise, token theft, public exposure and machine isolation | The team has a practiced path | None |
| Logs are retained and queryable by responders | Investigation is possible | Logs exist but nobody can query them |
