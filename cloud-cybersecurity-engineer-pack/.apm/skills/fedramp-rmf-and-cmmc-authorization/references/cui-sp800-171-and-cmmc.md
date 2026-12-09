# CUI, NIST SP 800-171 and CMMC

Facts below were read on dodcio.defense.gov, ecfr.gov, federalregister.gov, acquisition.gov and csrc.nist.gov on 2026-12-09. The CMMC rollout was interrupted in 2026. Re-check `https://dodcio.defense.gov/CMMC/` before every use: a banner or memo there outranks this file.

## Which SP 800-171 revision

| Question | Answer seen | Source |
|---|---|---|
| Latest published revision | SP 800-171 Rev. 3 and SP 800-171A Rev. 3, May 2024 | csrc.nist.gov |
| Status of Rev. 2 at NIST | Rev. 3 supersedes Rev. 2 | csrc.nist.gov |
| Revision CMMC Level 2 assesses | Rev. 2, incorporated by reference in 32 CFR Part 170 | ecfr.gov |
| DFARS 252.204-7012 wording | The version in effect when the solicitation is issued, or as the contracting officer authorizes | acquisition.gov |
| Defence position | The programme FAQ states a class deviation keeps Rev. 2 as the standard until Rev. 3 is brought into the CMMC rule | dodcio.defense.gov FAQ |
| Enhanced requirements | SP 800-172 Rev. 3 and SP 800-172A Rev. 3 were published 13 May 2026; the CMMC rule still cites the February 2021 edition for CMMC Level 3 | csrc.nist.gov, ecfr.gov |

So the latest published revision and the revision a defence contract is assessed against are different today. State both, cite the rule, and leave the contract-specific answer to the contracting officer. The deviation's number and date were not confirmed on an official page in this check; retrieve it before quoting it.

Rev. 3 reorganizes the requirements and adds organization-defined parameters. A contractor may plan toward it, but a readiness score for CMMC is computed on the revision the rule names.

## Rule status

- 32 CFR Part 170 (the programme rule): published 15 October 2024, effective 16 December 2024.
- 48 CFR DFARS rule (the contract clause rule): published 10 September 2025, effective 10 November 2025. Phase 1 began on that date.
- The rule text describes four phases, each starting one year after the previous one.
- **Suspension:** the programme site states that on 13 July 2026 the Department announced the immediate suspension of the Phase 2 requirements that had been scheduled for 10 November 2026, that Phase 1 self-assessment requirements remain in place, and that a comprehensive review of the programme has begun. Memos on the site say later milestones are held in abeyance and that CMMC Level 2 (C3PAO) and CMMC Level 3 (DIBCAC) assessments may not be designated in solicitations during the review. The implementing memo also directs program managers to amend active solicitations to remove CMMC Level 2 (C3PAO) and CMMC Level 3 requirements and to modify existing contracts before the next option period, describes a 60-day review, and allows no waivers during it. Read the current memo before relying on any of this.
- The regulation text itself was not amended as of the check. No new dates and no review outcome were posted.

Consequence for readiness work: do not tell an owner that a third-party certification assessment is or is not required from memory. Report the rule as written, the suspension as posted, the date you checked, and that the contracting officer and the solicitation decide what a given contract requires.

## CMMC levels as written in the rule

"Level" in this file always means a CMMC level. The pack's approval levels are written "approval Level 0", "approval Level 1" and "approval Level 2".

| Status | Requirements | Assessed by | Frequency | Affirmation | Recorded in |
|---|---|---|---|---|---|
| CMMC Level 1 (Self) | 15, from FAR 52.204-21 | The organization | Annual | With each assessment | SPRS |
| CMMC Level 2 (Self) | 110, from SP 800-171 Rev. 2 | The organization | Every 3 years | After each assessment and annually | SPRS |
| CMMC Level 2 (C3PAO) | 110, from SP 800-171 Rev. 2 | An accredited C3PAO | Every 3 years | After each assessment and annually | CMMC eMASS, passed to SPRS |
| CMMC Level 3 (DIBCAC) | The 110 plus 24 selected from SP 800-172 | The government assessment centre; a final CMMC Level 2 (C3PAO) status is a prerequisite | Every 3 years | After each assessment and annually | CMMC eMASS, passed to SPRS |

