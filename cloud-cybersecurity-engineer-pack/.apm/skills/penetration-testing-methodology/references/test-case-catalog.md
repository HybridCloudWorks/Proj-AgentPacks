# Test-case catalog by target type

Classes of test case to choose from when writing a test plan. Each row names what is being checked and the public identifiers that describe it. It gives no payloads, exploit steps or tool recipes: the plan states the method at the level a qualified tester can repeat.

Identifier notes, as checked on 2026-12-09:

- WSTG ids follow the stable release 4.2 (`WSTG-<category>-<number>`). Release 5.0 is in development and may renumber; cite the version beside each id, and confirm the id on wstg.owasp.org before it goes into a report.
- ATT&CK ids are Enterprise technique ids. The current release on the date above was v20.1. Techniques are added, merged and deprecated between releases: confirm each id and name on attack.mitre.org and record the ATT&CK version in the plan.
- CWE ids name the weakness class a finding would carry. Confirm on cwe.mitre.org that the entry is allowed for mapping.

Every case is Level 2 and runs only when the rules of engagement cover its target and technique. The "safe proof" column is the default expected safe outcome; tighten it for the target.

## External network and perimeter

| Area | What the case checks | Identifiers | Safe proof |
|---|---|---|---|
| Public footprint | Hosts, names, certificates and services discoverable from public sources | T1596, T1593, T1590 | A list reconciled against the declared inventory |
| Service discovery | Which ports and services answer from the internet | T1595, T1046 | Scan output at the agreed rate |
| Unintended exposure | Management interfaces, databases, storage or internal tools reachable publicly | T1133, T1190, CWE-284, CWE-668 | Banner or login page reached, no authentication attempt beyond the plan |
| Known vulnerable services | Versions with published vulnerabilities, validated manually | T1190, CWE-1104 | Version evidence plus a non-destructive check |
| Remote access | VPN, remote desktop and gateway configuration, MFA enforcement | T1133, CWE-287, CWE-308 | Configuration behaviour observed with a test account |
| Authentication endpoints | Lockout, throttling and default credentials on exposed logins | T1110, WSTG-ATHN-02, WSTG-ATHN-03, CWE-307, CWE-1392 | A small, agreed number of attempts against test accounts only |
| Transport security | Protocol versions, cipher suites, certificate validity | WSTG-CRYP-01, CWE-326, CWE-295 | Handshake results |
| DNS and mail posture | Dangling records, zone exposure, sender authentication records | WSTG-CONF-10, CWE-284 | Record analysis only. Never claim a dangling name: provider policy forbids takeover |

## Internal network

| Area | What the case checks | Identifiers | Safe proof |
|---|---|---|---|
| Segmentation | Whether a zone can reach systems it should not | T1046, T1018, CWE-923 | Connection attempt results between named zones |
| Shares and services | Open file shares, unauthenticated internal services | T1135, CWE-306 | Listing of share names, no file content beyond a marker |
| Name resolution and relay exposure | Whether legacy name resolution or unsigned protocols allow interception | T1557, CWE-300 | Configuration evidence; active interception only if the rules name it |
| Directory enumeration | What an ordinary domain user can read about accounts, groups and policy | T1087, T1069 | Enumeration output, redacted |
| Credential hygiene | Service accounts with weak protection, credentials in scripts and shares | T1552, T1558, CWE-522, CWE-798 | Location and type of each credential, never its value |
| Privilege escalation paths | Misconfigured delegation, group nesting, local admin reuse | T1068, T1548, T1078, CWE-269 | The path shown as a chain of permissions, exercised once if the rules allow |
| Lateral movement | Whether a proven credential opens other systems | T1021 | One authenticated session on one named host, then stop |
| Patch posture | Missing updates with known exploitation | T1210, CWE-1104 | Version evidence; exploitation only where the rules name the host |

## Cloud configuration and identity

| Area | What the case checks | Identifiers | Safe proof |
|---|---|---|---|
| Resource and service discovery | What the test identity can list across accounts, subscriptions or projects | T1580, T1526, T1538 | Enumeration output |
| Identity enumeration | Users, roles, groups, service principals and their policies | T1087, T1069 | Policy exports |
| Privilege escalation through policy | Permissions that let an identity grant itself more (policy edit, role pass, role assumption, key creation for another identity) | T1098, T1548, T1078, CWE-269, CWE-266 | The permission is shown by analysis; one read-back of the gained identity if the rules allow. Never grant privileges to the agent's own identity |
| Cross-account and cross-tenant trust | Role trust policies, guest access, federation conditions | T1199, T1078, CWE-284 | Trust policy analysis and one assume or sign-in attempt with a test principal |
| Workload metadata and credentials | Whether a workload weakness exposes instance or task credentials | T1552, CWE-918 | Reachability of the metadata service from the application path, credential value not retrieved |
| Public storage | Buckets, containers and shares readable or writable anonymously | T1530, T1619, CWE-732 | Listing or a read of a marker object |
| Public snapshots and images | Disk snapshots, machine images and container images shared publicly | T1530, CWE-200 | Sharing attribute read from configuration |
| Secrets in configuration | Secrets in function environment variables, user data, templates and pipeline variables | T1552, CWE-798, CWE-312 | Location and type only |
| Serverless and automation | Functions or automation documents an identity can alter or invoke to act as a stronger role | T1648, T1651, CWE-269 | Permission analysis; invocation of a harmless test function only |
| Network exposure | Security groups, firewall rules and endpoints open to the internet | T1133, CWE-284 | Rule export plus one connection test |
| Logging gaps | Whether the test actions appear in the audit trail | None: a detection coverage check | The log entries for the test's own calls. Never disable or alter logging |
| Key management | Key policies that allow unintended decrypt or grant | CWE-732 | Policy analysis |

