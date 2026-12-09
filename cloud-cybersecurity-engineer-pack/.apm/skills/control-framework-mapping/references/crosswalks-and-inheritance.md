# Crosswalks, inheritance, tailoring and gap analysis

## Crosswalks

A crosswalk is a table of relationships between statements in two documents. It saves reading time. It does not transfer a conclusion from one framework to another.

### Where to get one

Use sources in this order, and record the source, its version and the date for every crosswalk used:

1. A mapping published by the issuer of one of the two documents: NIST informative references for CSF 2.0, the NIST mapping between SP 800-53 Rev. 5 and ISO/IEC 27001:2022, the CIS Controls mappings, the mappings shipped inside the CSA CCM package, and mappings a regulator or standards council publishes for its own rule.
2. The NIST National Online Informative References (OLIR) catalog at https://csrc.nist.gov/projects/olir, which holds mappings submitted in a standard format and states the relationship type for each pair.
3. A mapping from a vendor, a tool or a previous audit. Treat it as a lead to verify, never as authority.

Never write a crosswalk from memory and present it as official.

### How to read one

- Relationship, not equivalence. NIST's own guidance on its mappings says not to assume equivalency from a relationship table, because mappings are not always one to one and the analysis can be subjective. OLIR-style mappings label a pair as a subset, a superset, an intersection, equal, or not related; only "equal" means the two say the same thing.
- Direction matters. "A supports B" does not mean "B supports A". A broad outcome can map to many narrow controls, and meeting one of them does not meet the outcome.
- Scope and assessment rules differ. One framework may want design evidence at a point in time, another operation over a period, another a named test method.
- Version drift. A mapping built for an earlier edition can point at a control that was merged, split or renumbered.

### Using one in the map

1. Start from the organization's control, not from the crosswalk.
2. Use the crosswalk to find candidate references in the second framework.
3. Read each candidate requirement in the licensed or official text and decide whether the control and its evidence answer it fully, partly or not at all.
4. Record full matches as framework references. For a partial match, either add what is missing to the control or record the remainder as a gap.
5. Note the crosswalk source in the map so the next reviewer can repeat the step.

## Inheritance under shared responsibility

A cloud customer inherits some controls from the provider, shares others and fully owns the rest. The split changes with the service model and with each service.

### Classify each control

| Class | Meaning | Evidence |
|---|---|---|
| `inherited` | The provider performs it entirely, for example physical security of a data centre. | The provider's independent report or certificate, in scope and current. |
| `shared` | The provider supplies a capability and the customer must configure or operate it, for example encryption, logging, patching of managed services. | The provider's report for its part, and the customer's own evidence for its part. |
| `customer` | The customer performs it entirely, for example access reviews of its own users. | The customer's own evidence. |

### Citing a provider attestation

For each report or certificate relied on, record:

- the document type (for example a SOC 2 Type 2 report, an ISO/IEC 27001 certificate, a PCI DSS attestation of compliance, a FedRAMP authorization package, a CSA STAR entry);
- who issued it and for what period or validity dates;
- the services and regions in its scope, checked against the services and regions actually used;
- any qualification, exception or carve-out that touches a control relied on;
- the customer-side controls the report says the customer must operate (in a SOC report, the complementary user entity controls), each added to the control map as a customer control;
- for a report whose period ended some time ago, the bridge letter that covers the gap, and the limit of what a bridge letter shows: it is management's statement, so `stated` evidence.

Rules:

- A provider's report proves the provider's controls for the services in scope. It proves nothing about how the customer configured those services.
- Provider reports are usually confidential and released under a non-disclosure agreement through the provider's compliance portal. Reference them by title, issuer and period. Do not copy their content into the map or into a report for a third party.
- A service outside the report's scope gives no inherited coverage, even when the same provider runs it.
- The provider's shared responsibility matrix or customer responsibility summary is `documented` evidence of the split, not evidence that either side operates its part.

## Scoping and tailoring

- Scope statement: boundary, data types, locations, people, third parties, interfaces, and explicit exclusions with reasons.
- Baseline selection: the baseline the obligation mandates, or the set chosen by risk treatment.
- Tailoring actions, each with a rationale and an approver:
  - assign organization-defined parameters;
  - mark a control Not Applicable when the technology, data or activity it addresses does not exist in scope;
  - add controls that the risk assessment calls for beyond the baseline;
  - record a compensating control where a baseline control cannot be implemented as written, with the reason, what it protects instead, and who accepted it;
  - record common controls provided by another team or the provider.
- "Not Applicable" is a scope fact, not a convenience. "We chose not to" is a risk acceptance and belongs in the RISK-REGISTER with an owner and an expiry.

## Gap analysis and remediation plan

For each control that is `Other Than Satisfied` or `Not Assessed`:

| Column | Content |
|---|---|
| Control and framework references | From the map. |
| Obligation at risk | Which clause or requirement is not met and its next deadline. |
| Gap type | Design gap (no control), implementation gap (not deployed everywhere), operating gap (not performed consistently) or evidence gap (performed but not provable). |
| Risk if left open | In plain terms, linked to the RISK-REGISTER entry when one exists. |
| Remediation | The required end state and an acceptance test, not just an activity. |
| Owner and due date | A named role and a date. |
| Interim measure | What reduces the risk until the fix lands. |

Order the plan by risk, then by the nearest audit or regulatory date, then by effort. Evidence gaps are often the fastest to close and should not be mistaken for design gaps. Hand each remediation to its owner as a REMEDIATION-REQUEST and track it through the findings register.

## Keeping one control set for many frameworks

- Keep the control wording framework-neutral. Framework language lives in `framework_refs`.
- Collect evidence once, at the strictest frequency and level any mapped framework needs.
- When a framework publishes a new version, diff its references against the map and record which controls need rework, instead of rebuilding the map.
- When an auditor or assessor rejects a mapping, record that decision in the control's notes so the map improves each cycle.
