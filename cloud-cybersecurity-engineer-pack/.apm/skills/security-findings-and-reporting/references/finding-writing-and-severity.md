# Writing a finding and rating its severity

## Field-by-field guidance

| Field | Write it so that | Common defect |
|---|---|---|
| `id` | It never changes, even if the title does. A prefix per engagement keeps ids unique across registers | Renumbering after a finding is removed |
| `title` | It names the weakness and the place: "Deployment role can attach administrator policy to itself" | A tool rule name, or the impact without the weakness |
| `asset` | The owner can identify the system: name, environment, account or project | "Production" |
| `location` | A second engineer can go straight to it: resource identifier, file and line, URL and parameter, policy statement | Only a hostname |
| `category` | It reflects the weakness, not the tool that found it | Filing an access-control flaw under `network` because a scanner found it |
| `evidence` | It says what was observed, by which method, when, by whom, and where the evidence file is. Reproduction is described as method and conditions, not as a payload | A screenshot with no date or source; a pasted secret |
| `evidence_level` | It is the level actually reached for this claim | `tested` for something only read in a configuration export |
| `impact` | It states what an attacker or failure achieves and what the business loses, bounded by what the evidence supports | "Full compromise" with no shown path |
| `likelihood` | It names the preconditions: position, privileges, user interaction, skill, exposure, known exploitation | A bare word with no reasoning |
| `control_references` | Each is framework, version and control id | An id with no framework |
| `recommendation` | It gives the required end state first, then one practical way to reach it and how to verify | "Harden the configuration" |
| `owner` | It is a team or role that can make the change | The person who found it |
| `blocking` | It is true only when the finding must be resolved before the release, approval or sign-off in question | Every High marked blocking by default |

### Reproducibility

A finding is reproducible when another qualified person, given the same authorization, could observe the same thing. Record:

1. Preconditions: identity and role used, network position, data seeded.
2. The method class and the tool class, with the test case id if one exists.
3. The observation that proves the weakness, with the redacted request and response or configuration extract.
4. Date, time zone and the evidence file name and hash reference.

Do not include exploit code, payload strings or steps that would only serve an attacker. The method and the proof are enough.

### Sensitive content

- Secrets, credentials, tokens and keys: give location and type ("access key id for a service user, in the function's environment variables"). Never the value, not even partly masked in a way that helps guess it.
- Personal and regulated data: describe the type and count, show at most a redacted sample that the data-handling rules allow.
- Internal addresses and names: keep them where the reader needs them to fix the issue; remove them from summaries with wider distribution.

## Severity method

Severity is a judgment from impact and likelihood, written down so it can be re-rated. If the organization has its own scheme, use that and say so.

### Impact

| Level | Meaning |
|---|---|
| Severe | Loss of control of a production environment or identity system, large-scale exposure of regulated or highly sensitive data, or lasting loss of a critical service |
| Major | Compromise of one important system or data set, privilege escalation to administrative rights in one boundary, or significant integrity loss |
| Moderate | Limited data exposure, access to non-sensitive systems, or a weakness that materially eases a further attack |
| Minor | Little direct effect; information that helps an attacker, or a hardening gap with defence in depth behind it |

### Likelihood

| Level | Meaning |
|---|---|
| High | Reachable by an unauthenticated or low-privileged party, no unusual conditions, or exploitation is known to occur |
| Medium | Needs an authenticated position, a specific condition, or user interaction that plausibly occurs |
| Low | Needs high privilege, an unlikely condition, or several independent failures |

### Combining

| Impact \ Likelihood | High | Medium | Low |
|---|---|---|---|
| Severe | Critical | High | Medium |
| Major | High | Medium | Medium |
| Moderate | Medium | Medium | Low |
| Minor | Low | Low | Low |

`Informational` is for observations with no present risk that the reader should still know about. It is not a place to hide disputed findings.

### Adjusting for the environment

After the table, adjust by at most one level, and write the reason:

- Raise when the asset is internet-facing, holds regulated data, is an identity or build system, or when exploitation is known in the wild.
- Lower when a compensating control was verified (state the evidence level), or the asset is isolated and holds nothing sensitive.
- Never lower for a control that is only `stated` or `documented`.

### When a CVSS score helps, and its limits

- It helps for software vulnerabilities with a CVE, where a common yardstick lets teams compare with advisories and scanners.
- Record version and vector with the score. Confirm the current CVSS version at use time; on 2026-12-09 it was v4.0, and many sources still publish v3.1.
- A published score is usually Base only. It does not know the asset's exposure, the data behind it or the controls around it. Use the Environmental metrics, or state the environmental adjustment in words.
- It fits poorly for misconfiguration, design flaws, process gaps, missing detection and governance findings. Do not force a vector onto these; use the rubric.
- The score never replaces the severity field. If the two disagree, keep both and explain.

### Rating a chain

Several Low or Medium findings can combine into a serious outcome, for example an information leak, a weak role trust and an over-broad permission that together reach sensitive data.

1. Write the chain as its own finding, with the path shown step by step at the level of permissions and conditions.
2. Rate it by the outcome reached and the likelihood of the whole path, which is no higher than its least likely step.
3. Use evidence level `tested` only if the whole chain was exercised under authorization. A chain inferred from configuration is `configuration`, and the text says it was not exercised.
4. Keep each component finding at its own severity, cross-referenced to the chain, so fixing any link is tracked.
5. Recommend the link whose fix breaks the chain most cheaply, and say which links remain.

### Consistency checks before release

- Sort by severity and read the top and bottom five: do they feel ordered?
- Compare findings of the same class across assets: same class and context, same severity.
- Have a second person re-rate a sample from the written reasoning alone. A different answer means the reasoning is incomplete.

## Deduplication and root-cause grouping

| Situation | Treatment |
|---|---|
| Same weakness, same asset, several tools | One finding, all sources as evidence |
| Same weakness on many assets from one cause | One finding for the cause, with affected instances listed and an owner who controls the cause |
| Same weakness on many assets with different owners and no shared cause | One finding per owner, cross-referenced |
| Different weaknesses with one fix | Separate findings, one remediation request that names both |
| Symptom and cause both observed | The cause is the finding; the symptom is its evidence |

A grouped finding takes the highest severity among its instances, and the instance list records where that severity applies.
