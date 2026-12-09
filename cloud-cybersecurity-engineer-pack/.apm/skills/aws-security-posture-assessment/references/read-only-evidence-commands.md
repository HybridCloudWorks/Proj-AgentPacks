# AWS read-only evidence commands

Reviewed examples, one or two per domain. They are patterns, not a catalog. Before the first use of any command, read `aws SERVICE COMMAND help` and confirm the flags, because syntax and output fields change. Last reviewed 2026-12-09; none of these were executed against a live account during review.

Conventions used in every example:

- `ASSESS_RO` is a named profile for the read-only assessment role. `111122223333` is a placeholder account id. `eu-west-1` stands for one in-scope Region; repeat per in-scope Region, never for all Regions by default.
- Every command carries `--profile` and, for regional services, `--region`.
- `--query` projects only the fields needed. `--max-items` caps the result. `--output json` or `table` is chosen for the report.
- Quoting is shown for a POSIX shell. In PowerShell, keep the `--query` expression in single quotes and re-check JSON arguments.
- Every command here is Level 1 (read-only). Nothing here returns a secret value.

## Identity check (run first)

```
aws sts get-caller-identity --profile ASSESS_RO --query "{Account:Account,Arn:Arn}"
```

Proves which account and role the evidence comes from. Stop if the account is not in scope.

## 1. Organization guardrails and policy

```
aws organizations list-roots --profile ASSESS_RO --query "Roots[].{Id:Id,PolicyTypes:PolicyTypes}"
aws organizations list-policies --filter SERVICE_CONTROL_POLICY --profile ASSESS_RO --query "Policies[].{Id:Id,Name:Name,AwsManaged:AwsManaged}"
```

Proves which policy types are enabled at the root and which service control policies exist. Repeat the second command with `RESOURCE_CONTROL_POLICY` and with the declarative policy type name shown by `help`. Follow with `list-targets-for-policy` to prove attachment; a policy that is attached nowhere limits nothing. Needs an identity in the management account or a delegated administrator. Evidence level: `configuration`.

## 2. Identity and access

```
aws iam get-account-summary --profile ASSESS_RO --query "SummaryMap.{RootAccessKeys:AccountAccessKeysPresent,RootMfa:AccountMFAEnabled,Users:Users,Roles:Roles}"
aws accessanalyzer list-analyzers --profile ASSESS_RO --region eu-west-1 --query "analyzers[].{Name:name,Type:type,Status:status}"
```

The first proves whether the root user has access keys and MFA and how many IAM users exist. The second proves whether external-access and unused-access analyzers exist; read their findings with `list-findings-v2` and a status filter. `aws iam get-credential-report` reads an existing report (it holds credential metadata such as key age, not secrets); generating a fresh report is a write-class call, so propose it first. Evidence level: `configuration`.

## 3. Network exposure

```
aws ec2 describe-security-groups --profile ASSESS_RO --region eu-west-1 --filters Name=ip-permission.cidr,Values=0.0.0.0/0 --query "SecurityGroups[].{Id:GroupId,Vpc:VpcId,Name:GroupName}" --max-items 100
aws ec2 describe-flow-logs --profile ASSESS_RO --region eu-west-1 --query "FlowLogs[].{Resource:ResourceId,Status:FlowLogStatus,Destination:LogDestinationType}"
```

The first lists groups with any rule open to the whole IPv4 internet; repeat with `ip-permission.ipv6-cidr` and `::/0`, then describe the listed groups to read ports. It proves that configuration allows reachability, not that a service answers. The second proves flow log coverage. Evidence level: `configuration`.

## 4. Compute and workload baseline

```
aws ec2 describe-instances --profile ASSESS_RO --region eu-west-1 --filters Name=metadata-options.http-tokens,Values=optional --query "Reservations[].Instances[].{Id:InstanceId,Subnet:SubnetId,Profile:IamInstanceProfile.Arn}" --max-items 100
aws ssm describe-instance-information --profile ASSESS_RO --region eu-west-1 --query "InstanceInformationList[].{Id:InstanceId,Ping:PingStatus,Platform:PlatformName}" --max-items 100
```

The first lists instances that still accept IMDSv1. The second proves which instances are managed and therefore patch-reportable; unmanaged instances are a coverage gap. Evidence level: `configuration`.

## 5. Data stores, encryption and public access

```
aws s3control get-public-access-block --account-id 111122223333 --profile ASSESS_RO --query "PublicAccessBlockConfiguration"
aws rds describe-db-instances --profile ASSESS_RO --region eu-west-1 --query "DBInstances[].{Id:DBInstanceIdentifier,Public:PubliclyAccessible,Encrypted:StorageEncrypted,Backup:BackupRetentionPeriod}"
```

