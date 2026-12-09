# Token handling and protocol-specific checklist

Review items for OAuth 2.x, OpenID Connect, JWT, service-to-service trust, GraphQL and gRPC. Confirm current guidance before citing a document: RFC 9700 (OAuth 2.0 security best current practice, BCP 240, published January 2025) was checked on 2026-12-09, and OAuth 2.1 was still an Internet-Draft on that date. Check https://www.rfc-editor.org/ and https://openid.net/ for updates.

## OAuth 2.x and OpenID Connect

| Item | Expected | Where to look |
|---|---|---|
| Grant types | Authorization code with proof key for code exchange for user-facing clients; client credentials for services; implicit and resource owner password grants not used | Client registrations, authorization server settings |
| Redirect URIs | Exact string match, no wildcards, no open redirectors on the registered hosts | Client registrations |
| Client authentication | Confidential clients use asymmetric keys or mutual TLS where supported; no client secret shipped in a browser or mobile app | Client registrations, front-end bundles (static review) |
| State and nonce | Bound to the user agent session and verified on return | Client code |
| Scopes and audiences | Narrow scopes; each token names the API it is for; the API rejects tokens issued for another audience | Token samples supplied by the owner (redacted), API validation code |
| Token lifetime | Short-lived access tokens; refresh tokens rotated or sender-constrained for public clients; revocation path exists | Authorization server settings |
| Token storage | Not in URLs or logs; browser storage choice justified against script injection risk | Client code, logging configuration |
| Identity token use | Used by the client to learn who signed in, not sent to APIs as an access token | Client and API code |
| Consent and dynamic registration | Restricted so an arbitrary party cannot register a client or obtain broad consent | Authorization server settings |

## JWT validation at the API

Check that validation is done by a maintained library and that each item is explicit:

1. Algorithm allowlist fixed in configuration; the token's own header never chooses between symmetric and asymmetric verification, and unsigned tokens are refused.
2. Keys come from a trusted, pinned location (configuration or the issuer's published key set over TLS); any key identifier or key URL inside the token is not used to fetch keys from an arbitrary place.
3. Issuer equals the expected value.
4. Audience contains this API.
5. Expiry and not-before are enforced with a small clock tolerance.
6. Token type or intended use is checked, so one kind of token cannot be replayed as another.
7. Claims that drive authorization (subject, tenant, roles, scopes) come only from the verified token.
8. Sensitive data is not placed in token claims, since signed tokens are readable by the holder.
9. There is a way to invalidate tokens early when a user or key is compromised.

Evidence: the validation call and its options at file and line (`static`), or gateway policy export (`configuration`). Do not create or alter tokens to test these items outside rules of engagement.

## API keys

- Identify a client application, not a person; never the only control on user data.
- Scoped per client and environment, rotatable, stored hashed server-side where the platform allows, kept out of URLs and client-side code.
- Usage logged per key, with anomaly review handed to security-monitoring-and-detection-engineering.

## Service-to-service trust

- Each service has its own identity (workload identity, mutual TLS certificate or signed service token); no shared static secret across services.
- The receiving service authorizes the calling service for the specific operation, and still authorizes the end user's rights when acting on a user's behalf.
- User context is propagated in a verifiable form, not as a plain header any internal caller can set.
- "Internal" network position is not treated as authentication; internal routes are not reachable from the edge.
- Mesh or gateway policy is deny by default between services.

## GraphQL

| Item | Expected |
|---|---|
| Introspection and field suggestions | Disabled or restricted in production unless the schema is intentionally public |
| Query depth, complexity and cost | Limits enforced server-side; pagination bounds on list fields |
| Batching and aliases | Bounded, so one request cannot multiply an expensive or rate-limited operation |
| Authorization | Enforced in resolvers or the business layer for every type and field that returns protected data, not only at the single HTTP endpoint |
| Mutations | Input types restrict writable fields; state-changing operations are not reachable through GET |
| Errors | No stack traces or schema internals in error responses |
| Persisted or allowlisted queries | Considered for first-party clients on sensitive APIs |
| Subscriptions | Authenticated at connection and authorized per event |

## gRPC

| Item | Expected |
|---|---|
| Transport | TLS on every channel; mutual TLS or token authentication per call |
| Reflection | Server reflection disabled in production or restricted to authenticated operators |
| Authorization | Interceptor or per-method checks cover every method, including streaming methods |
| Message bounds | Maximum message size, stream duration, concurrent streams and deadlines set |
| Input validation | Field constraints validated server-side; unknown fields handled deliberately |
| Gateways and transcoding | HTTP to gRPC transcoding applies the same authentication and authorization as native calls |
| Errors | Status details carry no internals |

## Webhooks and callbacks

- Outbound: destination allowlisting and egress control as for any server-side fetch.
- Inbound: signature verification with a per-sender secret or key, timestamp tolerance against replay, and idempotent handling.

## Recording results

For each item: `met`, `not met`, `not applicable` or `not assessed`, with location and evidence level. When a result is reported as a control conclusion under the pack's contract, `met` maps to `Satisfied`, `not met` to `Other Than Satisfied`, `not applicable` to `Not Applicable` (with the reason) and `not assessed` to `Not Assessed`. Findings cite the API Security Top 10 id with year, the CWE id and the ASVS requirement id with version.
