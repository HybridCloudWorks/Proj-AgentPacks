# Scanner triage and dynamic test planning

## Part 1: triage of SAST, SCA and DAST results

### Order of work

1. Normalize. Load each tool's output and record tool name, version, rule set and the commit or build scanned. Results from an unknown commit are leads, not evidence.
2. Deduplicate. Merge results that share a weakness class and a sink, or a component and an advisory. Keep one record and list the others as duplicates of it. The same flaw reported by SAST and DAST is one finding with two pieces of evidence.
3. Decide each result with the questions below.
4. Record the decision and the reason next to the result, so the next scan can carry the decision forward.

### Decision questions

| Question | How to answer it | Outcome if "no" |
|---|---|---|
| Is the pattern really present? | Open the file and line or the request and response. Check that the rule matched what it claims | Dismiss as false positive, with the reason |
| Is the code reachable? | Trace from an entry point to the flagged line. Test, sample and dead code do not count unless they ship | Dismiss or downgrade as not reachable, with the trace |
| Is the input attacker-influenced? | Follow the data back to its source | Downgrade; note what would change the answer |
| Do existing controls stop it? | Look for validation, encoding, authorization or framework protection on the path | Keep as defence-in-depth observation or dismiss |
| For a component: is the vulnerable function used, and is the affected version the one resolved in the lockfile and deployed? | Check the lockfile, the build output and the import or call sites | Record as present but not exploitable, with a review date |
| What is the impact here? | Data classification, privilege needed, exposure of the entry point | Sets severity |

### Triage states

`confirmed`, `false positive`, `not reachable`, `mitigated by existing control`, `duplicate of <id>`, `accepted risk` (needs an owner and expiry, recorded in the RISK-REGISTER), `needs dynamic confirmation`.

### Notes by tool type

- SAST: strongest on injection and unsafe API use, weak on authorization and business logic. A clean SAST run says nothing about access control.
- SCA: reports declared or resolved versions. Prioritize with exploit evidence, a known-exploited listing and exposure, then hand to vulnerability-management-operations. A transitive dependency still counts if it is in the built artifact.
- Secret scanners: every hit on a real credential is a finding even if the credential "is old"; validity can only be confirmed by the owner. Never test a found credential against a live system without rules of engagement.
- DAST: evidence is a request and response pair. Passive observations (headers, cookie flags) are reliable; active results need the same reachability and impact judgment as SAST.
- IaC and container scanners: hand results to software-supply-chain-and-pipeline-security and container-and-kubernetes-security.

### What a tool run proves

A scan proves that a rule set, at a version, found or did not find patterns in a named input. It never proves absence of a weakness class. Say "no results from <tool> <version> with <rule set>" and not "no injection vulnerabilities".

## Part 2: planning authenticated dynamic testing

Dynamic testing is Level 2. Nothing in this part is run without rules of engagement that name the target, the window, the accounts and the permitted techniques.

### WSTG categories as the catalog

The table uses the category structure of WSTG version 4.2 (stable when checked on 2026-12-09; version 5.0 in development). Confirm the current version and take exact test ids from the published guide. Ids are written `WSTG-<category>-<number>`.

| Category | Prefix | Use it to raise confidence in |
|---|---|---|
| Information Gathering | INFO | The application model: entry points and exposed components |
| Configuration and Deployment Management | CONF | Exposed admin interfaces, HTTP methods, transport security headers, backup and unreferenced files |
| Identity Management | IDNT | Registration, account provisioning and enumeration exposure |
| Authentication | ATHN | Lockout, recovery, multi-factor enforcement, default credentials |
| Authorization | ATHZ | Role enforcement, object-level access, privilege boundaries |
| Session Management | SESS | Cookie attributes, fixation, timeout, logout, cross-site request forgery |
| Input Validation | INPV | Injection classes confirmed in code review |
| Error Handling | ERRH | Information disclosure through errors |
| Weak Cryptography | CRYP | Transport configuration and sensitive data in transit |
| Business Logic | BUSL | Workflow sequence, limits, upload handling |
| Client-side | CLNT | Script injection in the browser, cross-origin policy, storage |
| API Testing | APIT | API-specific cases; see api-security-assessment |

### Selecting test cases

1. Start from conclusions at evidence level `static` whose impact would be High or Critical. A test is worth running when it changes a decision.
2. Add authorization cases for every role pair in the role matrix: can role B reach role A's function, and can user X reach user Y's object.
3. Add one case per ASVS chapter judged `not met` to confirm impact.
4. Drop anything that needs a prohibited technique: volume or stress testing, destructive writes, testing of third-party or provider-owned systems.

### Each planned test case records

Test id (WSTG id and version), objective, target route, account and role used, preconditions, the request class in words (no payload text), expected safe result, the observation that would count as a failure, data created and how it is removed, and request volume.

### Safe execution rules

- Use test accounts and synthetic data. If a test reveals another real user's data, stop that case, record the minimum needed to prove it, and redact.
- Keep volume low and sequential; an automated active scan needs its own line in the rules of engagement with a rate limit.
- Never try to bypass a WAF or other protective control by evasion; if the control blocks the test, record that as evidence the control operated and ask for an allowlisted test path.
- Stop on any sign of instability and use the emergency contact in the rules of engagement.
- Log every case with start and end time so the owner can correlate with their own logs. Missing alerts for obvious test activity are a finding for security-monitoring-and-detection-engineering.
