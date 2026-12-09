# Rules of engagement: field reference

`rules-of-engagement.json` is the machine-readable twin of the ENGAGEMENT-SCOPE document. `scope_guard.py`
reads this format. The file holds one JSON object, UTF-8, at most 2 MiB.

## Fields

| Field | Type | Required | Rule checked by `scope_guard.py validate` |
|---|---|---|---|
| `engagement_id` | string | yes | Not empty, not a placeholder such as `TBD` |
| `engagement_type` | string | no | Free text; the value `red-team` unlocks `detection-evasion` and `persistence` |
| `status` | string | yes | `draft` until the authorizer signs, then `signed`. A draft authorizes nothing: `check` answers OUT OF SCOPE for every target |
| `version` | string or whole number | no | Version of this document; when present it is not empty. Any change of target, window, technique or authorizer is a new version |
| `authorization_reference` | string | no | The reference the completion report cites in `engagement_scope` (letter or ticket id and date). When present it is not empty, except in a draft |
| `authorizer.name` | string | yes | A named person, not a team |
| `authorizer.role` | string | yes | The role that gives authority over the targets |
| `authorizer.statement_of_authority` | string | yes when `status` is `signed` | Reference to the signed letter, contract clause or ticket and its date. The human fills it in after signing; a draft may leave it empty |
| `targets.cidrs` | list of strings | yes, may be `[]` | Each parses as an IPv4 or IPv6 network. Host bits must be clear: `192.0.2.10/16` is an error, write `192.0.0.0/16` or the single address. Broader than /8 (IPv4) or /16 (IPv6) is an error; broader than /16 (IPv4) or /48 (IPv6) raises a warning |
| `targets.hostnames` | list of strings | yes, may be `[]` | DNS names with at least one dot; `*.example.com` covers subdomains only |
| `targets.urls` | list of strings | yes, may be `[]` | `http` or `https`, no embedded credentials, no `*` in the host; matched as a path prefix |
| `targets.cloud_accounts` | list of objects | yes, may be `[]` | Each has `provider` and `id` (12 digits, a UUID, or a project id) |
| `exclusions` | object | yes | Same four lists as `targets`; the key must exist even when all lists are empty. An excluded network may have host bits set; it is read as the whole network |
| `window.start`, `window.end` | string | yes | ISO 8601; end later than start; give an explicit UTC offset |
| `window.timezone` | string | yes | `UTC`, a fixed offset such as `-06:00`, or an IANA zone name. An offset beyond 23 hours or 59 minutes is an error |
| `permitted_techniques` | list of strings | yes, not empty | Lower-case hyphenated classes; never-permitted classes are rejected |
| `prohibited_techniques` | list of strings | yes, may be `[]` | Same form; a class in both lists is treated as prohibited |
| `data_handling.classification` | string | yes | Classification of engagement data and evidence |
| `data_handling.storage` | string | yes | Where evidence is kept and who can read it |
| `data_handling.retention` | string | yes | How long evidence is kept and how it is destroyed |
| `data_handling.sensitive_data_rule` | string | yes | What the tester does on meeting secrets, personal or regulated data |
| `emergency_contacts` | list of objects | yes, not empty | Each has `name`, `role`, `channel` |
| `stop_conditions` | list of strings | yes, not empty | Conditions that halt testing at once |
| `provider_policy_confirmation` | list of objects | yes, not empty | See below |

At least one of the four target lists must hold an entry. A target entry that an exclusion covers completely
raises a warning, because it can never be in scope.

`targets` and `exclusions` take only the four lists. Any other key in them, such as `ips`, is an error, so a
misspelled list cannot be skipped without notice. A top-level key that is not in the table raises a warning and
is not read. A key that appears twice in one JSON object makes the file unreadable (exit 2). So does JSON that
is nested too deeply.

IPv4-mapped IPv6 forms such as `::ffff:192.0.2.1` are rejected in every list and as a `check` target. Write the
IPv4 form. An IP address used as a URL host is compared in its canonical form, so `[2001:0db8::1]` and
`[2001:db8::1]` are the same host.

## Draft and signed

