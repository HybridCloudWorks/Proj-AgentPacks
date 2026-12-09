# Network review checklist

Use with the workflow in `SKILL.md`. Each row names the provider constructs side by side and the evidence the check needs. Service names and behaviors change: confirm each against the provider's documentation on the assessment date.

Every check here is configuration review (Level 0 from exports, Level 1 from live read-only reads). None of them requires sending a packet to a workload.

## 1. Construct map

| Concept | AWS | Azure | Google Cloud |
|---|---|---|---|
| Virtual network | VPC (regional) | Virtual network (regional) | VPC network (global, subnets regional) |
| Stateful workload rules | Security group (allow only) | Network security group (allow and deny, priority ordered), application security group as a label | VPC firewall rules and network firewall policy rules (allow and deny, priority ordered) |
| Stateless subnet rules | Network ACL (numbered, first match) | None separate; network security group on the subnet | None separate |
| Central or hierarchical policy | AWS Network Firewall, Firewall Manager policies | Azure Firewall policy, Virtual Network Manager security admin rules | Hierarchical firewall policies (organization and folder), global and regional network firewall policies |
| Routing | Route tables, Transit Gateway route tables | Route tables (user-defined routes), Virtual WAN hub routing | Routes, Network Connectivity Center, Cloud Router |
| Private access to provider services | Gateway and interface VPC endpoints (PrivateLink) | Private endpoints and service endpoints (Private Link) | Private Service Connect, Private Google Access |
| Network-to-network | VPC peering, Transit Gateway | Virtual network peering, Virtual WAN | VPC Network Peering, Shared VPC |
| Hybrid | Site-to-Site VPN, Direct Connect | VPN Gateway, ExpressRoute | Cloud VPN, Cloud Interconnect |
| Brokered admin access | Systems Manager Session Manager, EC2 Instance Connect Endpoint | Azure Bastion, just-in-time VM access | Identity-Aware Proxy TCP forwarding, OS Login |
| Web application firewall | AWS WAF | Azure Web Application Firewall (Application Gateway, Front Door) | Cloud Armor |
| DDoS protection | Shield Standard and Shield Advanced | Azure DDoS Protection | Cloud Armor (standard and Managed Protection) |
| Flow logs | VPC Flow Logs | Virtual network flow logs (network security group flow logs retire 2027-09-30) | VPC Flow Logs |
| DNS query logs | Route 53 Resolver query logging | DNS security policy or diagnostic settings, as the current documentation describes | Cloud DNS logging through a DNS policy |

## 2. Rule review method

Apply these in order to each rule set. Record the rule identifier, the direction, and the evidence file for every hit.

| # | Check | What to look for | Evidence needed |
|---|---|---|---|
| R1 | Overly permissive source | Inbound source `0.0.0.0/0`, `::/0`, a provider-wide service tag, or a range far wider than the documented flow | Full rule export including IPv6 entries; the approved flow list |
| R2 | Management ports open to the internet | TCP 22, 3389, 5985, 5986 and remote-management ports reachable from any address | Rule export, plus route and public address evidence showing the path is real |
| R3 | Data service ports exposed | Database, cache, search, message broker and directory ports reachable from the internet or from user zones | Rule export; inventory of data stores and their network settings |
| R4 | Any-to-any | All protocols, all ports, or source and destination both unrestricted, including self-referencing groups that span tiers | Rule export; group membership or tag assignment |
| R5 | Shadowed rules | A rule that can never match because a higher-priority or earlier-numbered rule covers the same traffic with the same or the opposite action | Ordered rule list with priorities; for layered policies, the evaluation order from provider documentation |
| R6 | Conflicting layers | A subnet-level or hierarchical rule that silently overrides the workload-level intent | Rules from every layer that applies to the same interface |
| R7 | Unused rules and groups | Groups attached to nothing, rules with zero hits over the logging period, references to deleted groups, tags or address sets | Attachment inventory; rule hit counts or flow logs for a stated period |
| R8 | Missing egress restriction | Outbound allow-all left in place, no central egress filter, no deny by default for zones holding sensitive data | Outbound rules; route tables showing the egress path; firewall policy |
| R9 | Broad internal trust | Whole virtual network or whole private range allowed between zones | Rule export; zone model |
| R10 | Unowned or stale rules | No description, owner, ticket or expiry; temporary rules past their date | Rule metadata; change records |
| R11 | Protocol gaps | ICMP, UDP or IPv6 handled by a looser rule than TCP over IPv4 | Full rule export, not a filtered view |

Provider notes that change the result:

