# Data protection checklist

Use with the workflow in `SKILL.md`. Provider service names, defaults and waiting periods change: confirm each against current provider documentation on the assessment date, and confirm command syntax with `--help`. The command examples were not re-run against a live account when written.

All reads here return configuration and metadata. None returns object content, secret values or key material.

## 1. Construct map

| Topic | AWS | Azure | Google Cloud |
|---|---|---|---|
| Key management | AWS KMS (customer managed keys, key policies, grants), CloudHSM, external key store | Azure Key Vault, Managed HSM | Cloud KMS, Cloud HSM, Cloud External Key Manager |
| Key deletion safety | Scheduled deletion with a waiting period | Soft delete and purge protection | Scheduled destruction of key versions with a waiting period |
| Secret store | Secrets Manager, Systems Manager Parameter Store | Key Vault secrets | Secret Manager |
| Object storage public-access guard | S3 Block Public Access (account and bucket) | Storage account setting that disallows anonymous blob access; public network access setting | Public access prevention; uniform bucket-level access |
| Data discovery and DLP | Macie | Microsoft Purview, Defender for Storage sensitive data discovery | Sensitive Data Protection |
| Backup with immutability | AWS Backup Vault Lock; S3 Object Lock | Immutable vaults in Azure Backup; immutable blob storage | Backup vaults with enforced retention; bucket retention policies and Bucket Lock |
| Database public exposure | RDS publicly accessible flag, subnet group, security groups | Public network access flag, server firewall rules | Cloud SQL public IP and authorized networks |

The length of each deletion waiting period, and whether it can be shortened, is a provider default that has changed over time. Read it from the documentation and from the resource itself.

## 2. Checks and evidence

| # | Area | Check | Evidence needed | Level if only this evidence |
|---|---|---|---|---|
| P1 | Inventory | Every store has an owner, class and region | Data register; provider resource inventory; tags or labels | documented, configuration |
| P2 | Inventory | Discovery covers the stores and its findings are triaged | Existing discovery job scope and findings summary | configuration |
| P3 | Exposure | Public-access guard on at account or organization level and on each bucket | Guard settings; bucket policy and ACL status | configuration |
| P4 | Exposure | No anonymous or all-authenticated-users grants; cross-account access is listed and justified | Bucket and resource policies | configuration |
| P5 | Exposure | No public or broadly shared snapshots, images or backups | Snapshot and image sharing attributes | configuration |
| P6 | Exposure | Databases have no public endpoint or any-source rule | Instance flags; firewall and authorized network lists | configuration |
| P7 | At rest | Each store and its copies (snapshots, replicas, exports, logs, queues) encrypted with the key type its class requires | Encryption settings per resource; key reference | configuration |
| P8 | In transit | Stores reject unencrypted connections and old protocol versions | Enforce-TLS setting, minimum TLS version, bucket policy conditions | configuration |
| P9 | Keys | Custody matches requirement (provider-managed, customer-managed, HSM-backed, external) | Key metadata: origin, protection level, key spec | configuration |
| P10 | Keys | Administration and use are separated; no wildcard principals; no account-wide grants | Key policies, role assignments, grants | configuration |
| P11 | Keys | Rotation enabled with a stated period, or a recorded reason | Rotation status and period per key | configuration |
| P12 | Keys | No key in pending deletion with live dependents; deletion protection in place | Key state list; purge protection or equivalent; dependency search | configuration |
| P13 | Keys | Key administration and use are logged centrally | Audit log configuration; sample events | configuration |
| P14 | Secrets | Workloads read secrets through workload identity; access is narrow and logged | Secret access policies; audit configuration | configuration |
| P15 | Secrets | Rotation configured where the backend supports it; age of each secret version | Secret metadata (names, rotation settings, last changed) | configuration |
| P16 | Secrets | None in repositories, infrastructure code, state files, pipeline variables, image layers or function settings | Static scan report: location, type, fingerprint | static |
| P17 | Minimization | Sensitive fields tokenized or masked before analytics, logs, non-production and third parties | Pipeline and schema definitions; masking policies | static, configuration |
| P18 | DLP | Egress paths inspected; alerts routed; exceptions recorded | DLP policy configuration; alert routing | configuration |
| P19 | Backup | Every store in the register has a backup plan matching its recovery objectives | Backup plan assignments compared with the register | configuration |
| P20 | Backup | Backups immutable for the retention period, in a mode administrators cannot shorten | Vault lock or immutability mode and retention settings | configuration |
| P21 | Backup | Backup store isolated: separate account, subscription or project and separate credentials | Vault location; access policies | configuration |
| P22 | Backup | Restore has been tested within the stated interval | Restore test record with date, scope and result | observed-over-time |
| P23 | Crypto | No deprecated algorithms, key sizes or protocol versions in use | Cryptographic inventory; configuration reads; code and dependency scan | static, configuration |
| P24 | Crypto | Algorithms and key sizes can be changed by configuration | Design review; code review of cryptographic calls | static |

