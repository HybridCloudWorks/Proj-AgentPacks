# Framework currency

Every framework, standard, rule and program the pack cites, with the version or status the skill authors verified, where, and which skills rely on it. All checks were made on 2026-12-09 against the issuing body's own site unless the "How verified" column says otherwise.

This table is a record of what was true on one day. It is not a source to cite from. The skills tell the model to confirm each fact at use time, and a maintainer uses this page to know what to re-check.

How to read the "How verified" column:

- Direct: the issuer's page or document was read.
- Search listing: the fact came from a search result or summary of the issuer's page, because the page itself did not load. Weaker than a direct read.
- Cached copy: the issuer's page was read from a cache dated within a few days of the check.

## NIST

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| SP 800-207, Zero Trust Architecture | Final, August 2020; no revision noted. Companion SP 800-207A final, September 2023 | https://csrc.nist.gov/pubs/sp/800/207/final and https://csrc.nist.gov/pubs/sp/800/207/a/final | Direct, with the PDF text for the tenets | security-architecture-and-zero-trust; identity-and-privileged-access-security (named without version) |
| SP 800-30 Rev. 1, Guide for Conducting Risk Assessments | Final, September 2012; no later revision noted. Risk matrix from Table I-2 | https://csrc.nist.gov/pubs/sp/800/30/r1/final | Direct, with the PDF text | security-risk-assessment-and-treatment |
| SP 800-39 | Final, March 2011 | https://csrc.nist.gov/pubs/sp/800/39/final | Direct | security-risk-assessment-and-treatment |
| SP 800-115 | Final, September 2008; no revision announced | https://csrc.nist.gov/pubs/sp/800/115/final | Direct | security-engagement-scoping-and-authorization, penetration-testing-methodology |
| SP 800-63-4, Digital Identity Guidelines | Final (dated July 2025 on one NIST page and 1 August 2025 on another); supersedes SP 800-63-3 | https://csrc.nist.gov/pubs/sp/800/63/4/final | Direct | identity-and-privileged-access-security |
| SP 800-61 Rev. 3 | Final, April 2025; supersedes Rev. 2; maps response onto the CSF 2.0 functions | https://csrc.nist.gov/projects/incident-response | Direct | incident-response-and-forensics |
| SP 800-86 | Final, September 2006 | https://csrc.nist.gov/pubs/sp/800/86/final | Search listing | incident-response-and-forensics |
| Cybersecurity Framework | Version 2.0, released 2024-02-26; no newer version announced | https://www.nist.gov/cyberframework | Direct | control-framework-mapping, third-party-and-vendor-risk, incident-response-and-forensics |
| SP 800-53 Rev. 5, with SP 800-53A Rev. 5 and SP 800-53B | Release 5.2.0, 2025-08-27 | https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final | Direct | control-framework-mapping, fedramp-rmf-and-cmmc-authorization |
| SP 800-37 Rev. 2 | Final, December 2018 | https://csrc.nist.gov/pubs/sp/800/37/r2/final | Direct | fedramp-rmf-and-cmmc-authorization |
| FIPS 199 and FIPS 200 | February 2004 and March 2006 | https://csrc.nist.gov/pubs/fips/199/final and https://csrc.nist.gov/pubs/fips/200/final | Direct | fedramp-rmf-and-cmmc-authorization |
| SP 800-60 Vol. 1 and 2 Rev. 1 | August 2008; a Rev. 2 initial working draft exists | https://csrc.nist.gov/pubs/sp/800/60/v1/r1/final | Cached copy | fedramp-rmf-and-cmmc-authorization |
| SP 800-18 Rev. 2 | Final, 2026-06-30; supersedes Rev. 1 | https://csrc.nist.gov/pubs/sp/800/18/r2/final | Cached copy | fedramp-rmf-and-cmmc-authorization |
| SP 800-137 and SP 800-137A | 2011 and 2020 | https://csrc.nist.gov/pubs/sp/800/137/final | Direct | fedramp-rmf-and-cmmc-authorization |
| SP 800-171 Rev. 3 and SP 800-171A Rev. 3 | Final, 2024-05-14; Rev. 3 supersedes Rev. 2. The CMMC programme FAQ says a class deviation keeps Rev. 2 for CMMC | https://csrc.nist.gov/pubs/sp/800/171/r3/final | Direct | fedramp-rmf-and-cmmc-authorization |
| SP 800-172 Rev. 3 and SP 800-172A Rev. 3 | Final, 2026-05-13 | https://csrc.nist.gov/pubs/sp/800/172/r3/final | Direct | fedramp-rmf-and-cmmc-authorization |
| SP 800-161 Rev. 1 Update 1 | Final, 2024-11-01 | https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final | Cached copy and search listing | third-party-and-vendor-risk, fedramp-rmf-and-cmmc-authorization |
| SP 800-66 Rev. 2 | Published 2024-02-14 | https://csrc.nist.gov/pubs/sp/800/66/r2/final | Direct | hipaa-security-compliance |
| SP 800-52 Rev. 2 (TLS) | Rev. 2 is the published revision; NIST announced on 2026-11-19 a decision to revise it; no Rev. 3 published | https://csrc.nist.gov/Projects/crypto-publication-review-project | Direct for the review project page, search listing for the publication page | network-security-assessment, data-protection-and-cryptography |
| SP 800-81 Rev. 3 (DNS) | Final, March 2026 | https://csrc.nist.gov/pubs/sp/800/81/r3/final | Search listing | network-security-assessment |
| SP 800-57 Part 1 | A Rev. 6 initial public draft was published 2025-12-05; which revision is final was not confirmed | https://csrc.nist.gov/pubs/sp/800/57/pt1/r6/ipd | Search listing | data-protection-and-cryptography |
| IR 8547, transition to post-quantum cryptography | Final, October 2026; replaced the November 2024 draft. NIST said on 2026-12-03 that it will publish a revised, faster deprecation timeline | https://csrc.nist.gov/pubs/ir/8547/final | Direct, with the full PDF text | data-protection-and-cryptography |
| FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA); SP 800-208 | FIPS 203 to 205 released 2024-08-13. A FALCON-derived FIPS and an HQC FIPS were under development; HQC was selected in March 2025 | https://www.nist.gov/pqc | Direct; the HQC page by search listing | data-protection-and-cryptography |
| SP 800-218, Secure Software Development Framework | A Rev. 1 initial public draft is dated 2025-12-17. The final version in force was not confirmed | https://csrc.nist.gov/pubs/sp/800/218/r1/ipd | Direct for the draft page only | software-supply-chain-and-pipeline-security |
| AI Risk Management Framework | AI RMF 1.0 (NIST AI 100-1), released 2023-01-26, and the Generative AI Profile (NIST AI 600-1), 2024-07-26, are the final documents. On 2026-12-09 NIST released an initial public draft of the successor, NIST SP 2400-101 ipd, 'Super Intelligence Risk Management Framework (SI RMF 2.0)', with comments due 2027-02-08; NIST's pages now use 'SI' where they used 'AI'. The draft is not the governing text: the skill cites AI RMF 1.0 until SP 2400-101 is final and takes the title and number from nist.gov on the day | https://www.nist.gov/itl/ai-risk-management-framework | Direct, through a summarizing fetch | ai-and-agent-security-assessment |

