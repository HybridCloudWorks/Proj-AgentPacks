# Scoping, segmentation and scope reduction

Scope errors are the most expensive PCI DSS mistakes: too narrow and the assessment is invalid, too wide and every control costs more. PCI SSC publishes an information supplement on scoping and network segmentation and another on cloud computing. Read the current editions in the document library.

## Terms

- Account data: cardholder data (the primary account number, and the cardholder name, expiry date and service code when kept with it) and sensitive authentication data (full track data, card verification code, PIN and PIN block).
- Cardholder data environment (CDE): the system components, people and processes that store, process or transmit account data, plus components on the same network segment or with unrestricted connectivity to them.

## System classification

| Category | Definition | Consequence |
|---|---|---|
| CDE systems | Store, process or transmit account data, or share a segment with a system that does. | All applicable requirements. |
| Connected-to or security-impacting systems | Can connect to the CDE, can affect its configuration or security, provide security services to it, or enforce its segmentation. | In scope for the applicable requirements. |
| Out-of-scope systems | Do not handle account data, are not in the CDE segment, cannot connect to the CDE, and cannot affect its security, even if compromised. | No requirements, but the claim must be supported by tested segmentation. |

### Cloud systems that are commonly missed

- The cloud management plane: organization and account administration, identity and access management, and any role or pipeline able to change CDE resources.
- The identity provider and single sign-on used for access into the CDE.
- CI/CD systems, image registries and infrastructure-as-code state that deploy into the CDE.
- Key management, secret stores and certificate services used by the CDE.
- Logging, monitoring, vulnerability scanning and endpoint protection platforms serving the CDE.
- Bastions, VPNs, remote access brokers and administrator workstations.
- Shared Kubernetes clusters, where a node, namespace or control plane is shared with CDE workloads.
- Serverless functions, queues and storage that payment events pass through.
- Customer support, analytics and data warehouse systems that receive unmasked card data by accident.

## Scoping procedure

1. List every channel that accepts or handles card payments.
2. For each, follow the data: capture, transmission, processing, storage, backup, logging, reporting, disposal.
3. Search for account data outside the intended locations. A discovery scan reads data content, so it is a Level 2 activity that needs approval, and its output must be locations and counts only.
4. Mark each system by category, with the reason.
5. Identify people and processes: who can access the CDE, who administers it, which third parties.
6. Document the result and have the entity confirm it. The standard requires scope to be documented and confirmed at a set interval and on significant change (12.5.2).

## Segmentation

Segmentation is not a PCI DSS requirement, but without it the whole network is in scope.

- Controls that count: network security controls that block traffic between the CDE and out-of-scope networks, separate cloud accounts, subscriptions or projects with no trust relationships, separate virtual networks without peering or routing, and strict identity boundaries on the management plane.
- Controls that do not count alone: a naming convention, a tag, a separate subnet with open routing, or a diagram.
- In the cloud, network isolation is not enough. If an identity in an out-of-scope account can assume a role in, deploy to, or read from the CDE account, that account's systems are security-impacting.
- Segmentation testing (11.4.5, with a shorter interval for service providers under 11.4.6) is a penetration test of the isolation controls. It is active testing: plan it under rules of engagement through penetration-testing-methodology and network-security-assessment.
- Evidence: the control configuration, the test report with method and results, and remediation and retest of any path found.

## Scope reduction options

| Option | What it removes | What remains in scope |
|---|---|---|
| Stop storing account data | Most of requirement 3 for the removed stores. | Systems that still process or transmit it; proof that storage really ceased, including logs and backups. |
| Truncation and masking | Readable primary account numbers in the affected stores and displays. | Systems where the full number still exists; controls preventing reconstruction from truncated and hashed forms. |
| Tokenization | Systems that hold only tokens, if tokens cannot be reversed from within them. | The token vault and tokenization service (or the provider that runs them), detokenization paths, and every system that sees the number before tokenization. |
| Validated point-to-point encryption | Merchant systems between a listed encrypting device and the solution provider's decryption environment, for card-present flows. | The devices and their management according to the solution's instruction manual; any channel not covered by the solution. Check the solution on the PCI SSC list. |
| Redirect to a hosted payment page | The merchant's handling of account data for e-commerce. | The page that performs the redirect and the systems that serve it; provider management under requirement 12.8. |
| Embedded payment form (iframe) from a provider | The merchant's handling of account data. | The parent page that hosts the iframe: its scripts can affect the payment form, so script-attack protections apply. |
| Outsourcing to a compliant service provider | The requirements the provider's attestation covers. | Requirements left to the customer in the responsibility matrix; monitoring the provider's status each year. |

## Payment pages, scripts and e-skimming

- Requirement 6.4.3 covers scripts that load and run in the consumer's browser on payment pages: each is authorized, its integrity is assured, and an inventory records why it is needed.
- Requirement 11.6.1 covers a change and tamper detection mechanism for the security-impacting HTTP headers and script content of payment pages as received by the browser, run at the required frequency.
- Both were future-dated to 2025-03-31 and are in force.
- In January 2025 PCI SSC revised SAQ A: it removed these two requirements and the related targeted risk analysis from that questionnaire, and added an eligibility criterion that the merchant confirms its site is not susceptible to script attacks that could affect its e-commerce systems. PCI SSC stated that this does not remove the underlying requirements from the standard. Read the current SAQ A, its FAQ and the payment page security information supplement before advising a merchant which applies.
- Common technical approaches include content security policy, subresource integrity, script inventory tooling and external page monitoring. State what each proves and what it misses; none is named by the standard as sufficient alone.
- Testing a live payment page is active testing and needs rules of engagement.

## Cloud provider responsibility

- Obtain the provider's current PCI DSS attestation of compliance and its responsibility matrix from the provider's compliance portal. Check the assessment date, the services listed and the regions.
- A provider's attestation covers the provider's infrastructure and the listed services. It does not make the customer's environment meet any requirement.
- Using a service that is not in the provider's assessed scope for account data means the entity must evidence those controls itself, which is usually impossible: avoid it.
- For each requirement record `inherited` (the matrix says provider), `customer` or `shared`, the CONTROL-MAP's `responsibility` values. The standard expects the entity to keep this record for every third-party service provider (12.8.5).
- Managed services shift more to the provider but never the customer's configuration, identity, data handling and monitoring.
