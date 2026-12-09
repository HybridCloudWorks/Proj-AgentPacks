# Risk analysis, business associates and enforcement patterns

## Who is regulated: facts to gather, not a decision to make

Whether an organization is a covered entity, a business associate, a subcontractor business associate or a hybrid entity is a legal determination. Gather the facts and give them to counsel:

- Does it provide health care, operate a health plan or act as a clearinghouse, and does it conduct the standard electronic transactions?
- Does it create, receive, maintain or transmit protected health information on behalf of a covered entity or another business associate?
- Does it only ever handle data that has been de-identified under the Privacy Rule's methods, and who verified that?
- Which legal entities and business units are involved?

Record the determination, who made it and when. Until then, write "assumed business associate (open legal question)" or similar in every deliverable.

## What a defensible risk analysis contains

The risk analysis under 164.308(a)(1)(ii)(A) is the foundation of the rule and the item regulators ask for first. HHS guidance and NIST SP 800-66 Rev. 2 describe its elements. Review an existing analysis against this list:

| Element | What good looks like | Common weakness |
|---|---|---|
| Scope | Every system, location and medium that creates, receives, maintains or transmits ePHI, including cloud services, backups, endpoints, removable media and vendors. | Covers only the main clinical or product system; ignores cloud accounts added later. |
| Data collection | An ePHI inventory and data flows backed by discovery, not only interviews. | No inventory; flows drawn from memory. |
| Threats and vulnerabilities | Reasonably anticipated threats (human, technical, environmental) paired with specific vulnerabilities per system. | A generic checklist with no link to real systems. |
| Current measures | The safeguards in place and whether they are configured and used. | Lists policies without checking operation. |
| Likelihood and impact | A stated method, applied per threat and vulnerability pair. | Scores with no criteria. |
| Risk level | A level per risk, with the reasoning. | A single overall rating. |
| Documentation | Written, dated, with author and approver. | A spreadsheet with no date or owner. |
| Review and update | Updated on a schedule and when systems, operations or threats change. | Done once, years ago. |

A gap assessment against the rule's standards is not a risk analysis, and neither is a vulnerability scan or a penetration test, although each can feed one. The risk management plan (164.308(a)(1)(ii)(B)) then shows which risks are reduced, by what measure, by whom and by when, and which are accepted and by whom.

Hand scoring and treatment to security-risk-assessment-and-treatment and keep the result in the RISK-REGISTER.

## Business associate agreements

Check for each vendor in the ePHI data flow:

- an executed agreement exists and is current;
- the security terms required by 164.314(a) are present (counsel reviews the wording);
- incident and breach reporting duties and time limits are stated, and the internal incident process can meet them;
- subcontractors that handle ePHI are bound by the same terms;
- return or destruction of ePHI at termination is addressed and technically possible.

### Cloud providers

- HHS cloud computing guidance treats a cloud service provider that creates, receives, maintains or transmits ePHI for a regulated entity as a business associate, including when it stores only encrypted ePHI and holds no key. Read the current guidance on hhs.gov before relying on this summary.
- AWS, Microsoft and Google each offer business associate terms and publish which services those terms cover. The lists change. Confirm on the provider's own HIPAA documentation at use time:
  - which account, tenant or organization the agreement was accepted for, and how acceptance is evidenced;
  - that every service in the ePHI data flow is on the covered list today, including newer managed, analytics and AI services;
  - any configuration conditions the provider attaches to covered use.
- The agreement and the provider's attestation reports cover the provider's side. Configuration of the service, identity, encryption choices, logging and backup remain the customer's responsibility.
- A provider signing an agreement does not make the customer's workload meet the rule.

## Common findings from enforcement

HHS publishes resolution agreements and civil money penalties. Read recent ones on hhs.gov for current emphasis. Themes that recur across years:

- no risk analysis, or one that is not accurate and thorough across the whole organization;
- no risk management plan, or identified risks left untreated for long periods;
- no regular review of information system activity, so intrusions and insider access go unnoticed;
- missing business associate agreements;
- access not removed at termination, shared or generic accounts, and excessive access;
- unencrypted portable devices and media, and internet-exposed servers or storage holding ePHI;
- weak or untested contingency plans, shown by ransomware events;
- late or missing breach notification.

Use these as a priority order for a first assessment, not as a substitute for mapping every standard.

## ePHI inventory and data flow checklist

- Primary application databases and object stores.
- Replicas, backups, snapshots, exports and archive tiers.
- Queues, caches, search indexes and data warehouses that receive copies.
- Logs, traces, crash dumps and monitoring payloads that may capture ePHI.
- File shares, email, messaging and collaboration tools.
- Endpoints and mobile devices of workforce members and contractors.
- Integration partners, interfaces and health information exchanges.
- Support, analytics, AI and machine learning services that receive records, documents or prompts.
- Development and test environments.

For each: owner, location and region, classification, encryption state, who can access it, logging state, backup state, vendor and agreement, retention and disposal.