## CISA

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| Zero Trust Maturity Model | Version 2.0, April 2023. The CISA page carries an archive notice and names no successor | https://www.cisa.gov/zero-trust-maturity-model | Direct, with the PDF text | security-architecture-and-zero-trust |
| Secure by Design | "Shifting the Balance of Cybersecurity Risk", April 2023, updated 2023-10-25 | https://www.cisa.gov/securebydesign | Direct | security-architecture-and-zero-trust |
| Implementing Phishing-Resistant MFA | Fact sheet, October 2022 | https://www.cisa.gov/sites/default/files/publications/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf | Search listing; the PDF did not parse | identity-and-privileged-access-security |
| Known Exploited Vulnerabilities catalog | Inclusion criteria; offered as CSV and JSON; due date and ransomware-use fields displayed, with new fields being added | https://www.cisa.gov/known-exploited-vulnerabilities-catalog | Direct | vulnerability-management-operations, security-operations-cadence |
| Binding Operational Directive 26-04 | Issued 2026-06-10; revokes BOD 22-01 and BOD 19-02; applies to federal civilian agencies | https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk | Direct; its timeline table was not readable | vulnerability-management-operations |
| SSVC | CISA guide dated November 2022; decision points and outcomes Track, Track*, Attend, Act | https://www.cisa.gov/stakeholder-specific-vulnerability-categorization-ssvc | Direct, with the guide PDF text | vulnerability-management-operations |
| #StopRansomware Guide | Joint guide; Part 2 is a response checklist | https://www.cisa.gov/stopransomware/ransomware-guide | Direct | incident-response-and-forensics |
| CIRCIA | No final rule published; reporting not required until a final rule is effective; proposed rule dated 2024-04-04 | https://www.cisa.gov/topics/cyber-threats-and-advisories/information-sharing/cyber-incident-reporting-critical-infrastructure-act-2022-circia | Direct | security-regulatory-obligations |

