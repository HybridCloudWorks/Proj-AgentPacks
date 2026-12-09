# Google Cloud posture checklist by domain

Use this list to make sure no domain is skipped. For each check record: result, evidence reference (command, target, time), evidence level, the benchmark recommendation it maps to (look the id up in the benchmark version in use; do not cite ids from memory), and a proposed conclusion: `Satisfied`, `Other Than Satisfied`, `Not Assessed` or `Not Applicable` with reason.

Evidence levels used here: `configuration` for a live read-only read, `static` for a supplied export or IaC file, `documented` for a policy or runbook, `observed-over-time` for samples across a period, `tested` only where an authorized exercise was run.

Policies in Google Cloud inherit down the hierarchy: organization, folder, project, resource. Always evaluate the effective value at the resource, and record at which level a binding or constraint was set.

## 1. Organization guardrails and policy (category `governance`)

| Check | What a pass proves | Common gap |
|---|---|---|
| All projects belong to the organization and sit in folders that reflect environment or sensitivity | Inherited policy and access reach every project | Projects with no organization, or all in one flat level |
| Service account key creation and upload are disabled by constraint, with narrow exceptions | Long-lived keys cannot be created casually | Constraint absent |
| External IP addresses on instances are denied except where listed | Direct internet exposure is opt-in | Constraint absent |
| Domain restricted sharing limits which identities can be granted roles | Outside identities cannot be added casually | Any identity can be bound |
| Public access prevention and uniform bucket-level access are enforced on storage | Buckets cannot be made public | Not enforced |
| Resource locations are restricted where residency applies | Data stays in approved regions | No location constraint |
| OS Login is required and serial port access is disabled | Instance access is tied to IAM identities | Metadata SSH keys allowed |
| Sensitive projects sit inside VPC Service Controls perimeters in enforced mode | Control-plane exfiltration is limited | Dry-run only, or no perimeter |
| Default constraints applied to the organization have not been relaxed without a record | The provider's baseline still holds | Overridden with allow-all |

## 2. Identity and access (category `identity`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Workforce users authenticate through the corporate identity provider with strong MFA enforced for administrators | People do not use unmanaged accounts | Consumer accounts bound to projects |
| No basic roles (Owner, Editor) for people or service accounts on production resources | Privilege is granular | Editor on default service accounts |
| Organization-level bindings are few and held by groups | Top-level privilege is contained | Individuals as Organization Administrator |
| No bindings to `allUsers` or `allAuthenticatedUsers` without a recorded reason | Resources are not public by IAM | Public buckets, functions or datasets |
| User-managed service account keys are absent or within the rotation period, with an owner | Long-lived workload credentials are controlled | Old keys, keys for default service accounts |
| Workloads use attached service accounts or workload identity federation, including CI systems | No static workload credentials | Key files in CI variables |
| Service account impersonation and token creator grants are narrow | Privilege cannot be chained casually | Token Creator at project level for broad groups |
| Privileged access is time-bound through a just-in-time mechanism where available | No standing administrator access | Permanent privileged bindings |
| IAM recommender findings on unused permissions are reviewed | Excess permissions are trimmed | Never reviewed |
| Separation of duties holds for key administration, logging administration and service account administration | One identity cannot both use and control a safeguard | Same principal holds both |

## 3. Network exposure (category `network`)

| Check | What a pass proves | Common gap |
|---|---|---|
| No firewall rule or firewall policy allows the internet to administrative or database ports | Configuration does not expose management or data planes | SSH, RDP or database ports from any source |
| The default network and its permissive rules are removed | Accidental placement is harmless | Default network in use |
| Instances have no external IP unless listed | The external attack surface is known | Unowned external addresses |
| Administrative access uses an identity-aware proxy or equivalent rather than open ports | Management paths are identity-checked | Direct SSH from the internet |
| Private Google Access and private service connectivity are used for managed services | Service traffic stays off the internet | Public endpoints by default |
| Egress is controlled for sensitive networks | Exfiltration paths are limited | Open egress with external IPs or broad NAT |
| VPC flow logs and firewall rule logging cover in-scope subnets and rules | Network activity can be investigated | Disabled |
| Internet-facing applications sit behind an external load balancer with a web application firewall policy | Layer 7 filtering exists | None on public applications |

Reachability from configuration is not proof of an exploitable service. Confirming it requires active testing under rules of engagement.

