# STRIDE and data-flow diagram catalog

## Diagram elements

| Element | Meaning | Cloud examples | Id prefix |
|---|---|---|---|
| External entity | Something outside the system's control that sends or receives data | End user, partner API, identity provider, SaaS webhook source | `EE` |
| Process | Code that transforms or routes data | API service, function, container workload, pipeline job, admission controller | `P` |
| Data store | Data at rest | Object bucket, database, queue, secret store, container registry, log archive | `DS` |
| Data flow | Movement of data between two elements | HTTPS request, queue message, replication, token exchange | `DF` |
| Trust boundary | A line where the level of trust changes | Internet edge, account boundary, network segment, namespace, tenant | `TB` |

Diagram rules:

- Every flow has a direction, a protocol and the kind of data carried. Write "not stated" when unknown.
- Every process has the identity it runs as. Every data store has its classification.
- Include the flows people leave out: deployment, administration, secrets retrieval, telemetry, backup.
- Number every element so that threats can reference it.

## STRIDE categories

STRIDE comes from Microsoft's Security Development Lifecycle. Each category is the violation of one property.

| Category | Property violated | One-line meaning |
|---|---|---|
| Spoofing | Authentication | Pretending to be another user, workload or service |
| Tampering | Integrity | Unauthorized change to data, code or configuration |
| Repudiation | Non-repudiation | Denying an action when no trustworthy record exists |
| Information disclosure | Confidentiality | Data reaching someone not allowed to see it |
| Denial of service | Availability | Making a service unusable for its legitimate users |
| Elevation of privilege | Authorization | Gaining rights beyond those granted |

## STRIDE per element

Apply only the categories that fit the element type.

| Element | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| External entity | yes | | yes | | | |
| Process | yes | yes | yes | yes | yes | yes |
| Data store | | yes | when it holds logs | yes | yes | |
| Data flow | | yes | | yes | yes | |

A flow that crosses a trust boundary deserves every question twice: once for each side.

## Prompt questions (cloud focus)

### Spoofing

- How does this element prove who is calling? Is the proof bound to the caller or replayable?
- Could a workload obtain another workload's identity (shared node, metadata service, mounted token)?
- Is a federation or trust policy wider than the one party it was written for?
- Can a look-alike resource name, domain or package stand in for the real one?

### Tampering

- Who can change this code, image, configuration or policy, and through which path?
- Is integrity checked between build and deployment (signatures, digests, provenance)?
- Can a message or object be altered in a queue, bucket or cache between writer and reader?
- Can IaC state, pipeline definitions or admission policies be changed by the workloads they govern?

### Repudiation

- Is this action logged with the acting identity, to a store the actor cannot alter or delete?
- Do shared or role-assumed identities hide which person or pipeline acted?
- Are data-plane reads logged for sensitive stores, or only control-plane changes?

### Information disclosure

- What does an unauthenticated caller learn from errors, metadata or listings?
- Can data leave through the control plane (snapshot sharing, export, public link, cross-account replication)?
- Where do secrets appear: environment variables, logs, build output, state files, images?
- Does a multi-tenant component separate tenants at every layer, including caches and search indexes?

### Denial of service

- Which shared quota, connection pool or downstream dependency can one caller exhaust?
- Can an attacker cause cost instead of outage (unbounded scaling, expensive queries, model inference)?
- Can a control-plane action remove availability (deleting keys, disabling a network path, locking an account)?

Model these threats and their controls. Testing them by generating load is outside what this pack does.

### Elevation of privilege

- Can this identity grant itself or another identity more rights (policy edit, role pass, key creation)?
- Does input reach an interpreter, template, deserializer or shell?
- Can a container, function or build job reach its host or orchestrator credentials?
- Does a low-privilege tenant action run with the platform's privileges?

## Threat statement format

`[Actor] [action] [element id] by [means], leading to [consequence].`

Example: "A tenant user reads another tenant's invoices from DS-3 by changing the tenant identifier in DF-7,
leading to disclosure of customer financial data."

Keep the means at the level of a weakness class (CWE id where one fits). Do not write a working procedure.

## Abuse case format

| Field | Content |
|---|---|
| Id | `AC-nn` |
| Actor | Who misuses the feature (anonymous user, tenant user, insider, compromised workload) |
| Legitimate feature | The function being misused |
| Abuse | What the actor does that the design did not intend |
| Precondition | What the actor needs first |
| Consequence | Business effect |
| Elements | Diagram ids involved |
| Existing controls | Controls that already limit it, with evidence level |
| Proposed control and test | What to add and how to verify it |

Sources of abuse cases: each state-changing workflow (what if steps are skipped, repeated or reordered),
each limit (what if it is exceeded across many accounts), each trust placed in a client-supplied value, and
each feature that sends messages, money, credits or compute on the actor's behalf.

## Attack tree format

Write trees as indented lists so they stay reviewable in plain text.

```text
G1 Obtain bulk customer records from DS-3                      [root goal]
  OR 1 Read DS-3 directly
       AND 1.1 Obtain an identity with read permission on DS-3
       AND 1.2 Reach the DS-3 endpoint from a permitted network
  OR 2 Read a copy of the data
       OR 2.1 Backup or snapshot shared outside the account
       OR 2.2 Non-production environment loaded with production data
  OR 3 Have the application return the data
       OR 3.1 Object-level authorization flaw in the export API (CWE-639)
       OR 3.2 Over-broad support tooling access
```

Leaf attributes to record: required capability, existing control, evidence level, linked threat id, linked
ATT&CK technique id. A leaf with no control on an OR branch is where to look first. An AND node is only as
feasible as its hardest child, so a strong control on one child covers the node.

## Review checklist for a finished model

- Does the diagram match what engineers say is deployed, and when was that last confirmed?
- Is every boundary-crossing flow authenticated, authorized, encrypted and logged, or is the gap recorded?
- Are deployment, administration and recovery paths modeled, not only the user request path?
- Does every threat have a response, an owner and a link to a control or a gap?
- Are assumptions written down, and has anyone checked the ones the model depends on most?
