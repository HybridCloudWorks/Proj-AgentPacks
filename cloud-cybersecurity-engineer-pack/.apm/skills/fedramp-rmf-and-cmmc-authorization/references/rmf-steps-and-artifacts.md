# RMF steps and artifacts

The Risk Management Framework is defined in NIST SP 800-37. Revisions below were confirmed on csrc.nist.gov on 2026-12-09. Confirm each again before citing it: open `https://csrc.nist.gov/pubs/` and check for a newer final or a withdrawal notice.

## Publications and revisions (checked 2026-12-09)

| Publication | Final revision seen | Use |
|---|---|---|
| SP 800-37 | Rev. 2 (December 2018) | The seven steps and their tasks |
| FIPS 199 | Original (February 2004) | Impact levels for confidentiality, integrity, availability |
| FIPS 200 | Original (March 2006) | Minimum security requirements |
| SP 800-60 | Vol. 1 and Vol. 2, Rev. 1 (August 2008); a Rev. 2 working draft exists | Information types to impact levels |
| SP 800-53 | Rev. 5, release 5.2.0 (27 August 2025) | Control catalog |
| SP 800-53A | Rev. 5, release 5.2.0 | Assessment procedures |
| SP 800-53B | Release 5.2.0, baselines unchanged | Low, moderate, high and privacy baselines, tailoring |
| SP 800-18 | Rev. 2 (30 June 2026), supersedes Rev. 1 | System security, privacy and supply chain plans |
| SP 800-30 | Rev. 1 (September 2012) | Risk assessment |
| SP 800-39 | Original (March 2011) | Organization-wide risk management |
| SP 800-137 and 800-137A | Originals (2011, 2020) | Continuous monitoring programme and its assessment |
| SP 800-161 | Rev. 1 update 1 | Supply chain risk management |

Release numbers of SP 800-53 change without a new revision number. Record the release you used.

## Steps

| Step | What happens | Main artifacts | Who owns the decision |
|---|---|---|---|
| Prepare | Assign roles, set risk strategy, identify common controls, define the system and its stakeholders | Role assignments, risk management strategy, common control list, system registration | Senior official, system owner |
| Categorize | Describe the system, identify information types, set impact levels | System description, boundary, categorization with rationale | System owner proposes, authorizing official approves |
| Select | Choose the baseline, tailor, allocate controls as common, hybrid or system-specific, plan monitoring | Tailored control set, tailoring rationale, monitoring strategy, draft plan | System owner, with authorizing official approval of the plan |
| Implement | Build the controls and record how each one is met | Implementation statements in the plan, configuration baselines | System owner, control implementers |
| Assess | An assessor with the needed independence evaluates the controls | Security assessment plan, security assessment report, remediation actions | Assessor produces, owner responds |
| Authorize | The authorizing official weighs the residual risk | Authorization package (plan, assessment report, POA&M, executive summary), authorization decision with terms and expiry | Authorizing official only |
| Monitor | Keep the picture current and report changes | Ongoing assessments, updated POA&M, change impact analyses, status reports, reauthorization or ongoing authorization evidence | System owner, authorizing official |

## Categorization method

1. List the information types the system handles and find each in SP 800-60 Volume 2.
2. Take the provisional impact for confidentiality, integrity and availability for each type.
3. Adjust with a written reason where the system's use differs from the default.
4. The system level for each objective is the highest value among its information types; the overall level is the highest of the three.
5. Record who approved it and when. A change in data types later reopens this step.

## Selection and tailoring decisions to record

- Baseline chosen and the publication release it came from.
- Controls scoped out, each with the reason (technology absent, function not provided, risk-based).
- Compensating controls, each with what it replaces and why it gives equivalent protection.
- Organization-defined parameter values, and who set them.
- Overlays applied (privacy, a programme overlay, a sector overlay).
- Allocation: common (inherited from an organization-wide or provider control), hybrid (shared) or system-specific. These are the RMF's words. In the CONTROL-MAP record them with its `responsibility` values: common is `inherited`, hybrid is `shared`, system-specific is `customer`.

## Assessment vocabulary

- Methods: examine (documents, configurations, records), interview (people who operate the control), test (exercise the mechanism).
- Depth and coverage are set in the assessment plan by the assessor, not by the system owner.
- Determination statements in SP 800-53A are the unit of assessment; a control is satisfied only when its determination statements are.
- Findings are `Satisfied` or `Other Than Satisfied`. The pack adds `Not Assessed` and `Not Applicable` for readiness work so gaps in coverage stay visible.

## Authorization decisions

An authorizing official can issue an authorization to operate, a common control authorization, an authorization to use (accepting another organization's authorization), or a denial. Authorizations carry terms, conditions and a termination date or an ongoing-authorization arrangement. None of these is something the pack or an assessor can issue.

## Readiness questions per step

- Prepare: are the system owner, security officer and authorizing official named, and do they know it?
- Categorize: does every data store appear in the information type list?
- Select: can each tailoring decision be explained by the person who approved it?
- Implement: does each statement name a mechanism and an evidence source, or does it restate the control?
- Assess: is evidence available for the assessment period, not only today?
- Authorize: is the residual risk stated in terms the authorizing official can accept or reject?
- Monitor: does every recurring deliverable have an owner and a date?
