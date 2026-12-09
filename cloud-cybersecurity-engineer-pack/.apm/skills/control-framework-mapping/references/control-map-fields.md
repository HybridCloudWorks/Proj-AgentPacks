# CONTROL-MAP field reference

The CONTROL-MAP is one JSON file, `control-map.json`, checked by `scripts/control_coverage.py`. It holds the organization's controls once, each mapped to as many framework references as apply.

## Top level

| Field | Required | Meaning |
|---|---|---|
| `system` | recommended | Name of the system or scope the map covers. |
| `scope` | recommended | Boundary statement: what is inside and what is explicitly outside. |
| `prepared` | recommended | Date of this version, ISO 8601. |
| `frameworks` | recommended | Array of `{ "name", "version", "source_url", "checked" }`, one per framework cited, so a reader knows which edition each reference means. |
| `controls` | required | Array of control objects, described below. The script also accepts a bare array. |

The script reads only `controls`. The other fields are for readers and reviewers.

## Control object

| Field | Required | Meaning and rules |
|---|---|---|
| `control_id` | yes | The organization's own stable id, unique in the map. |
| `obligation` | yes | The law, regulation, contract clause or policy that makes the control necessary. Use an identifier and a short description, not copied text. |
| `framework_refs` | yes | Non-empty array of `{ "framework": "...", "ref": "..." }`. Use the same framework name everywhere, because coverage is counted by name, ignoring letter case. |
| `implementation` | yes | Implementation statement: what is done, by whom, how often, with what tool, in the organization's words. |
| `conclusion` | yes | `Satisfied`, `Other Than Satisfied`, `Not Assessed` or `Not Applicable`. |
| `owner` | reported if missing | The accountable person or role. |
| `evidence_refs` | when Satisfied | Array of evidence ids or paths, matching entries in the EVIDENCE-MANIFEST where one exists. |
| `evidence_level` | when Satisfied | The highest level the evidence reaches: `stated`, `documented`, `static`, `configuration`, `tested`, `observed-over-time`. `stated` never supports `Satisfied`. |
| `test_method` | when Satisfied | `examine`, `interview`, `test`, or an array of them. Any other value is reported, on any control. |
| `gap` | when Other Than Satisfied | What is missing or failing, specific enough to act on. |
| `reason` | when Not Applicable | Why the control does not apply to this scope. |
| `responsibility` | optional | `customer`, `shared` or `inherited`. |
| `inherited_from` | when inherited | The provider report or certificate relied on, with its period and scope. |
| `parameters` | optional | Assigned organization-defined values, for example a review interval. |
| `frequency` | optional | How often the control operates, which sets what period evidence must show. |
| `remediation` | optional | `{ "action", "owner", "due" }` for an open gap. |
| `notes` | optional | Compensating controls, tailoring rationale, open questions. |

## What the script checks

- Required fields are present and non-empty, and `control_id` values are unique.
- `conclusion`, `evidence_level` and `responsibility` use the allowed values.
- Every `Satisfied` control has an evidence reference, an evidence level above `stated`, and a test method.
- `test_method`, wherever it appears, holds only `examine`, `interview` or `test`.
- A placeholder is not a value. `TBD`, `todo`, `n/a`, `na`, `none`, `unknown`, `?` and `-` (any letter case) do not count as an evidence reference, an owner, a gap, a reason or an `inherited_from` value.
- A key that appears twice in one JSON object, and JSON that is nested too deeply, are unreadable input (exit 2).
- Every `Other Than Satisfied` control has a gap, and every `Not Applicable` control has a reason.
- Every inherited control names what it is inherited from.
- Controls with no owner are flagged.
- Controls still `Not Assessed` count as gaps unless `--allow-not-assessed` is given.
- With `--require-framework NAME`, at least one control maps to that framework.

It prints coverage by conclusion and by framework. Exit code 0 means the map is complete as a document, 1 means gaps were found, 2 means a usage error or unreadable input. `--format json` prints the same result for another tool to read.

## Example

```json
{
  "system": "example-claims-portal",
  "scope": "Production accounts 111111111111 and 222222222222; corporate IT is out of scope",
  "prepared": "2026-12-09",
  "frameworks": [
    { "name": "NIST SP 800-53", "version": "Rev. 5 Release 5.2.0", "source_url": "https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final", "checked": "2026-12-09" },
    { "name": "ISO/IEC 27001", "version": "2022 with Amd 1:2024", "source_url": "https://www.iso.org/standard/27001", "checked": "2026-12-09" }
  ],
  "controls": [
    {
      "control_id": "CTL-ACC-01",
      "obligation": "Customer master agreement, security schedule section 4",
      "framework_refs": [
        { "framework": "NIST SP 800-53", "ref": "AC-2" },
        { "framework": "ISO/IEC 27001", "ref": "A.5.18" }
      ],
      "implementation": "Access is granted by identity provider group after manager approval in the ticket system; the platform team reviews membership each quarter.",
      "owner": "Identity platform lead",
      "responsibility": "customer",
      "frequency": "per request; review quarterly",
      "evidence_refs": ["EV-031-group-export", "EV-032-q3-review-tickets"],
      "evidence_level": "observed-over-time",
      "test_method": ["examine", "test"],
      "conclusion": "Satisfied"
    },
    {
      "control_id": "CTL-LOG-04",
      "obligation": "Internal policy SEC-09",
      "framework_refs": [{ "framework": "ISO/IEC 27001", "ref": "A.8.16" }],
      "implementation": "Alerts on administrative policy changes are routed to the on-call analyst.",
      "owner": "Detection engineering lead",
      "conclusion": "Other Than Satisfied",
      "gap": "The alert rule is deployed in one of the two production accounts.",
      "remediation": { "action": "Deploy the rule to the second account and test it", "owner": "Detection engineering lead", "due": "2027-01-31" }
    }
  ]
}
```

## Writing rules

- One control, one row. If two frameworks need different evidence for the same activity, keep one control and list both evidence items.
- Name the evidence level honestly. A design document is `documented`, a Terraform file is `static`, a read-only API result is `configuration`, an exercised control is `tested`, a sample across a period is `observed-over-time`.
- Do not place secret values, tokens or personal data in any field. Reference where the evidence is stored.
- Do not paste requirement text from a licensed standard into `obligation` or `notes`.
