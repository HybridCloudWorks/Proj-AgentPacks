# Report set and quality checks

## The report set

One body of findings, several views. Each part is written for its reader and can be handed over on its own. Every part carries the engagement id, version, date, classification and distribution list.

### 1. Executive summary

Reader: sponsor, CISO, system owner. One to two pages, no jargon.

- What was assessed, why, when, and under whose authorization.
- The overall picture in three to five sentences: what an attacker or auditor would conclude.
- Counts by severity, taken from the register.
- The few findings or themes that matter most, each as business impact, not as technique.
- What works well, where evidence supports it.
- The decisions needed from the reader: resources, risk acceptances, deadlines.
- Limits: what was not assessed and why this is a point-in-time view.

Never write "secure", "compliant", "certified" or "passed". Write what was tested and what was found.

### 2. Scope and method

Reader: reviewer, auditor, the next assessor.

- Targets and explicit exclusions, copied from ENGAGEMENT-SCOPE.
- Window, time zone, source addresses and identities used.
- Authorization reference and provider policy check, with dates.
- Method: standards followed with their versions, test types, tools by class, knowledge level.
- Evidence levels used and what each means.
- Severity method, and the SLA table that sets due dates with its source.
- Constraints met during the work: access not granted, time lost, systems unavailable.
- Deviations from the plan and stop events.

### 3. Findings

Reader: engineers who fix, reviewers who re-rate.

- Ordered by severity, then by owner.
- Each in the full finding format, with reproduction method, evidence reference and recommendation.
- Chains presented as their own findings with links to the components.
- Observations and positive results in a separate list.

### 4. Control and risk view

Reader: GRC, risk owner, auditor.

- Findings mapped to controls: framework, version, control id, and the conclusion each finding supports (`Satisfied`, `Other Than Satisfied`, `Not Assessed`, `Not Applicable` with reason), with evidence level. Conclusions are for a human to accept; they are not a certification.
- Themes: root causes that recur across findings (missing guardrail, ownership gap, pipeline weakness).
- Risks raised or changed, with a reference to the RISK-REGISTER entry and the proposed treatment.
- Existing risk acceptances that the findings touch, and whether they have expired.

### 5. Remediation plan

Reader: owners and their managers.

- One section per owner: finding ids, required end state, acceptance test, due date and its SLA source.
- Sequencing: fixes that break attack chains first, shared-cause fixes before instance fixes, quick configuration changes separated from work that needs design.
- Interim mitigations where the fix will take time, each with a verification step.
- Retest plan: which findings need an active retest and what authorization that needs.

### 6. Appendices

- Coverage statement: what was tested with no finding, what was not tested and why.
- Evidence index, referring to the EVIDENCE-MANIFEST by item id and hash.
- Test plan and execution log references for a penetration test.
- Tool list with versions and the dates of rule or signature sets.
- Glossary, and the definitions of severity and evidence levels.
- Change history of the report.

## Quality checks before release

Run every check. Record the result of each in the completion report as passed, failed or unverified. A check that was not run is unverified.

### Evidence and accuracy

- [ ] Every statement of fact traces to a finding or an evidence item.
- [ ] Every finding and every control conclusion names its evidence level, and the level matches how the evidence was obtained.
- [ ] No lower-level evidence is used for a higher claim: a policy document is not used to show that a control operates.
- [ ] Dates, counts and identifiers in the text match the register and the evidence.
- [ ] `findings_register.py validate` exits 0 on the final register.
- [ ] Summary counts equal `findings_register.py summary` output.

### Completeness

- [ ] Scope, exclusions, window and authorization are stated.
- [ ] Negative results are stated: areas tested where nothing was found.
- [ ] Untested areas are stated with reasons.
- [ ] Limitations and assumptions are stated.
- [ ] Every finding has an owner, a recommendation with an end state, and a due date or a reason for none.
- [ ] Standards and frameworks are cited with their versions, re-checked against the issuing body at the time of writing.

### Sensitive content

- [ ] No secret, credential, token, key or session value anywhere, including screenshots, logs and appendices.
- [ ] No unredacted personal or regulated data. Samples follow the data-handling rules in ENGAGEMENT-SCOPE.
- [ ] Screenshots and command output were read for incidental secrets, not only the prose.
- [ ] No exploit code or payload strings. Method and proof only.
- [ ] Real third-party names appear only where needed and permitted.
- [ ] Classification marking and distribution list are present and match the audience.

### Wording

- [ ] No statement that the organization is compliant, certified, secure or has passed an audit.
- [ ] Severity words are used only in their defined sense.
- [ ] Each recommendation is specific enough to act on and to verify.
- [ ] The executive summary can be read alone and does not contradict the detail.
- [ ] Uncertain statements are marked as inference, not as observation.

### Review

- [ ] A second person, or the security-control-reviewer specialist where the pack is installed, reviewed a sample of findings for evidence and severity. If nobody did, the report says the review was not independent.
- [ ] Owners had the chance to check factual accuracy of their findings. Their disagreement is recorded, not silently applied.

## Handling the report

- Store it in the approved workspace or the location the rules of engagement name.
- Sending it to anyone is a Level 2 action that the human approves, with the recipient list.
- Record the report file's hash in the EVIDENCE-MANIFEST.
- Follow the retention and destruction date agreed in the scope.
