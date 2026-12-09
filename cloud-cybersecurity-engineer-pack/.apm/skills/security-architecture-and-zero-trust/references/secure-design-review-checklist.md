# Secure design review checklist

Use the questions to find design weaknesses. A "no" or "unknown" is a candidate finding or an open question,
not automatically a defect: record the evidence and the context before rating severity.

## By principle

| Principle | Questions |
|---|---|
| Least privilege | Does each human and workload identity hold only the permissions its task needs? Are wildcard actions or resources justified? Is standing administrative access replaced by time-bound elevation? |
| Separation of duties | Can one identity both change a control and approve or hide the change? Are deployment, key administration and log administration held by different roles? |
| Complete mediation | Is every request to a resource authenticated and authorized at the resource or an enforcement point in front of it, including internal calls? |
| Fail-secure defaults | When an identity provider, policy service or inspection point is unavailable, does access fail closed? Is the default for a new resource private and encrypted? |
| Defense in depth | For each high-value asset, is there more than one independent control between it and an attacker, of different kinds (identity, network, data)? |
| Minimal attack surface | Which endpoints are public, and why? Are unused services, ports, APIs and regions disabled by guardrail? |
| Secure defaults | Do templates and modules produce a secure resource without extra settings? Can a team opt out silently? |
| Auditability | Is every administrative and data access logged to a place its subject cannot alter? Can an action be tied to one person or workload? |
| Simplicity | Can the trust model be explained in a page? Are there duplicate paths to the same resource with different controls? |
| Control resilience | What protects the logging account, the key management service, the identity provider and the pipeline? What is the recovery path if one is compromised? |
| Secrets hygiene | Are long-lived credentials avoided in favor of federation and short-lived tokens? Where do remaining secrets live and who can read them? |
| Data minimization | Does each component receive only the data it needs? Are non-production environments free of production data? |

## By layer (cloud and hybrid)

### Organization and control plane

- Is there an account, subscription or project structure that separates production, non-production, security
  tooling and logging?
- Are preventive guardrails applied at the organization level, and who can change them?
- How is the root or global administrator protected, and is break-glass access tested and monitored?
- Which cross-account, cross-tenant or third-party trusts exist, and is each scoped and conditional?

### Identity

- One workforce identity source with federation, or local users in each platform?
- Phishing-resistant authentication for administrators and for access to sensitive data?
- Workload identity through platform federation, or stored keys?
- CI/CD identity: scoped to the repository, branch and environment it deploys?

### Network

- Does any decision rely on network location alone (an internal subnet, a VPN, a peered network)?
- Is traffic between workloads restricted by default, with explicit allows?
- Is egress controlled, including DNS and access to provider APIs?
- Are management interfaces reachable only through an authenticated, logged path?
- Is all traffic encrypted in transit, including inside the private network?

### Workloads

- Are images and functions built from a controlled pipeline and verified before deployment?
- Can a compromised workload reach the instance metadata service credentials of a more privileged identity?
- Are workloads immutable, or do administrators log in and change them?
- Is there runtime detection, and does it feed a response process?

### Data

- Is each data store classified, and does access policy follow the classification?
- Who holds the encryption keys, and can the data administrator also administer the keys?
- Can data leave through the control plane (snapshot sharing, export, replication to another account)?
- Are backups isolated from the identities that can delete production data, and has a restore been tested?

### Detection and response

- Are control-plane, identity, network and data-access logs collected centrally with defined retention?
- Which design-level abuse cases have a detection, and who receives the alert?
- Can responders isolate a workload, revoke sessions and rotate credentials without the compromised path?

### AI components, when present

- Is untrusted content (user input, retrieved documents, tool results) kept from acting as instructions?
- Are tool permissions least privilege, and do consequential actions need human approval?
- Is model, prompt and training data access controlled and logged?

## Policy decision and enforcement points

For each access path, record:

| Item | Record |
|---|---|
| Subject | Human or workload, and how it authenticates |
| Enforcement point | Proxy, gateway, service mesh, resource policy, database |
| Decision inputs | Identity attributes, device posture, location, time, resource sensitivity, risk signals |
| Decision frequency | Once at sign-in, per session, per request, or re-evaluated on change |
| Bypass | Any route to the resource that does not cross the enforcement point |
| Failure mode | Behavior when the decision point is unreachable |
| Logging | Where decisions are recorded and who reviews denials |

## Implicit trust patterns to flag

- A flat internal network where any workload can reach any other.
- VPN access that grants network reach instead of access to named applications.
- Shared administrator accounts, or service accounts used by people.
- Long-lived access keys for workloads or pipelines.
- A trust policy that allows any principal in another account or tenant.
- Peering or transit links without filtering between environments.
- Management tooling with broad access to every environment from one credential.
- A single identity able to disable logging and act afterwards.

## Severity guidance for design findings

Design findings rarely have a CVSS score. Rate them from reach and consequence:

| Severity | Typical design condition |
|---|---|
| Critical | A single failure or credential gives control of the organization, the identity provider or all production data |
| High | A single failure exposes a production environment or a regulated data store, or removes detection |
| Medium | A weakness that needs a second failure to reach sensitive assets, or that widens blast radius materially |
| Low | A deviation from a principle with limited reach and other controls in place |
| Informational | An observation, a hardening opportunity or a documentation gap |

Record the reasoning. Severity describes the weakness; risk rating, which also weighs asset value and threat,
belongs in the risk register.