## MITRE

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| ATT&CK | v20.1, released 2026-10-13. Version 19 (April 2026) split Defense Evasion into Stealth and Defense Impairment and revoked some technique ids | https://attack.mitre.org/resources/versions/ | Direct | threat-modeling-and-attack-path-analysis, penetration-testing-methodology, security-monitoring-and-detection-engineering |
| ATT&CK Cloud matrix | Platforms Office Suite, Identity Provider, SaaS and IaaS | https://attack.mitre.org/matrices/enterprise/cloud/ | Direct | threat-modeling-and-attack-path-analysis, security-monitoring-and-detection-engineering |
| ATLAS | Released frequently through the project's data repository. No version is stated here or in the pack, and no technique id or count; take all three from the live matrix at use time | https://github.com/mitre-atlas/atlas-data | Direct, on the repository only; the ATLAS site returned no text | threat-modeling-and-attack-path-analysis, ai-and-agent-security-assessment |
| CWE Top 25 | 2025 list | https://cwe.mitre.org/top25/ | Direct | application-security-assessment |

## OWASP

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| Top 10 | 2025 edition | https://owasp.org/Top10/ | Direct | application-security-assessment, software-supply-chain-and-pipeline-security |
| ASVS | 5.0.0, published 2025-05-30; 17 chapters | https://asvs.owasp.org/ | Direct | application-security-assessment, api-security-assessment |
| API Security Top 10 | 2023 edition | https://owasp.org/API-Security/ | Direct | api-security-assessment |
| Web Security Testing Guide | 4.2 stable; 5.0 in development | https://owasp.org/www-project-web-security-testing-guide/ | Direct | application-security-assessment, api-security-assessment, penetration-testing-methodology, security-engagement-scoping-and-authorization |
| Top 10 for LLM Applications | A 2026 edition is published at https://genai.owasp.org/top-10-for-llm-applications-2026/ and the 2025 edition remains at /llm-top-10/. The 2026 page shows no publication date and its download link still served the 2025 PDF | https://genai.owasp.org/top-10-for-llm-applications-2026/ | Direct; see the unverified list | ai-and-agent-security-assessment |
| Top 10 for Agentic Applications for 2026 | Published 2025-12-09; ids ASI01 to ASI10 | https://genai.owasp.org/top-10-for-agentic-applications-2026/ | Direct | ai-and-agent-security-assessment |
| Top 10 CI/CD Security Risks | Ids CICD-SEC-1 to CICD-SEC-10; no edition year on the page | https://owasp.org/www-project-top-10-ci-cd-security-risks/ | Direct | software-supply-chain-and-pipeline-security |

