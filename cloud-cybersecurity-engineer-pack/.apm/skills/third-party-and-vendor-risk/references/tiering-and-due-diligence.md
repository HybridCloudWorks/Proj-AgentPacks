# Vendor inventory, tiering and due diligence depth

## Inventory record

| Field | Content |
|---|---|
| `vendor` | Legal entity and the product or service used |
| `business_owner` | The named person accountable for the relationship |
| `service_model` | IaaS, PaaS, SaaS, managed service, professional service, software component |
| `data_types` | Classification and kinds of data the vendor stores, processes or can view |
| `data_volume` | Order of magnitude of records or people affected |
| `access` | Network connectivity, identity federation, API credentials, OAuth scopes, administrative access, physical access |
| `dependency` | The business process that stops if the vendor is unavailable, and the tolerable outage |
| `regulatory_scope` | Obligations that flow down, for example a processor agreement or a sector rule |
| `subprocessors` | Known fourth parties for this service |
| `locations` | Where data is stored and from where it is accessed |
| `contract` | Start, renewal and notice dates; link to the terms reviewed |
| `tier` | Result of the scoring below, with date and approver |
| `evidence` | Documents held, each with issuer, scope, period and expiry |
| `next_review` | Date, and the triggers that would bring it forward |
| `status` | `proposed`, `active`, `restricted`, `offboarding`, `closed` |

## Inherent risk scoring

Score each factor from 1 to 4 before considering the vendor's controls. These thresholds are a default; the organization's approved criteria take precedence.

| Factor | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Data sensitivity | Public data only | Internal business data | Confidential or personal data | Regulated data, credentials, keys or large-scale personal data |
| Access depth | None to internal systems | User-level access to one application | Privileged access to an application, or API access to production data | Administrative access to identity, cloud control plane, network or pipelines |
| Business criticality | Outage is an inconvenience | Outage degrades one team | Outage stops a customer-facing or revenue process | Outage stops the business or creates a safety or legal exposure |
| Regulatory scope | None | Contractual security terms only | One regime with flow-down duties | Several regimes, or the vendor is inside a certified or assessed boundary |
| Substitutability | Replaceable in days | Replaceable in weeks | Replaceable in months | No practical alternative |

Tier rule: Tier 1 (critical) if any of data sensitivity, access depth or business criticality scores 4, or the total is 16 or more. Tier 2 (high) for a total of 12 to 15. Tier 3 (moderate) for 8 to 11. Tier 4 (low) below 8. Record every override with its reason and approver.

## Due diligence depth by tier

| Activity | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|
| Questionnaire | Full standard questionnaire, with evidence for key answers | Standard questionnaire, core or cloud-specific set | Short questionnaire | Self-attestation or none |
| Independent assurance | Current SOC 2 Type 2 or equivalent audit covering the service, plus certificate scope check | SOC 2 or ISO/IEC 27001 certificate covering the service | Certificate or published security documentation | None required |
| Technical testing evidence | Summary of a recent independent penetration test with remediation status | Summary if available | Not required | Not required |
| Shared responsibility and complementary control mapping | Full, with owners | Full | Key items | Not required |
| Contract security terms | Full clause review | Full clause review | Standard terms check | Standard terms |
| Integration and access review | Every grant, key and network path | Every grant and key | Grants with access to sensitive data | At onboarding only |
| Resilience and exit | Vendor continuity evidence and a documented exit plan | Exit considerations recorded | Not required | Not required |
| Reassessment interval | Set by policy, commonly yearly, plus triggers | Set by policy, plus triggers | Longer interval, plus triggers | At renewal |
| Decision authority | Accountable executive with risk owner | Risk owner with business owner | Business owner | Business owner |

The intervals are for the organization's policy to set. Where a framework in force prescribes vendor review frequency, look it up through control-framework-mapping and use the stricter value.

## Choosing a questionnaire

- CAIQ suits cloud service providers and aligns to the CCM, so answers can be traced to control ids. Check the vendor's entry in the STAR Registry first; a published self-assessment may already answer most of it. Confirm which CAIQ version the answers use.
- SIG covers a broad range of risk domains and comes in shorter and fuller forms. It is licensed, so the organization or the vendor must hold the right to use it. Confirm the edition year.
- A custom short set is appropriate for lower tiers. Keep the questions tied to the data and access the vendor actually has.
- Whatever the instrument, an answer is evidence at the `stated` level. Ask for a supporting document for the answers that matter most: access control, encryption and key custody, logging and incident notification, subprocessors, vulnerability and patch management, backup and recovery, personnel screening, secure development.

## Reassessment triggers

1. The vendor reports, or is publicly reported to have had, a security incident.
2. An attestation expires, a period gap appears, or an opinion is qualified.
3. The service, architecture, hosting location or ownership changes materially.
4. The organization starts sending a new data type or grants new access.
5. A new subprocessor is announced for the service.
6. A new legal or contractual obligation applies to the relationship.
7. Monitoring shows a sustained change: new exposed services, lapsed certificates, leaked credentials attributed to the vendor.
8. Contract renewal or renegotiation.

## Fourth-party concentration

Build a simple table from subservice and subprocessor disclosures: fourth party, the critical vendors that depend on it, the function it provides, and whether the organization also depends on it directly. A fourth party that appears behind several Tier 1 vendors is a common-mode dependency. Record it as a risk with the business processes that would fail together, and note that the organization has no contract with it and limited ability to obtain evidence.
