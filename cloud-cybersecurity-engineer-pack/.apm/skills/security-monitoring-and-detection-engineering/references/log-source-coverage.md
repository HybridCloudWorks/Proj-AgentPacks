# Log source coverage matrix

Use this as the starting inventory. Provider names, defaults and retention change: the facts marked "checked" were confirmed in provider documentation on 2026-12-09 and must be confirmed again before they are cited. Everything else is a prompt for what to look up, not a statement of current behavior.

## How to record each row

| Field | Meaning |
|---|---|
| `layer` | One of the layers below |
| `source` | The provider's name for the log |
| `enabled_scope` | Where it is on: organization, every account or subscription or project, some, none |
| `destination` | Central store, provider default store only, or none |
| `retention` | Period in the central store and in the default store |
| `integrity` | Write protection, separation from workload administrators, validation |
| `health_monitor` | Whether silence or disablement raises an alert |
| `status` | `covered`, `partial`, `at-risk` (default store only), `missing`, `not reviewed` (the source was not looked at; say why) |
| `evidence` | Command or query, target, time, evidence level |

## AWS

| Layer | Source to look for | Notes |
|---|---|---|
| Control plane audit | CloudTrail management events, through an organization trail or a CloudTrail Lake event data store | Checked: event history keeps 90 days of management events, per Region and per account, and holds no data events (<https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html>). Event history alone is `at-risk`. |
| Integrity | CloudTrail log file integrity validation | Checked: digest files use SHA-256 hashing and SHA-256 with RSA signing (<https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html>). |
| Identity | Sign-in, federation, role assumption and access key events in CloudTrail; IAM Identity Center events; the external identity provider's own logs | Root user activity deserves its own detection. |
| Data access | CloudTrail data events for object stores, functions and other supported resources; object store access logs | Off unless selected; record the decision and cost owner. |
| Network flow | VPC Flow Logs | Confirm which VPCs, subnets or interfaces, and whether rejected traffic is included. |
| DNS | Route 53 Resolver query logging | Confirm per VPC association. |
| Workload | Operating system and application logs through the agent in use; managed threat detection findings such as GuardDuty | Findings are alerts, not raw logs; keep both. |
| Kubernetes audit | EKS control plane logging, audit log type | Off by default per cluster; confirm. |

Read-only checks: `aws cloudtrail describe-trails`, `aws cloudtrail get-trail-status --name TRAIL_NAME`, `aws cloudtrail get-event-selectors --trail-name TRAIL_NAME`, `aws ec2 describe-flow-logs`.

## Azure and Microsoft Entra

