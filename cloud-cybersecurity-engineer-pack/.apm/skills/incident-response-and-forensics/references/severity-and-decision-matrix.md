# Severity and decision matrix

Use the organization's own severity scheme when it has one. This matrix is a default for when it does not, and a check on whether the existing scheme covers cloud cases.

## Incident severity (not finding severity)

This scale rates an incident and is recorded in the INCIDENT-RECORD as `incident_severity`. It is separate from the `severity` of a finding in the FINDINGS-REGISTER: an incident rated `Critical` here can produce findings of any severity, and the two are never copied into each other.

Rate on the worst confirmed or credibly suspected condition. Re-rate when facts change and log each change with its reason.

| `incident_severity` | Conditions (any one) | Response posture |
|---|---|---|
| Critical | Actor holds organization, tenant or root-level administrative access; confirmed theft or destruction of regulated or highly sensitive data; ransomware or extortion affecting production; safety or critical service impact; compromise of the identity provider, the build pipeline or the backup system | Incident commander, executives and counsel engaged at once; continuous response; notification assessment starts immediately |
| High | Actor holds privileged access in a production account, subscription or project; compromised credential with access to sensitive data and no proof it was unused; active compromise of an internet-facing production workload; business email compromise with a payment or data request in progress | Incident commander engaged; same-day containment decision; notification assessment starts |
| Medium | Compromise confined to a non-production environment with no path to production shown; single user account compromised and contained with no sensitive access; malware blocked after execution on one host | Handled by the response team in working hours; scope check for spread |
| Low | Attempt blocked before effect; policy violation without compromise; exposed non-sensitive resource with no access seen | Ticketed, reviewed, fed to detection tuning |
| Informational | Confirmed authorized test or false alarm | Recorded and closed; detection gaps noted |

Factors that raise `incident_severity` one level: evidence the actor still has access; logging gaps that prevent ruling out data access; privileged credentials in the blast radius; a regulated data type; a customer-facing or multi-tenant system.

## Decision authority

| Decision | Who decides | The skill provides |
|---|---|---|
| Declare an incident and set `incident_severity` | Incident commander | Facts, provisional rating, rationale |
| Contain: isolate, disable, revoke, block | Incident commander with the system owner | Options with effect, business impact, evidence impact, reversal |
| Take down or degrade a production service | System owner with business leadership | Impact estimate and alternatives |
| Rotate keys or secrets that applications depend on | System owner | Dependency list, order of rotation, verification test |
| Preserve evidence by snapshot or image | Incident commander | Preservation plan and data-handling note |
| Engage outside counsel, forensic firm, insurer, law enforcement | Executive sponsor and counsel | A reminder that the plan may require it, and the facts they will ask for |
| Notify regulators, customers, partners | Counsel and the named officer | Fact sheet for security-regulatory-obligations; no deadline stated from memory |
| Pay or refuse an extortion demand | Executives with counsel | Nothing beyond technical facts on recoverability |
| Declare recovery complete and close | Incident commander | Validation evidence and open items |

## Containment option paper

For each option write: what it does; what it stops the actor from doing; what it breaks for the business; what evidence it destroys, alters or preserves; whether the actor is likely to notice; how long it takes; how to reverse it; what must be preserved first; who approves. Offer at least one less disruptive and one more decisive option, and say which the evidence supports.

## Pattern checklist: credential or key compromise

1. Which credential, of which type (user password, session token, access key, service account key, application secret, signing key, encryption key), with which privileges?
2. First and last use that cannot be explained, with source addresses and user agents.
3. Everything that credential could read: other secrets, keys, tokens, configuration with embedded credentials. Treat those as exposed too.
4. Everything created or changed by it: new credentials, role bindings, trust or federation settings, application consents, compute, network rules.
5. Sessions and tokens already issued from it. Deactivating a key does not always end sessions derived from it; look up the provider's revocation mechanism for that credential type.
6. Rotation order that keeps responders and production working, with a test that the old credential now fails.
7. For an encryption or signing key: what was protected or signed with it, whether re-encryption or re-signing is needed, and the consequences of disabling the key. Hand the analysis to data-protection-and-cryptography. Key destruction is irreversible and is never a containment step.

## Pattern checklist: ransomware and data extortion

1. Is encryption still in progress? Which systems, and is there a shared path (credential, management tool, hypervisor, storage) that explains the spread?
2. Was data taken before encryption? Look for staging and large transfers; absence of logs is not absence of theft.
3. Backups: are they reachable by the compromised identities, are immutable or offline copies intact, when was the last successful restore test, and what is the newest restore point that predates the intrusion?
4. Preserve a sample of affected systems (image and memory where possible) and the ransom note as evidence before rebuilding.
5. Identify and close the entry point before restoring, or the restored systems will be taken again.
6. Restore into a clean environment, in the order of business priority, and scan restored data for the actor's persistence.
7. Payment: give no advice for or against. The decision belongs to executives with counsel, who will consider sanctions law, insurance terms and law enforcement guidance. Recommend engaging counsel and law enforcement early. Never contact the actor.
8. Check for publicly available decryption help only through law enforcement or channels the commander approves.

## Pattern checklist: business email compromise

1. How the mailbox was accessed: stolen password, token theft through a phishing proxy, malicious application consent, legacy protocol.
2. Mailbox changes: forwarding and inbox rules, delegates, added authentication methods, registered devices, application consents.
3. What was read or sent: scope of mail accessed, internal and external messages sent by the actor, any payment or bank-detail change requests.
4. Spread: other accounts that received the actor's messages, shared mailboxes, file stores accessed with the same session.
5. Financial exposure: any payment made or pending. Time matters for recall; the organization's finance team and bank act on this, not the agent.
6. Containment options: revoke sessions, reset credentials and authentication methods, remove rules and consents, block the sender infrastructure. Record each mailbox rule before removing it.

## Pattern checklist: cloud account takeover

1. Which principal, at what scope (organization, management group, account, subscription, project).
2. Persistence: new users, keys, roles, trust policies, federation providers, application registrations, service account keys, access tokens with long life.
3. Defense impairment: logging stopped or narrowed, detection services disabled, alerts rerouted, retention shortened.
4. Resource abuse: compute created in unusual regions, quota increases, new billing or marketplace activity.
5. Data: snapshots, images or exports shared outside the organization; storage policies changed; secrets read.
6. Lateral paths: cross-account or cross-tenant roles the principal could assume, pipelines it could modify, identity provider administration.
7. Containment options ordered so responders keep access: use the break-glass path, restrict the compromised principal, revoke its sessions, remove persistence, then rotate.