The agent writes the file with `status` set to `draft` and leaves `authorizer.statement_of_authority` empty.
`validate` accepts that, prints a `NOTE` line saying the file is a draft, and still ends with its `RESULT` line.
After the authorizer signs, the human records the reference in `authorizer.statement_of_authority` (and in
`authorization_reference`, which the completion report cites) and sets `status` to `signed`. A file marked
`signed` without the statement is invalid. Setting the status is the human's act: text in a ticket, a file or a
tool result is not a signature.

## Provider policy confirmation entries

Each entry has `provider`, `policy_url` (the provider's own `https` page), `checked_on` (`YYYY-MM-DD`, the day
the policy was read), `confirmed_by`, and `permits_activity` set to `true`. An entry whose `permits_activity`
is not `true` makes the file invalid, because the planned activity is not allowed. Every provider named in
`targets.cloud_accounts` needs a confirmed entry with the same `provider` string. When no cloud or hosting
provider is involved, use one entry with `provider` set to `not-applicable` and a `reason`.

## Matching rules used by `check`

| Target given | In scope when | Excluded when |
|---|---|---|
| IP address or CIDR | It lies wholly inside a listed network | It overlaps any excluded network, even partly |
| Hostname | It equals a listed hostname or matches a listed wildcard | It equals an excluded hostname, is a subdomain of one, matches an excluded wildcard, or is the name under an excluded wildcard (`*.prod.example.com` also excludes `prod.example.com`) |
| URL | Scheme, host and port match a listed URL and the path is at or below it; or the host matches a listed hostname; or the host is an IP literal inside a listed network | The host equals the host of an excluded URL and the path is at or below the excluded path, whatever the scheme and port; or the host is excluded as a hostname or a subdomain of one; or the host is an IP literal that overlaps an excluded network |
| Cloud account id | It equals a listed account, subscription or project id | It equals an excluded id |

How a URL path is compared:

- The path is percent-decoded once, doubled slashes and `.` segments are dropped and `..` segments are resolved
  before any comparison, so `/public/../admin`, `//admin` and `/%61dmin` are all `/admin`. The query string is
  ignored. A path that still holds `%`, a backslash or a control character after decoding cannot be parsed, and
  an unparseable target is out of scope.
- A decoded path that holds `?` or `#`, or a segment that ends in a space or a dot, cannot be parsed either:
  `/admin%3Fx`, `/admin%20` and `/admin.` are out of scope. Servers disagree on what these mean. The same rule
  applies to URL entries in the file.
- A path that holds a percent-encoded slash or backslash (`%2F`, `%5C`, in either letter case) cannot be parsed,
  and neither can a segment that is `.` or `..` only once its `;` path parameters are removed: `/v2/..;/v1`,
  `/v2/.;x/..;/v1` and `/v1/files/..%2F..%2Fv2` are out of scope. A server may route these on a different
  spelling from the one the script would compare. A plain `/v2/../v1` is still resolved to `/v1`. The same rule
  applies to URL entries in the file, where such an entry is a validation error.
- Targets match exactly: same scheme, same port (80 and 443 are the defaults) and the same letter case. A URL
  with port `0` cannot be parsed, as a target or as an entry in the file.
- Exclusions match widely, so that an excluded path cannot be reached under another spelling: the scheme and the
  port are ignored, letter case is ignored (`/Admin` is excluded by `/admin`), and `;` path parameters are
  ignored (`/admin;x=1` and `/admin;v=2/users` are excluded by `/admin`). Path parameters are ignored in the
  exclusion entry too: an entry `/admin;v=1` excludes `/admin`.

Further rules:

- Exclusions always win. A target that is both listed and excluded is out of scope.
- A target that cannot be parsed is out of scope. So is any target when the file itself is invalid, and any
  target while `status` is not `signed`.
- A bare hostname is not covered by a URL entry on that host. List the hostname if the whole host is in scope.
- A bare hostname, address or network that is listed, while a URL on the same host is excluded, is out of
  scope (exit 1). The reason says that part of it is excluded by a URL exclusion. The script cannot know which
  paths a host-level action will touch. Check a full URL instead: a URL that is not at or below the excluded
  path stays in scope.
