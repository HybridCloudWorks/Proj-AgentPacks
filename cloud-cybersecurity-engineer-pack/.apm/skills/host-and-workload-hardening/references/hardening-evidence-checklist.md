# Hardening evidence checklist

Use with the workflow in `SKILL.md`. The per-check detail for operating system baselines and serverless functions is in `os-and-serverless-baseline-checks.md`. Provider service names change: confirm each against current provider documentation on the assessment date, and confirm command syntax with `--help` before running anything. The command examples were not re-run against a live account when written.

## 1. Construct map

| Topic | AWS | Azure | Google Cloud |
|---|---|---|---|
| Inventory and patch service | Systems Manager (Fleet Manager, Inventory, Patch Manager) | Azure Update Manager, Azure Resource Graph | VM Manager (OS inventory, patch) |
| Configuration and drift | AWS Config rules, Systems Manager State Manager | Azure Policy with machine configuration | VM Manager OS policies, organization policy |
| Boot integrity | UEFI Secure Boot and NitroTPM on supported instance types and images | Trusted Launch (Secure Boot, vTPM, boot integrity monitoring) | Shielded VM (Secure Boot, vTPM, integrity monitoring) |
| Brokered admin access | Session Manager, EC2 Instance Connect | Azure Bastion, Microsoft Entra login for VMs, just-in-time access | OS Login, Identity-Aware Proxy TCP forwarding |
| Metadata service hardening | IMDSv2 required | Metadata security settings as currently documented | Metadata server settings as currently documented |
| Image pipeline | EC2 Image Builder, AMI sharing and deprecation settings | Azure VM Image Builder, Azure Compute Gallery | Image families, deprecation states, trusted image policy |
| Endpoint and workload protection | GuardDuty runtime monitoring, Inspector | Microsoft Defender for Servers | Security Command Center VM threat and vulnerability features |
| Functions | Lambda | Azure Functions | Cloud Run functions |

## 2. Evidence by check

| # | Check | Evidence that supports a conclusion | Evidence level |
|---|---|---|---|
| H1 | A named baseline with version exists per OS family | The standard itself, with benchmark title, version, profile, and deviation register | documented |
| H2 | Inventory is complete | Provider instance list reconciled with patch service, agent console and configuration service | configuration |
| H3 | Secure boot and measured boot enabled where supported | Instance or image attributes from the provider API | configuration |
| H4 | Hosts meet the baseline | Benchmark scan results with scanner name, content version, host, date | configuration |
| H5 | Deviations are approved | Deviation register entries with owner, reason, expiry, matched to failing items | documented |
| H6 | Patch policy is met | Patch compliance report per segment; oldest missing security update; reboot-pending list | configuration |
| H7 | Patch cadence is sustained | Compliance history or change records across at least one full policy period | observed-over-time |
| H8 | No end-of-support OS or runtime | Inventory versions compared with the vendor's published lifecycle page retrieved on the day | configuration |
| H9 | Endpoint agent present, enforcing and healthy | Agent console export: version, mode, tamper protection, last check-in, per host | configuration |
| H10 | Host telemetry leaves the host | Log agent configuration and a sample of received events in the central store | configuration |
| H11 | No shared accounts, no password SSH, no direct root login | Scan results for the relevant benchmark items; account inventory; SSH daemon settings from scan or image definition | configuration or static |
| H12 | Admin sessions are brokered and recorded | Session service preferences, logging destination, sample session records | configuration, observed-over-time |
| H13 | No long-lived SSH keys in metadata or project-wide settings | Instance and project metadata key listing (key names only), OS Login or equivalent setting | configuration |
| H14 | Images built by a controlled pipeline | Pipeline definition, hardening and test steps, scan gate, publish permissions | static |
| H15 | Images are fresh and old ones retired | Newest image date, oldest running instance launch date, deprecation settings | configuration |
| H16 | Drift is detected and acted on | Policy or configuration compliance results, frequency, recipient, sample of resolved drift | configuration, observed-over-time |
| H17 | Functions use supported runtimes and least-privilege identities | Function configuration export; attached role or identity policy | configuration |
| H18 | Functions hold no plaintext secrets | Environment variable names and secret references (never values) | configuration |
| H19 | Function triggers are authenticated or intentionally public | Trigger and URL authentication settings; resource policy | configuration |

## 3. Reviewed read-only command classes

