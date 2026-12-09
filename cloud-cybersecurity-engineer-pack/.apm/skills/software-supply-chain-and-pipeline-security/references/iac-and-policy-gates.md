# Infrastructure as code scanning and policy gates

How to review IaC security controls in a pipeline, what each kind of check proves, and which misconfiguration classes to expect per language. Tool names are options, used only if already installed; rule ids and flags differ by tool and version, so read the installed tool's help.

## What each check proves

| Check | Runs on | Proves | Does not prove |
|---|---|---|---|
| Static IaC scan (for example Checkov, Trivy configuration scanning, KICS, cfn-lint with security rules, PSRule for Azure, kube-linter) | Source files | A known risky pattern is or is not written in the files scanned | What is deployed; values computed at plan time; resources created outside code |
| Plan or what-if evaluation with policy as code (for example Open Policy Agent with Conftest, Sentinel, provider policy services) | The rendered plan or change set | The specific change about to be applied meets or breaks a rule, including computed values | That the applied state stays that way |
| Admission or deploy-time policy (Kubernetes admission policies, cloud organization policies) | The live control plane | Non-compliant resources are refused at creation | Resources that predate the policy |
| Drift detection | Live state against code | Whether reality still matches the reviewed code | Why it drifted |

A static scan gives `static` evidence. Reading the policy assignments from the platform gives `configuration`. Only an authorized attempt to create a violating resource in a test scope gives `tested`, and that attempt is Level 2.

## Gate design review

1. Scans and policy checks run on every change to infrastructure code, before merge and again on the plan.
2. A failing high-severity rule blocks the merge or the apply. Advisory-only gates are recorded as not enforcing.
3. Waivers are in code or a register, name the rule and resource, and carry an owner, a reason and an expiry. Blanket skips of a rule across a repository are findings.
4. The plan that was reviewed is the plan that is applied (saved plan or equivalent), and applies run only from protected references.
5. The identity that plans is read-only; the identity that applies is used only by the gated job.
6. State files and plan outputs are treated as sensitive: encrypted at rest, access-controlled, not published as readable artifacts, and free of plaintext secrets where the tool allows.
7. Modules and providers are pinned to versions and come from approved sources; lock files are committed.
8. Policy code is versioned, tested and owner-reviewed like any other code.

## Misconfiguration classes to check, by language

### Terraform and OpenTofu

- Public exposure: storage with public access, security groups or firewall rules open to any address on administrative or database ports, public IPs on data stores.
- Encryption and logging disabled or omitted on storage, databases, queues and audit trails.
- Identity: wildcard actions or resources in policies, roles assumable by any principal, static access keys created in code.
- Secrets in variables, defaults, outputs or state; sensitive values not marked sensitive.
- Unpinned modules and providers; remote modules from unreviewed sources.
- Lifecycle settings that hide change (ignored attributes on security-relevant fields).

### Bicep and ARM templates

- Public network access enabled on storage accounts, key vaults, databases and registries where private access is intended.
- Minimum TLS version unset or old; HTTPS-only disabled.
- Role assignments at broad scope, or to principals that do not need them; use of owner-level roles for workloads.
- Secrets passed as plain string parameters instead of secure parameters or key vault references; secrets in outputs.
- Diagnostic settings absent, so resource logs never reach the central workspace.
- Deployment at a scope wider than needed.

### CloudFormation

- Security group ingress from any address; buckets without public access blocks; resources without encryption properties.
- IAM policies with wildcards, roles with over-broad trust, inline credentials.
- Parameters holding secrets without no-echo and without a secret manager reference.
- Missing deletion and update protection on stateful resources; stack policies absent for production stacks.
- Stacks deployed with an administrator-level service role.

### Kubernetes manifests, Helm charts and Kustomize overlays

- Privileged containers, host namespaces, host path mounts, added capabilities, privilege escalation allowed, running as root, writable root filesystem.
- No resource requests and limits; no network policy for the namespace; default service account with mounted token.
- Images referenced by mutable tag instead of digest; images from unapproved registries.
- Secrets written in manifests or chart values; config maps holding credentials.
- Cluster-wide role bindings to broad roles; wildcard verbs or resources in roles.
- Services exposed through load balancers or node ports without intent. Render charts and overlays before scanning so the scan sees what will be applied.

Hand cluster-side enforcement and runtime questions to container-and-kubernetes-security.

## Triage of IaC scan results

- Confirm the resource is deployed from this code to an environment that matters; example and test stacks rank lower unless they deploy to shared accounts.
- Check for a compensating control outside the file (organization policy, private networking, a wrapping module) and cite it.
- Group results by root cause, such as a shared module, and raise one finding with the list of affected resources.
- Rate by exposure and data sensitivity, not by the tool's default.
- Findings cite the file and line, the rule's intent in words, the benchmark or baseline control it relates to where one applies, and the required end state.

## Secrets scanning gate

- Scanning runs before commit or on push with blocking where the platform supports it, and on full history at least once.
- Results are redacted in logs and reports; record location, type and commit, never the value.
- A real secret is treated as exposed from the moment it was pushed: the owner revokes and rotates it. Removing it from history alone does not make it safe.
- Allowlist entries for false positives are specific (path and pattern), reviewed and dated.
