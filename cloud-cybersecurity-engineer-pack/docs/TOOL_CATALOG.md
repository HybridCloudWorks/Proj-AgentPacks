# Tool catalog

Third-party tools the pack can use, grouped by purpose. This page is for people deciding what to make available to the agent.

## Ground rules

- The pack installs nothing and configures nothing. A tool is used only if it is already installed and the user has authorized its use.
- Installing a tool, plugin, CLI extension, agent or MCP server is always Level 2.
- Sending code, findings, hashes, indicators or results to a hosted service is always Level 2, including a scanner's own cloud dashboard or telemetry. Run tools with upload and telemetry off.
- This page states no tool versions. Command syntax and flags change; the skills tell the model to read a command's help before relying on a flag.
- The "examples" column separates tools the skills name from tools listed here only as common examples of the class. The second kind comes from general knowledge and was not checked by the authors on any date. Naming a tool is not an endorsement.
- A tool result is evidence at a stated level. It is never a conclusion on its own.

The levels are those in `APPROVAL_MATRIX.md`: Level 1 is local, passive and reversible; Level 2 is consequential and needs explicit approval, and for active testing, rules of engagement.

## Cloud and platform command lines

| Tool | What it proves | Typical use and level | Skills that use it |
|---|---|---|---|
| AWS CLI | The configuration a named account returns to a read-only identity at the time of the read (evidence level `configuration`) | `list`, `describe` and `get` calls, policy reads and time-bounded log reads with explicit profile and region: Level 1. Anything that creates, changes or deletes, generating a new credential report, creating an analyzer, a billed query: Level 2 | aws-security-posture-assessment, network, host, container, data protection, monitoring, incident response |
| Azure CLI (`az`) | The same, for a named tenant, management group or subscription | Read-only `list` and `show` calls: Level 1. Installing the `resource-graph` extension if it is absent: Level 2. Any write: Level 2 | azure-security-posture-assessment and the same cross-provider skills |
| Google Cloud CLI (`gcloud`) | The same, for a named organization, folder or project | Read-only `list` and `describe` calls with an explicit project or scope: Level 1. Any write, asset export or component install: Level 2 | google-cloud-security-posture-assessment and the same cross-provider skills |
| `kubectl` | What the cluster API returns to the identity used | `get` in table form (never `-o yaml` or `-o json` on Secrets), `describe` (not on Secrets) and `auth can-i --list`, with a kubeconfig the user supplied: Level 1. Fetching cluster credentials into a kubeconfig: Level 2. `exec`, `apply`, `delete`, port-forwarding or deploying anything: Level 2 | container-and-kubernetes-security |
| `gh` | Repository and organization settings as the platform reports them | Read-only API queries on named repositories with a read-only identity: Level 1. Any write, comment, workflow trigger or setting change: Level 2 | software-supply-chain-and-pipeline-security |

Limit of this class: a configuration read shows what is configured, not that a control operated across a period, and not what an attacker could do with it. The identity's own permissions bound what it can see, so a clean result can mean "not visible".

## Cloud posture scanners

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the posture skills as options: Prowler, ScoutSuite. Provider services read by the skills: AWS Security Hub CSPM, Microsoft Defender for Cloud, Security Command Center | That a named account, subscription or project passes or fails the scanner's automated checks for a stated benchmark version at scan time | A scan with the assessment identity is Level 1 only when every check it makes is a list, describe or get call and nothing is uploaded; a scanner that generates provider reports, starts scans, creates resources or sends results outside is Level 2. Reading existing findings from a provider service: Level 1. Enabling a service or a standard, starting a provider scan, or sending results to a hosted service: Level 2 |

Limits: a scanner automates only part of a benchmark, and the benchmark version it implements is often older than the current release. The skills record which version each result comes from and mark recommendations the tooling does not automate as Not Assessed. Some scanners perform reads that the skills class as Level 2, such as generating a credential report, so review what a scanner will call before running it. That caution is from general knowledge and was not verified against any scanner's documentation.

## Static application security testing (SAST)

| Examples | What they prove | Typical use and level |
|---|---|---|
| None named in the skills. Common examples of the class: Semgrep, CodeQL, Bandit | That a code pattern associated with a weakness is present at a file and line (evidence level `static`) | Run on local files with result upload off: Level 1 |

Limit: presence, not reachability or exploitability. The application skill triages each result for true positive, reachability and duplicates before it becomes a finding.

## Infrastructure-as-code and policy scanners

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the supply chain skill's references: Checkov, KICS, Trivy, cfn-lint, PSRule, Conftest. Workflow linters are named as a class | That a template, module, manifest or workflow file declares a risky setting, or violates a written policy | Run on local files: Level 1 |

Limit: the file, not the deployed state. A resource changed by hand, or a variable resolved at deploy time, can differ. Compare with a configuration read where it matters.

## Secret scanners

| Examples | What they prove | Typical use and level |
|---|---|---|
| None named in the skills. Common examples of the class: Gitleaks, TruffleHog, detect-secrets | That a string matching a credential pattern exists at a file, line and commit | Run on local files or a local clone, with verification against live services off: Level 1. Validating a found credential against the live service is credential testing: Level 2 |

Limits: a match is not proof the credential is live, and a miss is not proof none exists. Report file, line, secret type and a fingerprint, never the value. A real exposed secret also needs rotating, which is the owner's Level 2 decision.

## Dependency and software composition analysis (SCA)

| Examples | What they prove | Typical use and level |
|---|---|---|
| None named in the skills. Common examples of the class: OSV-Scanner, pip-audit, npm audit, OWASP Dependency-Check | That a declared or resolved component version has a published advisory | Run on local manifests and lockfiles: Level 1. Most of these tools fetch advisory data from the network, which is a download, not an upload. Check that the tool sends no manifest or source to a hosted service; if it does, that use is Level 2 |

