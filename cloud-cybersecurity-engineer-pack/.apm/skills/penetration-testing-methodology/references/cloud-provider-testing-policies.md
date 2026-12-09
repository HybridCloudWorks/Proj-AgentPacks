# Cloud provider testing policies

This file holds the questions a test plan must answer about provider policy. It does not summarize the policies. The dated summary of what each provider's page said is kept in one place, the provider testing policy reference of security-engagement-scoping-and-authorization, so that two copies cannot drift apart. That summary is a guide to what to look for; the provider's own page, read on the day the rules of engagement are written, is the policy.

A provider's policy is a ceiling, not an authorization. The client's written rules of engagement are still required, and they may be stricter.

## Provider pages

Open each page that applies, record the URL and the date read in ENGAGEMENT-SCOPE and in `provider_policy_confirmation`, and treat any difference from a summary as the truth.

- AWS: https://aws.amazon.com/security/penetration-testing/
- Microsoft cloud (Azure, Microsoft 365 and related services): https://www.microsoft.com/en-us/msrc/pentest-rules-of-engagement
- Google Cloud: https://support.google.com/cloud/answer/6262505

## Rules that do not depend on the page

- The provider's own infrastructure, the services themselves and other customers are never targets.
- Denial of service, including a simulated one, is outside this skill whatever a provider allows through a separate programme.
- A weakness that appears to be in the provider's platform is reported to the provider through its published channel, and testing of it stops.
- A third party's systems are never a target of this engagement; exclude them. In a third-party platform only the client's own tenant configuration is reviewed (Level 1). A third party that wants testing commissions its own engagement.

## Questions to settle before the first packet

1. Does every address, hostname and resource in the target list belong to an account, subscription or project the signer controls? How was that checked?
2. Is every in-scope service permitted by its provider's page as of today?
3. Does the provider restrict where testing may come from, and is the planned source allowed?
4. Does any planned activity need a provider request in advance, and is the approval attached?
5. Is any test case close to a class the page forbids (flooding, takeover, zone walking, excessive automated traffic)? Remove or redesign it.
6. Which endpoints are multi-tenant or provider-managed, and how will the test avoid affecting other tenants?
7. What must be reported to the provider if a weakness in its own service is found, through which channel and within what time?

## What to record in the plan

For each provider: the page, the date read and who read it; the services in scope and whether each is permitted; any advance request and its approval reference; the traffic limits chosen; and the account, subscription, tenant or project ids that every tested asset belongs to.
