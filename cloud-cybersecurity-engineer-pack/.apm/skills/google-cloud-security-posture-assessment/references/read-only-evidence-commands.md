# Google Cloud read-only evidence commands

Reviewed examples, one or two per domain. They are patterns, not a catalog. Before the first use of any command, read `gcloud help GROUP COMMAND` for the exact leaf command and confirm flags and output fields, because both change between CLI versions. Last reviewed 2026-12-09; none of these were executed against a live organization during review, so discover each response shape with `--limit=1 --format=json` before trusting a projection.

Conventions used in every example:

- `ORG_ID` is a placeholder organization id (for example `123456789012`), `PROJECT_ID` a project id (for example `example-project`), `SA_EMAIL` a service account email. Every command names its scope; none relies on the active configuration.
- Add `--impersonate-service-account=READ_ONLY_SA_EMAIL` when the user supplied a dedicated read-only service account.
- `--format` projects only the fields needed, `--filter` narrows server-side where supported, `--limit` caps the result.
- Every command here is Level 1 (read-only). Nothing here returns a secret value.

## Identity check (run first)

```
gcloud auth list --filter=status:ACTIVE --format="value(account)"
gcloud organizations describe ORG_ID --format="value(name,displayName)"
```

Proves which identity is active and that it can see the organization in scope. Stop if either is unexpected. The account email is personal data unless it is a service account.

## 1. Organization guardrails and policy

```
gcloud org-policies list --organization=ORG_ID --format="table(constraint,etag)"
gcloud org-policies describe iam.disableServiceAccountKeyCreation --project=PROJECT_ID --effective --format="yaml(spec.rules)"
```

The first lists constraints with a policy set at the organization. The second proves the effective value of one constraint on one project after inheritance; repeat for the constraints on the checklist. Perimeters: `gcloud access-context-manager perimeters list --policy=POLICY_ID --format="table(name.basename(),title,status.restrictedServices.len(),useExplicitDryRunSpec)"`. Evidence level: `configuration`.

## 2. Identity and access

```
gcloud asset search-all-iam-policies --scope=organizations/ORG_ID --query="policy:(roles/owner OR roles/editor)" --limit=100 --format="table(resource,assetType,policy.bindings.role)"
gcloud iam service-accounts keys list --iam-account=SA_EMAIL --managed-by=user --project=PROJECT_ID --format="table(name.basename(),validAfterTime,validBeforeTime,disabled)"
```

The first finds every resource where a basic role is bound, in one scoped search (members are left out of the projection; read them only for the bindings that matter). Repeat with `--query="policy:(allUsers OR allAuthenticatedUsers)"` for public bindings. The second lists user-managed keys and their age for one service account; it shows key ids, never key material. Evidence level: `configuration`.

## 3. Network exposure

```
gcloud compute firewall-rules list --project=PROJECT_ID --filter="direction=INGRESS AND disabled=false AND sourceRanges:(0.0.0.0/0)" --format="table(name,network.basename(),allowed[].map().firewall_rule().list():label=ALLOW,targetTags.list(),logConfig.enable)" --limit=100
gcloud compute instances list --project=PROJECT_ID --filter="networkInterfaces.accessConfigs.natIP:*" --format="table(name,zone.basename(),status)" --limit=100
```

The first lists enabled ingress rules open to the whole IPv4 internet with their protocols and ports. Also read hierarchical firewall policies (`gcloud compute firewall-policies list --organization=ORG_ID`) and network firewall policies, which are evaluated as well. It proves that configuration allows reachability, not that a service answers. The second lists instances with an external address. Evidence level: `configuration`.

## 4. Compute and workload baseline

```
gcloud compute instances list --project=PROJECT_ID --format="table(name,zone.basename(),shieldedInstanceConfig.enableSecureBoot,serviceAccounts[].email.list(),serviceAccounts[].scopes.list())" --limit=100
gcloud compute project-info describe --project=PROJECT_ID --format="json(commonInstanceMetadata.items[].key)"
```

The first proves secure boot and which service account and scopes each instance runs with. The second lists project metadata keys only (for example whether OS Login is set or project-wide SSH keys exist); never print metadata values, which can hold secrets. Evidence level: `configuration`.

## 5. Data stores, encryption and public access