Limit: an advisory on a component, not that the vulnerable function is called. The vulnerability skill adds exploit likelihood, known exploitation, exposure and asset criticality before prioritizing.

## SBOM generators and provenance tools

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the supply chain skill: cosign for verification, with CycloneDX and SPDX as formats. Common generator examples: Syft, Trivy | An SBOM lists the components found in an artifact by the generator's method. Signature and provenance verification shows who signed an artifact and which builder produced it, if the expected identity is pinned | Generating an SBOM from local files or an image already pulled: Level 1. Verifying a named artifact by reading from a registry the user named, with no transparency-log or other external lookup (a supplied key or an offline bundle): Level 1; verification that queries a transparency log or another external service sends hashes outside and is Level 2. Signing, attesting, pushing or publishing anything: Level 2 |

Limits: an SBOM is as complete as the generator's detection. A valid signature shows origin, not that the content is safe.

## Image scanners

| Examples | What they prove | Typical use and level |
|---|---|---|
| Trivy is named in the supply chain skill's references. Common examples of the class: Grype, Docker Scout | That an image's packages have published advisories, and sometimes that its configuration breaks a rule | Scanning an image already pulled, or a local archive: Level 1. Pulling an image from a registry the repository does not already reference, or scanning inside a running cluster: Level 2 |

Limit: the image as built. A running container can differ, and a fixed base image does not fix images already deployed.

## Kubernetes benchmark and cluster tools

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the container skill as classes: benchmark jobs, in-cluster scanners, runtime sensors, policy-as-code test runners. Admission controllers named: Pod Security Admission, Gatekeeper, Kyverno. Common benchmark tool example: kube-bench | That a cluster or node meets the automated checks of a stated CIS benchmark version, or that manifests pass a policy | Reading the results of a tool already running, or testing local manifests against policy: Level 1. Deploying a benchmark job, scanner or sensor into a cluster: Level 2, because it creates workloads that are often privileged with host access |

Limit: a managed service hides control plane settings the generic benchmark checks, so use the benchmark that matches the platform and mode.

## Host benchmark scanners

| Examples | What they prove | Typical use and level |
|---|---|---|
| None named in the skills. Common examples of the class: OpenSCAP, Lynis, the CIS assessment tooling | That a host's settings match a stated benchmark version and profile | Reading an existing scan report: Level 0. Running on a local image file or a mounted offline copy: Level 1. Running on a live host, or sending any script through a run-command channel: Level 2 |

## Detection rule tooling

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the monitoring skill: Sigma as a format, `sigma-cli` as its converter | That a rule is well formed and converts to a platform query | Converting or linting a local rule file with an installed converter: Level 1. Deploying or changing a rule, a log setting or an alert route: Level 2. Simulating an attack to test a detection: Level 2 under rules of engagement |

Limit: a rule that converts is not a rule that fires. Only a test under authorization, or operating evidence, shows that.

## Network testing tools

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the skills as classes only: network mappers, port scanners, TLS configuration scanners, vulnerability scanners, credential auditing tools, cloud and Kubernetes enumeration tools. Common examples: nmap, testssl.sh, sslyze | What answers on a network at the time of the test, from the tester's position (evidence level `tested`) | Every use against a live system is Level 2 and needs rules of engagement, with the provider's testing policy confirmed. No use of this class is Level 1 |

Limits: one position, one moment. Rate and timing must keep the test non-destructive. Flooding, stress and denial-of-service testing are hard limits and are never run.

## Web and API testing tools

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the skills as classes only: DAST scanners, intercepting proxies, API clients, fuzzers, schema-driven test generators. Common examples: OWASP ZAP, Burp Suite | That a running application or API responds to a request in a way that shows a weakness | Every use that sends requests to a running system is Level 2 and needs rules of engagement, including against staging. Linting an API specification file locally is Level 1 |

Limit: coverage depends on authentication, crawl depth and the test cases chosen. Untested areas are stated in the report.

## AI evaluation and red-team harnesses

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the AI skill as classes only: local scanners for model files, notebooks and MCP configuration; evaluation and red-team harnesses | A local scanner shows a risky file format or a suspicious tool description. A harness shows how a running system responded to a set of adversarial inputs | Local scanners without upload: Level 1. Every harness run against a running system, including a test deployment: Level 2 under rules of engagement. It also consumes paid tokens |

## Forensic and incident tools

| Examples | What they prove | Typical use and level |
|---|---|---|
| Named in the incident skill as a class only | What a preserved copy of a disk, memory image or log set contains | Analysis of evidence already collected, on a local copy: Level 1. Taking a snapshot or image from a system, placing a retention hold or lock, or any containment action: Level 2 with the incident commander's or system owner's decision. Sending a sample, hash or indicator to an external service: Level 2 |

## The pack's own scripts

These ship inside the skills, use the Python standard library only, read local files and never contact a system. Running one is Level 1.

| Script | Skill | What a pass shows |
|---|---|---|
| `scope_guard.py` | security-engagement-scoping-and-authorization | The rules-of-engagement file is well formed, or a target is in scope at a given time. Not that the authorization is genuine |
| `risk_score.py` | security-risk-assessment-and-treatment | The risk register has its required fields and no accepted risk is expired or unapproved. Not that the ratings are right |
| `findings_register.py` | security-findings-and-reporting | The findings register is well formed and shows no obvious secret pattern. Not that the findings are true |
| `control_coverage.py` | control-framework-mapping | Every conclusion in the control map has the evidence, reason, gap and owner fields it needs. Not that a control operates |
| `evidence_manifest.py` | audit-evidence-and-attestation | The files in an evidence folder match the hashes in the manifest. Not that the evidence is relevant or sufficient |
