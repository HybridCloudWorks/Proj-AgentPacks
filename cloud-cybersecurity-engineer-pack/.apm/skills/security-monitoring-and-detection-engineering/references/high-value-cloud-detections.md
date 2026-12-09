# High-value cloud detections by class

Each class gives the behavior, the ATT&CK reference, the data it needs, a benign way to test it and the usual tuning problem. The technique ids were read from the ATT&CK Cloud matrix (<https://attack.mitre.org/matrices/enterprise/cloud/>) on 2026-12-09, when the current release was version 20.1. Ids are renumbered between releases: confirm each id before tagging a rule.

No event names or queries are given on purpose. Look up the current event name for the provider and service, confirm it appears in the data, then write the logic.

## 1. Privilege escalation and persistence through identity

- Behavior: a principal gains or grants rights it did not have. New administrator-level role or policy attachment, a new credential added to an existing user, service account or application, a new role assignment at a high scope, a change to who may assume a role.
- ATT&CK: Account Manipulation T1098, Additional Cloud Credentials T1098.001, Additional Cloud Roles T1098.003, Cloud Accounts T1078.004.
- Data: control plane audit, identity provider audit.
- Benign test: a named test identity attaches a harmless, tagged role to a test principal and removes it.
- Tuning: infrastructure pipelines do this legitimately. Match on the actor not being the approved pipeline identity, and alert on the pipeline identity being used from outside the pipeline.

## 2. Logging and security tooling disabled

- Behavior: a trail, diagnostic setting, sink, flow log or threat detection service is stopped, deleted or narrowed; retention is shortened; an exclusion filter is added.
- ATT&CK: Disable or Modify Cloud Log T1685.002, under Disable or Modify Tools T1685, tactic Defense Impairment. Before version 19 this was tagged under Impair Defenses, which is revoked.
- Data: control plane audit from an account or project the actor cannot administer.
- Benign test: create and delete a tagged, non-production log export in a test scope.
- Tuning: almost none should be needed. This class should be low volume and high severity. An alert that depends on the log it protects is not a control.

## 3. Public exposure

- Behavior: a storage container, snapshot, image, database, function or management port becomes reachable or readable by anyone; a firewall or security group rule opens administrative ports to the internet; a resource policy grants access to all principals.
- ATT&CK: often the precondition for Data from Cloud Storage T1530 and for initial access; Transfer Data to Cloud Account T1537 when snapshots or images are shared to another account.
- Data: control plane audit, plus posture findings for state.
- Benign test: none needed live in most cases; replay a historical change event, or use a test resource holding no data, under rules of engagement.
- Tuning: intended public assets (static sites, public endpoints) go on a reviewed allow list with an owner and expiry.

## 4. Unusual key and token use

- Behavior: a long-lived key used from a new network or geography, a workload credential used outside its workload, a token replayed from another client, a credential used after a long dormant period, activity in a region the organization does not use.
- ATT&CK: Steal Application Access Token T1528, Application Access Token T1550.001, Cloud Accounts T1078.004, Unused/Unsupported Cloud Regions T1535.
- Data: control plane audit with source address and user agent, identity sign-in logs, workload identity logs.
- Benign test: use a dedicated test credential from an approved alternate network.
- Tuning: baselines per credential are noisy at first. Start with the highest-privilege credentials and with service credentials whose expected sources are fixed.

## 5. Mass data access and transfer

- Behavior: a principal lists and reads far more objects, secrets or rows than its baseline; a snapshot, backup or export is created and shared to another account or tenant; bulk download from a SaaS file store.
- ATT&CK: Data from Cloud Storage T1530, Transfer Data to Cloud Account T1537.
- Data: data access logs. If data events are off, this class is `not logged` and must be reported as such.
- Benign test: a test identity reads a set of synthetic objects in a test container.
- Tuning: backup, analytics and replication jobs. Scope by identity and destination, never by excluding the whole data store.

## 6. New federation or trust

- Behavior: a new identity provider, federation or domain trust is added or changed; a cross-account or cross-tenant trust is created; an OAuth application receives broad consent; a workload identity pool or provider is added.
- ATT&CK: Trust Modification T1484.002 under Domain or Tenant Policy Modification T1484.
- Data: identity provider audit, control plane audit.
- Benign test: usually historical replay only; trust changes in production should not be simulated without specific approval.
- Tuning: rare by nature. Every occurrence should match a change record.

## 7. Discovery and resource abuse (supporting classes)

- Behavior: broad enumeration by a principal that does not normally list resources; sudden creation of large compute in unusual regions.
- ATT&CK: Cloud Service Discovery T1526, Unused/Unsupported Cloud Regions T1535.
- Data: control plane audit, including read events where available, and billing or quota signals.
- Tuning: posture scanners and inventory tools enumerate constantly. Identify them by identity and keep the detection for everything else.

## Coverage statement wording

For each class and each provider, write one of these, never a blended percentage:

- "Detected and tested on DATE by METHOD."
- "Detected, not tested."
- "Logged, no detection."
- "Not logged: SOURCE is not enabled in SCOPE."
