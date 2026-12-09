# Risk register format

`risk-register.json` is the RISK-REGISTER handoff artifact. `risk_score.py` reads this format. The file holds
one JSON object with a `risks` list, UTF-8, at most 8 MiB. Extra fields are allowed and ignored by the script.

## Register fields

| Field | Required | Notes |
|---|---|---|
| `register_id` | no | Identifier and version of the register |
| `scope` | no | System or organizational boundary the register covers |
| `scales` | no | Where the scales and matrix are documented, if not the defaults |
| `risks` | yes | List of risk entries; must not be empty |

## Risk entry fields

| Field | Required | Rule checked by `risk_score.py` |
|---|---|---|
| `id` | yes | Not empty, unique in the file |
| `asset` | yes | The system, data set, identity or process at risk |
| `threat_event` | yes | A specific event, ideally with an ATT&CK technique id |
| `vulnerability` or `condition` | one of them | The weakness or predisposing condition that the event relies on |
| `likelihood` | yes | Very Low, Low, Moderate, High, Very High, or 1 to 5 |
| `impact` | yes | Same scale |
| `existing_controls` | yes | List of strings; `[]` when there are none |
| `treatment` | yes | `mitigate`, `accept`, `transfer` or `avoid` |
| `owner` | yes | The role or person accountable for the risk |
| `approver` | when `treatment` is `accept` or `decision` is `Accepted` | Who accepted it; flagged when missing |
| `expiry` | when `treatment` is `accept` or `decision` is `Accepted` | `YYYY-MM-DD`; flagged when missing, malformed or earlier than `--as-of` |
| `decision` | no | When present: exactly `Proposed`, `Accepted`, `Mitigated`, `Transferred` or `Avoided`, and it must agree with `treatment` (see below) |
| `residual_likelihood`, `residual_impact` | no, but both or neither | Rated after planned treatment; a residual level above the inherent level is flagged |

Placeholders such as `TBD`, `N/A`, `unknown` or `-` count as missing.

Recommended extra fields: `threat_source`, `rationale`, `evidence` (with evidence level), `finding_ids`,
`control_references`, `decision_date`, `treatment_plan`, `due`, `review_trigger`, `confidence`,
`annualized_loss_range`. Record a `decision` on every entry, even though the script does not require one.

## Treatment and decision values

| `treatment` | Meaning | `decision` once the human has acted |
|---|---|---|
| `mitigate` | Add or strengthen controls | `Mitigated` when the control is in place and verified |
| `accept` | Keep the residual risk for a limited time | `Accepted`, with approver and expiry |
| `transfer` | Shift financial consequence by contract or insurance | `Transferred` |
| `avoid` | Stop or redesign the activity | `Avoided` |

Until the named human has recorded the decision, it is `Proposed`. The script checks the pairing: `Proposed`
goes with any treatment, and every other decision must be the one in the row of its treatment. `Mitigated` on a
risk whose treatment is `accept`, or `Accepted` on one whose treatment is `mitigate`, is reported as a
contradiction. A decision of `Accepted` needs an approver and an unexpired expiry date whatever the treatment
says.

## What the script reports

- A table sorted from the highest level to the lowest, then by id: id, level, residual level, treatment, owner
  and asset.
- One `PROBLEM` line per defect: missing or invalid field, duplicate id, accepted risk with no approver, with no
  valid expiry, or expired, a `decision` outside the five allowed values, or a decision that contradicts the
  treatment.
- `NOTE` lines that do not fail the run: approver equal to owner, and acceptance of a High or Very High risk.
- Counts by level and a `RESULT` line.
- `--as-of YYYY-MM-DD` fixes the date used for expiry so the output is reproducible; `--json` prints the same
  content as JSON.
- An empty `--as-of` value is a usage error (exit 2); it never means today. A key that appears twice in one
  JSON object, and JSON that is nested too deeply, are unreadable input (exit 2).

Exit codes: 0 no problems; 1 at least one problem; 2 usage error, unreadable file, or a file that is not a
JSON object with a `risks` list. The `--json` output carries each row's `decision` (null when absent or invalid).

## Example

Fictitious data.

```json
{
  "register_id": "RR-2026-01",
  "scope": "Order platform, production accounts",
  "risks": [
    {
      "id": "R-001",
      "asset": "Customer order database",
      "threat_source": "External adversary",
      "threat_event": "Order data copied out through an over-privileged workload role (ATT&CK T1530)",
      "vulnerability": "The workload role can read every storage bucket in the account",
      "likelihood": "High",
      "impact": "Very High",
      "existing_controls": ["Bucket access logging, configuration evidence"],
      "treatment": "mitigate",
      "owner": "Platform lead",
      "residual_likelihood": "Low",
      "residual_impact": "Very High",
      "decision": "Proposed"
    },
    {
      "id": "R-002",
      "asset": "Legacy reporting host",
      "threat_event": "Exploitation of an unsupported operating system",
      "condition": "Vendor support has ended; the host is reachable only from the admin subnet",
      "likelihood": "Low",
      "impact": "Moderate",
      "existing_controls": [],
      "treatment": "accept",
      "owner": "Reporting manager",
      "approver": "Chief Information Security Officer",
      "expiry": "2027-03-31",
      "decision": "Accepted"
    }
  ]
}
```

With `--as-of 2026-12-09` the script rates R-001 Very High (residual Moderate) and R-002 Low, reports no
problems and exits 0.

## Acceptance record content

When a risk is accepted, the register entry or a linked record carries:

1. The risk id, the residual level and the scales used.
2. Why treatment is not being applied now, and what would change that.
3. Compensating controls and their evidence level.
4. The approver's name and role, and the date.
5. The expiry date and the event that forces earlier review.
6. A statement that the approver understands the event and the impact described.

The approver signs or records the decision in the organization's system of record. A drafted record is
`Proposed`.
