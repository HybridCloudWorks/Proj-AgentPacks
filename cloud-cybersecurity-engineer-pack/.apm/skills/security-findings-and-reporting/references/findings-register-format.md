# Findings register format (findings.json)

The format `scripts/findings_register.py` checks. The file is UTF-8 JSON and is either a list of findings or an object with a `findings` list and optional register-level keys.

## Register-level keys (object form)

| Key | Required | Content |
|---|---|---|
| `findings` | yes | List of finding objects |
| `engagement` | no | Engagement id, printed in the summary |
| `as_of` | no | `YYYY-MM-DD`. The date overdue is measured against. `--as-of` overrides it. With neither, the script uses the system date and says so |
| `sla_days` | no | Object of severity to whole days, for example `{"Critical": 7, "High": 30}`. Each value is from 0 to 3650. `--sla` overrides it and has the same limit. A severity with no entry gets no computed due date |

Other register-level keys are allowed. Every string in them, and in the keys above, is included in the secret check.
A key that appears twice in one JSON object makes the file unreadable (exit 2). So does JSON that is nested too deeply.

## Required finding fields

| Field | Type | Rule |
|---|---|---|
| `id` | string | Non-empty and unique in the register |
| `severity` | string | `Critical`, `High`, `Medium`, `Low` or `Informational` |
| `title` | string | Non-empty |
| `asset` | string | Non-empty |
| `location` | string | Non-empty |
| `category` | string | `identity`, `network`, `infrastructure`, `application`, `data`, `supply-chain`, `detection`, `response`, `governance` or `ai` |
| `evidence` | string | Non-empty. Location and type of any secret, never its value |
| `evidence_level` | string | `stated`, `documented`, `static`, `configuration`, `tested` or `observed-over-time` |
| `impact` | string | Non-empty |
| `likelihood` | string | Non-empty |
| `control_references` | list of strings | May be empty, entries may not be blank |
| `recommendation` | string | Non-empty |
| `owner` | string | Non-empty |
| `blocking` | boolean | `true` or `false` |

## Optional tracking fields

| Field | Type | Rule |
|---|---|---|
| `status` | string | Local tracking status of the finding: `open`, `in-remediation`, `fixed-pending-retest`, `closed`, `risk-accepted` or `false-positive`. Treated as `open` when absent. It is not a completion status, a criterion status or a control conclusion |
| `identified` | date string | `YYYY-MM-DD`. The start of the SLA clock for the computed due date |
| `due` | date string | An explicit due date. When present it is used instead of the computed one |
| `closed_on` | date string | When the finding was closed |
| `acceptance_expires` | date string | Required when `status` is `risk-accepted` |
| `cvss` | object | `version` and `vector` required, `score` optional (0 to 10). For version 3 and later the vector must start with `CVSS:<version>/` |

Other keys are allowed (for example `affected_instances`, `retest`, `related_findings`); every string in them is included in the secret check.

## What the script checks

1. Required fields are present and correctly typed.
2. Severity, category, evidence level and local tracking status are allowed values.
3. Ids are unique.
4. Dates parse as `YYYY-MM-DD`.
5. A CVSS record carries its version and vector.
6. A risk-accepted finding has an expiry date.
7. No string in the register matches an obvious secret pattern: private key headers, cloud access key id shapes, common token shapes, signed URL signatures, bearer credentials, and password or secret assignments with a value. The check reads every string, including `id`, `severity`, `status`, `owner`, key names and register-level keys. An assignment is found inside a longer name too, such as `DB_PASSWORD=`, `access_token=` or `AWS_SECRET_ACCESS_KEY=`, and when the name is quoted, as in `{"password": "..."}` or `'api_key': '...'`. A value is not flagged when the whole of it is a placeholder: `[REDACTED]`, `<redacted>`, `redacted`, `xxxxxxxx` or `********`. A value that only starts like a placeholder is flagged. An unquoted value is also not flagged when it reads as prose: a word of lower-case letters followed by two more such words, as in `token: validation is missing` or `password: complexity is not enforced`. Any other value of eight or more characters is flagged, so `password: validation` (one word) and `"password": "complexity is not enforced"` (quoted) are flagged; rephrase the sentence (`validation of the token is missing`) when it is prose. The prose rule means a real secret made of lower-case letters only, followed by two lower-case words, is not caught by this pattern. The token pattern matches a JSON Web Token whose header is up to 1,024 characters and whose payload is up to 8,192 characters after the `eyJ` prefix; a longer one is not matched by that pattern.

8. The register holds at least one finding. An empty register is a problem unless `--allow-empty` is given (both subcommands accept it), so that an empty file is never mistaken for a clean result.

The secret check is a heuristic. It misses secrets with no recognizable shape and cannot see personal data. A person still reads the evidence before release.

A register file larger than 20 MiB is not read: the script reports it as unreadable input (exit 2).

The script never prints a value that matches a secret pattern. Where it would echo one, in a problem line or in the summary (text or JSON), it prints `[REDACTED: looks like a secret]`. In problem lines and the text summary, an echoed value is cut at 80 characters and control characters are printed in escaped form.

## What the summary computes

- Due date per finding: the `due` field if present, otherwise `identified` plus the days for its severity. No `identified` date or no SLA entry means no due date, and the finding is listed as such.
- Settled: status `closed` or `false-positive`, or `risk-accepted` with an `acceptance_expires` date that is not earlier than the as-of date. A finding whose risk acceptance has expired is not settled, and neither is a `risk-accepted` finding whose `acceptance_expires` is missing or is not a valid date.
- Overdue: due date earlier than the as-of date and the finding is not settled. A finding with an expired risk acceptance, or with no valid `acceptance_expires` date, can be overdue.
- Expired risk acceptances: `risk-accepted` with `acceptance_expires` earlier than the as-of date.
- Counts by severity, category and status, and the number of blocking findings not yet settled.
- The SLA source is printed on every run: the `--sla` argument, the register, or the labelled example default. The example default is Critical=7, High=30, Medium=90, Low=180 days, the same numbers as the example in the skill and in vulnerability-management-operations. It is not a policy.

Exit codes: 0 when the register is valid, 1 when problems are found (and, with `--fail-on-overdue`, when anything is overdue or an acceptance has expired), 2 for a usage error or an unreadable file. `--format json` prints the same content as JSON.

## Example

```json
{
  "engagement": "EX-2026-014",
  "as_of": "2026-12-09",
  "sla_days": {"Critical": 7, "High": 30, "Medium": 90, "Low": 180},
  "findings": [
    {
      "id": "F-001",
      "severity": "High",
      "title": "Log archive bucket allows anonymous listing",
      "asset": "Bucket example-log-archive, account 000000000000",
      "location": "Bucket policy, statement 2",
      "category": "data",
      "evidence": "Policy export E-014 (read 2026-11-20) shows an anonymous principal with the list action. Anonymous listing confirmed on 2026-11-21, test case TC-CLD-003, evidence E-019.",
      "evidence_level": "tested",
      "impact": "Object names reveal internal hostnames and account structure; object content was not readable.",
      "likelihood": "High: reachable from the internet without credentials and found by routine scanning.",
      "control_references": ["NIST SP 800-53 Rev. 5 AC-3"],
      "recommendation": "Remove the anonymous statement and turn on the account-level public access block; enforce it with an organization guardrail.",
      "owner": "platform-team",
      "blocking": true,
      "status": "open",
      "identified": "2026-11-21"
    }
  ]
}
```

The SLA numbers in this example are illustrative, not a policy.