## FIRST, IETF and supply chain specifications

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| CVSS | v4.0, first released November 2023; specification document version 1.2 dated 2024-06-18 | https://www.first.org/cvss/ | Direct | vulnerability-management-operations, security-findings-and-reporting |
| EPSS | Probability of exploitation in the next 30 days; the model version is named in the first line of the score file | https://www.first.org/epss/ | Direct | vulnerability-management-operations |
| RFC 9700, OAuth 2.0 security best current practice | BCP 240, January 2025 | https://www.rfc-editor.org/info/rfc9700 | Direct | api-security-assessment |
| RFC 8725, JSON Web Token best current practices | BCP 225, February 2020; not shown as obsoleted | https://www.rfc-editor.org/info/rfc8725 | Direct | api-security-assessment |
| OAuth 2.1 | Still an Internet-Draft | https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/ | Direct | api-security-assessment |
| SLSA | v1.2 is the approved specification, with a Build track (L0 to L3) and a Source track (L1 to L4) | https://slsa.dev/spec/ | Direct | software-supply-chain-and-pipeline-security |
| CycloneDX | Specification 1.7 | https://cyclonedx.org/specification/overview/ | Direct | software-supply-chain-and-pipeline-security |
| SPDX | 3.0 specification line | https://spdx.dev/use/specifications/ | Direct | software-supply-chain-and-pipeline-security |
| CA/Browser Forum ballot SC-081v3 | Passed; maximum public TLS certificate validity falls in steps from March 2026 to 47 days by March 2029 | https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/ | Direct; the interim steps were not read and are not stated | network-security-assessment |
| Sigma | Generic YAML detection format, converted with `sigma-cli` | https://sigmahq.io/docs/guide/about.html | Direct | security-monitoring-and-detection-engineering |
| Penetration Testing Execution Standard | Seven sections; no version asserted | https://pentest-standard.readthedocs.io/en/latest/ | Search listing; the canonical site refused the connection | penetration-testing-methodology, security-engagement-scoping-and-authorization |

## CIS, CSA, ISO, AICPA and PCI SSC

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| CIS AWS Foundations Benchmark | Latest release v7.1.0 (November 2026 update). AWS Security Hub CSPM supported versions 5.0.0, 3.0.0, 1.4.0 and 1.2.0 | https://www.cisecurity.org/insights/blog/cis-benchmarks-november-2026-update | Direct | aws-security-posture-assessment |
| CIS Microsoft Azure Foundations Benchmark | Latest release listed on cisecurity.org v7.0.0. Defender for Cloud listed older versions. Where identity (Entra ID) recommendations now live is read from the v7.0.0 change log before deciding whether the CIS Microsoft 365 Foundations Benchmark is also needed; the pack does not state it | https://www.cisecurity.org/cis-benchmarks | Direct | azure-security-posture-assessment |
| CIS Google Cloud Platform Foundation Benchmark | Latest release v5.0.1. Compliance Manager listed v3.0 | https://www.cisecurity.org/cis-benchmarks | Direct | google-cloud-security-posture-assessment |
| CIS Kubernetes and managed-service benchmarks | Benchmarks exist for Kubernetes, EKS, EKS Auto Mode, AKS, AKS Automatic, GKE and GKE Autopilot. Versions are deliberately not stated in the pack | https://www.cisecurity.org/benchmark/kubernetes | Direct | container-and-kubernetes-security |
| CIS Controls | v8.1; 18 Controls and 153 Safeguards | https://www.cisecurity.org/controls/v8-1 | Direct | control-framework-mapping |
| CSA Cloud Controls Matrix and CAIQ | v4.1, released January 2026; 17 domains | https://cloudsecurityalliance.org/research/cloud-controls-matrix | Direct; see the conflict noted below | control-framework-mapping, third-party-and-vendor-risk |
| ISO/IEC 27001 | 2022, edition 3, with Amd 1:2024; the 2013 edition is withdrawn | https://www.iso.org/standard/27001 | Direct, for edition and amendment status only | control-framework-mapping, soc2-and-iso27001-audit-readiness |
| ISO/IEC 27002 | 2022 | https://www.iso.org/standard/75652.html | Direct | control-framework-mapping, soc2-and-iso27001-audit-readiness |
| AICPA Trust Services Criteria | 2017 criteria with revised points of focus (2022); no newer revision mentioned | https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022 | Direct, for the listing only | soc2-and-iso27001-audit-readiness |
| PCI DSS | v4.0.1, published 2024-06-11; v4.0 retired 2024-12-31; requirements future-dated to 2025-03-31 are in force | https://www.pcisecuritystandards.org/document_library/ | Direct | pci-dss-compliance |
| PCI SAQ A | Revised with effect from 2025-03-31: requirements 6.4.3, 11.6.1 and 12.3.1 removed from SAQ A and an eligibility criterion added | https://blog.pcisecuritystandards.org/important-updates-announced-for-merchants-validating-to-self-assessment-questionnaire-a | Direct | pci-dss-compliance |

