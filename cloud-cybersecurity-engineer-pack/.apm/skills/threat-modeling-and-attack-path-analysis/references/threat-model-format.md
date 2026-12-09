# Threat model format, mapping rules and handoffs

## Threat model document outline

1. Title, system, version, date, owner, review trigger.
2. Scope: in, out, and the reason for each exclusion.
3. Assets and security objectives.
4. Assumptions, each with who confirmed it.
5. Data-flow diagram with element ids and trust boundaries.
6. Threat register.
7. Abuse cases.
8. Attack trees and attack paths, with choke points.
9. Mitigation trace.
10. Gaps, findings raised and risks handed over.
11. Knowledge base versions used (ATT&CK, ATLAS) and the date they were read.

## Threat register fields

| Field | Content |
|---|---|
| `id` | `T-nnn` |
| `element` | Diagram element id, or path id |
| `stride` | One category, or `abuse-case` |
| `statement` | Actor, action, element, means, consequence |
| `weakness` | CWE id or a plain description of the weakness class |
| `attack_pattern` | CAPEC id when one fits |
| `attack_technique` | ATT&CK technique id and name, or ATLAS technique id and name |
| `likelihood`, `impact` | On the organization's risk scales, or the five-point scale (Very Low to Very High) of security-risk-assessment-and-treatment, or left for the risk assessment |
| `existing_controls` | With evidence level |
| `response` | mitigate, accept, transfer or avoid |
| `mitigation` | The control to add or strengthen |
| `verifying_test` | How the mitigation will be shown to work |
| `detection` | The signal that would show an attempt |
| `owner` | Role accountable |
| `status` | Local tracking status of the threat in this model: open, mitigated, accepted, retired. "Accepted" here only records that a risk decision exists; the decision itself, with approver and expiry, lives in the RISK-REGISTER |

## Mapping to MITRE ATT&CK

- Use the Enterprise matrix. For cloud systems start from the Cloud matrices, which group techniques by
  platform: IaaS, SaaS, Identity Provider and Office Suite (as published when checked on 2026-12-09, v20.1).
  Add the Containers, Linux, Windows and Network Devices platforms when the system includes them.
- Map the behavior, not the tool or the vulnerability. A technique describes what the adversary does.
- Choose a sub-technique only when the evidence supports that specific behavior; otherwise use the parent.
- One threat can map to several techniques across tactics. Keep each mapping on its own row.
- Record the tactic alongside the technique. Tactic names and groupings have changed between releases, so
  read them from the current matrix instead of memory, and record the release (for example "ATT&CK v20.1").
- When a release retires or renames a technique, update the mapping and note the change in the model history.
- Use the mitigations and detection guidance on each technique page as prompts, not as a control list to copy.
- Leave a threat unmapped when nothing fits, and say so. Business logic abuse often has no technique.

## Mapping to MITRE ATLAS

- Use ATLAS (Adversarial Threat Landscape for AI Systems) for threats to models, training and retrieval data,
  prompts, agent tools and the AI supply chain.
- ATLAS ids start with `AML.`. Read the current matrix at <https://atlas.mitre.org/> and record the data
  version; the knowledge base is updated several times a year.
- Map conventional infrastructure threats around the AI component (the hosting account, the pipeline, the
  storage) to ATT&CK, and the AI-specific behavior to ATLAS. A single path often uses both.
- Cross-reference the OWASP Top 10 for LLM applications category where the organization reports against it,
  after confirming its current edition.

## Mitigation trace

One row per threat and mitigation pair. This is the table reviewers and auditors use.

| Column | Content |
|---|---|
| Threat id | From the register |
| Control | The preventive, detective or responsive control |
| Control type | Preventive, detective or responsive |
| Control reference | Framework control id when the organization maps to one |
| Implementation | Where the control lives (policy, IaC module, service setting, code) |
| Evidence and level | What shows it exists, with one of: `stated`, `documented`, `static`, `configuration`, `tested`, `observed-over-time` |
| Verifying test | The test case id that would exercise it |
| Detection | The detection id or requirement that would show an attempt |
| Owner | Role accountable |
| Status | Planned, in place, verified |

Rules:

- "In place" needs at least `static` or `configuration` evidence. "Verified" needs `tested` evidence.
- A threat rated High or Very High (on the risk scale of security-risk-assessment-and-treatment, or the organization's own named scale) with only a detective control is a gap unless the owner accepts it.
- A control listed against many threats is a single point of failure for all of them: note it.

## Handoff: candidate test cases

Hand these to the penetration test plan. They are proposals; nothing runs until rules of engagement cover it.

| Column | Content |
|---|---|
| Test case id | `TC-nnn` |
| Threat or path id | What it tests |
| Hypothesis | The assumption being checked, for example "a tenant cannot read another tenant's objects" |
| Target | Element or node, to be matched against the rules of engagement |
| Technique class | The exact token from the technique class vocabulary of security-engagement-scoping-and-authorization (for example `api-testing` or `privilege-escalation`), which is the `roe_technique` of the test plan and must be in the rules of engagement's `permitted_techniques` |
| Public reference | WSTG test id, ATT&CK technique id or CWE id |
| Expected safe result | What a working control looks like |
| Stop condition | When to halt the test |
| Evidence to capture | What proves the result, with data minimization rule |

## Handoff: detection requirements

| Column | Content |
|---|---|
| Requirement id | `DR-nnn` |
| Threat or path id | What it should reveal |
| Technique | ATT&CK or ATLAS id and name, with version |
| Behavior to detect | Plain description of the observable action |
| Log source | The source that records it, and whether it is collected today |
| Expected signal | Fields or event types that indicate the behavior |
| Priority | From asset value and path count |
| Response link | The response step or playbook that the alert should trigger |

## Keeping the model current

Review the model when any of these occurs:

- a new entry point, identity, data store, integration or AI component;
- a change to a trust boundary, federation or network link;
- a finding, test result or incident that contradicts an assumption;
- a new ATT&CK or ATLAS release that changes a mapped technique;
- the review date set by the owner.

Record each review: date, who took part, what changed, which threats were added, retired or re-rated.
