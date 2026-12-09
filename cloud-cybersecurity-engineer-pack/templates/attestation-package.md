# ATTESTATION-PACKAGE

**DRAFT. Not signed. Not for distribution until the named signer removes this marking.**

Text in angle brackets is a fill-in field. The format follows the audit-evidence-and-attestation skill. The pack drafts; a named human reviews, takes responsibility and signs. An independent auditor's or assessor's own report is written and issued by that firm and is never drafted here. Check who must sign under the framework or contract in question; if the signer is not identified or lacks authority, stop and say so.

## Cover note

| Field | Value |
|---|---|
| Document type | <management assertion, penetration test attestation letter, control self-attestation, bridge letter or questionnaire responses> |
| Intended recipient | <recipient> |
| Purpose | <what the recipient will use it for, and who may rely on it> |
| Draft status | Draft, version <n>, <date> |
| Reviewer | <name and role> |
| Signer | <name and role; authority to sign this type of document confirmed by <whom, when>> |

## Scope statement

- Legal entity: <entity>
- System or service: <system>
- Environments, locations, accounts or tenants: <list>
- Explicit exclusions: <list>

## Period

<Start and end dates with time zone, or the as-of date for a point-in-time statement.>

## Basis

<The framework, criteria, standard or contract clause the statement is made against, with the version confirmed on the issuer's site and the date checked.>

## Method

<What was done: examination of documents, configuration reads, testing under authorization, sampling of records; by whom.>

## Statements

Each statement is specific, in the past tense for what was done and seen, and traceable to the evidence index. A statement with no row in the index is removed or moved to limitations.

| Ref | Statement |
|---|---|
| S-1 | <for example: "Testing of the scope listed above between the stated dates identified the findings summarized in the exceptions section."> |
| S-2 | <for example: "Of the controls examined, the conclusions in the attached table were reached; controls not examined are listed under limitations."> |

## Exceptions

<Known deviations, open findings, controls not operating for part of the period, items not examined. Exceptions sit here, in the document, near the statements they qualify.>

## Limitations

<What the document does not cover and should not be relied on for. It reflects the stated scope and period only. It is not a certification and gives no assurance beyond the scope and dates stated. A provider's attestation is not described as covering the organization's own controls.>

## Evidence index

| statement_ref | evidence_file | manifest | what_it_shows | period_covered | evidence_level | collected_by | collected_utc |
|---|---|---|---|---|---|---|---|
| <S-1> | <path as listed in the manifest> | <manifest file name and its SHA-256> | <one sentence> | <dates> | <stated to observed-over-time> | <collector> | <UTC time> |

## Signature block

```
Signed: ______________________________

Name:   ______________________________
Role:   ______________________________
For:    <organization>
Date:   ______________
```

The printed name, role and date are filled in by the signer, and the signature line stays empty in every draft. The pack names the intended signer in the cover note only. It never types a name in this block, adds an image, applies a digital signature or records the document as signed.

## Review record

| Reviewer | Date | What changed |
|---|---|---|
| <name and role> | <date> | <change> |

## Review before handing to the signer

- [ ] Scope, period and basis are exact and match the underlying report or evidence.
- [ ] Every statement has evidence at a level that supports it.
- [ ] Every known exception and open finding is present.
- [ ] The wording states what was examined, when and by what method; it does not say the organization is compliant, certified or secure, or that it passed, and it uses no unbounded "all", "always", "never" or "fully".
- [ ] No secret, personal data or internal hostname that the recipient does not need.
- [ ] The manifest verifies for the indexed evidence.
- [ ] The signature block is empty and the draft marking is present.
- [ ] The signer's authority to sign this type of document was confirmed by the organization.
- [ ] Sending is left to the signer or their delegate.
