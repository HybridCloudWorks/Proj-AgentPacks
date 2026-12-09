# Azure read-only evidence commands

Reviewed examples, one or two per domain. They are patterns, not a catalog. Before the first use of any command, read `az GROUP COMMAND --help` and confirm the flags and output fields, because both change between CLI versions. Last reviewed 2026-12-09; none of these were executed against a live tenant during review, so discover each response shape with one item before trusting a projection.

Conventions used in every example:

- `SUB_ID` is a placeholder subscription id (for example `00000000-0000-0000-0000-000000000000`), `MG_ID` a management group id, `RG` a resource group. Every command names its scope; none relies on the default subscription.
- `--query` (JMESPath) projects only the fields needed. Use `--output table` or `json` for the report.
- Microsoft Graph requests use `az rest` with `$select` and `$top`. Keep the URL in single quotes in a POSIX shell so `$select` is not expanded; in PowerShell use single quotes as well.
- Every command here is a read-only call and nothing here returns a secret value. One exception to "Level 1": `az graph query` belongs to the `resource-graph` extension, which the CLI may install on first use. Installing an extension is Level 2, so check `az extension list` first and, if it is absent, ask for approval or use the core `list` commands instead.

## Identity check (run first)

```
az account show --query "{tenant:tenantId,subscription:id,name:name,type:user.type}"
```

Proves which tenant and subscription the session points at. Stop if either is not in scope. The signed-in name is personal data; keep it out of the report unless the user wants it.

## 1. Organization guardrails and policy

```
az account management-group show --name MG_ID --expand --query "{name:displayName,children:children[].{name:displayName,type:type}}"
az policy assignment list --scope /subscriptions/SUB_ID --query "[].{name:displayName,enforcement:enforcementMode,definition:policyDefinitionId}"
```

The first proves where subscriptions sit in the hierarchy. The second proves which policies and initiatives apply and whether they enforce (`Default`) or only evaluate (`DoNotEnforce`). Follow with `az policy state summarize --subscription SUB_ID` for non-compliant counts, and `az policy exemption list` for waivers. Evidence level: `configuration`.

## 2. Identity and access

```
az role assignment list --subscription SUB_ID --all --query "[?roleDefinitionName=='Owner' || roleDefinitionName=='User Access Administrator'].{role:roleDefinitionName,type:principalType,scope:scope}"
az rest --method get --url 'https://graph.microsoft.com/v1.0/identity/conditionalAccess/policies?$select=displayName,state'
```

The first proves how many principals of each type hold the most powerful resource roles and at what scope (principal names are omitted on purpose). The second lists Conditional Access policies and whether each is enabled, report-only or disabled; it needs a directory role such as `Security Reader` or `Global Reader`, or the `Policy.Read.All` permission. Read a single policy to see its conditions and exclusions. Evidence level: `configuration`.

## 3. Network exposure

```
az graph query -q "Resources | where type =~ 'microsoft.network/networksecuritygroups' | mv-expand r = properties.securityRules | where r.properties.access =~ 'Allow' and r.properties.direction =~ 'Inbound' and r.properties.sourceAddressPrefix in ('*','0.0.0.0/0','Internet') | project nsg = name, resourceGroup, rule = tostring(r.name), ports = tostring(r.properties.destinationPortRange)" --subscriptions SUB_ID --first 100
az network public-ip list --subscription SUB_ID --query "[].{name:name,rg:resourceGroup,attachedTo:ipConfiguration.id,sku:sku.name}"
```

The first finds inbound allow rules from any internet source; it needs the `resource-graph` extension (check `az extension list` before running, because first use installs it). Without the extension, use `az network nsg list --subscription SUB_ID` and read rules per group. It proves that configuration allows reachability, not that a service answers. The second inventories public addresses and what they attach to. Evidence level: `configuration`.

## 4. Compute and workload baseline

```
az vm list --subscription SUB_ID --query "[].{name:name,rg:resourceGroup,securityType:securityProfile.securityType,identity:identity.type,os:storageProfile.osDisk.osType}"
az security assessment list --subscription SUB_ID --query "[?status.code=='Unhealthy'].{name:displayName,resource:resourceDetails.id}"
```

The first proves trusted launch and managed identity use per machine. The second lists unhealthy Defender for Cloud assessments, which include update, endpoint protection and vulnerability items; the output can be large, so filter by display name once the names in use are known. Evidence level: `configuration`.

