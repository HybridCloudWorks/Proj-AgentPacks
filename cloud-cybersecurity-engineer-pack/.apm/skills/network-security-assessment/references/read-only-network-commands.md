# Read-only network commands

These are examples of the Level 1 command class: `list`, `describe`, `show` and `get` calls that return configuration and change nothing. They are a starting point, not a catalog.

Rules for every command:

- Run only against the accounts, subscriptions and projects named in the assignment, with the read-only identity the user provided.
- Name the scope explicitly (`--profile` and `--region`, `--subscription`, `--project`). Never rely on an ambient default.
- Confirm the subcommand and flags with `--help` first. Syntax changes between CLI versions, and these examples were not re-run against a live account when written.
- Write output to the evidence folder, record the command, time and identity, and do not paste raw output into a report.
- If a command name contains `create`, `update`, `delete`, `put`, `set`, `add`, `remove`, `attach`, `authorize`, `revoke`, `start` or `run`, it is not in this class.
- An extension or plugin that is not installed stays not installed: installing one is Level 2.

The placeholders below are fake: account `111122223333`, subscription `00000000-0000-0000-0000-000000000000`, project `example-project`.

## AWS

```bash
# Stateful rules that allow any IPv4 source
aws ec2 describe-security-groups --profile audit-ro --region us-east-1 \
  --filters Name=ip-permission.cidr,Values=0.0.0.0/0 --output json

# Stateless subnet rules, routes and where flow logs exist
aws ec2 describe-network-acls --profile audit-ro --region us-east-1 --output json
aws ec2 describe-route-tables --profile audit-ro --region us-east-1 --output json
aws ec2 describe-flow-logs --profile audit-ro --region us-east-1 --output json
```

Same class, for the other evidence in the checklist: `describe-vpc-endpoints`, `describe-vpc-peering-connections`, `describe-transit-gateway-attachments`, `describe-network-interfaces`, `describe-vpn-connections` under `aws ec2`; `aws elbv2 describe-load-balancers` and `describe-listeners`; `aws wafv2 list-web-acls`; `aws acm list-certificates`; `aws route53 list-hosted-zones`; `aws route53resolver list-resolver-query-log-configs`; `aws network-firewall list-firewalls`.

Repeat per region in scope. A single-region read is not account coverage.

## Azure

```bash
# Network security groups and their rules, defaults included
az network nsg list --subscription 00000000-0000-0000-0000-000000000000 --output json
az network nsg rule list --resource-group rg-example --nsg-name nsg-example \
  --include-default --subscription 00000000-0000-0000-0000-000000000000 --output json

# Routes and flow log configuration
az network route-table list --subscription 00000000-0000-0000-0000-000000000000 --output json
az network watcher flow-log list --location eastus \
  --subscription 00000000-0000-0000-0000-000000000000 --output json
```

Same class: `az network vnet list`, `az network vnet peering list`, `az network private-endpoint list`, `az network public-ip list`, `az network lb list`, `az network application-gateway list`, `az network application-gateway waf-policy list`, `az network vnet-gateway list`, `az network express-route list`, `az network ddos-protection list`, `az network dns zone list`. Azure Resource Graph queries are also read-only and cover many subscriptions in one call; they need the `resource-graph` extension to be present already.

Effective rules on a network interface (`az network nic list-effective-nsg`) are a read, but they require the virtual machine to be running and a role that permits the action. If the call is denied, report the missing permission.

## Google Cloud

```bash
# VPC firewall rules and policy-based rules
gcloud compute firewall-rules list --project=example-project --format=json
gcloud compute network-firewall-policies list --project=example-project --format=json

# Routes, and which subnets have flow logs enabled
gcloud compute routes list --project=example-project --format=json
gcloud compute networks subnets list --project=example-project \
  --format="table(name,region,ipCidrRange,privateIpGoogleAccess,logConfig.enable)"
```

Same class: `gcloud compute networks list`, `gcloud compute networks peerings list`, `gcloud compute addresses list`, `gcloud compute forwarding-rules list`, `gcloud compute ssl-policies list`, `gcloud compute ssl-certificates list`, `gcloud compute security-policies list`, `gcloud compute vpn-tunnels list`, `gcloud compute interconnects attachments list`, `gcloud dns managed-zones list`, `gcloud dns policies list`. Hierarchical policies are read at the organization or folder with `gcloud compute firewall-policies list --organization=ORG_ID`, which needs a read role at that level. Cloud Asset Inventory searches are read-only and cover many projects in one call.

## Not in this class

| Action | Why it is Level 2 |
|---|---|
| Port, host-discovery, vulnerability or web scans; TLS handshake scans of an endpoint | Sends packets to a target; needs rules of engagement |
| Reachability or connectivity tests that create a test or analysis resource | Creates a resource in the account and may send probes |
| DNS zone-transfer attempts and brute-force name enumeration against live servers | Active test against a target |
| Packet capture or traffic mirroring sessions | Changes configuration and collects traffic content |
| Enabling flow logs or changing a rule to "see what happens" | Control change |
| Uploading an export to an online analyzer | Sends evidence to an external service |
