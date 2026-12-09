# Cloud attack path catalog

An attack path is a chain of edges from an entry point to a high-value asset. This catalog names the node
and edge types and the recurring path patterns, at the level of weakness class. It contains no procedures.
A path is a hypothesis until an authorized test produces `tested` evidence.

## Nodes

| Node type | Examples | Attributes to record |
|---|---|---|
| Entry point | Public endpoint, exposed management port, phished user, compromised dependency, leaked credential, partner connection | Exposure, authentication required |
| Human identity | User, administrator, break-glass account, support engineer | Authentication strength, standing versus elevated access |
| Workload identity | Instance role, managed identity, service account, function role, pod identity | Permissions, where it can be assumed from |
| Automation identity | CI/CD role, IaC deployment identity, scanner or backup role | Trigger conditions, branch or environment restriction |
| Compute | Virtual machine, container, function, build agent, cluster node | Network position, attached identity, patch state |
| Secret | Key, token, connection string, certificate private key | Where stored, who can read, lifetime |
| Data store | Bucket, database, queue, backup, log archive, registry | Classification, access policy, encryption key |
| Control plane | Organization, account, subscription, project, cluster API, identity provider tenant | Who administers it, guardrails |
| High-value asset | The node the path ends at | Why it matters, owner |

## Edges

### Identity edges

| Edge | Meaning | Evidence source |
|---|---|---|
| can-authenticate-as | Holds or can obtain the credential of the target identity | Secret store access policy, key inventory |
| can-assume | Trust policy or role assignment lets the source act as the target | Role trust policies, role assignments, impersonation bindings |
| can-pass-to | May attach the target identity to compute it controls | Permission policies on compute services |
| can-modify-policy | May change the permissions of itself or another identity | Identity policy analysis |
| can-create-credential | May issue keys, tokens or certificates for the target | Identity policy analysis |
| member-of | Group or role membership, including nested and dynamic groups | Directory export |
| federated-from | An external identity provider or pipeline may obtain the identity | Federation configuration and its conditions |

### Network edges

| Edge | Meaning | Evidence source |
|---|---|---|
| can-reach | Routing and filtering allow a connection on a port | Effective security rules, route tables, firewall policy |
| exposes | A load balancer, gateway or public address publishes a service | Exposure inventory |
| peers-with | Networks are joined by peering, transit or VPN | Network topology export |
| resolves-via | DNS control that could redirect traffic | DNS zone permissions |

### Data edges

| Edge | Meaning | Evidence source |
|---|---|---|
| can-read, can-write | Data-plane access to a store | Resource policies, grants, access control lists |
| can-export | May snapshot, replicate, share or copy the data elsewhere | Control-plane permissions on the store |
| can-decrypt | May use the key that protects the data | Key policy |
| can-read-secret | May retrieve a secret that unlocks another node | Secret store policy |
| contains-credential | A store, image, repository or log holds a usable credential | Secret scanning results |

### Compute and pipeline edges

| Edge | Meaning | Evidence source |
|---|---|---|
| runs-as | Compute holds a workload identity | Instance, pod or function configuration |
| can-execute-on | May run commands on the compute (remote management, deploy, exec) | Management service permissions |
| deploys-to | A pipeline can change what runs in an environment | Pipeline definition and its identity |
| builds-from | An artifact depends on a source, base image or package | Build definition, SBOM |
| can-escape-to | A workload could reach its host or orchestrator (design-level judgment) | Workload security settings |

## Path patterns to look for

Each pattern lists the edges to check and a representative ATT&CK technique. Confirm every id and name in the
current ATT&CK release before using it; the ids below were present when checked on 2026-12-09 (v20.1).

| Pattern | Edges in sequence | Representative technique |
|---|---|---|
| Exposed workload to its identity to data | exposes, runs-as, can-read | T1552.005 Unsecured Credentials: Cloud Instance Metadata API; T1530 Data from Cloud Storage |
| Stolen or leaked credential to cloud account | can-authenticate-as, then any identity edge | T1078.004 Valid Accounts: Cloud Accounts |
| Privilege gain by policy change | can-modify-policy or can-create-credential | T1098 Account Manipulation (see its cloud sub-techniques) |
| Role chaining across accounts | can-assume repeated across account boundaries | Look up the current technique for cloud role assumption |
| Pipeline as a bridge | deploys-to, runs-as from a repository that many can write to | Look up the current supply chain compromise techniques |
| Secret in a readable place | contains-credential, can-authenticate-as | T1552 Unsecured Credentials |
| Data leaves by the control plane | can-export to an external account | Look up the current transfer-to-cloud-account technique |
| On-premises to cloud | Directory sync or federation trust, then can-authenticate-as | Look up the current hybrid identity techniques |
| Management plane reach | can-execute-on across many workloads from one tool identity | Look up the current cloud administration command technique |
| Logging blind spot | can-modify-policy on log settings before other actions | Look up the current techniques for impairing cloud logs |
| Backup and recovery path | can-read or can-export on backups, can-decrypt | T1530 or the technique matching the store |

For AI components, add these patterns and map them to MITRE ATLAS at use time:

| Pattern | Edges or conditions |
|---|---|
| Untrusted content steers the model | A flow from user input, retrieved documents or tool output into the model context, with tools attached |
| Tool identity wider than the task | runs-as for the agent's tools, followed by any identity or data edge |
| Data leaves through model output | can-read on sensitive stores by the retrieval layer, output returned to a less trusted caller |
| Tampered model or data supply | builds-from an unverified model, dataset or plugin source |

## Building paths

1. List entry points and high-value assets.
2. Collect edges from design documents and, with a read-only identity on named systems, from configuration.
3. For each edge record: source node, target node, edge type, evidence, evidence level, date.
4. Walk forward from each entry point, or backward from each asset, to a depth that stays reviewable (four to
   six edges is usually enough to show the design problem).
5. Discard paths that need an edge with no evidence, or keep them marked as assumptions.
6. Write each surviving path as a numbered sequence of edges with node ids.

## Path record format

| Field | Content |
|---|---|
| Path id | `AP-nn` |
| Entry point | Node id and exposure |
| Target asset | Node id and why it matters |
| Steps | Ordered edges: source, edge type, target |
| Preconditions | What the attacker must already have |
| Weakest evidence level | The lowest level among the edges |
| ATT&CK or ATLAS mapping | Technique id per step, with knowledge base version |
| Existing controls on the path | Preventive and detective, with evidence level |
| Break points | The edges where one change removes the path |
| Status | Local tracking status of the path: hypothesis, confirmed by test, mitigated, accepted (a risk decision recorded in the RISK-REGISTER) |

## Choke point analysis

1. Count how many paths each node and each edge appears in.
2. Weight the count by the value of the assets those paths reach.
3. Rank the top nodes and edges. Typical choke points: an over-privileged automation identity, a shared
   secret, a flat network segment, a broad cross-account trust, a management tool credential.
4. For each, state the single change that removes the edge, who owns it and what it would break.
5. Recompute after the proposed change to show the paths removed. Report paths removed per change so that
   owners can see the return on each fix.

## Blast radius statement

For a given node, answer: if this identity, workload or secret is compromised, which assets are reachable
within three edges, at what data classification, and which detections would fire. Use it to size the impact
rating in the risk register and to justify segmentation and least-privilege work.
