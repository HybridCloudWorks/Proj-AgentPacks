# Contract security terms, integrations, vendor incidents and offboarding

This file lists what to look for. It is not contract language and not legal advice. Report each term as `present`, `weak` or `missing`, with the clause reference, for counsel and the business owner to act on.

## Contract security term review

| Term | What a sound clause covers | Common weakness |
|---|---|---|
| Security incident notification | A defined trigger (suspected or confirmed incident affecting the organization's data or service), a fixed time limit from the vendor's awareness, the content of the notice, a named contact route, and updates until closure | "Without undue delay" with no limit; notice only for confirmed breaches of personal data; notice sent to a generic mailbox |
| Timing fit | The vendor's limit leaves the organization enough time to meet its own deadlines | The vendor's limit is longer than the organization's shortest regulatory clock; take the clocks from security-regulatory-obligations |
| Cooperation in incidents | Access to relevant logs and facts, preservation of evidence, support for the organization's investigation and notifications | Cooperation "as commercially reasonable", at extra cost, or limited to a summary |
| Audit and assessment rights | Right to receive current independent audit reports, to ask follow-up questions, and for higher tiers to assess or audit on notice | Rights satisfied only by a marketing summary; no right after an incident |
| Security requirements | Commitment to a named standard or a security schedule, and to maintain the attestations shown at signing | A general promise of "industry standard" security |
| Data location and transfer | Where data is stored and from where it may be accessed, and notice before a change | Silent on support access from other countries |
| Data use limits | Use only to provide the service; no secondary use, including for training models, without agreement | Broad rights to use "service data" or "derived data" |
| Subprocessors | A current list, advance notice of changes, a right to object, and flow-down of equivalent terms | A link to a web page that may change without notice |
| Data return and deletion | Export in a usable format on request and at exit, deletion within a stated time including backups on their normal cycle, and written confirmation | No time limit; no confirmation; silence on backups |
| Encryption and key custody | Encryption in transit and at rest, and who controls the keys | Not stated |
| Access by vendor staff | Least privilege, authentication strength, logging, and screening of personnel with access | Not stated |
| Vulnerability and change management | Time limits for fixing serious vulnerabilities; notice of material changes to the service | Not stated |
| Business continuity | Recovery objectives, tested plans, and notice of invoking them | Objectives stated only as targets with no remedy |
| Termination for security cause | Right to terminate or suspend after a serious or unremedied security failure | Only general material-breach terms |
| Liability and insurance | Noted for counsel; outside the security review | |

For personal data, a data processing agreement carries several of these terms by law in some jurisdictions. Identify which regime applies through security-regulatory-obligations instead of assuming.

## Integration and delegated-access review

Inventory every way a third party can act inside the organization's systems.

| Access type | What to record | Finding conditions |
|---|---|---|
| OAuth grant or application consent | Application, publisher and whether verified, scopes or permissions, user or administrator consent, who consented, date, last activity | Tenant-wide consent to read mail, files or directory with no business owner; scopes wider than the function needs; consent by a user to a high-impact scope; no activity for 90 days |
| API key or token issued to a vendor | Purpose, privileges, creation date, expiry, last used, where the vendor stores it, source address restriction | No expiry; shared across environments; privileges beyond the integration's need; never rotated |
| Cross-account or cross-tenant role, service account or federation trust | Trusted party, conditions on assumption, privileges | Trust without a condition that binds it to this organization's relationship; administrative privileges |
| Marketplace or app store application | Publisher, installed scope, permissions requested, update channel | Installed by an individual with broad permissions; publisher unknown |
| Network path | Private connectivity, VPN, allow-listed addresses | Broad network reach where one service endpoint is needed |
| Vendor support access | How it is requested, approved, time-limited and logged | Standing access; no log available to the organization |

Reviewed read-only listing approaches: the identity provider's enterprise application and consent listings, the cloud provider's role and trust policy listings, and each SaaS platform's connected-application page. Look up current commands in the provider's documentation at use time. Revoking or changing any of these is Level 2 and belongs to the system owner.

## Continuous monitoring

| Signal | Source | Action |
|---|---|---|
| Attestation expiry or new report | Evidence dates in the inventory | Request the new document through the business owner |
| Vendor security advisories and status notices | Vendor notification channel named in the contract | Assess relevance; open a reassessment if a trigger is met |
| Subprocessor change notices | Vendor notices | Review the new party; exercise the objection right if needed |
| Public breach reports | News and regulator publications | Ask the vendor for facts through the agreed route; do not rely on press detail |
| External posture signals | A rating or attack-surface service the organization already uses | Treat as a prompt for questions, not as proof; such scores observe only what is public |
| Integration activity | The organization's own logs of the vendor's grants and keys | Investigate use outside the expected pattern |

## Vendor incident checklist

1. Record the notice: who, when, what the vendor states as fact and what as assumption.
2. From the inventory: the data the vendor holds, the access it has, and the integrations and credentials shared with it.
3. Ask, through the business owner or counsel: what systems and data were affected, the time window, whether the organization's data or credentials were accessed, what the vendor has contained, and when the next update will come.
4. Decide on protective steps for the organization's side: rotate shared credentials and keys, suspend integrations, restrict network paths, increase monitoring of the vendor's access. Each is Level 2 for the system owner to approve.
5. Review the organization's own logs for the vendor's identities and integrations across the stated window.
6. Hand the facts to security-regulatory-obligations to determine whether the organization's own notification duties are triggered, and open an INCIDENT-RECORD if the organization's data or systems are affected.
7. After closure: reassess the vendor, record lessons, and check the contract terms performed as written.

## Offboarding checklist

| Step | Evidence to keep |
|---|---|
| Confirm the end date and the data export needed before it | Export record with hash |
| Remove the vendor's identities, federation and support access in the organization's systems | Before and after listings |
| Revoke OAuth grants, API keys, tokens, cross-account roles and service accounts used by the vendor | Revocation records; a later listing showing none remain |
| Remove network paths, allow-list entries and DNS records pointing at the vendor | Change records; check for dangling DNS entries that could be taken over |
| Rotate any secret the vendor could have read | Rotation records |
| Obtain return or deletion of data, including the vendor's subprocessors, with the treatment of backups stated | Written confirmation from the vendor, dated and signed by a responsible person |
| Remove the organization's users from the vendor's platform and close administrative accounts | Confirmation from the platform |
| Update the inventory, CONTROL-MAP and data flow records | Updated records |
| Retain the due diligence file and contract for the period policy requires | Location in the evidence store |

A deletion confirmation is `stated` evidence. Say so, and note any contractual right to verify.