## 4. Compute and workload baseline (category `infrastructure`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Shielded VM with secure boot is on | Boot integrity protections are on | Secure boot off |
| Instances do not run as the default service account with broad scopes | A compromised instance has limited reach | Default account with full cloud-platform scope |
| OS Login is enabled and project-wide SSH keys are blocked or absent | Access is attributable | Shared metadata keys |
| Patch management and vulnerability scanning cover instances and images | Patch state is measurable | No coverage |
| Serverless services require authentication unless public by design, and run with dedicated service accounts | Entry points are controlled | Unauthenticated invocations allowed by default account |
| GKE control planes use private endpoints or authorized networks, with workload identity | Cluster control plane is controlled | Public endpoint open to any address |
| No secrets in instance metadata, startup scripts or environment variables | Secrets are managed | Credentials in startup scripts |

## 5. Data stores, encryption and public access (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Buckets enforce public access prevention and uniform bucket-level access | Objects cannot be exposed through ACLs or public bindings | Fine-grained ACLs, public bindings |
| BigQuery datasets have no public or all-authenticated bindings | Analytical data is not public | Public datasets by accident |
| Cloud SQL instances have no public IP, or tightly restricted authorized networks, and require TLS | Data plane is private and encrypted in transit | Authorized network covering all addresses |
| Customer-managed keys are used where policy requires them, co-located with the data | Key custody meets the requirement | Requirement exists but default keys used |
| Sensitive data discovery covers stores that may hold regulated data | Location of sensitive data is known | No discovery |
| Disk images and snapshots are not shared outside the organization | Copies do not leak | Public images |

## 6. Key and secret management (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Symmetric keys have a rotation period within policy | Key material ages are bounded | No rotation |
| Key IAM separates administration from use, with no public or broad bindings | Custody is controlled | Project Editors can use every key |
| Keys live in a dedicated project separate from data projects | A data project owner cannot control keys | Keys beside data |
| No key versions scheduled for destruction without a recorded reason | No accidental data loss in progress | Unexplained destruction |
| Secrets live in Secret Manager with replication that matches residency, rotation metadata and narrow accessor bindings | Secrets are managed | Secrets in code or metadata; accessor granted project-wide |

Read metadata only. The value of a secret is never evidence.

## 7. Logging, audit trail and retention (category `detection`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Data Access audit logs are enabled for the services holding sensitive data, with few exemptions | Reads of sensitive data are recorded | Default off; exempted principals |
| An aggregated sink at the organization exports audit logs, children included, to a central destination | Control-plane activity is recorded centrally | Per-project sinks with gaps |
| The destination is in a dedicated project with restricted access, retention and a lock | The audit trail resists tampering | Logs beside workloads, no lock |
| Log exclusions do not drop security-relevant logs | Nothing important is discarded | Broad exclusion filters |
| Retention meets the policy and any regulatory period | Evidence exists when needed | Default retention only |
| Alerts exist for changes to IAM, sinks, firewall rules, routes, organization policy and key state | Guardrail tampering is noticed | No log-based alerts |

## 8. Threat detection and posture services (category `detection`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Security Command Center is activated at the organization, at a tier that includes the detection the workloads need | Posture and threat detection have coverage | Project-level activation; Standard tier without threat detection |
| Built-in services are enabled and no project is excluded without a record | Coverage is complete | Services disabled per project |
| The provider baseline framework and a current CIS framework are applied where the tier allows | Posture is measured against named benchmarks | No framework applied |
| Findings export continuously or notify a queue with an owner | Someone acts on findings | Findings accumulate unread |
| Mute rules have a recorded reason and review date | Exceptions are governed | Broad permanent mutes |

## 9. Backup and recovery protection (category `data`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Cloud SQL automated backups and point-in-time recovery are on for critical instances | Database recovery copies exist | Disabled |
| Critical buckets use versioning or soft delete, and retention policies where immutability is required | Overwrites and deletions are recoverable | Off |
| Disks have snapshot schedules with adequate retention | Volume recovery copies exist | Manual snapshots only |
| Backup vaults enforce minimum retention and are in a separate project | An administrator or attacker cannot delete backups easily | Backups deletable by workload owners |
| Copies exist in another region | Regional loss is survivable | Single region |
| A dated restore test exists | Recovery works (`tested`) | No restore record |

## 10. Incident readiness (category `response`)

| Check | What a pass proves | Common gap |
|---|---|---|
| Essential Contacts has a security contact at the organization | The provider can reach the security team | Missing |
| Responder groups have pre-staged read access to logs and scoped containment roles | Response does not start with an access request | No pre-staged access |
| Break-glass access is documented, monitored and tested | Emergency access works and is visible | Untested |
| Runbooks exist for key compromise, public exposure and instance isolation | The team has a practiced path | None |
| Logs are retained and queryable by responders | Investigation is possible | Logs exist but nobody can query them |