## Cloud providers and platforms

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| AWS penetration testing policy | Listed services need no prior approval; prohibited activities listed; simulated events need a form | https://aws.amazon.com/security/penetration-testing/ | Direct | security-engagement-scoping-and-authorization, penetration-testing-methodology |
| AWS DDoS simulation testing | Limited to approved partners under conditions | https://aws.amazon.com/security/ddos-simulation-testing/ | Direct | security-engagement-scoping-and-authorization |
| Microsoft cloud testing rules | No pre-approval or notification; Microsoft's rules of engagement are authoritative; prohibited list | https://www.microsoft.com/en-us/msrc/pentest-rules-of-engagement and https://learn.microsoft.com/en-us/azure/security/fundamentals/pen-testing | Direct | security-engagement-scoping-and-authorization, penetration-testing-methodology |
| Google Cloud testing position | No need to contact Google; the Acceptable Use Policy and Terms of Service apply; only the customer's own projects | https://support.google.com/cloud/answer/6262505 | Direct | security-engagement-scoping-and-authorization, penetration-testing-methodology |
| AWS Security Hub naming | The posture service is AWS Security Hub CSPM; AWS Security Hub is the unified service | https://docs.aws.amazon.com/securityhub/latest/userguide/what-are-securityhub-services.html | Direct | aws-security-posture-assessment |
| AWS Organizations policy types | Service control, resource control and declarative policies | https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies.html | Direct | aws-security-posture-assessment |
| Microsoft cloud security benchmark | Default standard in Defender for Cloud; v2 in preview | https://learn.microsoft.com/security/benchmark/azure/overview | Direct | azure-security-posture-assessment |
| Azure AD and MSOnline PowerShell modules | Deprecated and retired | https://learn.microsoft.com/entra/fundamentals/whats-new-archive | Direct | azure-security-posture-assessment |
| Security Command Center tiers | Standard-legacy, Standard, Premium, and Enterprise (deprecated, with a move to Premium on or after 2027-05-21) | https://docs.cloud.google.com/security-command-center/docs/service-tiers | Direct | google-cloud-security-posture-assessment |
| Kubernetes Pod Security Standards and Admission | Levels Privileged, Baseline, Restricted; modes enforce, audit, warn | https://kubernetes.io/docs/concepts/security/pod-security-standards/ | Direct | container-and-kubernetes-security |
| Azure network security group flow logs | Retire 2027-09-30; virtual network flow logs replace them | https://learn.microsoft.com/azure/network-watcher/nsg-flow-logs-migrate | Direct | network-security-assessment, security-monitoring-and-detection-engineering |
| Cloud log defaults and retention | CloudTrail event history 90 days; Azure Activity log 90 days; Entra log retention by licence; Google Cloud log bucket retention | Provider pages listed in the monitoring skill's `log-source-coverage` reference | Direct | security-monitoring-and-detection-engineering, incident-response-and-forensics |
| STRIDE | As used in Microsoft's SDL threat modeling | https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats | Direct | threat-modeling-and-attack-path-analysis |
| DISA STIGs | Published on the DoD Cyber Exchange public site; no versions stated | https://public.cyber.mil/stigs/ | Search listing | host-and-workload-hardening |

