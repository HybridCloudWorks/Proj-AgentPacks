# Pipeline threat checklist

Review questions for CI/CD definitions and settings, grouped by threat. The right-hand column gives the related id from the OWASP Top 10 CI/CD Security Risks (ids checked on https://owasp.org/www-project-top-10-ci-cd-security-risks/ on 2026-12-09; confirm they are unchanged before citing). The questions are platform-neutral; translate each to the platform's own setting names from its current documentation.

For each item record: `met`, `not met`, `not applicable` or `not assessed`, with file and line or setting name, and evidence level (`static` for files, `configuration` for settings read from the platform). When a result is reported as a control conclusion under the pack's contract, `met` maps to `Satisfied`, `not met` to `Other Than Satisfied`, `not applicable` to `Not Applicable` (with the reason) and `not assessed` to `Not Assessed`.

## 1. Untrusted code and triggers

| Check | Why it matters | Id |
|---|---|---|
| Triggers that run on pull requests from forks or outside contributors do not receive secrets or a write-capable token | Code the organization has not reviewed would run with its credentials | CICD-SEC-4 |
| Any trigger that runs in the context of the base repository never checks out or executes the contributor's code | This pattern gives unreviewed code the base repository's privileges | CICD-SEC-4 |
| Workflows started by comments, labels or other events anyone can cause are limited to trusted actors | Event-driven runs are an indirect way to reach privileged jobs | CICD-SEC-1, CICD-SEC-4 |
| First-time and outside contributors need approval before any pipeline runs | Limits exposure of runners and caches | CICD-SEC-1 |
| Pipeline definitions and the scripts they call are protected by owner review | Editing the pipeline is equivalent to editing production | CICD-SEC-1, CICD-SEC-5 |

## 2. Script injection

| Check | Why it matters | Id |
|---|---|---|
| Values an outsider controls (titles, branch names, commit messages, comment bodies, file names, issue text) are never expanded by the pipeline's template engine directly inside a shell or script step | The text becomes part of the script | CICD-SEC-4 |
| Such values are passed through environment variables or typed inputs and quoted in the script | The shell then treats them as data | CICD-SEC-4 |
| Dynamic generation of pipeline steps from repository content is reviewed | Generated steps inherit the job's privileges | CICD-SEC-4 |

## 3. Token and permission scope

| Check | Why it matters | Id |
|---|---|---|
| The platform's automatic job token defaults to read-only at organization or repository level | Limits what any compromised step can change | CICD-SEC-2, CICD-SEC-5 |
| Each job declares only the permissions it needs | Least privilege per job | CICD-SEC-5 |
| The pipeline cannot approve or merge its own changes | Preserves two-person control | CICD-SEC-1 |
| Long-lived personal or machine tokens are absent, or inventoried with owner, scope and expiry | They outlive the job and are hard to trace | CICD-SEC-6 |
| Secrets are scoped to environments with required reviewers, not to the whole repository or organization | Limits which jobs can read them | CICD-SEC-6 |
| Secrets are not printed, written to artifacts or caches, or passed to third-party steps that do not need them | Common leak paths | CICD-SEC-6 |

## 4. Cloud authentication

| Check | Why it matters | Id |
|---|---|---|
| Pipelines obtain short-lived cloud credentials through workload identity federation, not stored keys | Removes long-lived secrets from the platform | CICD-SEC-6 |
| The cloud role's trust condition pins the issuer, the audience and a subject that names the exact repository and the allowed branch, tag or environment | A loose condition lets other repositories or branches assume the role | CICD-SEC-2 |
| No wildcard that spans an organization or all branches unless documented and justified | Typical cause of cross-repository privilege escalation | CICD-SEC-2 |
| Separate roles for plan or read and for apply or deploy; production roles assumable only from protected references | Unreviewed branches cannot change production | CICD-SEC-5 |
| Role permissions match the job, and session duration is short | Limits the effect of a stolen token | CICD-SEC-2 |
| Cloud audit logs record the federated subject so a session can be traced to a pipeline run | Needed for investigation | CICD-SEC-10 |

Provider notes, each to be confirmed in current documentation: on AWS the condition is on the role trust policy's subject and audience claims for the identity provider; on Azure it is the federated identity credential's issuer, subject and audience on an application or managed identity; on Google Cloud it is the workload identity pool provider's attribute mapping and attribute condition plus the principal set bound to the service account.

## 5. Third-party components in the pipeline

| Check | Why it matters | Id |
|---|---|---|
| Reusable actions, tasks, orbs, templates and plugins are pinned to an immutable reference such as a full commit hash or digest | A mutable tag can be repointed | CICD-SEC-3, CICD-SEC-8 |
| An allowlist restricts which third-party components may run | Reduces exposure to a compromised publisher | CICD-SEC-8 |
| Build container images are pinned by digest and come from approved registries | Same risk as any dependency | CICD-SEC-3 |
| Updates to pinned references arrive as reviewed changes | Keeps pins current without blind trust | CICD-SEC-3 |
| Integrations and apps installed on the organization have minimal scopes and an owner | Third-party access to source and secrets | CICD-SEC-8 |

## 6. Runners and build environments

| Check | Why it matters | Id |
|---|---|---|
| Self-hosted runners are never available to public repositories or untrusted triggers | Outsiders could run code on internal hosts | CICD-SEC-7 |
| Runners are ephemeral, or wiped between jobs | Prevents one job leaving something for the next | CICD-SEC-7 |
| Runner groups separate trust levels (production deploy, internal build, untrusted) | Stops a low-trust job reaching a high-trust runner | CICD-SEC-5 |
| Runner hosts have no standing cloud credentials, restricted egress and no route to networks they do not need | Limits lateral movement from a build | CICD-SEC-7 |
| Runner images are patched and built from a controlled pipeline | The runner is part of the supply chain | CICD-SEC-7 |

## 7. Caches and artifacts

| Check | Why it matters | Id |
|---|---|---|
| Caches written by untrusted or lower-trust jobs are not restored by privileged jobs | Poisoned cache content executes later with more privilege | CICD-SEC-9 |
| Release jobs build from a clean state or verify cache content | Same | CICD-SEC-9 |
| Artifacts passed between jobs or workflows are verified (digest or attestation) before use, especially across trust levels | An earlier job could substitute content | CICD-SEC-9 |
| Artifact retention and access are limited; artifacts contain no secrets | Artifacts are often readable more widely than expected | CICD-SEC-6 |

## 8. Flow control and visibility

| Check | Why it matters | Id |
|---|---|---|
| Production deployment needs approval from a named group and cannot be self-approved | Two-person control | CICD-SEC-1 |
| Deployments originate only from protected branches or signed tags | Ties production to reviewed source | CICD-SEC-1 |
| Platform audit logs, pipeline logs and setting changes are exported to central logging with retention | Detection and investigation | CICD-SEC-10 |
| Alerts exist for protection changes, new secrets, new runners and disabled checks | These changes precede most pipeline abuse | CICD-SEC-10 |

## Source control protections

- Protected default and release branches: pull request required, at least one approval from someone other than the author, stale approvals dismissed on new commits, required status checks, conversation resolution where used.
- Owner review required for pipeline definitions, dependency manifests and infrastructure code.
- Force push and branch deletion blocked; administrators included in the rules; bypass lists short and justified.
- Signed commits or signed tags where the organization requires proof of authorship; verify that signatures are checked, not just produced.
- Organization: multi-factor authentication enforced, base permission read or none, outside collaborators reviewed, default-branch protections applied through organization-level rules so new repositories inherit them.
