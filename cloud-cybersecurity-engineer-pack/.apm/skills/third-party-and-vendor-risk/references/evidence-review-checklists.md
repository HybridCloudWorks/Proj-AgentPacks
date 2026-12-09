# Evidence review checklists

For every document, record issuer, date, scope, period, page references and an evidence level. Terminology in audit standards changes; confirm current terms with the issuing body (the AICPA for SOC reporting, ISO and the accreditation body for certificates) when a term matters to a conclusion.

## SOC 2 report

Read in this order and stop to record a gap as soon as one appears.

1. Report identity. Is it a SOC 2 report, and is it Type 1 (design at a point in time) or Type 2 (design and operating effectiveness over a period)? A Type 1 report gives no evidence that controls operated.
2. Period. Start and end dates. Is the end date recent enough for the organization's policy, and is there a gap since the previous report? For a gap, ask for a bridge letter, which is a management statement and therefore `stated` evidence.
3. Service auditor. The firm, and the opinion: unqualified, qualified, adverse or disclaimed. Read the basis paragraph for any qualification before anything else.
4. System description. Does it name the product, components, infrastructure and locations the organization actually uses? A report for a different product line or region does not transfer.
5. Categories in scope. Security is always present; availability, confidentiality, processing integrity and privacy are optional. If the organization depends on availability or confidentiality and the category is absent, that reliance is unsupported.
6. Subservice organizations. Which are named (for example the hosting provider), and is each handled by the carve-out method (their controls are excluded) or the inclusive method? For carved-out providers, note the complementary subservice organization controls the vendor assumes, and whether the vendor monitors them.
7. Complementary user entity controls. List every one. These are controls the vendor assumes its customers operate; the vendor's controls are designed to work only if they do. Map each to an internal control and owner. An unmapped one is a finding against the organization, not the vendor.
8. Tests and results. Find every exception or deviation. For each: the control, what failed, how often in the sample, management's response, and whether it touches something the organization relies on. Several exceptions in access management or change management deserve more weight than an isolated one elsewhere.
9. Other information. Management's unaudited section may describe remediation or incidents; treat it as `stated`.
10. Restrictions. Note the restricted-use statement and handle the report as confidential.

Record of the review:

| Field | Content |
|---|---|
| Report type and period | |
| Auditor and opinion | |
| Scope match with service in use | `full`, `partial`, `none`, with explanation |
| Categories covered | |
| Subservice organizations and method | |
| Complementary user entity controls | Count, mapped, unmapped |
| Exceptions | Each with relevance |
| Currency | Days since period end; bridge letter held or not |
| Conclusion for the reviewer | What reliance the report supports and what it does not |

## ISO/IEC 27001 certificate

1. Certified entity: the legal entity named, against the contracting entity.
2. Scope statement: the activities, products, sites and sometimes the exclusions. Compare it word by word with the service in use.
3. Standard edition named on the certificate; confirm the current edition and any transition deadline with ISO or the accreditation body before treating an older edition as acceptable.
4. Certification body, and whether it is accredited by a recognized national accreditation body. Verify the certificate number with the certification body where a lookup exists.
5. Issue and expiry dates, and whether surveillance audits are current.
6. Statement of Applicability: ask for it, or at least its version and date. It shows which controls were selected and which were excluded with reasons.
7. Related certificates the vendor cites, such as cloud or privacy extensions: check each has its own scope and validity.

What it supports: an information security management system exists and was audited by sampling. What it does not show: that a particular control is effective for this service, or any detail of findings.

## Penetration test summary

1. Who tested: an independent firm or an internal team, and the testers' relationship to the vendor.
2. When: test dates, and whether a material release has shipped since.
3. Scope: which applications, APIs, networks and cloud accounts; production or a staging copy; authenticated or not; what was excluded.
4. Method: named methodology, and whether it was a time-boxed test or a scan presented as a test.
5. Results: counts by severity, and whether the severity scale is stated.
6. Remediation: status of each High and Critical finding, and whether a retest confirmed the fix.
7. Form: an attestation letter gives less than an executive summary, which gives less than a full report. Record which was provided.

A summary with no scope, dates or tester is `stated` evidence only.

## Questionnaire response

1. Which instrument and which version or edition year.
2. Who completed it and when, and whether it is specific to the service in use or a company-wide generic response.
3. Answers of "not applicable": is the reason credible for this service?
4. Answers that contradict other evidence, such as a claim of encryption at rest alongside a report exception on the same control.
5. Answers that defer to a subservice provider: follow them to that provider's evidence.
6. The key answers that need a supporting document, and whether one was supplied.

## Cloud provider assurance and shared responsibility

For the major cloud providers, audit reports and certificates are published through the provider's own compliance portal, usually under terms of use. Retrieve them from there, not from a third party.

For each service in use, write three lists:

| Party | Typical items, to be confirmed in the provider's documentation for the specific service |
|---|---|
| Provider | Physical facilities, hardware, the virtualization or service platform, and for managed services more of the operating system and runtime |
| Organization | Identity and access configuration, data classification and protection choices, network exposure settings, logging enablement and retention, key management choices, workload patching where the organization runs the operating system, backup configuration, and tenant-level security settings |
| Shared or varying by service | Patching, encryption defaults, availability architecture, incident response coordination |

Points to make explicit:

- The provider's report covers the provider's controls. It says nothing about how the organization configured its tenant.
- A service being listed in a provider's audit scope is a per-service, per-region fact; check the service and region in use.
- Every item on the organization's list needs an owner and a control in the CONTROL-MAP.