During the review only the two self-assessment statuses are described as active on the programme site.

Roles: the accreditation body authorizes and accredits C3PAOs and the wider assessor ecosystem; a C3PAO conducts CMMC Level 2 certification assessments; the Defense Industrial Base Cybersecurity Assessment Center conducts CMMC Level 3 assessments and assesses the C3PAOs. An affirming official of the contractor affirms continuing compliance; that affirmation is a legal statement by that person.

## Scoring and POA&M limits (32 CFR 170.21 and 170.24)

- CMMC Level 2 requirements are weighted 1, 3 or 5 points. The maximum equals the number of requirements (110). Unmet requirements subtract their weight, so a score can be negative.
- A conditional CMMC Level 2 status needs a score of at least 80 percent of the maximum (88 of 110) and a POA&M that meets the limits below.
- Only 1-point requirements may be on the POA&M, with one stated exception for the encryption requirement where encryption is used but is not FIPS-validated.
- Some requirements may never be on a POA&M. The rule lists them by identifier (they include the system security plan requirement, two access control requirements on external connections and public information, and three physical protection requirements). Read 170.21 for the exact list; do not reproduce it from memory.
- The POA&M must be closed within 180 days of the conditional status date, confirmed by a closeout assessment, or the conditional status expires.
- CMMC Level 1: no POA&M is permitted at any time. Every requirement must be met.
- CMMC Level 3: one point each, the same 80 percent rule, and its own list of requirements that cannot be deferred.

The score worksheet the pack drafts is a readiness estimate. The number entered in SPRS, and the affirmation with it, belong to the contractor's affirming official.

## Scoping

1. Identify where federal contract information and controlled unclassified information enter, are stored, processed and transmitted. The contract and the marking decide what is CUI; ask, do not assume.
2. Classify assets using the scoping categories in the rule and the programme's scoping guides: assets that handle CUI, security protection assets, contractor risk managed assets, specialized assets, out-of-scope assets.
3. Prefer an enclave that keeps CUI in a small, well-defined boundary. Show the separation with evidence, not a diagram alone.
4. Record external service providers and what they do inside the boundary.

## Cloud specifics

- DFARS 252.204-7012 requires that a cloud service provider storing, processing or transmitting covered defence information meets security requirements equivalent to the FedRAMP Moderate baseline, and supports the clause's incident reporting, media preservation and access paragraphs.
- 32 CFR 170.16 accepts an offering authorized at FedRAMP Moderate or higher, or one that meets equivalent requirements under Department policy. A Department memo defines equivalency strictly (full implementation of the Moderate baseline, assessed by a recognized assessor, with no open remediation items from that assessment).
- FedRAMP's own vocabulary changed in 2026 (classes in place of impact levels). How the Department maps "FedRAMP Moderate" onto the new classes was not confirmed in this check. Ask the contracting officer, and cite what the clause says.
- A provider's government-region offering and its commercial offering have different authorization scopes. Check the exact service and region.
- The provider's status covers the provider's part. The customer still implements and evidences its own share for every requirement the responsibility matrix marks as customer or shared.
- The clause also sets a cyber incident reporting duty to the Department: paragraph (a) defines "rapidly report" as within 72 hours of discovery of any cyber incident, paragraph (c) sends the report to DoD at https://dibnet.dod.mil, and paragraph (e) requires images of affected systems and relevant monitoring and packet capture data to be preserved for at least 90 days from the report. Read on https://www.acquisition.gov/dfars/252.204-7012-safeguarding-covered-defense-information-and-cyber-incident-reporting. on 2026-12-09 (clause dated MAY 2024); confirm the clause version in the contract. security-regulatory-obligations owns the obligation row, the register and the clock; this file only points to it.
