# Cluster review checklist

Use with the workflow in `SKILL.md`. Map each failed check to the item in the benchmark that applies to the platform, quoting the benchmark title and version from the document in hand. Do not cite benchmark item numbers from memory: numbering changes between versions.

## 1. Which benchmark applies

| Platform and mode | Benchmark family to retrieve from CIS | Note |
|---|---|---|
| Self-managed Kubernetes | CIS Kubernetes Benchmark | All sections apply, including control plane and etcd |
| Amazon EKS | CIS Amazon Elastic Kubernetes Service (EKS) Benchmark | Control plane items are the provider's; node and policy items are the customer's |
| Amazon EKS Auto Mode | CIS benchmark for EKS Auto Mode | Nodes are provider-managed; fewer node items |
| Azure Kubernetes Service | CIS Azure Kubernetes Service (AKS) Benchmark | |
| AKS Automatic | CIS benchmark for AKS Automatic | |
| Google Kubernetes Engine | CIS Google Kubernetes Engine (GKE) Benchmark | |
| GKE Autopilot | CIS GKE Autopilot Benchmark | Many workload restrictions are enforced by the platform |

These names were listed at https://www.cisecurity.org/benchmark/kubernetes on 2026-12-09. Confirm the list and the current version on the day of the assessment. Each provider also publishes its own hardening guidance, which often moves faster than the benchmark.

## 2. Pod Security Standards quick reference

Three levels, cumulative: **Privileged** (unrestricted), **Baseline** (blocks known privilege escalations), **Restricted** (current hardening practice). The exact controls per level are defined at https://kubernetes.io/docs/concepts/security/pod-security-standards/ and vary by Kubernetes version. Read that page for the cluster's version rather than relying on the summary below.

| Typical control | Baseline | Restricted |
|---|---|---|
| Privileged containers, host namespaces, host ports, hostPath volumes | Disallowed or limited | Disallowed |
| Added capabilities beyond a small default set | Limited | Drop all; only a named exception may be added back |
| Privilege escalation | Not addressed | Must be disallowed |
| Running as root | Not addressed | Must run as non-root |
| Seccomp profile | Must not be unconfined | Must be set to the runtime default or a local profile |
| Volume types | Not addressed | Limited to a named set |

Pod Security Admission applies a level per namespace in three modes: `enforce` (reject), `audit` (record in the audit log), `warn` (warn the client). Labels take the form `pod-security.kubernetes.io/<mode>: <level>`, with an optional `-version` label that pins the policy version.

Review questions: Which namespaces have no `enforce` label? Which enforce `privileged`, and why? Are `audit` and `warn` set one level stricter than `enforce` to show what the next step would break? Is the version pinned or `latest`? Which namespaces does a cluster-level admission configuration exempt?

## 3. Checks and evidence