The first proves the account-level Block Public Access setting (an error stating that no configuration exists means it is not set). The second proves database exposure, encryption and backup retention. Do not list or read object contents. Evidence level: `configuration`.

## 6. Key and secret management

```
aws kms get-key-rotation-status --key-id KEY_ID --profile ASSESS_RO --region eu-west-1 --query "{Rotation:KeyRotationEnabled}"
aws secretsmanager list-secrets --profile ASSESS_RO --region eu-west-1 --query "SecretList[].{Name:Name,Rotation:RotationEnabled,LastRotated:LastRotatedDate,LastAccessed:LastAccessedDate}" --max-items 100
```

The first proves rotation for one customer managed key (get key ids from `aws kms list-keys`). The second reads metadata only. Never run `get-secret-value`, `get-parameter --with-decryption` or `decrypt`. Evidence level: `configuration`.

## 7. Logging, audit trail and retention

```
aws cloudtrail describe-trails --profile ASSESS_RO --region eu-west-1 --query "trailList[].{Name:Name,MultiRegion:IsMultiRegionTrail,Org:IsOrganizationTrail,Validation:LogFileValidationEnabled,Kms:KmsKeyId,Bucket:S3BucketName}"
aws cloudtrail lookup-events --profile ASSESS_RO --region eu-west-1 --lookup-attributes AttributeKey=EventName,AttributeValue=StopLogging --start-time 2026-12-02T00:00:00Z --end-time 2026-12-09T00:00:00Z --max-items 20 --query "Events[].{Time:EventTime,Name:EventName}"
```

The first proves trail design; follow with `get-trail-status --name TRAIL_ARN` to prove it is logging now. The second is a bounded log read (one event name, seven days, twenty results) showing whether and when logging was stopped in the window. The projection leaves out `Username` on purpose: principal names are personal data. Report the count and times; if the owner needs to know who, read the principal in a separate, approved step and redact it in the report. Evidence level: `configuration`; a sample taken across a period supports `observed-over-time`.

## 8. Threat detection and posture services

```
aws securityhub get-enabled-standards --profile ASSESS_RO --region eu-west-1 --query "StandardsSubscriptions[].{Arn:StandardsArn,Status:StandardsStatus}"
aws securityhub get-findings --profile ASSESS_RO --region eu-west-1 --filters '{"SeverityLabel":[{"Value":"CRITICAL","Comparison":"EQUALS"}],"RecordState":[{"Value":"ACTIVE","Comparison":"EQUALS"}],"WorkflowStatus":[{"Value":"NEW","Comparison":"EQUALS"}]}' --max-items 50 --query "Findings[].{Control:Compliance.SecurityControlId,Title:Title,Resource:Resources[0].Id,Account:AwsAccountId}"
```

The first proves which Security Hub CSPM standards and versions are enabled. The second reads active Critical control findings in the AWS Security Finding Format; `get-findings-v2` reads the OCSF findings of the unified AWS Security Hub when that is enabled. Also run `aws guardduty list-detectors` per in-scope Region; an empty list means no detector there. Evidence level: `configuration`.

## 9. Backup and recovery protection

```
aws backup list-backup-vaults --profile ASSESS_RO --region eu-west-1 --query "BackupVaultList[].{Name:BackupVaultName,Locked:Locked,MinDays:MinRetentionDays,Points:NumberOfRecoveryPoints}"
aws backup list-protected-resources --profile ASSESS_RO --region eu-west-1 --query "Results[].{Type:ResourceType,Last:LastBackupTime}" --max-items 100
```

Proves that vaults exist, whether they are locked against deletion, and which resource types have recent recovery points. It does not prove that a restore works. Evidence level: `configuration`.

## 10. Incident readiness

```
aws account get-alternate-contact --alternate-contact-type SECURITY --profile ASSESS_RO --query "AlternateContact.AlternateContactType"
aws iam list-roles --profile ASSESS_RO --path-prefix /security/ --query "Roles[].{Name:RoleName,LastUsed:RoleLastUsed.LastUsedDate}"
```

The first proves a security contact is registered without printing the person's details (a not-found error means none is set). The second looks for responder or break-glass roles under an agreed path; adjust the path to the organization's naming. Evidence level: `configuration`.

## Recording a permission gap

When a command returns `AccessDenied`, record: the command, the API action named in the error, the domain blocked, and the least-privileged read grant that would close it. Mark the affected checks `Not Assessed`. Do not switch to another identity.
