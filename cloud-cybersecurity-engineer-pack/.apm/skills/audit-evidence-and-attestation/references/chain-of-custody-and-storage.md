# Chain of custody, storage and the manifest

## Why custody matters for both audits and incidents

Audit evidence must be shown to be the evidence that was collected, unchanged. Incident evidence may also have to stand up in a dispute, an insurance claim or a prosecution, where an unexplained gap in handling can make it worthless. The same discipline serves both; incident evidence simply needs it applied more strictly and from the first minute.

## Custody log fields

One row per event in the life of an evidence item or evidence set.

| Field | Content |
|---|---|
| `evidence_id` | Stable id for the item or set, matching the manifest name |
| `description` | What it is, without sensitive content |
| `event` | Collected, copied, transferred, accessed, verified, redacted copy made, archived, disposed |
| `time_utc` | When |
| `actor` | Person, role or agent performing the event |
| `from` and `to` | Locations or custodians for a transfer |
| `method` | Tool, command class or channel used |
| `manifest_reference` | Manifest file and its own SHA-256 |
| `verification_result` | Match or differences, for verify events |
| `authorization` | Who approved the event, where approval is required |
| `notes` | Reason, anomalies |

Rules:

- Start the log at collection, not at the first handover.
- Record the hash of the manifest file itself in the log, so the manifest cannot be swapped unnoticed.
- Every transfer is two events: released by one custodian, received and verified by the next.
- Access to restricted evidence is logged even when nothing is copied.
- Never fill gaps afterwards. If a step was not logged, record that it was not, when you notice.

## Collection hygiene

1. Use a read-only identity and record which one.
2. Record the command class or the console path, the target scope and the time.
3. Save output in its native format. Do not open and re-save files in an editor.
4. Hash at collection: build the manifest before anything else touches the folder.
5. Work on copies; the original set is write-protected.
6. For incident evidence, collect in order of volatility and record what could not be collected and why. Technique belongs to incident response; custody starts here.

## Storage and access

- Keep evidence in a store separate from the systems it describes, where the administrators of those systems cannot alter or delete it.
- Enable versioning or write-once retention where the platform offers it, and encryption at rest with keys the evidence custodians control.
- Grant access by role, to named people, for a stated purpose. Review the access list at each engagement milestone.
- Log reads and writes to the store, and keep those logs somewhere else.
- Keep originals, redacted copies and working copies in separate paths.
- Do not hold evidence in chat tools, personal drives, ticket attachments or an AI assistant's context longer than the task needs.

## Retention and disposal

- Retention periods come from the framework, the contract, the regulator and the organization's records policy. Ask the owner; do not assume a number. Audit evidence is commonly kept for the audit cycle plus the period the auditor or contract requires; incident evidence may be under a legal hold with no end date.
- A legal hold overrides normal disposal. Ask counsel before disposing of anything related to an incident, dispute or investigation.
- Disposal is an event in the custody log, with the approver, the method and the date. Disposing of evidence is a Level 2 action.

## The EVIDENCE-MANIFEST

`scripts/evidence_manifest.py` writes and checks it.

Build:

```
python scripts/evidence_manifest.py build <folder> --collector "<name>" --source "<text>" --collected-at <ISO 8601 time> -o evidence-manifest.json [--force]
```

- `--collected-at` is required. It is an ISO 8601 date and time with a UTC offset or `Z`, such as `2026-01-15T10:00:00Z`; anything else is a usage error (exit 2).
- `build` never replaces an existing file. If the output path exists it stops with exit 2 and writes nothing. Build a new dated manifest and keep the old one. `--force` replaces the file and is meant for repeating a build that was interrupted, not for recording changed evidence.
- `-o` is not restricted: the manifest may be written inside the evidence folder or anywhere else the user chooses. Prefer a location the collectors cannot write to.

Verify:

```
python scripts/evidence_manifest.py verify evidence-manifest.json <folder> [--json]
```

Exit codes: 0 the folder matches (or the build succeeded), 1 differences found, 2 usage error or unreadable input, including a missing or malformed `--collected-at` and an output file that already exists.

### Manifest format

```json
{
  "schema": "evidence-manifest/1",
  "collector": "security-evidence-collector",
  "source": "example account 000000000000, read-only configuration export",
  "collected_at": "2026-01-15T10:00:00Z",
  "file_count": 1,
  "total_bytes": 2048,
  "files": [
    {
      "path": "iam/account-summary.json",
      "size_bytes": 2048,
      "sha256": "<64 hexadecimal characters>",
      "modified_utc": "2026-01-15T09:58:12Z",
      "collector": "security-evidence-collector",
      "source": "example account 000000000000, read-only configuration export"
    }
  ],
  "skipped_links": []
}
```

| Field | Meaning |
|---|---|
| `path` | Path relative to the evidence folder, forward slashes |
| `size_bytes` | File size |
| `sha256` | SHA-256 of the file content, lower-case hexadecimal |
| `modified_utc` | File modification time in UTC, to the second. It is the only time recorded per file |
| `collector`, `source` | Who collected and from where; repeated per file so manifests can be combined |
| `collected_at` | One collection time for the whole run, required and supplied by the caller as an ISO 8601 time with a UTC offset; the script never inserts the current time, so the same folder always gives the same manifest |
| `skipped_links` | Symbolic links, junctions and special files found; they are listed and never followed. Verify compares this list with what it skips now |

### Behaviour to know

- Files are sorted by path, and the output is identical for identical input.
- Only regular files inside the folder are hashed. A link pointing outside the folder is never read.
- File contents never appear in the manifest or in the verify report.
- The manifest file itself is left out of the listing when it sits inside the folder. Prefer keeping it outside. A link inside the folder that points at the manifest is not left out: it is listed in `skipped_links` like any other link.
- Verify reports `missing` (in the manifest, not in the folder), `extra` (in the folder, not in the manifest) and `changed` (size or digest differs). A changed modification time with identical content is reported for information and is not a difference, because copying evidence to another store can change it.
- Verify also compares the entries it skips with `skipped_links` in the manifest. A link, junction or special file added since the build is listed under `skipped_not_in_manifest`. One that was recorded and is gone is listed under `skipped_only_in_manifest`. Either is a difference (exit 1).
- Empty folders are not recorded in the manifest. An empty folder added or removed after the build is not detected.
- A manifest whose paths are absolute or climb out of the folder is rejected as unreadable input.
- Verify checks the manifest header before it compares anything: `schema` must be `evidence-manifest/1`, and `file_count` and `total_bytes` must agree with the file entries. A size must be a whole number, not `true` or `false` and not negative. A header that fails is unreadable input (exit 2).
- A manifest larger than 64 MiB, one with a key that appears twice in a JSON object, and one nested too deeply are unreadable input (exit 2). So is a file whose modification time cannot be written as a date. A manifest that starts with a UTF-8 byte order mark is read normally.
- In text output, control characters in a file name are printed in escaped form (a line break appears as `\n`), so a name cannot add a line to the report.

### What a match means

A match shows the files are the same bytes that were hashed when the manifest was built. It says nothing about whether the evidence was complete, relevant or true at collection, and nothing about whether any control operates. A person still judges that.

### Using it across an engagement

1. Build one manifest per collection run, named with the date and the source.
2. Record each manifest's own SHA-256 in the custody log.
3. Verify before each handover, before each use as the basis of a finding or attestation, and at archive.
4. When evidence is legitimately added, build a new dated manifest. Keep the old one; never edit a manifest by hand, and do not overwrite one with `--force`.
5. Reference the manifest and the file path in findings, control conclusions and the evidence index, so every statement leads to a hashed file.
