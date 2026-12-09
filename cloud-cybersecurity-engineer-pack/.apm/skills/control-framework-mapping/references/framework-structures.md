# Framework structures

How each framework is organized, what it is for, and how to cite it. Versions were checked on 2026-12-09. Confirm the current version on the issuer's site before citing an identifier, and record the version in the control map.

## Choosing a framework

| If the obligation is | The usual governing document | Notes |
|---|---|---|
| A board or regulator asks how cybersecurity risk is managed | NIST CSF 2.0 | An outcome framework. It organizes and communicates; it is not a control catalog and there is no certification against it. |
| A US federal system, or a contract that flows federal requirements down | NIST SP 800-53 with an SP 800-53B baseline | See fedramp-rmf-and-cmmc-authorization for the authorization process. |
| Customers ask for a certificate | ISO/IEC 27001 | Certifies a management system for a stated scope. Only an accredited certification body issues the certificate. |
| Customers ask for an auditor's report on a service | SOC 2 against the trust services criteria | Only a licensed CPA firm issues the report. See soc2-and-iso27001-audit-readiness. |
| A small or new program needs a prioritized starting point | CIS Controls | Implementation groups give an order of work. |
| A cloud provider or customer needs a cloud-specific catalog or questionnaire | CSA CCM with CAIQ | Used for provider self-assessment and customer due diligence. |
| Health, payment card or other regulated data | The regime's own rule | See hipaa-security-compliance, pci-dss-compliance and security-regulatory-obligations. |

Pick one catalog as the spine of the control inventory. Map the others to it. The spine is normally the most detailed catalog an obligation actually mandates.

## NIST CSF 2.0

- Published 2024-02-26. Source: https://www.nist.gov/cyberframework
- Core: functions, then categories, then subcategories. Each subcategory is an outcome, not an instruction.
- Six functions with their identifiers: Govern (GV), Identify (ID), Protect (PR), Detect (DE), Respond (RS), Recover (RC). Govern was added in version 2.0 and covers context, risk strategy, roles, policy, oversight and supply chain risk.
- Identifier form: function, category, number, for example `GV.SC-01` or `PR.AA-05`.
- Profiles: a Current Profile records which outcomes are achieved today, a Target Profile records the outcomes wanted. The difference is the gap list. Community Profiles are published for a sector or use case.
- Tiers: four levels (Partial, Risk Informed, Repeatable, Adaptive) that describe the rigor of risk governance and management. Tiers are not maturity scores for individual controls and a higher tier is not always the goal.
- Resources: implementation examples, informative references (mappings to other documents), quick start guides and the reference tool. Use the informative references for crosswalks.
- Read the category and subcategory counts from the reference tool at use time instead of quoting them from memory.

## NIST SP 800-53 Rev. 5

- Release 5.2.0 was issued 2025-08-27 as a minor release of Rev. 5. Source: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- Structure: twenty control families, each with base controls and control enhancements. Identifier form: family, number, optional enhancement, for example `AC-2` and `AC-2(1)`. The first control in each family is its policy and procedures control.
- Families: AC, AT, AU, CA, CM, CP, IA, IR, MA, MP, PE, PL, PM, PS, PT, RA, SA, SC, SI, SR.
- Each control has a statement, organization-defined parameters to assign, a discussion and related controls. A map must record the assigned parameter values.
- SP 800-53B defines the low, moderate and high security baselines and a privacy baseline, with tailoring guidance. A baseline is a starting point: tailoring adds, removes with rationale, and sets parameters.
- SP 800-53A gives an assessment procedure per control: determination statements, the assessment methods examine, interview and test, and the objects each applies to. Use its determination statements as the test steps behind a conclusion.
- Machine-readable forms (OSCAL, JSON, spreadsheet) are published through the Cybersecurity and Privacy Reference Tool. Prefer them to retyping.

## ISO/IEC 27001 and ISO/IEC 27002

- ISO/IEC 27001:2022 is edition 3, published 2022-10, with Amendment 1:2024 (climate action changes). Source: https://www.iso.org/standard/27001
- ISO/IEC 27002:2022 gives guidance for the same controls. Source: https://www.iso.org/standard/75652.html
- ISO/IEC 27001 has two parts that are mapped differently:
  - Clauses 4 to 10 are management system requirements (context, leadership, planning, support, operation, performance evaluation, improvement). All are mandatory and none can be excluded.
  - Annex A is a reference list of controls in four themes: organizational (A.5), people (A.6), physical (A.7) and technological (A.8). Controls are selected by risk treatment, and each inclusion or exclusion is justified in the Statement of Applicability.
- ISO/IEC 27002 adds, for each control, a purpose, guidance and attributes (control type, security property, cybersecurity concept, operational capability, security domain) that help filtering and mapping.
- The text is copyrighted. Cite clause and control numbers and short titles, paraphrase the intent, and work from the organization's licensed copy.

## CIS Controls

- Version 8.1 was published in June 2024. Source: https://www.cisecurity.org/controls/v8-1
- Structure: 18 Controls, each divided into Safeguards (153 in total). Identifier form: control, then safeguard, for example `5.3`.
- Each Safeguard names an asset class and a security function. Version 8.1 added a Govern function to align with CSF 2.0.
- Implementation Groups set priority: IG1 is essential cyber hygiene for every enterprise, IG2 adds to IG1, and IG3 includes all Safeguards.
- CIS publishes mappings from the Controls to other frameworks. The CIS Benchmarks are a separate product: configuration baselines per technology, used by the posture assessment skills.

## CSA Cloud Controls Matrix

- Version 4.1 was released 2026-01-27 with 207 controls in 17 domains (count from the v4.1 artifact page; CSA's research overview page still showed the v4.0 figure of 197 on the check date, so confirm in the downloaded spreadsheet). Source: https://cloudsecurityalliance.org/artifacts/ccm-v4-1
- Identifier form: domain abbreviation and number, for example `IAM-05`.
- Each control carries applicability by service model, an indication of whether the provider, the customer or both typically own it, and mappings to other standards.
- The Consensus Assessments Initiative Questionnaire (CAIQ) turns the controls into questions. A provider's completed CAIQ in the STAR Registry is a self-assessment: treat it as `stated` or `documented` evidence unless an independent STAR certification or attestation backs it.
- The package also includes implementation guidelines and auditing guidelines. Check the CSA transition guidance when a provider's published answers are still on an earlier version.