All are `list`, `describe`, `show` or `get` calls against management services. None logs in to a host or runs code on one. Scope each call explicitly and use the read-only identity provided. Placeholders are fake.

### AWS

```bash
# Managed-instance inventory and patch state
aws ssm describe-instance-information --profile audit-ro --region us-east-1 --output json
aws ssm describe-instance-patch-states --instance-ids i-0123456789abcdef0 \
  --profile audit-ro --region us-east-1 --output json

# Metadata service setting per instance
aws ec2 describe-instances --profile audit-ro --region us-east-1 \
  --query "Reservations[].Instances[].{id:InstanceId,imds:MetadataOptions.HttpTokens,launch:LaunchTime}"
```

Same class: `aws ec2 describe-images --owners self`, `aws imagebuilder list-image-pipelines`, `aws configservice describe-compliance-by-config-rule`, `aws lambda get-policy`, and `aws lambda list-functions` with a `--query` that selects runtime, role and the environment variable names only. `list-functions` and `get-function-configuration` return environment variable values by default, so a names-only projection is required: a `--query` that selects `FunctionName`, `Runtime`, `Role` and only the key names of `Environment.Variables` (the JMESPath `keys()` function; test the expression on a function with no secrets first). An unfiltered call reads secret values and is Level 2.

### Azure

```bash
# Security profile (secure boot, vTPM) and OS per virtual machine
az vm list --subscription 00000000-0000-0000-0000-000000000000 \
  --query "[].{name:name,rg:resourceGroup,secureBoot:securityProfile.uefiSettings.secureBootEnabled,vtpm:securityProfile.uefiSettings.vTpmEnabled}" -o json

# Policy compliance summary, which carries machine configuration results
az policy state summarize --subscription 00000000-0000-0000-0000-000000000000 -o json
```

Same class: `az vm get-instance-view`, `az sig image-version list`, `az functionapp list`, `az functionapp config show`. Patch assessment results are read through Azure Resource Graph (the `resource-graph` CLI extension; installing it is Level 2). `az functionapp config appsettings list` returns setting values, so a names-only projection is required: `--query "[].name"`. An unfiltered call reads secret values and is Level 2.

### Google Cloud

```bash
# Shielded VM settings per instance
gcloud compute instances list --project=example-project \
  --format="table(name,zone,shieldedInstanceConfig.enableSecureBoot,shieldedInstanceConfig.enableVtpm,shieldedInstanceConfig.enableIntegrityMonitoring)"

# OS inventory and patch job history from VM Manager
gcloud compute os-config inventories list --location=us-central1-a --project=example-project
gcloud compute os-config patch-jobs list --project=example-project
```

Same class: `gcloud compute images list --no-standard-images`, `gcloud compute project-info describe` (project-wide metadata, including OS Login and SSH key entries: report key names only), `gcloud compute os-config os-policy-assignments list`, `gcloud functions list`, `gcloud run services list`, and `gcloud functions describe` or `gcloud run services describe` with a `--format` that selects runtime, service account, ingress and environment variable names only. An unfiltered describe returns environment values and is Level 2.

## 4. Not read-only

| Action | Why it is Level 2 |
|---|---|
| SSH, RDP, serial console or session-service login to a host | Interactive access to a system |
| `send-command`, `run-command`, guest policy or startup-script changes | Executes code on hosts |
| Running a benchmark scanner or collection script on a live host | Executes on a system; may change state or load |
| Starting a patch job, patch baseline change, reboot | Changes hosts |
| Enabling secure boot, changing metadata options, assigning a policy | Control change |
| Installing or upgrading an agent, scanner or CLI extension | Installs software |
| Reading function app settings, parameter values or user data that hold secrets, or any unfiltered function or app describe call | Reads secret values |

## 5. Baseline sources

| Source | Use | Retrieve |
|---|---|---|
| CIS Benchmarks | Consensus configuration baselines per OS and platform, with profile levels | https://www.cisecurity.org/cis-benchmarks |
| DISA STIGs and SRGs | Baselines required in US Department of Defense contexts | https://public.cyber.mil/stigs/ |
| Provider hardened images and security baselines | Starting points that still need verification against the chosen benchmark | The provider's documentation and marketplace listing |
| Vendor lifecycle pages | End-of-support dates for operating systems and runtimes | The vendor's own lifecycle page |

Record title, version or release, and retrieval date for each source used. A benchmark version in a scan report that differs from the version in the standard is a finding about the process, not a detail to smooth over.
