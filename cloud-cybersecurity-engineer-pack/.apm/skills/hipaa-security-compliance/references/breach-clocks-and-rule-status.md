# Breach notification clocks and the status of the proposed Security Rule changes

Both parts of this file date quickly. Re-check them every time the skill is used and state the date you checked.

## Part 1: status of the proposed rule

### What was verified, and when

Checked on 2026-12-09:

- HHS issued a notice of proposed rulemaking to modify the Security Rule on 2024-12-27. It was published in the Federal Register on 2025-01-06 at 90 FR 898, document number 2024-30983, RIN 0945-AA22. The comment period closed in March 2025.
- A Federal Register search for RIN 0945-AA22 returned only that proposed rule: no final rule and no withdrawal.
- The Unified Agenda entry for RIN 0945-AA22 on reginfo.gov listed the rulemaking under Long-Term Actions, with a projected final action date of July 2027. Agenda dates are projections and are not binding.
- The HHS fact sheet for the proposal says the current Security Rule remains in effect while the rulemaking continues.

So on that date the proposal was still a proposal. Do not carry this status forward without checking again.

### How to re-check

1. Search federalregister.gov for RIN 0945-AA22 and for the title "HIPAA Security Rule To Strengthen the Cybersecurity of Electronic Protected Health Information". Look for a document of type Rule, or a withdrawal notice.
2. Open the newest Unified Agenda entry for RIN 0945-AA22 on reginfo.gov and read its stage and timetable.
3. Read the HHS Security Rule pages on hhs.gov for announcements.
4. If a final rule exists, read from the rule itself: the effective date, the compliance date, any transition provisions for existing business associate agreements, and what was changed from the proposal. Then compare 45 CFR Part 164 Subpart C in the eCFR with the section numbers used in this skill and update the mapping.
5. Check whether other HIPAA rulemakings (for example Privacy Rule changes) have been finalized, since they can change related duties.
6. Record: status, source links, date checked.

### What the proposal contained

Summarized from the HHS fact sheet. These are proposals, not requirements, unless and until a final rule adopts them, and a final rule may differ.

- Remove the distinction between required and addressable specifications, with limited exceptions.
- Require written documentation of all policies, procedures, plans and analyses.
- Require a technology asset inventory and a network map of ePHI movement, updated at least every 12 months and on change.
- Make the risk analysis more specific, tied to the inventory and map.
- Require encryption of ePHI at rest and in transit, and multi-factor authentication, each with limited exceptions.
- Require vulnerability scanning at least every six months and penetration testing at least every 12 months.
- Require network segmentation, anti-malware protection, removal of extraneous software and disabling of unused network ports.
- Require written procedures to restore certain systems and data within 72 hours, and a criticality analysis for restoration priority.
- Require notification within 24 hours when a workforce member's access to ePHI is changed or ended, in certain cases, and when a business associate activates its contingency plan.
- Require a compliance audit at least every 12 months, and annual written verification by business associates of their technical safeguards.
- Require separate technical controls for backup and recovery, and annual review and testing of certain measures.

### How to use it while it is proposed

- Assess against the rule in force. Report conclusions against it only.
- If asked, add a separate table headed "Proposed rule readiness (not in force on the date checked)", with that date written out, that marks each proposed item as in place, partly in place or absent.
- Most proposed items are sound security practice regardless of the rule. Recommend them on risk grounds, not as legal requirements.

## Part 2: Breach Notification Rule clocks

The Breach Notification Rule is 45 CFR 164.400 to 164.414. Timing work is handed to security-regulatory-obligations and incident-response-and-forensics; this summary helps the security team recognise what starts a clock. Confirm every figure against the eCFR and the HHS breach notification page before it is used in a decision.

| Notice | From whom to whom | Time limit in the rule |
|---|---|---|
| Individual notice | Covered entity to each affected individual | Without unreasonable delay and no later than 60 calendar days after discovery |
| Notice to the Secretary, 500 or more individuals | Covered entity to HHS | Without unreasonable delay and no later than 60 calendar days after discovery |
| Notice to the Secretary, fewer than 500 individuals | Covered entity to HHS | No later than 60 days after the end of the calendar year in which the breach was discovered |
| Media notice | Covered entity to prominent media outlets | Required when more than 500 residents of a state or jurisdiction are affected; same 60-day outer limit |
| Business associate notice | Business associate to the covered entity | Without unreasonable delay and no later than 60 calendar days after discovery; the agreement often sets a much shorter period |

Points that matter to engineers:

- The clock runs from discovery. A breach is treated as discovered on the first day it is known, or would have been known with reasonable diligence, to the organization, which includes its workforce. Record the exact time of first awareness in the INCIDENT-RECORD.
- Sixty days is an outer limit, not a target. "Without unreasonable delay" governs.
- An impermissible use or disclosure of unsecured PHI is presumed to be a breach unless a documented risk assessment shows a low probability of compromise. That assessment weighs four factors: the nature and extent of the information, who used or received it, whether it was actually acquired or viewed, and how far the risk has been mitigated. The privacy officer and counsel own that assessment.
- PHI encrypted in line with HHS guidance, where the key was not also compromised, is not "unsecured". Evidence that encryption was in place and that keys were not exposed is therefore critical: preserve key access logs.
- A law enforcement hold can delay notice. Counsel handles it.
- State breach laws, contracts and other regulators can set shorter clocks. They are tracked in security-regulatory-obligations.

The security team's contribution: preserve evidence, establish what data and how many individuals were affected, establish whether data was encrypted and whether keys were exposed, and give the decision makers a dated timeline. Sending any notification is a Level 2 action that belongs to named humans.