## United States federal programs

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| FedRAMP Consolidated Rules for 2026 | Launched 2026-06-24; optional early adoption from 2026-07-04; mandatory for all stakeholders from 2027-01-01; end of new Rev5 certifications 2027-06-11; existing Rev5 active until at least 2028-12-31. Rev5 deadlines are set per ruleset: some were already mandatory on the check date (AFC, SCG, MKT during 2026; VDR and VER from 2026-12-07 with grace to 2027-03-07), most others become mandatory for new certifications on 2027-01-01 with ongoing-certification dates through 2027-08-01, and grace periods end on fixed dates up to 2028-02-01 or at the first independent assessment after the ruleset's date. Terminology changed (Certification, Classes A to D, Security Decision Record, Ongoing Certification); the rules replaced POA&Ms with accepted-weakness and vulnerability reporting, so the skill says POA&M for FedRAMP only as "POA&M under legacy Rev5" | https://www.fedramp.gov/2026/timeline/, https://www.fedramp.gov/2026/providers/updating/deadlines/rev5/ and https://www.fedramp.gov/2026/definitions/ | Direct | fedramp-rmf-and-cmmc-authorization |
| CMMC programme | 32 CFR Part 170 effective 2024-12-16; DFARS rule effective 2025-11-10; Phase II requirements suspended 2026-07-13 with a review under way; Phase I self-assessment requirements remain. The implementing memo directs program managers to amend active solicitations to remove Level 2 (C3PAO) and Level 3 requirements and to modify existing contracts before the next option period, describes a 60-day review and allows no waivers during it; read the current memo before relying on this | https://dodcio.defense.gov/CMMC/ | Direct | fedramp-rmf-and-cmmc-authorization |
| DFARS 252.204-7012 cyber incident reporting | Clause dated MAY 2024 (DFARS change effective 2026-05-07 on the page): "rapidly report" means within 72 hours of discovery of any cyber incident; report to DoD at https://dibnet.dod.mil; images of affected systems and monitoring data preserved at least 90 days from the report | https://www.acquisition.gov/dfars/252.204-7012-safeguarding-covered-defense-information-and-cyber-incident-reporting. | Direct | security-regulatory-obligations, fedramp-rmf-and-cmmc-authorization |
| Post-quantum migration for federal agencies | OMB Memorandum M-26-15 (2026-06-24). Under Executive Order 14306 and M-26-15, agencies must support TLS 1.3 no later than 2030-01-02 | The memorandum and order as cited in the data protection skill's post-quantum reference | As recorded by the fact check; re-read both documents before quoting a date | data-protection-and-cryptography |
| HIPAA Security Rule proposed rule | Published 2025-01-06 (90 FR 898). Still proposed on the check date: neither finalized nor withdrawn. The current Security Rule remains in effect | https://www.federalregister.gov/api/v1/documents/2024-30983.json | Direct | hipaa-security-compliance, security-regulatory-obligations |
| HIPAA Breach Notification Rule | Notice to individuals, the Secretary and in some cases the media; 60-day outer limit | https://www.hhs.gov/hipaa/for-professionals/breach-notification/index.html | Direct, page summary only | hipaa-security-compliance, security-regulatory-obligations |
| SEC cybersecurity disclosure | Rule effective 2023-09-05; Item 1.05 of Form 8-K, four business days | https://www.sec.gov/rules-regulations/2023/07/s7-09-22 | Direct, with the SEC compliance guide | security-regulatory-obligations |
| FTC Safeguards Rule | 16 CFR Part 314; notification provision effective 2024-05-13 | https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-314 | Direct | security-regulatory-obligations |
| Regulation S-P | Customer notice within 30 days | https://www.sec.gov/files/34-100155-fact-sheet.pdf | Search listing | security-regulatory-obligations |

## European Union

| Item | Version or status verified | Source | How verified | Skills that rely on it |
|---|---|---|---|---|
| GDPR | Articles 32, 33 and 34; no adopted amendment. The Digital Omnibus proposal COM(2025) 837 was still a proposal | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32016R0679 | Direct | security-regulatory-obligations |
| NIS2 Directive | Articles 21, 23 and 41; Implementing Regulation 2024/2690. Infringement referral of four member states to the Court of Justice in July 2026 | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32022L2555 and, for the referral, https://ec.europa.eu/commission/presscorner/detail/en/ip_26_1499 | Direct | security-regulatory-obligations |
| DORA | Applies from 2025-01-17; reporting time limits in Delegated Regulation 2025/301 | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32022R2554 | Direct for the regulation; search listing for parts of the delegated and implementing acts | security-regulatory-obligations |
| Cyber Resilience Act | Dates in Article 71 and reporting stages in Article 14; single reporting platform operational from 2026-09-11 | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R2847 | Direct | security-regulatory-obligations |

## Conflicts the authors found