## 3. Reviewed read-only command classes

Scope each call explicitly and use the read-only identity provided. Placeholders are fake.

### AWS

```bash
# Account-level public access guard (account id is a fake example)
aws s3control get-public-access-block --account-id 111122223333 --profile audit-ro

# Per bucket: guard, policy status and default encryption
aws s3api get-public-access-block --bucket example-bucket --profile audit-ro
aws s3api get-bucket-policy-status --bucket example-bucket --profile audit-ro
aws s3api get-bucket-encryption --bucket example-bucket --profile audit-ro

# Keys: state and rotation
aws kms list-keys --profile audit-ro --region us-east-1
aws kms describe-key --key-id KEY_ID --profile audit-ro --region us-east-1
aws kms get-key-rotation-status --key-id KEY_ID --profile audit-ro --region us-east-1
```

Same class: `aws kms get-key-policy`, `aws kms list-grants`; `aws secretsmanager list-secrets` (metadata only); `aws rds describe-db-instances`; `aws ec2 describe-snapshot-attribute --attribute createVolumePermission`; `aws backup list-backup-vaults`, `aws backup describe-backup-vault`; `aws macie2 get-findings-statistics`.

Never in this class: `aws secretsmanager get-secret-value`, `aws ssm get-parameter --with-decryption`, `aws s3 cp`, `aws s3api get-object`, `aws kms decrypt`.

### Azure

```bash
# Storage accounts: anonymous access, minimum TLS, public network access
az storage account list --subscription 00000000-0000-0000-0000-000000000000 \
  --query "[].{name:name,anonymous:allowBlobPublicAccess,minTls:minimumTlsVersion,publicNetwork:publicNetworkAccess,httpsOnly:enableHttpsTrafficOnly}" -o json

# Key vaults: soft delete, purge protection, authorization model
az keyvault list --subscription 00000000-0000-0000-0000-000000000000 -o json
az keyvault show --name kv-example \
  --query "properties.{softDelete:enableSoftDelete,purgeProtection:enablePurgeProtection,rbac:enableRbacAuthorization,publicNetwork:publicNetworkAccess}"
```

Same class: `az keyvault key list` and `az keyvault secret list` (names and attributes; these are data-plane reads that need a reader role on the vault), `az sql server list`, `az sql server firewall-rule list`, `az backup vault list`, `az role assignment list --scope VAULT_ID`.

Never in this class: `az keyvault secret show` (returns the value), `az storage blob download`, `az storage account keys list`.

### Google Cloud

```bash
# Buckets: public access prevention and uniform access
gcloud storage buckets list --project=example-project \
  --format="table(name,location,public_access_prevention,uniform_bucket_level_access,default_kms_key)"
gcloud storage buckets get-iam-policy gs://example-bucket

# Keys: rotation and protection level
gcloud kms keys list --keyring=example-ring --location=us-central1 --project=example-project \
  --format="table(name,purpose,rotationPeriod,nextRotationTime,versionTemplate.protectionLevel)"
```

Same class: `gcloud kms keys get-iam-policy`, `gcloud kms keys versions list` (states, including scheduled destruction), `gcloud secrets list`, `gcloud secrets get-iam-policy`, `gcloud sql instances list`, `gcloud sql instances describe`, `gcloud compute snapshots list`.

Never in this class: `gcloud secrets versions access`, `gcloud storage cp`, `gcloud storage cat`, `gcloud kms decrypt`.

## 4. Static secret scanning rules

