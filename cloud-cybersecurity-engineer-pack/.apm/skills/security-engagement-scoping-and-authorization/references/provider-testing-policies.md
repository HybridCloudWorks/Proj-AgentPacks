# Cloud provider testing policies: retrieval-first

A provider's testing policy is part of the customer's contract. It changes without notice, so read the current
page before every engagement and record the URL and the date in `provider_policy_confirmation`. The notes below
are what each page said on 2026-12-09. Treat them as a guide to what to look for, not as the policy.

## Retrieval procedure

1. Open the provider's own page (links below). Do not rely on a blog, a summary or memory.
2. Record: URL, date read, who read it.
3. Answer five questions from the page text:
   - Is prior approval or notification needed for the planned activity?
   - Which services or resource types may be tested, and is the planned target among them?
   - What is prohibited outright?
   - Is there a separate process for simulated events (red team, phishing simulation, load or stress tests)?
   - What must be reported to the provider, and by when, if a flaw in the provider's own service is found?
4. If the planned activity is prohibited, remove it. If a form or approval is needed, add it to the open items
   and do not start that activity until the provider's reply is on file.
5. If the page cannot be retrieved, the confirmation is missing and the activity stays blocked.

## Amazon Web Services

- Policy page: <https://aws.amazon.com/security/penetration-testing/>
- Related: the DDoS simulation testing policy at <https://aws.amazon.com/security/ddos-simulation-testing/> and
  the stress test policy linked from the main page.
- As read on 2026-12-09: customers may test a published list of services on their own resources without prior
  approval; services not on the list go through AWS Support or the account team. Prohibited items include denial
  of service and its simulation, protocol, port and request flooding, DNS zone walking, hijacking and pharming
  through hosted zones, S3 bucket takeover, Subdomain Takeover, and any assessment of AWS infrastructure or the
  services themselves. Red-team, phishing-simulation and similar simulated events use a request form submitted
  in advance, and command-and-control testing needs approval. DDoS simulation is limited to approved partners
  under stated conditions.
- AWS also lists services that may not be used as the source of testing (on the check date Amazon API Gateway
  and Amazon Bedrock AgentCore). Weaknesses caused by AWS tools or services are reported to AWS Security within
  24 hours of the end of testing.
- Confirm at use time: the current permitted-service list, the lead time on the simulated events form, and the
  reporting duty for flaws found in AWS services.

## Microsoft Azure

- Summary page: <https://learn.microsoft.com/en-us/azure/security/fundamentals/pen-testing>
- Authoritative rules: <https://www.microsoft.com/msrc/pentest-rules-of-engagement>
- As read on 2026-12-09: no pre-approval or notification is required for testing resources the customer owns,
  provided the Microsoft rules of engagement are followed; a third party needs the resource owner's written
  authorization. Prohibited items include every form of denial-of-service testing, testing tenants or data the
  tester does not own, using credentials or secrets that are not the tester's own, traffic-heavy fuzzing, and
  phishing or social engineering against Microsoft staff. A flaw found in a Microsoft service must be reported
  and not explored further. DDoS resilience is tested only through the simulation partners Microsoft lists.
- Confirm at use time: which Microsoft cloud services the rules cover and the current prohibited list.

## Google Cloud

- Support statement: <https://support.google.com/cloud/answer/6262505>
- Governing terms: the Google Cloud Acceptable Use Policy at <https://cloud.google.com/terms/aup> and the
  Google Cloud Terms of Service.
- As read on 2026-12-09: the customer does not need to contact Google before testing its own projects, must
  follow the Acceptable Use Policy and the Terms of Service, and must keep the testing to its own projects so
  that other customers' applications are not affected. Flaws in Google's services go to its vulnerability
  reporting program.
- Not verified on 2026-12-09: the exact Acceptable Use Policy wording (the page did not load in full). Read it
  directly and record the clauses on interference, other customers and circumvention.

## Other parties to check

| Party | What to confirm |
|---|---|
| CDN, WAF or DDoS protection provider in front of a target | Whether scanning through the service is allowed and whether it needs notice |
| SaaS identity provider | Its testing policy; most forbid testing the shared login service itself |
| Managed service or hosting provider | Contract clause on security testing and the notice period |
| SaaS application holding the customer's tenant | Only the client's own tenant configuration is reviewed (Level 1); the application itself is the vendor's system and is never a target |
| Upstream network or colocation provider | Notice required for scans from or to their address space |

A third party's systems are never a target of this engagement; exclude them. In a third-party
platform only the client's own tenant configuration is reviewed (Level 1). A third party that
wants testing commissions its own engagement.
The checks in this table decide whether traffic may pass through or near such a party, never whether it may be
tested.

## Rules that hold for every provider

- Denial of service is forbidden on all three. AWS and Microsoft allow DDoS simulation only through their
  separate simulation policies and approved partners; this pack excludes it.
- The customer may authorize testing only of what the customer controls. Shared platform components, other
  tenants and the provider's control plane are never in scope.
- Flooding and destructive tests are excluded by this skill regardless of what a provider might allow through
  a partner program.
- Abuse detection may flag legitimate testing. Keep the authorization reference and source addresses at hand so
  the customer can answer an abuse notice quickly.