- CSA Cloud Controls Matrix control count. The v4.1 artifact page says 207 controls; CSA's research overview page still showed the v4.0 figure of 197 on the check date. One reference file in control-framework-mapping states 207 with its source and that caveat; third-party-and-vendor-risk states no count. Confirm in the downloaded spreadsheet before quoting a count.
- CSA v4.1 release date. 2026-01-27 on the artifact page and 2026-01-28 in a CSA blog post.
- CIS Microsoft 365 Foundations Benchmark. The December 2026 and June 2026 CIS update pages gave different versions, so the pack states none, and no longer states that Azure identity recommendations moved into it.
- MITRE ATLAS data version. Two authors read different version labels in the project's repository on the same day. This document and the pack therefore state no ATLAS version; read it from the live data at use time.
- KEV catalog fields. One author left unverified whether entries still carry a due date and a ransomware-use field under the directive in force; another saw both fields displayed on the catalog page the same day. Confirm at use time: read the catalog's current field list at https://www.cisa.gov/known-exploited-vulnerabilities-catalog before relying on any field. The skills use wording that holds either way.

## Not verified

These items could not be verified on the issuing body's site on 2026-12-09. Each is written in the skills as a retrieval-first instruction, stated without a version, or labelled as orientation to confirm. Treat every one as unverified.

### Titles, versions and status

- Whether NIST SP 2400-101 has moved beyond its initial public draft of 2026-12-09. The fact check read the draft's title and number on nist.gov; because NIST renamed its pages on the same day, take the title and number from nist.gov again before citing them.
- Where the CIS Microsoft Azure Foundations Benchmark v7.0.0 places identity (Entra ID) recommendations. The skill tells the reader to check the v7.0.0 change log.
- Whether the OWASP Top 10 for LLM Applications 2026 edition is the fully released edition, and its publication date: the 2026 page shows no date and its download link still served the 2025 PDF. The pairing of 2026 entries to 2025 entries in the AI skill's coverage reference is the author's reading.
- Whether the OWASP Top 10 2025 page is final or a release candidate.
- The final version of NIST SP 800-218 in force, and whether Rev. 1 became final during 2026.
- Which revision of NIST SP 800-57 Part 1 is final.
- Current revisions of NIST SP 800-190, SP 800-131A and SP 800-227, and whether newer drafts exist for most NIST publications.
- Whether a successor to the CISA Zero Trust Maturity Model exists.
- Editions of ISO/IEC 27005, ISO 31000 and Open FAIR.
- The version of the OWASP Software Component Verification Standard.
- The exact SPDX patch version and which SPDX version ISO/IEC 5962:2021 corresponds to.
- The current edition, variants and domain count of the Shared Assessments SIG.
- The AICPA description criteria edition and the SOC 2 guide edition.
- CIS Controls v8.1 publication month and per-group Safeguard counts; CSF 2.0 category and subcategory counts.
- CIS Benchmark and DISA STIG versions for operating systems, and the version numbers of the CIS Kubernetes benchmarks.
- No PTES version, and the PTES section names rest on a search listing.

### Requirement numbers, identifiers and mappings

- The count of ASVS verification levels, and WSTG category prefixes and ids other than the two confirmed on test pages.
- CWE ids outside the 2025 Top 25, all CWE-to-chapter and CWE-to-risk pairings, and CAPEC references.
- ATT&CK technique ids T1078, T1046, T1135, T1552, T1550, T1199, T1210 and T1525 as used in the penetration testing test-case catalog: their own entries were not read by that author. T1078.004 and T1552.005 were confirmed separately for the threat modeling skill.
- The MITRE ATLAS id format beyond the `AML.` prefix, and all ATLAS counts.
- ISO/IEC 27001:2022 Annex A count and numbering, clause-level content, and the content of Amd 1:2024 beyond its title. The standard is licensed.
- PCI DSS sub-requirement numbers and intervals other than 6.4.3, 11.6.1 and 12.3.1, and the SAQ type summaries. The skill lists them as pointers to look up.
- SOC 2 common criteria series topics, from general knowledge.
- 45 CFR section and specification structure for the HIPAA Security Rule, and the detailed breach clock table. The eCFR was not read.
- The pairings between the OWASP Top 10 2025 and ASVS chapters, the CI/CD risk ids per checklist row and the API Top 10 to CWE pairings are the author's judgment, not official mappings.

### Deadlines and programme details

