# ISO/IEC 27001 readiness

Clause and control numbers follow ISO/IEC 27001:2022 (edition 3) with Amd 1:2024, the edition and amendment listed on iso.org when checked on 2026-12-09. Confirm on iso.org whether a further amendment or a revision exists before citing. The standard is copyrighted: this file gives numbers and paraphrased intent only, and readiness work needs the organization's licensed copy.

## What certification is

- ISO/IEC 27001 specifies requirements for an information security management system (ISMS): the way an organization decides, implements, checks and improves its security, for a stated scope.
- A certification body audits the ISMS. An accredited certificate comes from a certification body that a national accreditation body has accredited for ISO/IEC 27001. ISO itself does not certify.
- The certificate states the scope and refers to a version of the Statement of Applicability. Readers should check both.
- Certification shows that the management system conforms. It is not a statement that every control is strong.

## Clauses 4 to 10: mandatory, none can be excluded

| Clause | Topic | Readiness questions |
|---|---|---|
| 4 | Context of the organization | Are internal and external issues, interested parties and their requirements identified? Is the scope documented with interfaces and dependencies? Has the climate-related consideration added by Amd 1:2024 been addressed? |
| 5 | Leadership | Is there an approved policy? Are roles and authorities assigned? Can top management show involvement? |
| 6 | Planning | Is there a documented risk assessment process with criteria, and are results reproducible? Is there a risk treatment plan approved by risk owners? Does the Statement of Applicability exist? Are objectives measurable? Are changes to the ISMS planned? |
| 7 | Support | Are resources, competence, awareness and communication addressed? Is documented information controlled? |
| 8 | Operation | Are risk assessments performed at planned intervals and on change? Is the treatment plan being carried out? Are outsourced processes controlled? |
| 9 | Performance evaluation | Is there monitoring and measurement with defined methods? Has an internal audit covered the ISMS? Has management review taken place with the required inputs? |
| 10 | Improvement | Are nonconformities recorded with cause, corrective action and effectiveness review? Is continual improvement shown? |

## Risk assessment and treatment

- The risk assessment (6.1.2) must use defined acceptance criteria and criteria for performing assessments, identify risks to confidentiality, integrity and availability within the scope, name risk owners, analyse and evaluate.
- Risk treatment (6.1.3) selects options, determines the controls needed, compares them with Annex A to check that none was overlooked, produces the Statement of Applicability and a treatment plan, and obtains risk owners' approval of the plan and acceptance of residual risk.
- Auditors look for the chain: risk, decision, control, Statement of Applicability entry, evidence. A break in the chain is a common nonconformity.
- Hand method and scoring to security-risk-assessment-and-treatment.

## Statement of Applicability

The Statement of Applicability (SoA) is required documented information. Review that it:

- lists the necessary controls, whatever their source, and every Annex A control;
- states for each whether it is included and gives the justification for inclusion;
- justifies each exclusion of an Annex A control with a reason tied to scope or risk, not to convenience;
- states whether each included control is implemented;
- carries a version, a date and an approval, and matches the version the certificate will cite;
- agrees with the risk treatment plan and with practice.

## Annex A

- Annex A of the 2022 edition lists controls in four themes: organizational (A.5), people (A.6), physical (A.7) and technological (A.8). The edition lists 93 controls; confirm counts and numbering in the licensed copy.
- The 2022 edition introduced controls that earlier certificates did not cover, including threat intelligence, information security for use of cloud services, ICT readiness for business continuity, physical security monitoring, configuration management, information deletion, data masking, data leakage prevention, monitoring activities, web filtering and secure coding.
- Annex A is a reference list, not the requirement. The requirement is to determine the controls needed by risk treatment and compare them against Annex A.
- ISO/IEC 27002:2022 gives implementation guidance per control. It is guidance, not auditable requirement.
- For cloud services, physical controls are largely inherited from the provider: justify them in the SoA by reference to the provider's certificate and scope, and keep customer-side controls (offices, endpoints) included where they exist.

## Internal audit and management review

- Internal audit (9.2): a programme covering the ISMS and controls at planned intervals, with criteria, scope, competent and objective auditors (not auditing their own work), reported results, and follow-up. A complete internal audit before stage 2 is expected.
- Management review (9.3): top management reviews at planned intervals with defined inputs, including status of earlier actions, changes in context, feedback on performance (nonconformities, monitoring results, audit results, objectives), interested party feedback, risk assessment results and treatment status, and improvement opportunities. Outputs are decisions, kept as documented information.
- Both must have happened, with records, before the certification audit. Missing either is commonly raised as a major nonconformity.

## The certification cycle

| Event | Purpose | Readiness focus |
|---|---|---|
| Stage 1 | The certification body reviews documented information, scope, site conditions and readiness for stage 2. | Scope, policy, risk method and results, SoA, internal audit and management review records exist and are consistent. |
| Stage 2 | The certification body evaluates implementation and effectiveness of the ISMS and controls. | Controls operate as the SoA says; staff can explain their part; records exist. |
| Certificate | Issued after any nonconformities are resolved as the certification body requires. Typically valid for three years. | Corrective action plans with root cause. |
| Surveillance audits | At least annually during the cycle, on a sample of the ISMS. | Internal audit, management review, corrective actions, changes, and selected controls. |
| Recertification | A full audit before the certificate expires. | The whole ISMS again, plus performance over the cycle. |

Timing rules and audit duration come from the accreditation rules the certification body follows (ISO/IEC 17021-1 and ISO/IEC 27006-1). Ask the certification body for its programme rather than assuming.

## Nonconformities

- The auditor classifies findings. Common classes: major nonconformity (a failure that raises significant doubt about the ISMS meeting requirements or achieving its intended results), minor nonconformity (a lapse that does not), and opportunity for improvement (not a nonconformity).
- A major nonconformity normally has to be corrected, with evidence accepted by the certification body, before a certificate is issued or continued. A minor one normally needs an accepted corrective action plan, checked at the next audit.
- For each: correction (fix the instance), root cause, corrective action (stop recurrence), and review of effectiveness (10.2).
- Readiness work reports gaps as `Other Than Satisfied` with evidence. It does not label them major or minor; that classification is the auditor's.

## Documented information commonly requested

- ISMS scope.
- Information security policy and objectives.
- Risk assessment process, risk assessment results, risk treatment process, risk treatment plan.
- Statement of Applicability.
- Evidence of competence.
- Operational planning and control records.
- Monitoring and measurement results.
- Internal audit programme and results.
- Management review results.
- Nonconformities, corrective actions and their results.
- Plus the documents the organization itself decided are necessary, and those that individual controls call for (for example an asset inventory, acceptable use rules, an incident response procedure, supplier agreements).
