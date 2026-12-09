# Security Rule standards and evidence

Section numbers refer to 45 CFR Part 164 as in force when this file was written. Confirm each against the eCFR before citing it, because a final rule could renumber or change them. (R) marks a required implementation specification and (A) an addressable one under the rule in force. Addressable means: implement it if reasonable and appropriate, otherwise document why and implement an equivalent alternative.

The evidence column lists what typically supports a conclusion and the evidence level it reaches. Policy alone is `documented`; it does not show that a safeguard operates.

## General rules (164.306)

| Topic | What to check | Typical evidence |
|---|---|---|
| Flexibility of approach | Decisions on security measures consider size, complexity, technical capability, cost and risk, and are written down. | Risk analysis, decision records (`documented`) |
| Maintenance | Measures are reviewed and modified as the environment changes. | Review minutes, change-triggered reassessments (`observed-over-time`) |

## Administrative safeguards (164.308)

| Standard | Specifications | Typical evidence |
|---|---|---|
| Security management process (a)(1) | Risk analysis (R), risk management (R), sanction policy (R), information system activity review (R) | Dated risk analysis covering all ePHI systems; risk treatment plan with owners; sanction records; log review tickets across the period |
| Assigned security responsibility (a)(2) | Named security official (R) | Appointment record, job description |
| Workforce security (a)(3) | Authorization and supervision (A), clearance (A), termination procedures (A) | Access request approvals; leaver list reconciled to disabled accounts with timestamps |
| Information access management (a)(4) | Clearinghouse isolation (R, where relevant), access authorization (A), access establishment and modification (A) | Role definitions; group membership exports; periodic access review results |
| Security awareness and training (a)(5) | Reminders (A), malicious software protection (A), log-in monitoring (A), password management (A) | Training completion records; endpoint protection coverage; sign-in anomaly alerts |
| Security incident procedures (a)(6) | Response and reporting (R) | Incident response plan; incident tickets with timeline and outcome |
| Contingency plan (a)(7) | Data backup plan (R), disaster recovery plan (R), emergency mode operation plan (R), testing and revision (A), applications and data criticality analysis (A) | Backup configuration for each ePHI store; restore test results; exercise reports; criticality ranking |
| Evaluation (a)(8) | Periodic technical and non-technical evaluation (R) | Assessment reports, including after major change |
| Business associate contracts (b) | Written contract or arrangement (R) | Executed agreements; vendor inventory reconciled to ePHI data flows |

## Physical safeguards (164.310)

In a public cloud the provider performs most facility controls; the customer keeps offices, endpoints and media it handles.

| Standard | Specifications | Typical evidence |
|---|---|---|
| Facility access controls (a) | Contingency operations (A), facility security plan (A), access control and validation (A), maintenance records (A) | Provider attestation report for inherited data centre controls; office access logs for customer sites |
| Workstation use (b) and workstation security (c) | Standards with no separate specifications (R) | Endpoint management baseline; screen lock and disk encryption compliance reports |
| Device and media controls (d) | Disposal (R), media re-use (R), accountability (A), data backup and storage (A) | Media sanitization records; provider documentation on storage media destruction; asset register |

## Technical safeguards (164.312)

| Standard | Specifications | Typical cloud evidence |
|---|---|---|
| Access control (a) | Unique user identification (R), emergency access procedure (R), automatic logoff (A), encryption and decryption (A) | Identity provider export showing no shared accounts; break-glass procedure and its last test; session timeout settings; encryption settings for each ePHI store and the key policy (`configuration`) |
| Audit controls (b) | Standard with no separate specifications (R) | Control-plane and data-access logging enabled for ePHI stores; retention settings; proof that logs are reviewed (`observed-over-time`) |
| Integrity (c) | Mechanism to authenticate ePHI (A) | Versioning, object lock or checksums on stores; database integrity controls; change detection |
| Person or entity authentication (d) | Standard with no separate specifications (R) | Multi-factor authentication enforcement reports; workload identity configuration |
| Transmission security (e) | Integrity controls (A), encryption (A) | TLS policy on load balancers, gateways and endpoints; private connectivity configuration; email and file transfer encryption settings |

## Organizational requirements (164.314) and documentation (164.316)

| Standard | What to check | Typical evidence |
|---|---|---|
| Business associate contracts or other arrangements (164.314(a)) | Agreements contain the required security terms, including reporting of security incidents and flow-down to subcontractors. | Agreement text reviewed by counsel; subcontractor list |
| Requirements for group health plans (164.314(b)) | Plan documents require the sponsor to safeguard ePHI. | Plan documents (counsel reviews) |
| Policies and procedures (164.316(a)) | Written policies and procedures implement the rule and are changed when needed. | Policy set with version history |
| Documentation (164.316(b)) | Time limit (R): retain six years from creation or last effective date. Availability (R). Updates (R). | Document management settings; retention schedule; review dates |

## Cloud-specific checks that support several standards

- ePHI stores are private: no public bucket, share, snapshot, database endpoint or link.
- Encryption at rest is on for every store, backup and snapshot, and key access is limited and logged.
- Data-access logging (not only management logging) is on for stores that hold ePHI.
- Support and operations tooling, including ticket systems, chat, observability platforms and AI assistants, do not receive ePHI unless covered by an agreement and listed in the inventory.
- Non-production environments hold no real ePHI, or are in scope with the same safeguards.
- Each service in the data flow appears on the provider's current list of services covered by its business associate agreement.

## Recording a conclusion

For each standard record: section, control, owner, evidence reference, evidence level, test method, and one of `Satisfied`, `Other Than Satisfied`, `Not Assessed`, `Not Applicable` with reason. A standard itself is never Not Applicable merely because an implementation specification is addressable.
