# Coverage against the OWASP API Security Top 10

Keyed to the 2023 edition, the current edition on https://owasp.org/API-Security/ when checked on 2026-12-09. Confirm the current edition before use; if it has changed, re-key the rows and cite the new ids. The review questions and evidence notes are this pack's own; read the OWASP text for the authoritative description of each risk.

For each row record: result (`met` when the row was assessed and no weakness was found, `not met` with the finding id, `not applicable` with reason, `not assessed` with reason), evidence and evidence level. `met` means no weakness was found by the method and at the evidence level recorded, not that none exists. When a result is reported as a control conclusion under the pack's contract, `met` maps to `Satisfied`, `not met` to `Other Than Satisfied`, `not applicable` to `Not Applicable` (with the reason) and `not assessed` to `Not Assessed`.

| Id | Risk | What to establish by static review (Level 0 or 1) | What an authorized live test adds (Level 2) | Evidence that proves a weakness | Common CWE |
|---|---|---|---|---|---|
| API1:2023 | Broken Object Level Authorization | Every operation taking an object identifier checks the caller's right to that object, with tenant or owner in the data lookup | Account A requests an object owned by account B, for read and for each write method | Request made as A, response containing or changing B's object, both identities recorded, data redacted | CWE-639, CWE-862 |
| API2:2023 | Broken Authentication | Which operations are anonymous; token validation completeness; credential recovery and throttling design; API keys not used as user proof | Calls without a token, with an expired token and with a token for another audience are refused | The accepted request and the validation step that is missing | CWE-287, CWE-306, CWE-307 |
| API3:2023 | Broken Object Property Level Authorization | Responses built from explicit per-caller models; request binding restricted to an allowlist of writable fields | Compare returned fields across roles; submit a field the role should not set and read the object back | Response showing a field the role should not see, or a stored change to a protected field | CWE-213, CWE-915 |
| API4:2023 | Unrestricted Resource Consumption | Limits on payload, page, batch, upload, query depth and complexity, timeouts, per-client rate and quota, spend caps on paid downstream calls | Confirm a limit is enforced by a small number of requests just past the documented bound. Never test by exhaustion | Configuration showing no limit, or one over-bound request accepted | CWE-770, CWE-400 |
| API5:2023 | Broken Function Level Authorization | Role model against routes; administrative operations; alternative methods and older versions of the same path | A low-privilege account calls an operation reserved for a higher role | The accepted request with the role of the caller recorded | CWE-285, CWE-862 |
| API6:2023 | Unrestricted Access to Sensitive Business Flows | Which flows cause harm when automated (purchase, reservation, sign-up, referral, messaging) and what slows automation | Usually design review only; any automation test needs its own line in the rules of engagement | Absence of any control on a flow the business names as sensitive | CWE-799, CWE-841 |
| API7:2023 | Server Side Request Forgery | Operations that fetch a caller-supplied destination; allowlist after resolution; redirect handling; egress policy; metadata service protection | A request naming a tester-controlled destination agreed in the rules of engagement shows the fetch occurs. Do not target internal or provider addresses | The outbound request observed at the agreed destination | CWE-918 |
| API8:2023 | Security Misconfiguration | Gateway and server hardening, cross-origin rules, verbose errors, unneeded methods, missing transport security, default credentials on management interfaces, unpatched components | Passive observation of headers and error responses during other tests | The configuration item or response showing the setting | CWE-16, CWE-209, CWE-942 |
| API9:2023 | Improper Inventory Management | Documented versus deployed versus observed comparison; owners; retirement of old versions; non-production hosts exposed with production data | Confirm a listed deprecated route still answers, with one request | Route present in gateway export or answering, absent from the documented inventory | CWE-1059 |
| API10:2023 | Unsafe Consumption of APIs | Validation of third-party responses, transport security and authentication to upstreams, redirect following, timeouts, and limits on trust in partner data | Normally design and code review only | Code path where upstream data reaches a sink without validation | CWE-20, CWE-918 |

The CWE column is orientation chosen by this pack, not an official mapping. Confirm each id on https://cwe.mitre.org/ before citing.

## Authorization test matrix

Authorization conclusions need two identities. Prepare, with the owner:

| Dimension | Minimum for a meaningful result |
|---|---|
| Tenants | Two test tenants with distinct data |
| Users per tenant | Two users of the same role, plus one user of each other role |
| Unauthenticated | One case per operation class |
| Service identity | One case showing a service credential cannot act outside its purpose |

For each operation record: caller identity, target object owner, expected result from the role model, established result, evidence level. A matrix filled only from the specification is `documented`; filled from handler code it is `static`.

## Inventory record fields

`api`, `host`, `path_or_operation`, `method`, `version`, `environment`, `authentication` (none, key, user token, service identity, mutual TLS), `authorization_model`, `data_classification`, `owner`, `documented` (yes or no), `deployed` (yes or no), `observed` (yes, no or unknown), `behind_gateway` (yes or no), `status` (current, deprecated, retired), `notes`.

## Severity notes

- Cross-tenant read or write of sensitive data is normally Critical or High regardless of how hard the identifier is to guess.
- An unowned, internet-reachable endpoint is a finding in its own right; its severity follows the data it can reach.
- A missing limit is rated by what an abuser can make the organization spend or deny, not by the absence of the setting alone.