```
gcloud storage buckets list --project=PROJECT_ID --format="table(name,location,public_access_prevention,uniform_bucket_level_access,default_kms_key)"
gcloud sql instances list --project=PROJECT_ID --format="table(name,region,settings.ipConfiguration.ipv4Enabled,settings.ipConfiguration.sslMode,settings.backupConfiguration.enabled)"
```

The first proves public access prevention and uniform access per bucket (confirm the field names from a one-item JSON read, since output keys have changed across versions). The second proves public IP, TLS mode and backup setting per database instance. Do not list objects or query tables. Evidence level: `configuration`.

## 6. Key and secret management

```
gcloud kms keys list --keyring=KEY_RING --location=LOCATION --project=PROJECT_ID --format="table(name.basename(),purpose,rotationPeriod,nextRotationTime,primary.protectionLevel,primary.state)"
gcloud secrets list --project=PROJECT_ID --format="table(name.basename(),createTime,rotation.nextRotationTime,replication.automatic)" --limit=100
```

The first proves rotation and protection level for the keys in one key ring (find key rings with `gcloud kms keyrings list --location=LOCATION --project=PROJECT_ID`). The second reads secret metadata only. Never run `gcloud secrets versions access` or any decrypt command. Evidence level: `configuration`.

## 7. Logging, audit trail and retention

```
gcloud logging sinks list --organization=ORG_ID --format="table(name,destination,includeChildren,filter)"
gcloud logging read 'protoPayload.methodName="SetIamPolicy" AND resource.type="project"' --project=PROJECT_ID --freshness=7d --limit=20 --format="table(timestamp,protoPayload.serviceName,protoPayload.status.code)"
```

The first proves whether an aggregated organization sink exists and whether it includes child resources. The second is a bounded log read (one method, seven days, twenty entries) showing recent IAM policy changes; the principal email is left out because it is personal data. Data Access audit configuration comes from `gcloud projects get-iam-policy PROJECT_ID --format="yaml(auditConfigs)"`, and retention from `gcloud logging buckets list --project=PROJECT_ID --location=global --format="table(name.basename(),retentionDays,locked)"`. Evidence level: `configuration`; a sample taken across a period supports `observed-over-time`.

## 8. Threat detection and posture services

```
gcloud scc findings list organizations/ORG_ID --location=global --filter='state="ACTIVE" AND severity="CRITICAL"' --limit=50 --page-size=50 --format="table(finding.category,finding.resourceName,finding.eventTime)"
gcloud services list --enabled --project=PROJECT_ID --filter="config.name:securitycenter.googleapis.com" --format="value(config.name)"
```

The first reads active Critical findings across the organization; the parent can also be `folders/FOLDER_ID` or `projects/PROJECT_ID`. Field paths differ between API versions, so confirm with one finding in JSON. The second checks that the Security Command Center API is enabled in a project. Read the tier and activation level in the Security Command Center settings; a tier limits which services produce findings. Evidence level: `configuration`.

## 9. Backup and recovery protection

```
gcloud storage buckets describe gs://BUCKET_NAME --format="json(versioning_enabled,soft_delete_policy,retention_policy)"
gcloud compute resource-policies list --project=PROJECT_ID --format="table(name,region.basename(),snapshotSchedulePolicy.retentionPolicy.maxRetentionDays)"
```

The first proves versioning, soft delete and retention on one bucket. The second proves snapshot schedules and their retention. Cloud SQL backup settings were read in domain 5. If the Backup and DR Service is used, read its backup vaults with the `gcloud backup-dr` group after confirming the command in `gcloud help`. None of this proves that a restore works. Evidence level: `configuration`.

## 10. Incident readiness

```
gcloud essential-contacts list --organization=ORG_ID --format="table(notificationCategorySubscriptions.list(),validationState)"
gcloud asset search-all-iam-policies --scope=organizations/ORG_ID --query="policy:roles/resourcemanager.organizationAdmin" --limit=20 --format="table(resource,policy.bindings.role)"
```

The first proves that a contact subscribes to the security category, without printing addresses. The second locates where the Organization Administrator role is bound; compare the holders with the documented break-glass and administrator groups. Evidence level: `configuration`.

## Recording a permission gap

When a command returns `PERMISSION_DENIED`, record: the command, the permission named in the error, the domain blocked, and the least-privileged predefined viewer role that includes it. When a command reports a disabled API, record the API and the domain blocked. Mark the affected checks `Not Assessed`. Do not switch identity and do not enable anything.