## 5. Data stores, encryption and public access

```
az storage account list --subscription SUB_ID --query "[].{name:name,anonymousBlob:allowBlobPublicAccess,sharedKey:allowSharedKeyAccess,minTls:minimumTlsVersion,publicNetwork:publicNetworkAccess,httpsOnly:enableHttpsTrafficOnly}"
az sql server list --subscription SUB_ID --query "[].{name:name,rg:resourceGroup,publicNetwork:publicNetworkAccess,minTls:minimalTlsVersion}"
```

Proves, per account or server, whether anonymous access, shared keys, weak TLS or public network access are allowed. Do not list containers or blobs and do not list account keys. Evidence level: `configuration`.

## 6. Key and secret management

```
az keyvault list --subscription SUB_ID --query "[].{name:name,rg:resourceGroup}"
az keyvault show --name VAULT_NAME --subscription SUB_ID --query "properties.{rbac:enableRbacAuthorization,purgeProtection:enablePurgeProtection,softDeleteDays:softDeleteRetentionInDays,publicNetwork:publicNetworkAccess,defaultAction:networkAcls.defaultAction}"
```

Proves the authorization model, deletion protection and network restriction of each vault. Listing secret or key metadata (`az keyvault secret list`) is a data-plane read that returns names and expiry, not values; run it only if the scope allows it. Never run `az keyvault secret show` or any download command. Evidence level: `configuration`.

## 7. Logging, audit trail and retention

```
az monitor diagnostic-settings subscription list --subscription SUB_ID --query "value[].{name:name,workspace:workspaceId,storage:storageAccountId,eventHub:eventHubAuthorizationRuleId}"
az monitor activity-log list --subscription SUB_ID --offset 7d --max-events 20 --query "[?contains(operationName.value,'diagnosticSettings/delete')].{time:eventTimestamp,operation:operationName.value,status:status.value}"
```

The first proves whether the subscription activity log is exported and where. The second is a bounded log read (seven days, twenty events) looking for deleted diagnostic settings; the caller field is left out because it is personal data. Workspace retention comes from `az monitor log-analytics workspace show`. Evidence level: `configuration`; a sample taken across a period supports `observed-over-time`.

## 8. Threat detection and posture services

```
az security pricing list --subscription SUB_ID --query "value[].{plan:name,tier:pricingTier,subPlan:subPlan}"
az security regulatory-compliance-standards list --subscription SUB_ID --query "[].{standard:name,state:state,passed:passedControls,failed:failedControls,skipped:skippedControls}"
```

The first proves which Defender plans are on (`Standard`) or off (`Free`) for the subscription. The second proves which standards are assigned and their control counts; drill in with `az security regulatory-compliance-controls list --standard-name NAME`. Evidence level: `configuration`.

## 9. Backup and recovery protection

```
az backup vault list --subscription SUB_ID --query "[].{name:name,rg:resourceGroup,location:location}"
az backup vault backup-properties show --name VAULT_NAME --resource-group RG --subscription SUB_ID
```

The first inventories Recovery Services vaults. The second shows soft delete state and storage redundancy for one vault; inspect the shape once, then project the fields needed. Use `az backup item list` to prove which workloads are protected. None of this proves that a restore works. Evidence level: `configuration`.

## 10. Incident readiness

```
az security contact list --subscription SUB_ID --query "[].{name:name,alertNotifications:alertNotifications,roles:notificationsByRole}"
az rest --method get --url 'https://graph.microsoft.com/v1.0/roleManagement/directory/roleAssignments?$filter=roleDefinitionId eq ''62e90394-69f5-4237-9190-012177145e10''&$select=principalId,directoryScopeId'
```

The first proves alert notification is configured, without printing addresses. The second counts active Global Administrator assignments by principal id (that role template id is the well-known built-in value; confirm it in the Entra built-in roles reference); compare the count with the documented emergency access accounts. Reading eligible assignments needs the Privileged Identity Management endpoints and `RoleManagement.Read.Directory`. Evidence level: `configuration`.

## Recording a permission gap

When a command returns `AuthorizationFailed` or Graph returns `Authorization_RequestDenied`, record: the command, the operation named in the error, the domain blocked, and the least-privileged read grant that would close it. Mark the affected checks `Not Assessed`. Do not switch identity and do not activate an eligible role.
