# Security operations calendar

A starting calendar for a cloud security function. The frequencies here are common practice, not requirements. For each task, look up what the frameworks in force actually require through control-framework-mapping, take the strictest, and record the source and date. Owners are roles; assign each to a named person with a backup.

Columns: task, owner role, input, output evidence, metric, method skill.

## Daily

| Task | Owner | Input | Output evidence | Metric | Method |
|---|---|---|---|---|---|
| Alert queue triage and escalations | SOC analyst on shift | Alert queue, runbooks | Triage record per alert with disposition and time; escalation tickets | Time to triage; alerts open past target | security-monitoring-and-detection-engineering |
| Critical vulnerability and KEV watch | Vulnerability lead | New entries in the CISA KEV catalog, vendor advisories, scanner feed, asset inventory | Dated note of new entries checked against inventory; tickets for affected assets | Time from catalog entry to exposure decision | vulnerability-management-operations |
| Backup job health | Platform operations with security review | Backup platform job status | Daily status export; ticket for each failure | Failed jobs unresolved after one day | data-protection-and-cryptography |
| Logging health | Detection engineer | Source heartbeat monitor, ingestion volume by source | Health check record; ticket for each silent source | Silent sources; hours of lost coverage | security-monitoring-and-detection-engineering |
| Security change review queue | Security engineer on duty | Change requests flagged for review | Review decision per change with conditions | Changes reviewed within target; emergency changes pending retrospective review | this skill |

## Weekly

| Task | Owner | Input | Output evidence | Metric | Method |
|---|---|---|---|---|---|
| Exposure and public-resource review | Cloud security engineer | Posture tool or read-only listing of public endpoints, storage, snapshots, images and open management ports | Dated listing, comparison with last week, decision per new item | New unapproved exposures; age of open exposures | network-security-assessment and the posture assessment skill for the provider |
| Privileged activity review | Identity security lead | Privileged role activations, break-glass use, root or global administrator sign-ins, policy and role changes | Review record: each event matched to a change or ticket, or escalated | Unexplained privileged events; break-glass uses without a ticket | identity-and-privileged-access-security |
| Exception and expiring-risk review | Risk owner or GRC analyst | Exception register, RISK-REGISTER | List of items expiring within 30 days and already expired, with decisions | Expired exceptions still in place | security-risk-assessment-and-treatment |
| Vulnerability SLA check | Vulnerability lead | Open findings by severity and age | Aging report; escalations for items past SLA | Share of findings within SLA, by severity | vulnerability-management-operations |

## Monthly

| Task | Owner | Input | Output evidence | Metric | Method |
|---|---|---|---|---|---|
| Patch and SLA reporting | Vulnerability lead | Scanner results, patch deployment records, exception list | Monthly report with coverage, aging and exceptions | Scan coverage of inventory; median time to remediate by severity | vulnerability-management-operations |
| Access review sampling | Identity security lead | Joiner, mover and leaver records; a sample of accounts and entitlements | Sample selection method, tested items, exceptions, corrections raised | Leaver accounts active after the policy limit; sample exception rate | identity-and-privileged-access-security |
| Key, secret and certificate expiry review | Platform security engineer | Key and certificate inventory with expiry and rotation dates; secret age report | List of items expiring in the next 60 days and items past rotation policy; tickets raised | Expired certificates in production; keys past rotation age | data-protection-and-cryptography |
| Detection tuning | Detection engineer | Alert quality metrics, rule change log | Tuning record: rules changed, exclusions added or removed with reason, rules retired | Precision by rule; exclusions past review date | security-monitoring-and-detection-engineering |
| Metrics pack for leadership | Security manager | Evidence register, source reports | Metrics summary with trend and commentary | See the metric set in `evidence-register.md` | this skill |
| Image age and endpoint agent health | Platform security engineer | Image registry or gallery with publication dates; instance launch dates; endpoint agent console export | Newest approved image date, oldest running instance per fleet segment, hosts with a missing, non-enforcing or silent agent; tickets raised | Instances older than the rebuild policy; hosts without a healthy agent | host-and-workload-hardening |
| Finding and remediation follow-up | Security manager | FINDINGS-REGISTER, open REMEDIATION-REQUEST items | Status report; overdue items escalated to owners | Overdue High and Critical findings | security-findings-and-reporting |