| Layer | Source to look for | Notes |
|---|---|---|
| Control plane audit | Azure Activity log, exported with a diagnostic setting | Checked: kept 90 days, then deleted, unless exported (<https://learn.microsoft.com/azure/azure-monitor/fundamentals/activity-log>). It does not record requests rejected before an operation starts, and does not usually record reads. |
| Identity | Microsoft Entra sign-in logs and audit logs, exported with diagnostic settings; Microsoft Graph activity logs | Checked: audit and sign-in logs are kept 7 days on Free and 30 days on P1 or P2; Graph activity logs are not retained unless exported (<https://learn.microsoft.com/entra/identity/monitoring-health/reference-reports-data-retention>). |
| Data access | Resource logs (data plane) for key vaults, storage accounts, databases | Checked: not collected by default; each needs a diagnostic setting (same Activity log page). |
| Network flow | Virtual network flow logs | Checked: NSG flow logs retire on 2027-09-30 and no new ones can be created; an estate still relying on them has a dated gap (<https://learn.microsoft.com/azure/network-watcher/nsg-flow-logs-migrate>). |
| DNS | DNS query logging for the resolver in use | Look up the current feature name and scope before assessing. |
| Workload | Azure Monitor agent data, Defender for Cloud alerts | Confirm which plans are on and where alerts are exported. |
| Kubernetes audit | AKS control plane resource logs, audit categories | Needs a diagnostic setting per cluster. |
| SaaS | Microsoft 365 unified audit log (Purview Audit) | Checked: Audit (Standard) default retention is 180 days for records created on or after 2023-10-17 (<https://learn.microsoft.com/purview/audit-log-retention-policies>). It is separate from Entra logs. |

Read-only checks: `az monitor diagnostic-settings subscription list`, `az monitor diagnostic-settings list --resource RESOURCE_ID`, `az network watcher flow-log list --location REGION`.

## Google Cloud

| Layer | Source to look for | Notes |
|---|---|---|
| Control plane audit | Cloud Audit Logs: Admin Activity, System Event, Policy Denied | Checked: Admin Activity and System Event are always written and cannot be disabled; Policy Denied is generated by default but can be excluded from storage (<https://docs.cloud.google.com/logging/docs/audit>). |
| Data access | Cloud Audit Logs: Data Access | Checked: must be enabled for most services; BigQuery writes them by default (same page). |
| Retention | Log buckets | Checked: `_Required` keeps 400 days and is not configurable; `_Default` keeps 30 days by default; project buckets can be set from 1 to 3650 days (<https://docs.cloud.google.com/logging/quotas>). |
| Centralization | Aggregated sink at organization or folder level to a central log bucket or other destination | Confirm child resources are included and exclusions are reviewed. |
| Identity | Sign-in and administration audit logs of the identity service in use (Cloud Identity or Google Workspace, or the external provider) | Confirm they are shared with or exported to the central store. |
| Network flow | VPC Flow Logs per subnet | Confirm sampling rate; a low sample is `partial`. |
| DNS | Cloud DNS logging | Enabled per network through a DNS policy; confirm. |
| Workload | Ops Agent data, Security Command Center findings | Confirm the tier and the export of findings. |
| Kubernetes audit | GKE audit logs, delivered through Cloud Audit Logs | Data Access settings affect which read operations appear. |

Read-only checks: `gcloud logging sinks list --organization=ORG_ID`, `gcloud logging buckets list --project=PROJECT_ID`, `gcloud projects get-iam-policy PROJECT_ID --format=json` (inspect `auditConfigs`).

## Identity provider, SaaS and delivery systems

| Layer | What to confirm |
|---|---|
| Identity provider | Authentication, administration, policy change, application assignment and token events are exported to the central store; retention in the provider is known |
| Source control and CI/CD | Organization audit log, pipeline run logs, secret and variable changes, runner registration |
| SaaS with sensitive data | Admin and data access audit logs exist at the purchased tier and can be exported; many tiers do not include them |
| Hybrid links | VPN, private connectivity, firewall and proxy logs reach the central store |

## API gateway and AI application sources

Record each with the same fields as any other source. Provider feature names and defaults differ and change: look each one up before assessing, and treat nothing in this table as a statement of a current default.

| Layer | Source to look for | What to confirm |
|---|---|---|
| API gateway access | Access or request logs of the managed gateway or ingress in use (for example Amazon API Gateway access logging, Azure API Management diagnostic logs, Google Cloud API Gateway or Apigee logs) | On for every stage or API, not only production; fields include caller identity or key id, source address, route, method, status, latency and request id; delivered to the central store |
| API gateway execution and policy | Execution or policy trace logs, authorizer results, throttling and quota rejections, web application firewall logs in front of the gateway | Authorization failures and throttled calls are logged with the caller; full request and response body logging is off or redacted, because bodies carry personal data, tokens and secrets |
| API gateway control plane | Audit events for changes to routes, authorizers, API keys, usage plans, custom domains and resource policies | Present in the control plane audit log and covered by a detection for unauthenticated routes and removed authorizers |
| API identity | Token issuance and validation events from the authorization server; API key creation and use | Correlates with gateway logs by client id or key id; key ids only, never key values |
| AI model invocation | The provider's model invocation or request logging for the managed model service in use | Whether it is enabled, for which models and accounts, where it is delivered, and whether prompt and response content is captured. Content capture is a data decision with an owner: it can hold personal data and secrets, so restrict access, set retention and record the decision |
| AI application | The application's own structured log per request: session and user id, model and version, system prompt version (id or hash, not text), retrieval sources consulted, guardrail or content filter verdicts, token counts, refusals and errors | One request can be followed end to end by a correlation id; filter and guardrail blocks are logged as events a detection can use |
| Agent tool use | One event per tool or MCP server call: the agent identity, the tool, the target, a summary or hash of arguments, the approval decision where a human gate exists, the result status | Consequential actions are attributable to an agent run and a human approval; tool credentials are never logged |
| Retrieval and knowledge stores | Data access logs of the vector store, search index and document stores behind retrieval, and ingestion pipeline logs | Writes to the knowledge base are logged with the writer identity, since poisoned content enters there |
| AI control plane | Audit events for changes to model access, guardrail and filter configuration, agent definitions, tool registrations and invocation-logging settings | Disabling invocation logging or a guardrail raises an alert, as disabling a trail does |

Detection content that uses these sources is in `high-value-cloud-detections.md` where it is cloud-generic; AI-specific abuse cases come from ai-and-agent-security-assessment and API abuse cases from api-security-assessment.

## Cross-cutting checks

1. Is there one place where a responder can query all of the above, with UTC timestamps?
2. Can an administrator of a workload account delete or shorten the central archive? If yes, integrity is `partial`.
3. Does disabling or deleting a trail, diagnostic setting or sink raise an alert within minutes?
4. Is there a monitor for a source that stops sending?
5. Does retention meet the longest applicable obligation, confirmed through control-framework-mapping?
6. Is the cost of data access logging a recorded decision with an owner, or an accident?
