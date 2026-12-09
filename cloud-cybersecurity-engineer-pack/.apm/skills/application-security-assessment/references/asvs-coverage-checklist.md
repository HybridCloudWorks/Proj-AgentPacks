# ASVS coverage checklist

Keyed to the chapter structure of OWASP ASVS 5.0.0 (checked on https://asvs.owasp.org/ on 2026-12-09). Confirm the current version before use. If a newer version is published, re-key this list to its chapters and cite ids in the form `v<version>-<chapter>.<section>.<requirement>`.

This is a coverage aid. It summarizes what to look for in each chapter in this pack's own words; it is not the standard. Open the standard for the exact requirement text, the level each requirement belongs to, and the requirement id you cite.

## How to record a result

For each row record: result (`met`, `not met`, `not applicable` with reason, `not assessed` with reason), the evidence (file and line, configuration key, document section or test log entry), and the evidence level (`documented`, `static`, `configuration`, `tested`). When a result is reported as a control conclusion under the pack's contract, `met` maps to `Satisfied`, `not met` to `Other Than Satisfied`, `not applicable` to `Not Applicable` (with the reason) and `not assessed` to `Not Assessed`.

## Chapters

| Chapter | What to establish | Typical evidence | Related Top 10:2025 | Common CWE |
|---|---|---|---|---|
| V1 Encoding and Sanitization | Output is encoded for the context it lands in; queries are parameterized; OS commands, templates, LDAP, XPath and similar interpreters never receive concatenated input; deserialization of untrusted data is avoided or type-restricted | Data-path trace from entry point to sink; framework auto-escaping settings; query builder usage | A05 Injection | CWE-79, CWE-89, CWE-78, CWE-94, CWE-502 |
| V2 Validation and Business Logic | Input is validated server-side against an expected shape; business rules (limits, sequence, quantity, state transitions) are enforced server-side; anti-automation exists where abuse matters | Validation schemas; state machine code; rate and limit configuration | A06 Insecure Design | CWE-20, CWE-841, CWE-770 |
| V3 Web Frontend Security | Content security policy, cookie attributes, cross-origin resource sharing rules, framing protection, cross-site request forgery defences, safe handling of browser storage and of redirects | Response header configuration; cookie settings; CORS allowlist | A02 Security Misconfiguration, A05 Injection | CWE-352, CWE-1021, CWE-942, CWE-601 |
| V4 API and Web Service | Consistent content types and parsers, HTTP method restrictions, protection against request smuggling and parser differentials, GraphQL and WebSocket controls where used | Gateway and server configuration; schema definitions | A02 Security Misconfiguration | CWE-444, CWE-436 |
| V5 File Handling | Uploads are limited by type, size and count; stored outside the web root or in object storage with safe names; scanned where required; downloads cannot traverse paths; served with safe content types | Upload handler code; storage configuration | A01 Broken Access Control, A05 Injection | CWE-434, CWE-22, CWE-73 |
| V6 Authentication | Password and credential rules, multi-factor support, credential recovery, protection against guessing and stuffing, no default accounts, secure handling by the identity provider integration | Identity provider configuration; lockout and throttling settings; recovery flow code | A07 Authentication Failures | CWE-287, CWE-306, CWE-307, CWE-640 |
| V7 Session Management | Session identifiers are unpredictable, rotated at login and privilege change, expire on idle and absolute timers, and are invalidated at logout and on credential change | Session library configuration; logout handler; token lifetime settings | A07 Authentication Failures | CWE-384, CWE-613 |
| V8 Authorization | Every request for a function or an object is authorized server-side against the caller's identity, role and tenant; deny by default; no reliance on hidden fields or client checks | The authorization decision point for each handler; the role and permission matrix; tenant filter in data access | A01 Broken Access Control | CWE-862, CWE-863, CWE-639, CWE-284 |
| V9 Self-contained Tokens | Signed tokens are verified with an allowlisted algorithm and a trusted key source; issuer, audience, expiry and token type are checked; tokens are not trusted for more than they were issued for | Token validation code and library options; key retrieval configuration | A07 Authentication Failures, A04 Cryptographic Failures | CWE-347, CWE-345 |
| V10 OAuth and OIDC | Correct grant types for the client type, exact redirect URI matching, proof key for code exchange, state and nonce handling, token storage and scope limits | Client registration; authorization server metadata; client code | A07 Authentication Failures | CWE-601, CWE-352, CWE-287 |
| V11 Cryptography | Approved algorithms and modes, keys from a key management service, secure random sources, password storage with an adaptive function, inventory that supports algorithm change | Crypto calls in code; key management configuration; algorithm inventory | A04 Cryptographic Failures | CWE-327, CWE-326, CWE-330, CWE-916 |
| V12 Secure Communication | TLS on every external and internal hop that carries sensitive data, current protocol versions, certificate validation not disabled, strict transport security at the edge | Listener and client TLS settings; service mesh policy | A04 Cryptographic Failures | CWE-319, CWE-295 |
| V13 Configuration | Secrets held in a secret manager and not in code or images; debug features off; least-privilege service accounts; dependencies' default settings reviewed; unintended data exposure through backups or source maps prevented | Deployment manifests; environment configuration; secret scan results | A02 Security Misconfiguration | CWE-798, CWE-16, CWE-489 |
| V14 Data Protection | Sensitive data identified and minimized, not written to logs, URLs or caches, protected at rest, with retention and deletion honoured on the client and server | Data classification; logging code; cache headers | A04 Cryptographic Failures | CWE-200, CWE-312, CWE-532 |
| V15 Secure Coding and Architecture | Dependencies inventoried and maintained, dangerous language features contained, safe concurrency, mass-assignment protection, defence against prototype pollution and similar object-injection classes | SBOM or lockfile; binding and allowlist code; concurrency controls | A03 Software Supply Chain Failures, A08 Software or Data Integrity Failures | CWE-1104, CWE-915, CWE-362 |
| V16 Security Logging and Error Handling | Security events (authentication, authorization failure, administrative change, input rejection) are logged with who, what, when and where, protected from tampering, free of secrets; errors fail closed and reveal nothing useful to an attacker | Logging calls at decision points; log pipeline configuration; error handlers | A09 Security Logging and Alerting Failures, A10 Mishandling of Exceptional Conditions | CWE-778, CWE-117, CWE-209, CWE-755 |
| V17 WebRTC | Only when used: media and signalling server controls, relay credentials, resource limits | Server configuration | A02 Security Misconfiguration | CWE-770 |

The Top 10 and CWE columns are orientation only and reflect this pack's judgment, not an official OWASP mapping. Confirm a CWE id on https://cwe.mitre.org/ before putting it in a finding.

## Choosing the level

ASVS defines verification levels (three in the 5.0 line; confirm in the standard). Read the standard's own description of each before agreeing one with the owner, and record the reason. As a rule of thumb: the first level is the floor for any internet-facing application, the second suits applications that handle sensitive or regulated data, and the third suits applications where failure causes severe harm. A level is a verification target, not a rating the application "achieves" on this pack's say-so.

## Coverage statement

End the verification record with: ASVS version, level, chapters assessed, chapters not applicable with reasons, chapters not assessed with reasons, and the highest evidence level reached per chapter.