- AWS security groups cannot deny. A deny must come from a network ACL or a firewall, so absence of an allow is the control. Network ACLs are stateless: check the return direction and ephemeral ports.
- Azure network security groups carry default rules that allow traffic inside the virtual network and outbound to the internet. Collect rules with defaults included. A subnet and a network interface can each have a group, and both apply.
- Google Cloud has implied rules (deny all ingress, allow all egress) that do not appear in a rule list. Hierarchical and network firewall policies are evaluated in a documented order relative to VPC firewall rules: confirm the order before calling a rule shadowed. Rules can target service accounts or tags.

## 3. Architecture and path checks

| # | Check | AWS evidence | Azure evidence | Google Cloud evidence |
|---|---|---|---|---|
| A1 | Subnets labeled private have no direct internet route | Route tables: no `0.0.0.0/0` to an internet gateway | Route tables and default outbound access setting | Routes: default route target, external address on instances |
| A2 | Public addresses are inventoried and justified | Elastic IPs, public address on interfaces, internet-facing load balancers | Public IP resources, load balancer frontends | External addresses, forwarding rules |
| A3 | Peering and transit create no unintended transitive path | Peering connections, Transit Gateway route tables and attachments | Peering settings (forwarded traffic, gateway transit), hub routing | Peering config, exported and imported routes, Shared VPC attachments |
| A4 | Provider APIs reached privately | Endpoint list and endpoint policies | Private endpoints, public network access setting per resource | Private Service Connect endpoints, Private Google Access per subnet |
| A5 | Data stores not publicly reachable | Public accessibility flag, subnet group, bucket policy | Public network access flag, firewall rules on the resource | Authorized networks, public IP flag, bucket access settings |
| A6 | Egress passes a filtering control | Route to Network Firewall or proxy, NAT gateway placement | Route to Azure Firewall or appliance, NAT gateway | Cloud NAT, Secure Web Proxy or firewall policy with FQDN objects |
| A7 | Admin access is brokered and logged | Session Manager preferences and logging, absence of open 22 and 3389 | Bastion deployment, just-in-time policy | IAP tunnel rules limited to the IAP source range, OS Login setting |
| A8 | Hybrid links filtered and encrypted | VPN tunnel options, Direct Connect with MACsec or VPN overlay, advertised prefixes | VPN connection policy, ExpressRoute encryption option, route filters | VPN tunnel ciphers, Interconnect with MACsec or HA VPN overlay, Cloud Router advertisements |

## 4. DNS, TLS and edge checks

| # | Check | Evidence needed |
|---|---|---|
| D1 | Public zones signed with DNSSEC where the organization requires it, and the parent holds a matching DS record | Zone signing state from the provider; registrar record |
| D2 | Resolver query logging enabled for every in-scope network and delivered centrally | Query logging configuration and its network associations |
| D3 | DNS egress filtered (resolver firewall or equivalent) and direct outbound port 53 restricted | Resolver firewall rule groups; egress rules |
| D4 | No dangling records | Zone export compared with the live resource and address inventory |
| D5 | Zone transfer not open | Zone configuration. An actual transfer attempt is an active test (Level 2) |
| T1 | Minimum TLS version and cipher policy on each listener match the organization's standard | Listener and policy configuration from load balancers, gateways, CDNs and storage endpoints |
| T2 | Certificates: issuer, key type and size, expiry, automated renewal, no wildcard overreach | Certificate inventory from the provider's certificate service; private CA configuration |
| T3 | Internal traffic that crosses zones is encrypted or the exception is recorded | Listener configuration, service mesh policy, design documents |
| T4 | Validity period complies with the current CA/Browser Forum limit for public certificates | Certificate dates; the limit in force on the assessment date |
| E1 | Web application firewall attached to every internet-facing application entry point | Association list compared with the exposure inventory |
| E2 | Managed and custom rules in blocking mode, with logging and rate limiting | Policy export; logging configuration |
| E3 | Origin accepts traffic only from the edge | Origin rules, headers or private connectivity configuration |
| E4 | DDoS protection tier, protected resource list, alarms and a response runbook with provider contact path | Protection configuration; runbook; last exercise record |

A live TLS handshake scan, a port scan, a web scan or a reachability probe raises these checks to `tested` evidence and is Level 2: it needs rules of engagement and confirmation that the provider's testing policy permits it.

## 5. Logging coverage

| Log | Minimum questions | Evidence needed |
|---|---|---|
| Flow logs | Enabled on every in-scope network or subnet? Accepted and rejected traffic? Aggregation interval? Destination and retention? | Flow log configuration per network; destination retention setting |
| Firewall logs | Alert and flow logs enabled on central firewalls? | Firewall logging configuration |
| Web application firewall logs | Full logging or sampled? Sensitive fields redacted? | Policy logging configuration |
| DNS query logs | All networks associated? | Query log configuration |
| Load balancer and gateway access logs | Enabled on internet-facing entry points? | Listener or resource attributes |