- Scan only repositories and artifacts the user named, from a local copy. Include history when the user asked for it; a secret removed from the latest revision is still exposed in history.
- Use a scanner that is already installed. Turn off any option that verifies findings against live services or sends content to a remote service, unless the user approved that as a Level 2 action.
- Configure output to redact matches. If the tool cannot redact, post-process its output before it enters a report, a log or the conversation.
- Record per finding: repository, path, line, commit, detector type, a short non-reversible fingerprint, first-seen date, and a judgment of likely live, likely test or unknown.
- Infrastructure state files, pipeline variable exports, container image layers, notebook outputs and shell history are frequent locations. So are example and sample files that someone filled in with real values.
- The recommendation for a likely-live secret is revoke and rotate at the issuer, then remove from history if policy requires. Removal alone does not fix exposure.
- Store raw scanner output as sensitive evidence with restricted access, list it in the EVIDENCE-MANIFEST by hash, and keep it out of tickets and chat.

## 5. Key destruction is irreversible

Before any recommendation that touches key lifecycle, state these points to the owner:

- Destroying a key or key version makes all data encrypted under it unrecoverable, including backups and replicas in other regions and accounts.
- Disabling is reversible and is the correct first step. It also reveals dependents, because their operations begin to fail.
- Search for dependents first: resources that reference the key, grants, and recent key-use events over a period at least as long as the slowest workload cycle.
- Use the longest waiting period the provider allows, and require a named approver who is not the requester.
- Destruction as a deliberate data-disposal method (crypto-shredding) is a decision for the data owner, recorded with scope and evidence.

Scheduling, cancelling or forcing a deletion are all Level 2 actions for the key owner.

## 6. Restore test method

A restore test is the only evidence that a backup can be used. The restore creates resources, copies real data and costs money, so running it is Level 2: the platform owner performs it under an approved change, and this skill plans it, witnesses it through read-only checks and records the result.

### Plan

| Field | Content |
|---|---|
| `test_id` | Stable id, for example RT-2026-Q4-01 |
| `objective` | What the test must show: a single store restores, a whole service rebuilds, or recovery works with the production account unavailable |
| `scope` | The stores and data sets selected, and why. Rotate through the register so every critical store is tested within the interval the policy sets; include at least one store from each backup mechanism in use |
| `restore_point` | Which recovery point, and why (latest, a point before a simulated corruption time, the oldest point within retention) |
| `target` | An isolated account, subscription, project or network, never the production resource. Name it exactly |
| `objectives_measured` | The recovery time objective and recovery point objective for each store, from the owner's stated targets |
| `integrity_check` | How correctness will be shown: record counts and checksums against a reference taken at backup time, an application-level consistency check, a sample query the data owner supplies |
| `data_handling` | The restored copy holds the same sensitive data as production: who may read it, how access is restricted, when and how it is destroyed |
| `approval` | The system owner and data owner who approved, the change reference and the window |
| `cleanup` | Every resource the test creates and who removes it |

### Run and witness

1. Before the restore, record the backup's metadata read-only: recovery point time, size, encryption key, vault and immutability state.
2. The platform owner starts the restore. Record the start time, the identity used and the command or console action as they report it.
3. Record when the restored resource becomes available and when the application-level check passes. The first interval against the recovery time objective is the result; the gap between the recovery point and the simulated failure time is the result against the recovery point objective.
4. Run the integrity check. A restore that completes but fails the integrity check is a failed test.
5. Check that the restore used the backup store's own credentials and keys, not a production path that would be unavailable in the scenario being tested. If the decryption key lives only in the account being recovered, say so: that is a finding.
6. Confirm cleanup by a read-only listing: restored resources removed or handed to an owner, temporary access revoked, and the restored copy's destruction recorded.

### Record

Per store tested: `test_id`, date, performer, witness, store, restore point, target, time to restore against the objective, recovery point against the objective, integrity check and result, problems met, cleanup state, and the evidence file references with hashes. State the result as `met`, `not met` or `not assessed` per objective.

### Reading the result

- A performed restore with a passing integrity check supports check P22 at evidence level `tested` for the stores restored, and `observed-over-time` when records span several periods. It says nothing about stores that were not restored.
- A test that restored into the same account with the same administrator shows the backup is readable. It does not show recovery from loss of that account or of that administrator's credentials; record which scenario the test covered.
- Objectives not met, a failed integrity check, a key dependency on the lost environment, or a restore that needed undocumented manual steps each become a finding, category `data`.
- Hand the dated record to security-operations-cadence for the evidence register and to audit-evidence-and-attestation when a package needs it.
