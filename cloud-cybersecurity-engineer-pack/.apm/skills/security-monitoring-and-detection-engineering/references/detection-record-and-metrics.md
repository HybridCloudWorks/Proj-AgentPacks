# Detection record, repository checks, metrics and hunt report

## Detection record

Keep one record per rule beside the rule file. A portable rule in Sigma already carries several of these fields (`title`, `id`, `status`, `description`, `logsource`, `detection`, `falsepositives`, `level`, `tags`); add the rest in the record.

| Field | Content |
|---|---|
| `id` | Stable identifier that never changes when the logic does |
| `title` | The behavior, not the tool: "Audit log export deleted" |
| `hypothesis` | Who does what to which asset, and why it matters here |
| `source` | Threat model entry, attack path, incident id or hunt that produced it |
| `attack` | Technique ids and the ATT&CK version they were checked against |
| `log_source` | Provider, service and event class; the coverage row it depends on |
| `logic` | The rule file path and a one-sentence plain description |
| `known_benign` | Legitimate causes and how the logic separates them |
| `exclusions` | Each with reason, owner and review date |
| `severity` | `Critical`, `High`, `Medium`, `Low` or `Informational`, with the reason |
| `test_historical` | Window, number of matches, sample dispositions |
| `test_live` | Benign action, test identity, time, authorization reference, result, cleanup; or "not tested live" |
| `expected_volume` | Alerts per week after tuning |
| `runbook` | The response runbook, first triage questions and escalation path |
| `owner` | The person or team that answers for the rule |
| `status` | `draft`, `testing`, `production`, `deprecated` |
| `last_reviewed` | Date and reviewer |

## Repository checks for detection as code

A change to a rule is reviewed like any other code change. The repository should enforce, or the reviewer should check by hand:

1. The rule parses in its format and converts to the target platform's query without error.
2. Required fields are present: id, owner, severity, ATT&CK tags, runbook.
3. The id is unique and unchanged from the previous version.
4. A test case exists: at least one sample event that must match and one similar benign event that must not.
5. No exclusion was added without a reason and review date.
6. No secret, token, real account id or personal data appears in the rule, the test events or the record.
7. Deployment to the platform is a separate, approved step. Merging a rule file does not by itself authorize changing production detections.

## Alert quality metrics

Compute per rule and in total, for a stated period. Give the count behind every ratio.

| Metric | Definition | Use |
|---|---|---|
| Precision | True positives divided by all alerts that were triaged | Below the team's threshold for two periods: tune or retire |
| Benign true positive share | Correct matches on authorized activity, divided by triaged alerts | High share: the logic matches the behavior but needs context, such as a change record lookup |
| Volume | Alerts per week | Compare with expected volume in the record |
| Time to triage | Median and 90th percentile from alert to first analyst decision | Rising values point to queue overload or poor alert context |
| Time to detect | From the earliest attacker action in a confirmed incident to the first alert | Only available from incidents and tests; state the sample size |
| Closed without action | Share of alerts closed with no investigation note | A sign of alert fatigue |
| Untested rules | Count of production rules with no live or historical test in the last year | Coverage claimed for these is unproven |
| Silent sources | Count of expected log sources with no events in the period | Each is a finding |

Recall cannot be measured from production alerts alone. State it only for techniques exercised in an authorized test, and name the test.

## Hunt report

| Section | Content |
|---|---|
| Hypothesis | A testable statement tied to a technique and an asset |
| Trigger | Threat model, intelligence report, incident, or coverage gap |
| Scope | Estates, log sources, time window, identity used |
| Method | The query approach in words, and the queries as an appendix |
| Result | Confirmed, refuted, or inconclusive with the reason |
| Evidence | Query, target, time, row counts; raw events only where needed, redacted |
| Follow-up | New detection, log coverage finding, or escalation to the incident process |
| Limits | What the data could not show |

A hunt that finds nothing still produces a record of what was searched, so the next hunt does not repeat it and so the absence of findings is not overstated.
