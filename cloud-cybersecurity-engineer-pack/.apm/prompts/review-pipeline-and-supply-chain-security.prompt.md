---
description: "Review source control protections, CI/CD workflows, cloud trust, dependencies, SBOM, provenance, signing and IaC gates from source to production"
agent: cloud-cybersecurity-engineer
---

# Review pipeline and supply chain security

## Inputs

- The repositories and pipelines in scope, and the deployables they produce.
- Workflow and pipeline files, branch and repository protection settings (as exports or read access), runner configuration.
- The cloud roles each pipeline can assume, with their trust conditions, and any stored cloud keys by location and type.
- Dependency manifests and lockfiles, SBOMs, provenance and signing configuration, IaC source and scan results.
- Container build files and the registry in use.
- The owning team per repository and the release process document.

## Workflow

1. Level 0. Apply software-supply-chain-and-pipeline-security to map the path to production with each trust transition, then review source protections and the pipeline threat checklist: untrusted pull requests, script injection, over-broad tokens, self-hosted runners, cache and artifact poisoning.
2. Level 0 or Level 1. Apply identity-and-privileged-access-security to the cloud trust: each federated role with its trust condition and permissions, and the list of stored keys that federation should replace. Live reads are Level 1 with the provided read-only identity.
3. Level 0. Review dependency pinning, license and SCA status, SBOM generation, build provenance and the SLSA level per track with the specification version used, and artifact signing with verification at deploy.
4. Level 0. Apply container-and-kubernetes-security to image builds, base image provenance, registry controls and admission policy where containers are deployed.
5. Level 1. Review IaC and policy gates. Run an installed IaC, secret or dependency scanner on local files only, without uploading anything. A secret scan reports location, type and fingerprint, never the value.
6. Level 1. Apply security-findings-and-reporting to write findings (category `supply-chain`), validate the register and draft one REMEDIATION-REQUEST per owning team, with proposed diffs in the approved workspace when the user asks.

## Where this stops for authorization

Changing a workflow, a branch rule, a repository setting, a role trust policy or a registry setting is Level 2 and belongs to the owner. So are installing a scanner, uploading code or an SBOM to an external service, and writing to a pull request. A discovered secret is reported for rotation by location and type; rotating it is the owner's Level 2 action. Never weaken a gate to make a build or deployment pass.

## Expected output

The path-to-production map, the source protection and pipeline review, the cloud trust review, dependency, SBOM, provenance and signing status, the IaC and policy gate review, findings in the contract's finding format, REMEDIATION-REQUEST drafts, and the completion report. Follow the `cloud-cybersecurity-engineer-contract` instruction.
