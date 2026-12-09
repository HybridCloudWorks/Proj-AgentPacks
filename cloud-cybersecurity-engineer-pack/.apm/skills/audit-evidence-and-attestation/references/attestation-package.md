# Attestation and assertion documents

The pack drafts. A named human reviews, takes responsibility and signs. An independent auditor's or assessor's own report is written and issued by that firm, never by the pack.

## Document types and who signs

| Document | What it is | Who signs | The pack may |
|---|---|---|---|
| Management assertion | Management's written statement about its system description and controls, which an auditor's report then addresses | A responsible executive of the organization | Draft the assertion and index the supporting evidence |
| Auditor's or assessor's report or opinion | The independent party's conclusion | The audit or assessment firm | Not draft it; supply evidence only |
| Penetration test attestation letter | A short letter stating that a test of a defined scope took place in a defined period, by whom and by what method, usually with a findings summary by severity and retest status | The test lead or an officer of the testing organization | Draft from the test report and rules of engagement |
| Control self-attestation | An internal control owner's statement that their control operated as described for a period | The control owner | Draft the statement and attach the evidence |
| Attestation of compliance | A framework-defined form that records the outcome of an assessment (for example in payment card programmes) | The assessed entity's officer, and the qualified assessor where the programme requires one | Prepare supporting material; the official form and its wording belong to the programme |
| Bridge letter (gap letter) | Management's statement covering the time between the end of the last audit period and a later date, saying whether material changes or issues occurred | A responsible executive of the organization, not the auditor | Draft it from change and incident records |
| Customer security questionnaire responses | Answers to a customer's questions about controls | The named owner approving the responses | Draft answers from the evidence index |
| Federal or defence affirmations and scores | Statements entered in a government system | The affirming official | Prepare the worksheet only |

Check who must sign under the framework or contract in question. If the signer is not identified or does not have authority, stop and say so.

## ATTESTATION-PACKAGE structure

| Part | Content |
|---|---|
| Cover note | Document type, intended recipient, purpose, draft status, the reviewer and signer by name and role |
| Scope statement | Legal entity, system or service, environments, locations, accounts or tenants, and explicit exclusions |
| Period | Start and end dates with time zone, or "as of" date for a point-in-time statement |
| Basis | The framework, criteria, standard or contract clause the statement is made against, with version |
| Method | What was done: examination of documents, configuration reads, testing under authorization, sampling of records; by whom |
| Statements | The specific statements being made, each traceable to evidence |
| Exceptions | Known deviations, open findings, controls not operating for part of the period, items not examined |
| Limitations | What the document does not cover and should not be relied on for |
| Evidence index | Table of evidence items with manifest references |
| Signature block | Left empty: blank lines for the signature, printed name, role, organization and date, all filled in by the signer |
| Review record | Who reviewed the draft, when, and what changed |

### Evidence index fields

| Field | Content |
|---|---|
| `statement_ref` | Which statement the item supports |
| `evidence_file` | Path as listed in the manifest |
| `manifest` | Manifest file name and its SHA-256 |
| `what_it_shows` | One sentence |
| `period_covered` | Dates |
| `evidence_level` | From `stated` to `observed-over-time` |
| `collected_by` and `collected_utc` | Provenance |

A statement with no row in the index is removed or moved to limitations.

### Signature block

```
Signed: ______________________________

Name:   ______________________________
Role:   ______________________________
For:    ______________________________
Date:   ______________
```

The printed name, role, organization and date are filled in by the signer, and the signature line stays empty in every draft. The intended signer is named in the cover note only. Never type a name in this block, add an image, apply a digital signature or record the document as signed. The draft status stays on every page until the signer removes it.

## Wording rules

State what was examined, when, by what method, and what was not.

| Instead of | Write |
|---|---|
| "The system is secure" | "Testing of the scope listed in section 2 between the stated dates identified the findings summarized in section 4" |
| "The organization is compliant with the standard" | "Management asserts that the controls described in section 3 were designed and operated as described throughout the period, except as noted in section 5" (for the signer to adopt or change) |
| "No vulnerabilities exist" | "No findings rated High or Critical remained open at the retest on the stated date for the tested scope" |
| "All controls are effective" | "Of the controls examined, the conclusions in the attached table were reached; controls not examined are listed" |
| "We guarantee" | No equivalent. Remove it |
| "Fully", "always", "never", "all" without a defined population | The population, the period and the count |

Further rules:

- Use past tense for what was done and seen. Avoid forward-looking promises.
- Name the version of every framework or standard relied on.
- Put exceptions in the document itself, near the statements they qualify, not in a separate file the reader may never see.
- Distinguish design from operation, and point-in-time from period.
- Do not use an auditor's name, logo or report language in a document the auditor did not issue.
- Do not describe a provider's attestation as covering the customer's own controls.
- A bridge letter states management's knowledge for the gap period. It does not extend the auditor's opinion, and it should say so.
- A penetration test letter states scope, dates, method and tester independence, and that it reflects the state at the time of testing only.
- Say who may rely on the document and for what purpose.

## Review before handing to the signer

- [ ] Scope, period and basis are exact and match the underlying report or evidence.
- [ ] Every statement has evidence at a level that supports it.
- [ ] Every known exception and open finding is present.
- [ ] No absolute claim, no "compliant", "certified", "secure" or "passed" as the pack's own conclusion.
- [ ] No secret, personal data or internal hostname that the recipient does not need.
- [ ] The manifest verifies for the indexed evidence.
- [ ] The signature block is empty and the draft marking is present.
- [ ] The signer's authority to sign this type of document was confirmed by the organization.
- [ ] Sending is left to the signer or their delegate.