## Web application

Identifiers in this table are WSTG 4.2 unless stated.

| Area | What the case checks | Identifiers | Safe proof |
|---|---|---|---|
| Mapping | Entry points, technology, hidden content | WSTG-INFO category | Site map |
| Configuration | Admin interfaces, HTTP methods, transport headers, backup files | WSTG-CONF category | Response evidence |
| Identity management | Registration, provisioning, account enumeration | WSTG-IDNT category, CWE-204 | Differential responses for test accounts |
| Authentication | Default credentials, lockout, bypass, reset and change flows, alternative channels | WSTG-ATHN-02, -03, -04, -09, -10, CWE-287, CWE-640 | Behaviour with test accounts |
| Authorization | Path traversal, schema bypass, vertical escalation, direct object references | WSTG-ATHZ-01, -02, -03, -04, CWE-22, CWE-285, CWE-639 | Access to seeded data of a second test account |
| Session management | Cookie attributes, fixation, request forgery, logout, timeout | WSTG-SESS-02, -03, -05, -06, -07, CWE-384, CWE-352, CWE-613 | Token behaviour across login, logout and idle time |
| Input handling | Cross-site scripting, SQL and other injection, template injection, server-side request forgery, XML handling | WSTG-INPV-01, -02, -05, -07, -12, -18, -19, CWE-79, CWE-89, CWE-78, CWE-1336, CWE-918, CWE-611 | A benign, self-identifying marker reflected or evaluated; no data extraction beyond one proving value |
| Error handling | Stack traces and verbose errors | WSTG-ERRH category, CWE-209 | The error response |
| Cryptography | Transport and storage protection of sensitive values | WSTG-CRYP category, CWE-319, CWE-327 | Observation |
| Business logic | Workflow circumvention, limits on function use, request forgery, file upload type checks | WSTG-BUSL-01 to -09, CWE-841, CWE-434 | The logic flaw shown with test data and a harmless file |
| Client side | DOM scripting, redirects, cross-origin sharing, framing, browser storage | WSTG-CLNT category, CWE-601, CWE-942, CWE-1021 | Browser evidence |

## API

| Area | What the case checks | Identifiers | Safe proof |
|---|---|---|---|
| Inventory | Undocumented, deprecated or debug operations | OWASP API Security Top 10 (confirm current edition) | Operation list compared with the specification |
| Object-level authorization | One principal reading or changing another's object | WSTG-ATHZ-04, CWE-639 | Seeded object of a second test account |
| Function-level authorization | Ordinary principal calling administrative operations | WSTG-ATHZ-03, CWE-285 | Response status and body for a harmless administrative read |
| Property-level authorization | Over-returned fields and writable fields that should be read-only | CWE-213, CWE-915 | Field list in the response, one harmless property change on a test object |
| Authentication and tokens | Token validation, expiry, audience and signature checks, key handling | T1528, T1550, CWE-287, CWE-347 | Rejection or acceptance of altered test tokens |
| Resource consumption | Presence of rate limits, size and pagination limits | CWE-770 | Limits observed with a small number of requests. Never flood: this is a configuration check, not a load test |
| Server-side request forgery | Whether a URL parameter reaches internal addresses | WSTG-INPV-19, CWE-918 | A request to a tester-controlled marker endpoint or a refused internal address |
| Schema and query languages | Introspection, depth and batching limits | WSTG-APIT-01 | Introspection response and limit behaviour |

## Container and Kubernetes

| Area | What the case checks | Identifiers | Safe proof |
|---|---|---|---|
| Cluster discovery | What an in-cluster test identity can list | T1613, T1526 | Listing output |
| API server and kubelet exposure | Anonymous or over-broad access to control-plane endpoints | T1133, T1552, CWE-306 | Response to an unauthenticated read |
| RBAC escalation | Roles that allow creating workloads, reading secrets, impersonation or binding roles | T1078, T1098, CWE-269 | Permission review output; one harmless action in a test namespace |
| Workload isolation | Privileged settings, host namespaces, host path mounts, added capabilities | T1611, T1610, CWE-250 | The setting shown in the workload specification; escape attempt only in a namespace and node the rules name |
| Service account tokens | Token mounting and what the token can do | T1528, T1552, CWE-522 | Token permissions listed, value not exported |
| Network policy | Whether namespaces and pods that should be isolated can connect | T1046, CWE-923 | Connection results between test pods |
| Secrets | Secrets readable by workloads that do not need them, secrets in images or environment | T1552, CWE-312 | Name, namespace and type only |
| Image and registry | Pull and push permissions, unsigned or mutable tags | T1525, CWE-494 | Registry permission read; no push to a shared repository |
| Node and metadata access | Workload reach to the node's cloud credentials | T1552, CWE-918 | Reachability shown, credential not retrieved |

## Assumed breach, purple team and red team

- Assumed breach: start from the foothold named in the rules of engagement and select from the internal, cloud and Kubernetes tables. Add one case per objective that asks "was this detected, by which rule, how fast".
- Purple team: each case is one technique with its ATT&CK id, the expected telemetry and the expected detection. The outcome recorded is detected, logged but not alerted, or not visible. Gaps go to security-monitoring-and-detection-engineering.
- Red team: the plan is an objective and a list of permitted technique classes, approved by an executive sponsor and coordinated by a control group. It needs its own rules of engagement and, on some providers, a request to the provider in advance. Nothing in this catalog authorizes stealth or evasion.

## Cases this catalog never contains

Denial of service or resource exhaustion, destructive writes or deletions, ransomware simulation that encrypts real data, takeover of names or storage that belong to someone else, attacks on provider infrastructure or other tenants, and social engineering that the rules of engagement do not name.