## Quarterly

| Task | Owner | Input | Output evidence | Metric | Method |
|---|---|---|---|---|---|
| User access review, at the frequency the access review plan and the governing framework set (quarterly is only this calendar's default) | System and data owners, coordinated by identity security | Full entitlement export per system in scope, with privileged and service accounts marked | Signed review per owner, removals requested and completed, population reconciliation | Reviews completed on time; removals completed within policy | identity-and-privileged-access-security |
| Firewall and security rule review | Network security engineer | Rule export for firewalls, security groups and equivalents; rule justifications | Review record: rules without owner or justification, overly broad rules, unused rules, changes raised | Rules without justification; rules open to any source | network-security-assessment |
| Restore test | Platform operations with security witness | Backup catalog; selected systems and data sets | Test record: what was restored, from which point, time taken, integrity check, problems | Restore success; time to restore against target | data-protection-and-cryptography (restore test method in its data protection checklist) |
| Tabletop exercise | Incident commander | Incident response plan, a scenario tied to the threat model | Attendance by role, scenario, decisions, gaps, actions | Actions closed from the previous exercise | incident-response-and-forensics (its tabletop exercise method) |
| Break-glass account test, at the frequency the break-glass procedure sets | Identity security lead with a witness | Break-glass procedure, the sealed credential's custody record, alert rule for break-glass sign-in | Test record: who ran it, approval, time, whether sign-in worked, whether the alert fired and reached someone, credential re-sealed or rotated afterwards | Tests on schedule; alert received within target | identity-and-privileged-access-security. The sign-in itself is a Level 2 action by the named human, never by the agent |
| Vendor review | Vendor risk owner | Vendor inventory, reassessment triggers, expiring attestations | Reassessments completed, open vendor findings, new or changed integrations | Critical vendors with current evidence | third-party-and-vendor-risk |
| Vulnerability scanning where a framework sets a cadence | Vulnerability lead | Scope for internal and external scans; the framework's scan requirements | Scan reports, rescans showing fixes, attestation where the framework requires an approved vendor | Passing scans on schedule | vulnerability-management-operations and the framework skill |
| Security configuration baseline check | Cloud security engineer | Benchmark or baseline results per provider | Drift report against last quarter; findings raised | Failed high-severity checks; drift items older than one quarter | the posture assessment skill for the provider, host-and-workload-hardening, container-and-kubernetes-security |

## Annual

| Task | Owner | Input | Output evidence | Metric | Method |
|---|---|---|---|---|---|
| Risk assessment | CISO or risk owner | Asset and data inventory, threat sources, last assessment, incidents, findings | Risk assessment report, updated RISK-REGISTER, treatment decisions with owners | High risks without a treatment decision | security-risk-assessment-and-treatment |
| Penetration test | Security lead with system owners | ENGAGEMENT-SCOPE and rules of engagement, prior report | Test report, retest results, remediation tracking | High findings closed and retested within SLA | penetration-testing-methodology |
| Policy and standard review | Policy owners | Policy set, changes in obligations, incidents, audit findings | Version history with reviewer, approver and date for each document | Policies past review date | this skill, method below; control-framework-mapping supplies the obligations each policy must cover |
| Incident response plan test | Incident commander | Plan, contact list, runbooks | Test record with scope, participants, results, plan updates | Plan updated after the test | incident-response-and-forensics (its tabletop exercise method for a discussion-based test; a functional test of a containment or restore step is Level 2 and planned under the skill that owns the step) |
| Business continuity and disaster recovery test | Continuity owner with platform operations | Continuity plan, recovery objectives | Test record against recovery time and recovery point objectives | Objectives met | data-protection-and-cryptography (restore test method) for the data and platform restore; the continuity owner runs the wider business exercise, which is outside the pack |
| Security awareness training evidence | People team with security | Training completion export, role-based training list | Completion report by population, follow-up for non-completion | Completion by due date; privileged staff with role-based training | this skill, method below |
| Threat model and architecture review refresh | Security architect | Current architecture, changes in the year | Updated threat models for critical systems | Critical systems with a current threat model | threat-modeling-and-attack-path-analysis, security-architecture-and-zero-trust |
| Framework-specific annual tasks | Compliance owner | The framework's own list of periodic requirements | Per the framework | Per the framework | hipaa-security-compliance, pci-dss-compliance, soc2-and-iso27001-audit-readiness, fedramp-rmf-and-cmmc-authorization |
| Calendar review | Security manager | This calendar, obligations list, staffing | Approved calendar for the next year, retired and added tasks with reasons | Tasks without an obligation or risk | this skill |

## Event-driven tasks

These have no fixed date but belong on the calendar as triggers.

| Trigger | Task | Method |
|---|---|---|
| Significant change to a system, network boundary or scope | Targeted risk analysis, threat model update, and any test a framework requires after significant change | security-risk-assessment-and-treatment for the targeted risk analysis; threat-modeling-and-attack-path-analysis for the model; penetration-testing-methodology for a required test |
| A framework lets the organization set how often a periodic control runs | Frequency-setting (targeted) risk analysis, reviewed at the interval the framework sets | security-risk-assessment-and-treatment |
| New KEV entry affecting an inventoried asset | Out-of-cycle remediation decision | vulnerability-management-operations |
| Person with privileged access leaves or changes role | Immediate access removal check; shared secret rotation | identity-and-privileged-access-security |
| Vendor breach notice or attestation lapse | Vendor reassessment | third-party-and-vendor-risk |
| Incident closed | Post-incident review and action tracking | incident-response-and-forensics |
| New law, contract or framework version | Obligations list and calendar update | security-regulatory-obligations and control-framework-mapping |

## Method: policy and standard review

This skill owns the review record; the policy owner owns the content and the approval.

1. List the policy set: each document's title, owner, approver, version, approval date and next review date. A document missing any of these is an exception before the review starts.
2. For each document due, collect the review inputs since its last approval: changed obligations (from security-regulatory-obligations and the CONTROL-MAP), findings and audit exceptions that cite it, incidents whose review named it, approved deviations and exceptions against it, and technology changes that made a statement untrue.
3. Check each document against those inputs: does every obligation mapped to it still have a statement that covers it, does any statement describe something the organization no longer does, and does it name roles that still exist.
4. Draft the proposed changes, or the statement "reviewed, no change needed" with the inputs considered. The owner decides; the approver approves. Record both names and dates. A review with no named reviewer and approver is not evidence.
5. Check that the approved version is the one published where staff read it, and that superseded versions are withdrawn.
6. Register the run: document, version before and after, reviewer, approver, dates, inputs considered, changes made. Evidence level `documented`. The review shows the policy is current; it does not show the policy is followed.

Decision rule: a document past its review date is reported as late with the number of days, even when nothing in it needed to change.

## Method: security awareness training evidence

This skill owns the evidence pull and the review record; the people team owns the training programme. Training records are personal data: work from counts and a pseudonymous id where the export allows, keep the raw export in the evidence store, and copy no names into reports.

1. Fix the population for the period from the authoritative staff and contractor list, with start dates, leavers and role flags (privileged access, developer, finance or other role-based groups the policy names). The training platform's own user list is not the population.
2. Take the completion export for the period: person id, course, assignment date, due date, completion date.
3. Reconcile the two. Report, with the count behind each figure: completed by the due date, completed late, not completed, and people in the population who were never assigned. New joiners are measured against the on-hire deadline the policy sets.
4. Check role-based training separately for each role group, against the list of people who hold that role today.
5. Record the follow-up for each non-completion: reminder, escalation to the manager, or an approved exemption with owner and expiry.
6. Register the run with the population count, the export file hash and the reviewer. Evidence level `observed-over-time` when records span the period, `documented` for the policy and course list alone.

The frequency and the deadline for new joiners come from the governing framework and the organization's policy, looked up through control-framework-mapping. Completion shows that training was delivered. It does not show that behaviour changed; phishing simulation is social engineering testing, Level 2, and outside this method.
