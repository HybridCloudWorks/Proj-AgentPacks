# Zero Trust maturity worksheet

Structure taken from the CISA Zero Trust Maturity Model, Version 2.0 (April 2023), read on 2026-12-09 at
<https://www.cisa.gov/zero-trust-maturity-model>. On that date the page carried an archive notice. Before an
assessment, confirm whether CISA has published a later version, and read the stage descriptors for each
function in the model itself: the summaries below are in this worksheet's own words and are not a substitute.

## Model structure

- Five pillars: Identity, Devices, Networks, Applications and Workloads, Data.
- Three cross-cutting capabilities, rated within every pillar: Visibility and Analytics, Automation and
  Orchestration, Governance.
- Four maturity stages: Traditional, Initial, Advanced, Optimal.

## What the stages mean

| Stage | Short meaning |
|---|---|
| Traditional | Manual lifecycles and configuration, static policy, each pillar managed in isolation, manual response |
| Initial | Automation has started; some cross-pillar integration; least privilege adjusted after provisioning; visibility aggregated for internal systems |
| Advanced | Lifecycles and policy are automated where applicable and coordinated across pillars; central visibility and identity control; response to predefined mitigations; least privilege informed by risk and posture |
| Optimal | Fully automated, just-in-time lifecycles; dynamic policy driven by observed triggers; least privilege applied dynamically across the enterprise; continuous monitoring with full situational awareness |

## Functions per pillar

| Pillar | Functions |
|---|---|
| Identity | Authentication; Identity Stores; Risk Assessments; Access Management |
| Devices | Policy Enforcement & Compliance Monitoring; Asset & Supply Chain Risk Management; Resource Access; Device Threat Protection |
| Networks | Network Segmentation; Network Traffic Management; Traffic Encryption; Network Resilience |
| Applications and Workloads | Application Access; Application Threat Protections; Accessible Applications; Secure Application Development and Deployment Workflow; Application Security Testing |
| Data | Data Inventory Management; Data Categorization; Data Availability; Data Access; Data Encryption |

Each pillar also has three capability rows: Visibility and Analytics Capability, Automation and Orchestration
Capability, Governance Capability.

## Evidence to request per pillar (cloud focus)

| Pillar | Evidence that supports a rating | Typical level |
|---|---|---|
| Identity | Identity provider authentication policy export; share of users and admins on phishing-resistant methods; federation and workload identity configuration; privileged access workflow records; access review records | `configuration`, `observed-over-time` |
| Devices | Device inventory against identity sign-in logs; compliance policy and the access rule that consumes it; endpoint protection coverage report; workload image inventory | `configuration` |
| Networks | Segmentation design and effective rule exports; private connectivity and egress controls; TLS and service-to-service authentication settings; flow log sample showing denied lateral traffic | `configuration`, `tested` |
| Applications and Workloads | Access path per application (identity-aware proxy or network only); pipeline definition with security testing stages; deployment authorization records; runtime protection settings | `static`, `configuration` |
| Data | Data inventory and classification coverage; access policy at the data layer; encryption and key management settings; backup immutability and restore test record; data access logs | `configuration`, `observed-over-time` |
| Cross-cutting | Log source inventory and retention; detection and response automation runbooks; policy documents with owners and review dates; exception register | `documented`, `observed-over-time` |

## Rating rules

1. Rate each function, not the pillar. The pillar summary is derived.
2. Award a stage only when every descriptor of that stage in the model is met for the assessed scope. Partial
   achievement stays at the lower stage and is noted as "in progress toward" the next.
3. Record the evidence and its level for every rating. Evidence levels, lowest to highest: `stated`,
   `documented`, `static`, `configuration`, `tested`, `observed-over-time`.
4. A rating supported only by `stated` or `documented` evidence is provisional and flagged for confirmation.
5. Coverage matters: a control on half the estate does not earn the stage for the whole scope. Record the
   coverage figure and where it came from.
6. Use "Not Assessed" when evidence is unavailable. Never assume the lowest or the claimed stage.
7. Report the lowest function rating in each pillar next to any summary rating.

## Worksheet row format

| Column | Content |
|---|---|
| Pillar | One of the five |
| Function or capability | Name from the model |
| Current stage | Traditional, Initial, Advanced, Optimal or Not Assessed |
| Evidence | What was seen, with source, date and coverage |
| Evidence level | One of the six levels |
| Confidence | Firm or provisional |
| Gap to next stage | The unmet descriptors, in plain words |
| Target stage and date | Agreed with the owner |
| Owner | Role accountable for the function |

## Roadmap format

| Column | Content |
|---|---|
| Item | One change that closes a named gap |
| Pillar and function | Where it moves the rating |
| Risk reduced | Reference to a finding or risk id |
| Depends on | Items that must finish first |
| Owner | Role accountable |
| Exit criterion | A measurable condition, for example "all administrative sign-ins use phishing-resistant authentication, shown by 30 days of sign-in logs" |
| Evidence at exit | What will be collected, and at which level |
| Target date | Agreed date |

Ordering guidance:

1. Inventory first: identities, devices, workloads and data stores. Policy cannot reference what is unknown.
2. Strong authentication and privileged access next. They reduce the most common initial access paths.
3. Then enforcement points in front of applications and data, replacing network-location trust.
4. Then segmentation and egress control between workloads.
5. Automation and analytics grow alongside each step; do not leave them to the end.

## Mapping tenets to pillars

Use this to cross-check the tenet review against the maturity ratings.

| SP 800-207 tenet (short form) | Pillars most affected |
|---|---|
| All data sources and computing services are resources | Devices, Applications and Workloads, Data |
| All communication is secured regardless of network location | Networks |
| Access is granted per session | Identity, Applications and Workloads |
| Access is determined by dynamic policy | Identity, Devices, Data |
| Integrity and posture of assets are monitored | Devices, cross-cutting Visibility and Analytics |
| Authentication and authorization are dynamic and strictly enforced | Identity |
| Information is collected and used to improve posture | Cross-cutting Visibility and Analytics, Governance |

A tenet marked as met while the related pillar sits at Traditional is a contradiction to resolve before
reporting.
