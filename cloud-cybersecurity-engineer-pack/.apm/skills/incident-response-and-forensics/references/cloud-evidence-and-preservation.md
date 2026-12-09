# Cloud evidence sources and preservation checklist

Provider facts marked "checked" were confirmed in provider documentation on 2026-12-09. Confirm them again at use time: retention defaults decide what is lost first, and they change. Everything not marked is a pointer to what to look up.

## Order of volatility in a cloud estate

Collect in this order unless the incident commander decides otherwise. Items higher in the list disappear sooner.

| Order | Evidence | Why it is volatile | Action class |
|---|---|---|---|
| 1 | Memory and running state of a compromised workload (processes, connections, loaded modules) | Lost on stop, restart, scale-in or redeploy | Level 2: needs tooling on or beside the workload |
| 2 | Ephemeral compute: containers, functions, autoscaled and spot instances, their local disks | Replaced by the platform without notice | Level 2 to pause scaling or snapshot; Level 1 to export their logs |
| 3 | Active sessions and tokens of the suspected identities | Expire or refresh; revocation changes the record | Level 1 to list; Level 2 to revoke |
| 4 | Logs held only in a short default store | Aged out by the provider | Level 1: export now |
| 5 | Current configuration and metadata of affected resources and identities | Changed by the actor or by containment | Level 1: describe and save before any change |
| 6 | Disk volumes of persistent workloads | Survive until deleted, but altered by continued running | Level 2: snapshot |
| 7 | Centralized logs and archives with long retention | Stable if write-protected | Level 1: export the relevant window. Level 2: place a retention hold or lock (it changes a log setting) |
| 8 | Backups, images, infrastructure code and pipeline history | Stable | Level 1: record versions and hashes |

## Retention facts that set the clock

| Source | Default that matters | Reference |
|---|---|---|
| AWS CloudTrail event history | Checked: 90 days of management events, per Region, no data events. Anything older exists only if a trail or event data store was configured. | <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html> |
| AWS CloudTrail trail files | Checked: integrity validation, when enabled, provides SHA-256 digests signed with RSA, which supports evidence integrity claims. | <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html> |
| Azure Activity log | Checked: 90 days, then deleted, unless exported by a diagnostic setting. | <https://learn.microsoft.com/azure/azure-monitor/fundamentals/activity-log> |
| Microsoft Entra sign-in and audit logs | Checked: 7 days on the Free tier, 30 days on P1 or P2, unless exported. Upgrading a license does not recover expired data. | <https://learn.microsoft.com/entra/identity/monitoring-health/reference-reports-data-retention> |
| Microsoft 365 unified audit log | Checked: Audit (Standard) keeps 180 days for records created on or after 2023-10-17; longer periods depend on licensing. | <https://learn.microsoft.com/purview/audit-log-retention-policies> |
| Google Cloud `_Required` log bucket | Checked: 400 days, not configurable; holds Admin Activity and System Event audit logs. | <https://docs.cloud.google.com/logging/quotas> |
| Google Cloud `_Default` log bucket | Checked: 30 days by default; holds Data Access audit logs when they are enabled, and most other logs. | <https://docs.cloud.google.com/logging/quotas> |
| Flow, DNS, load balancer, object access and Kubernetes audit logs on any provider | Exist only if they were enabled before the incident. Confirm, do not assume. | Provider documentation |
| Identity provider and SaaS audit logs | Retention depends on the vendor and tier. Look it up in the first hour. | Vendor documentation |

## Preservation checklist: read-only steps (Level 1)

Run these with a read-only identity, bounded to the entities and time window in scope. Save raw output, then hash it.

1. Record the collector identity, workstation, tool versions and the time source.
2. Export control plane audit events for the window, for every affected account, subscription or project and for the organization-level store.
3. Export identity evidence: sign-in events, token and session listings, credential and key metadata (ids, creation and last-used times, never the secret values), role and policy bindings, federation and application consent settings.
4. Save the current configuration of each affected resource: instance or workload description, network interfaces, security rules, attached identities, tags, startup configuration, public exposure settings.
5. Export network evidence where it exists: flow logs, DNS query logs, load balancer and gateway logs, firewall logs.
6. Export data access logs for affected stores, and the store's sharing and policy settings.
7. Export Kubernetes audit logs and the relevant object manifests for affected clusters.
8. Export the provider's threat detection findings and posture findings for the window.
9. Record the list of existing snapshots, images and backups with creation times, without creating or deleting any.
10. Hash every exported file with SHA-256, write the EVIDENCE-MANIFEST entry, and verify the hash after copying to the evidence store.

Reviewed read-only examples, one per provider: `aws cloudtrail lookup-events --start-time START --end-time END --lookup-attributes AttributeKey=Username,AttributeValue=NAME`, `az monitor activity-log list --start-time START --end-time END --caller NAME`, `gcloud logging read 'FILTER' --project=PROJECT_ID --freshness=WINDOW --format=json`. Confirm current syntax in the provider's reference before use.

## Preservation checklist: steps that change state (Level 2)

Each of these needs the incident commander's or system owner's decision recorded before it runs, with the target, the time and the way to reverse it.

| Step | Purpose | Consequence to state in the option paper |
|---|---|---|
| Snapshot the disks of an affected workload | Preserve persistent state for examination | Creates billable resources that hold the same sensitive data; must be access-restricted and tagged to the case |
| Capture memory | Preserve running state | Needs an agent or tool on the host, which alters the system; may not be possible on managed services |
| Protect the instance from termination and remove it from scaling groups or load balancers | Stop the platform from destroying evidence | Reduces capacity; may alert the actor |
| Isolate at the network layer by replacing its security rules | Stop attacker traffic while keeping the workload running | Breaks legitimate traffic to that workload; existing tracked connections may persist on some platforms, so confirm behavior in provider documentation |
| Place a retention hold or lock on log and evidence stores | Prevent deletion | Some locks cannot be shortened or removed once set |
| Copy evidence to a separate forensic account, subscription or project | Put it beyond the reach of workload administrators | Cross-boundary copy of sensitive data; record the data-handling basis |
| Export a full disk image out of the cloud | Offline examination | Large transfer of sensitive data; cost and custody implications |

Do not stop, deallocate or delete a compromised workload as a first step. Stopping loses memory and may lose instance-store or ephemeral disks. Deleting loses everything not already preserved.

## Chain of custody record

For each evidence item: item id, description, source system and identifier, collection method and command, collector, collection time (UTC), SHA-256, storage location, each transfer (from, to, time, purpose, hash verified), and access restrictions. Evidence that will go to an external examiner, insurer or law enforcement leaves only on the incident commander's decision, with counsel informed.