| # | Area | Check | Evidence needed | Level if only this evidence |
|---|---|---|---|---|
| C1 | Image | Base image from an approved source, pinned by digest | Dockerfile; build definition | static |
| C2 | Image | Runs as non-root; minimal packages; no secrets in layers | Dockerfile; image configuration and history from an existing scan or local inspection | static |
| C3 | Image | Scanned, with results newer than the policy window | Scan report with scanner, database date, image digest | configuration |
| C4 | Image | Signed or carries provenance that admission verifies | Signature or attestation record; admission policy | static, configuration |
| C5 | Registry | Private, narrow push rights, immutable tags, scan-on-push | Registry and repository configuration and access policy | configuration |
| C6 | Control plane | API endpoint private or restricted to named ranges | Cluster description from the cloud CLI | configuration |
| C7 | Control plane | Audit logging enabled and exported | Cluster logging configuration; sample of received audit events | configuration |
| C8 | Control plane | Secrets encrypted with a managed key where required | Cluster encryption configuration; key policy | configuration |
| C9 | Control plane | Supported Kubernetes version | Cluster version; provider's support calendar retrieved that day | configuration |
| C10 | Access | Cloud-to-cluster identity mapping is explicit and minimal; local or static admin credentials disabled | Access entries or identity integration settings | configuration |
| C11 | RBAC | No unneeded `cluster-admin`; no bindings to broad system groups | ClusterRoleBindings and RoleBindings export | configuration |
| C12 | RBAC | No wildcard or escalation-capable rights outside platform administrators | ClusterRoles and Roles export, analyzed offline | configuration |
| C13 | RBAC | Default service accounts unused; token automount off where not needed | ServiceAccount and pod spec export | configuration |
| C14 | Admission | Pod Security Admission enforced at Baseline or stricter on workload namespaces | Namespace labels; admission configuration | configuration |
| C15 | Admission | Policy engine policies in enforce mode; exemptions listed and justified; webhook failure policy reviewed | Policy resources; webhook configurations | configuration |
| C16 | Workload | No privileged, host-namespace, hostPath or root workloads outside system namespaces | Pod spec export or manifest scan | configuration or static |
| C17 | Workload | Resource requests and limits set; images not on mutable tags | Pod spec export | configuration |
| C18 | Network | Policy-enforcing plugin; default-deny ingress and egress per namespace | NetworkPolicy export; cluster network settings | configuration |
| C19 | Network | Pods blocked from instance metadata and node management ports unless required | NetworkPolicy; node metadata settings | configuration |
| C20 | Secrets | Sourced from a secret manager or encrypted at rest; none in manifests, values files or images | Repository secret scan (names and locations only); secret store integration config | static, configuration |
| C21 | Identity | Workloads use federated workload identity; one narrow cloud identity per service account | Service account annotations; cloud role trust and permissions | configuration |
| C22 | Nodes | Hardened OS image, automatic upgrade, no public address, minimal node identity | Node pool description; node role or identity policy | configuration |
| C23 | Runtime | Runtime detection covers all node pools and serverless profiles; alerts routed | Sensor or provider detection configuration; sample alert | configuration |
| C24 | Tenancy | Isolation mechanism matches the trust between tenants | Tenancy statement; quotas, policies, node pool separation | documented, configuration |
| C25 | Serverless containers | Service identity minimal; ingress authenticated or intentionally public; secrets by reference | Service or task definition from the cloud CLI | configuration |

A `tested` conclusion for any row needs an authorized test that exercised the control, for example submitting a non-compliant pod to confirm admission rejects it. That creates an object in the cluster and is Level 2.

## 4. Rights that enable escalation

Flag any subject outside the platform administration group that holds these, and say which escalation the right enables without describing how to carry it out:

| Right | Why it matters |
|---|---|
| `*` on verbs or resources | Implicit full control |
| `escalate` or `bind` on roles and cluster roles | Can grant itself rights it does not hold |
| `impersonate` on users, groups or service accounts | Can act as a more privileged subject |
| `create` or `update` on pods and workload controllers | Can run a pod with any service account in the namespace or a privileged spec where admission allows |
| `create` on `pods/exec`, `pods/attach`, `pods/ephemeralcontainers` | Can run code inside existing workloads |
| `get`, `list` or `watch` on secrets | A list returns Secret contents |
| `create` on `serviceaccounts/token` | Can mint tokens for other service accounts |
| Write on admission webhook configurations | Can disable or subvert policy |
| `nodes/proxy`, certificate signing request approval | Reaches kubelet or issues cluster credentials |

Relevant public identifiers for mapping: the MITRE ATT&CK Containers matrix (retrieve current technique ids from https://attack.mitre.org/matrices/enterprise/containers/).

## 5. Managed service specifics to confirm

| Topic | Amazon EKS | Azure Kubernetes Service | Google Kubernetes Engine |
|---|---|---|---|
| Cluster access mapping | Access entries; the older `aws-auth` ConfigMap | Microsoft Entra integration; local accounts setting; Azure RBAC for Kubernetes authorization | IAM plus Kubernetes RBAC; Google Groups for RBAC |
| Workload identity | IAM roles for service accounts; EKS Pod Identity | Microsoft Entra Workload ID (pod-managed identity is deprecated) | Workload Identity Federation for GKE |
| Endpoint restriction | Public and private endpoint settings with allowed source ranges | Authorized IP ranges or private cluster | Authorized networks, private endpoint settings |
| Policy add-on | Admission policies and third-party engines | Azure Policy for Kubernetes | Policy Controller, Binary Authorization |
| Provider runtime detection | GuardDuty EKS protection and runtime monitoring | Defender for Containers | Security Command Center container threat detection |
| Serverless containers | Fargate on ECS or EKS | Azure Container Apps, Azure Container Instances | Cloud Run |

Product and feature names in this table are the ones in provider documentation at the time of writing; confirm them, and the recommended option where there are two, on the assessment date.
