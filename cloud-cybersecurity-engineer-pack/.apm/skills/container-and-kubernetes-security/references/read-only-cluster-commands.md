# Read-only cluster commands

Reviewed examples of the Level 1 command class for cluster inspection. They read configuration and change nothing. They are a starting point, not a catalog.

## Rules

- Confirm the context first and pass it on every command (`--context`). Never rely on the current context.
- Use an identity bound only to read verbs (`get`, `list`, `watch`). If `kubectl auth can-i create pods --context CTX` answers `yes`, the identity is not read-only: stop and ask for one that is.
- Never read Secret contents. List Secret names and types only, in the plain table form. `kubectl get secret` with `-o yaml`, `-o json`, `-o custom-columns` or `jsonpath` fetches whole Secret objects, and `describe` on some resource types exposes values.
- Write output to the evidence folder with command, context, identity and time.
- Confirm syntax with `kubectl <command> --help` and the cloud CLI's `--help`. Flags change between versions. These examples were not re-run against a live cluster when written, except where the source is noted.
- Large clusters: scope reads by namespace and use `--chunk-size` so the API server is not loaded by one huge list.

Placeholders are fake: context `example-ctx`, account `111122223333`, subscription `00000000-0000-0000-0000-000000000000`, project `example-project`.

## kubectl

```bash
# What can this identity do? (syntax confirmed against the kubectl reference, 2026-12-09)
kubectl auth can-i --list --namespace=example-ns --context example-ctx

# Version and nodes
kubectl version --context example-ctx
kubectl get nodes -o wide --context example-ctx

# Pod Security Admission labels on every namespace
kubectl get namespaces --show-labels --context example-ctx

# Cluster-wide bindings, for review of who holds broad roles
kubectl get clusterrolebindings -o json --context example-ctx > clusterrolebindings.json
kubectl get clusterroles -o json --context example-ctx > clusterroles.json

# Network policies and admission configuration
kubectl get networkpolicies --all-namespaces --context example-ctx
kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations --context example-ctx

# Workload specs for offline review of security contexts (pod specs, not Secrets)
kubectl get pods --all-namespaces -o json --chunk-size=200 --context example-ctx > pods.json

# Secret inventory: the plain table form prints names, types and key counts only.
# Needs explicit approval first: see the note on Secrets below.
kubectl get secrets --all-namespaces --context example-ctx
```

Notes:

- Secrets: permission to `list` or `get` Secrets is permission to read their values, whatever the output format. `-o custom-columns`, `-o json`, `-o yaml` and `jsonpath` all fetch the whole Secret objects and filter on the client. The plain table form asks the API server for a table that carries no values, but the identity can still read them. So a role that can list Secrets is not a plain read-only role: ask for explicit approval before using it, run only the plain table form, and prefer an inventory the cluster owner exports. Reading a Secret's data is Level 2.
- Pod specs can carry literal environment variable values. Store `pods.json` as sensitive evidence and report variable names, not values.
- `kubectl auth can-i ... --as=system:serviceaccount:NS:NAME` answers questions about another subject but needs the `impersonate` right, which a read-only reviewer should not hold. Prefer offline analysis of the exported roles and bindings.
- Policy engine resources (for example Kyverno policies or Gatekeeper constraints) are read with `kubectl get` on their own resource types; list the types with `kubectl api-resources`.

## Cloud CLI reads

```bash
# Amazon EKS: endpoint access, logging, encryption, version
aws eks describe-cluster --name example-cluster --profile audit-ro --region us-east-1 \
  --query "cluster.{version:version,endpoint:resourcesVpcConfig,logging:logging,encryption:encryptionConfig,auth:accessConfig}"
aws eks list-access-entries --cluster-name example-cluster --profile audit-ro --region us-east-1

# Azure Kubernetes Service: API server access, local accounts, identity integration
az aks show --resource-group rg-example --name example-cluster \
  --subscription 00000000-0000-0000-0000-000000000000 \
  --query "{version:kubernetesVersion,api:apiServerAccessProfile,localAccountsDisabled:disableLocalAccounts,aad:aadProfile,oidc:oidcIssuerProfile,network:networkProfile.networkPolicy}"

# Google Kubernetes Engine: private cluster settings, authorized networks, workload identity, shielded nodes
gcloud container clusters describe example-cluster --location=us-central1 --project=example-project \
  --format="yaml(currentMasterVersion,privateClusterConfig,masterAuthorizedNetworksConfig,workloadIdentityConfig,shieldedNodes,networkPolicy,databaseEncryption,loggingConfig)"
```

Same class:

- AWS: `aws eks list-nodegroups`, `describe-nodegroup`, `list-pod-identity-associations`, `list-addons`; `aws ecr describe-repositories`, `get-repository-policy`, `describe-image-scan-findings`; `aws ecs describe-task-definition` with a `--query` that selects image, roles and environment variable names only. The unfiltered call returns environment values and is Level 2 (reading secret values).
- Azure: `az aks nodepool list`; `az acr list`, `az acr show`, `az acr repository list`; `az containerapp list` and `az containerapp show` with a `--query` that selects image, identity, ingress and environment variable names only. The unfiltered calls return environment values and are Level 2.
- Google Cloud: `gcloud container node-pools list`; `gcloud artifacts repositories list`, `gcloud artifacts repositories get-iam-policy`; `gcloud run services describe` with a `--format` that selects image, service account, ingress and environment variable names only. The unfiltered call returns environment values and is Level 2.

Commands that fetch cluster credentials (`aws eks update-kubeconfig`, `az aks get-credentials`, `gcloud container clusters get-credentials`) write a credential to the local kubeconfig and may generate an audit event. They are not reads of configuration. Fetching a kubeconfig is Level 2: the primary agent runs one only with the user's explicit approval for that cluster, never with an admin flag, and the `security-evidence-collector` never fetches one. It works with a context the user already supplied.

## Not in this class

| Command or action | Why it is Level 2 |
|---|---|
| `kubectl apply`, `create`, `patch`, `edit`, `replace`, `delete`, `label`, `annotate`, `scale`, `rollout` | Changes cluster state |
| `kubectl exec`, `cp`, `attach`, `debug`, `port-forward`, `proxy` | Executes in or opens a channel to a workload |
| `kubectl drain`, `cordon`, `taint` | Changes scheduling |
| `kubectl get secret` with `-o yaml`, `-o json`, `-o custom-columns` or `jsonpath`, or any read that returns Secret data | Reads secret values |
| Fetching cluster credentials into a kubeconfig | Obtains a credential and writes local configuration |
| An unfiltered describe of a task definition, container app or serverless service | Returns environment values, which can hold secrets |
| `kubectl apply --dry-run=server` | Calls admission webhooks and can trigger side effects |
| Running a benchmark job, a scanner pod or a sensor in the cluster | Creates a workload, usually privileged with host access |
| `kubectl auth can-i` with `--as` | Uses impersonation rights |
| Pulling an image from a production registry to scan it | Reads workload content; confirm it is in scope and that the scanner does not upload |
