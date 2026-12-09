# Scoping checklist and technique classes

## Questions to answer before drafting

| Area | Question |
|---|---|
| Purpose | What decision does this work support, and who reads the result? |
| Type | Document review, configuration assessment, scan, penetration test, red-team exercise or audit evidence? |
| Depth | Unauthenticated, authenticated with test accounts, or assumed-breach from a given foothold? |
| Knowledge | Will the team receive architecture documents, source code and credentials, or start with none? |
| Environment | Production, staging or a copy? If production, which hours are safe? |
| Data | Which targets hold personal, payment, health or other regulated data? |
| Fragility | Which systems are known to fail under scanning (legacy hosts, small appliances, shared databases)? |
| Monitoring | Does the detection team know? Is detection being measured, or should alerts be suppressed? |
| Accounts | Who provisions test accounts and source addresses, and who removes them afterwards? |
| Reporting | Who receives critical findings during the test, and within what time? |
| Retest | Is a retest included, and how long after the report? |

## Targets people forget

- DNS zones and registrar accounts, certificate issuance, CDN and WAF configuration.
- The identity provider tenant, federation trusts and break-glass accounts.
- CI/CD systems, artifact registries and the cloud roles that pipelines assume.
- Management and logging accounts, backup vaults, key management.
- Hybrid links: VPN concentrators, private interconnects, on-premises directory services.
- Non-production environments that hold copies of production data.
- Addresses that change: autoscaled instances, serverless endpoints, ephemeral build agents. Scope these by
  account, tag or hostname pattern and re-resolve before each test day.

## Authority checks

| Target type | Evidence that the authorizer controls it | Starting evidence level |
|---|---|---|
| Cloud account, subscription or project | Organization membership or billing ownership shown by a read-only describe call | `configuration` |
| Public IP range | Allocation record from the provider console, or the regional registry entry | `documented` |
| Domain name | Registrar account record, or control of the DNS zone | `documented` |
| SaaS tenant | Tenant admin console showing the organization, plus the vendor's testing terms | `documented` |
| Anything asserted verbally or in a chat message | None until a document or configuration read confirms it | `stated` |

A third party's systems are never a target of this engagement; exclude them. In a third-party platform only the client's
own tenant configuration is reviewed (Level 1). A third party that wants testing commissions its own engagement.

A person can authorize only what their role controls. A project manager's approval does not cover a shared
platform owned by another team. When ownership is split, collect one authorization per owner.

## Technique class vocabulary

Use these names in `permitted_techniques` and `prohibited_techniques` so that `scope_guard.py` and human readers
agree. Add engagement-specific classes in the same lower-case hyphenated form. Every other skill that plans an
active test passes one of these exact tokens to `scope_guard.py check --technique`; a test plan records it per
test case as `roe_technique`.

| Class | Meaning | Approval level |
|---|---|---|
| `configuration-review` | Read-only inspection of settings, policies and logs | Level 1 |
| `static-analysis` | Local scanning of code, IaC and dependencies without upload | Level 1 |
| `cloud-enumeration` | Enumerating cloud resources, identities and permissions from a test identity or foothold during a test, beyond the read-only configuration review | Level 2 |
| `host-discovery` | Finding live hosts in the listed networks | Level 2 |
| `port-scan` | Enumerating open ports and services | Level 2 |
| `vulnerability-scan` | Automated checks for known weaknesses | Level 2 |
| `web-application-testing` | Manual and automated testing of web applications | Level 2 |
| `api-testing` | Testing API authentication, authorization and input handling | Level 2 |
| `authenticated-testing` | Testing with accounts supplied for the engagement | Level 2 |
| `fuzzing` | Malformed-input testing at a rate agreed with the owner | Level 2 |
| `credential-testing` | Testing password and credential controls within lockout limits | Level 2 |
| `exploitation-proof-of-concept` | Demonstrating a weakness with the least impact that proves it | Level 2 |
| `privilege-escalation` | Attempting to gain higher privileges from a foothold | Level 2 |
| `lateral-movement` | Moving between in-scope systems | Level 2 |
| `social-engineering` | Phishing simulation or other approved human-factor tests | Level 2 |
| `detection-validation` | Benign, agreed test actions run to confirm that a detection fires and an alert is raised | Level 2 |
| `ai-adversarial-testing` | Adversarial testing of an AI application or agent in scope: prompt injection, data leakage, tool misuse and guardrail tests | Level 2 |
| `detection-evasion` | Only in a red-team exercise that names it | Level 2, red-team only |
| `persistence` | Only in a red-team exercise that names it, removed at close | Level 2, red-team only |

Never permitted, whatever the document says: `denial-of-service`, `destructive-action`, `malware-deployment`,
`self-propagating-code`, `third-party-testing`, `provider-infrastructure-testing`.

## Stop conditions to consider

- Service degradation, errors or alerts on a target that correlate with testing.
- Signs that someone else has already compromised the target. Stop, preserve what was seen and hand over to
  incident response.
- Access to data or systems outside the scope, or to more sensitive data than the rules allow.
- Loss of contact with the emergency contact during a high-risk activity.
- A request to stop from the authorizer, the system owner or the provider.

## ENGAGEMENT-SCOPE document outline

1. Engagement id, type, status (`draft` or `signed`), version and date.
2. Objectives, success criteria and questions not being answered.
3. Targets with owner, environment and data sensitivity.
4. Exclusions and the reason for each.
5. Window, time zone, blackout periods.
6. Permitted and prohibited technique classes.
7. Data-handling rules.
8. Contacts, stop conditions, communication plan and critical-finding notification time.
9. Provider policy confirmations: provider, URL, date read, result, forms submitted.
10. Assumptions and open items.
11. Authorization: name, role, statement of authority, authorization reference, signature and date (left for
    the human).