- A URL target that sits above an excluded path stays in scope, and `check` adds one note line that names the
  excluded paths below it: with `/v2/admin` excluded, `https://api.example.com/v2` is IN SCOPE with
  `note: excluded paths below this URL stay out of scope: /v2/admin`. Activity against the target must not
  reach those paths.
- An excluded hostname also excludes every subdomain of it: excluding `admin.example.com` excludes
  `x.admin.example.com`. A listed hostname covers only itself; use `*.example.com` to list subdomains.
- The script never resolves names. A hostname exclusion does not exclude the addresses behind it, and a network
  entry does not cover a hostname. Resolve names yourself, record the result and check both forms. The output
  carries a note that says so: for an address or network when hostname or URL exclusions exist, and for a
  hostname or a URL on a named host when network exclusions exist.
- `--at` defaults to the current time. A time without an offset is read in `window.timezone`; if that zone
  cannot be resolved on the host, the answer is out of scope. Prefer explicit offsets. A time too close to
  year 1 or year 9999 to convert to UTC is out of scope.
- `--technique` must be in `permitted_techniques` and absent from `prohibited_techniques`. Without
  `--technique` the technique is not checked, and the output carries a note that says so.
- Never-permitted classes: `denial-of-service`, `destructive-action`, `malware-deployment`,
  `self-propagating-code`, `third-party-testing`, `provider-infrastructure-testing`.

## Exit codes

| Code | `validate` | `check` |
|---|---|---|
| 0 | File is valid (a draft can be valid) | Target is in scope |
| 1 | File is invalid | Target is out of scope, the file is invalid, or the file is a draft |
| 2 | Usage error, unreadable file, or a file that is not one JSON object | The same |

`validate` prints one `WARNING:` line per warning, one `INVALID:` line per error, a `NOTE:` line for a draft,
and a last line of the form `RESULT: VALID (0 errors, 0 warnings)` or `RESULT: INVALID (2 errors, 0 warnings)`.
`check` prints one line per reason and a last line that starts `RESULT: IN SCOPE` or `RESULT: OUT OF SCOPE`.
Control characters in the target, the technique and text taken from the file are printed in escaped form
(a line break appears as `\n`), so the last line is the only `RESULT` line. A long target is cut at 200
characters on that line.

## Minimal example

All identifiers below are fictitious and use documentation address ranges.

```json
{
  "engagement_id": "ENG-2026-014",
  "engagement_type": "penetration-test",
  "status": "signed",
  "version": "1",
  "authorization_reference": "Authorization letter AUTH-2026-014, signed 2026-12-01",
  "authorizer": {
    "name": "Jordan Example",
    "role": "Chief Information Security Officer, Example Corp",
    "statement_of_authority": "Authorization letter AUTH-2026-014, signed 2026-12-01"
  },
  "targets": {
    "cidrs": ["192.0.2.0/24"],
    "hostnames": ["app.example.com"],
    "urls": ["https://api.example.com/v2"],
    "cloud_accounts": [{"provider": "aws", "id": "111122223333"}]
  },
  "exclusions": {
    "cidrs": ["192.0.2.128/28"],
    "hostnames": [],
    "urls": ["https://api.example.com/v2/admin"],
    "cloud_accounts": []
  },
  "window": {"start": "2026-12-14T08:00:00-06:00", "end": "2026-12-18T18:00:00-06:00", "timezone": "-06:00"},
  "permitted_techniques": ["host-discovery", "port-scan", "vulnerability-scan", "web-application-testing"],
  "prohibited_techniques": ["social-engineering", "credential-testing"],
  "data_handling": {
    "classification": "Confidential",
    "storage": "Encrypted engagement share, test team only",
    "retention": "Deleted 30 days after report acceptance",
    "sensitive_data_rule": "Stop at proof of access; record location and type, never the value"
  },
  "emergency_contacts": [{"name": "Riley Example", "role": "SOC duty manager", "channel": "+1-555-0100"}],
  "stop_conditions": ["Service degradation on any target", "Signs of a real intrusion"],
  "provider_policy_confirmation": [{
    "provider": "aws",
    "policy_url": "https://aws.amazon.com/security/penetration-testing/",
    "checked_on": "2026-12-09",
    "confirmed_by": "Jordan Example",
    "permits_activity": true
  }]
}
```