- The day values in the BOD 26-04 timeline table, which is an image.
- FedRAMP: what replaced the Joint Authorization Board; per-class details such as validation methods and reporting intervals.
- CMMC: the number and date of the class deviation that keeps SP 800-171 Rev. 2; Phase 3 and 4 calendar dates; the outcome of the review; how "FedRAMP Moderate" maps to the new FedRAMP classes.
- The PCI SSC request for comments on v4.0.1 in mid-2026, from a search listing.
- HHS cloud computing guidance, which returned an error; which Unified Agenda edition carries the projected final action date for the HIPAA proposed rule; whether a HIPAA Privacy Rule final rule of 2026-11-19 affects breach notification.
- NIS2: the number of member states with complete transposition, and the status of proposal COM(2026) 13.
- SEC staff statements from 2025 and 2026, and the Form 8-K and 6-K text read directly.
- Regulation S-P compliance dates.
- The interim steps of the certificate validity reduction.
- Key deletion waiting periods on each provider: no numbers are stated.

### Provider facts and commands

- No command example in any skill was run against a live account, tenant, organization, project or cluster. Only a handful of command groups were checked against the provider's CLI reference. Field names inside query and format expressions are the most likely to be wrong.
- Provider product and service names not individually checked on the date, listed in the authors' notes for the posture, network, host, container, data and monitoring skills.
- The Google-authored baseline framework name in Compliance Manager, Google Cloud role ids other than one, and the Google Cloud Acceptable Use Policy wording.
- The Entra Global Administrator role template id in one Azure example, and the Graph filter syntax beside it.
- The statement about which AWS and Google Cloud read roles can read data content.
- AWS separate policies for stress testing, beyond the fact that they exist.
- The provider federation notes and the `gh api` and `cosign verify` examples in the supply chain skill.
- Sigma rule fields `id`, `status` and `tags`.
- Cloud providers' HIPAA-eligible service lists and PCI responsibility matrices are never listed in the pack; they change often.

### The pack's own defaults

These are not facts about a standard. They are defaults the authors chose and labelled as such: impact scale descriptors, suggested acceptance authorities and periods, design finding severity guidance, vendor tiering thresholds, the incident severity matrix, the leadership metric set, the suggested access review cadence, the operations calendar frequencies, the example SLA table and the cloud order of volatility.

## Re-verification procedure

1. Pick the row. Open the URL in the "Source" column in a browser, not through a summarizing tool, and read the version, date and status from the issuer's page.
2. If the issuer's site is down, try again later. Do not substitute a third-party page; record the row as not re-verified.
3. Compare with the row. If nothing changed, update only the date checked in the skill text and in this table.
4. If something changed, search the pack for every place the fact appears: `grep -rn "<old version or name>" .apm docs compatibility examples templates tests`. A fact usually appears in one `SKILL.md`, one or more of its reference files and this table. Change every occurrence in one commit.
5. Check whether the change renumbers identifiers (requirement numbers, technique ids, control ids). If it does, re-key the affected reference files and say so in `DESIGN_DECISIONS.md`.
6. Move an item from "Not verified" into a table only after a direct read of the issuer's page.
7. Regenerate skill coverage and run the validator as `MAINTENANCE.md` describes.

## Suggested refresh triggers

- On a fixed interval: quarterly for everything on this page, monthly for the items marked as drafts, proposals or under review.
- After each MITRE ATT&CK release (the versions page showed April and October releases in 2025 and 2026).
- When NIST publishes the revised post-quantum deprecation timeline it announced on 2026-12-03, the next TLS guidance revision, the final SSDF revision or the final NIST SP 2400-101 (the AI RMF successor).
- On 2027-01-01, when the FedRAMP 2026 rules become mandatory for all stakeholders, on each per-ruleset Rev5 date after it, and when the CMMC review reports.
- When a final HIPAA Security Rule is published or the proposal is withdrawn.
- When PCI SSC publishes a revision after its 2026 request for comments.
- When OWASP publishes WSTG 5.0, a new API Security Top 10 or a new edition of either GenAI list.
- When CIS publishes a monthly benchmark update that names an AWS, Azure, Google Cloud or Kubernetes benchmark.
- When a cloud provider renames a security service or changes its penetration testing policy page.
- Before 2027-09-30 for the Azure flow log retirement, and at each step of the certificate validity reduction.
- When a final CIRCIA rule is published, and when an EU implementing act or national transposition changes a reporting deadline.
