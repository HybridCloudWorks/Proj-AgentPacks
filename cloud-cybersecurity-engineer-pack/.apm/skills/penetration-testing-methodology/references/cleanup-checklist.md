# Cleanup checklist and artifact removal list

Cleanup starts on the first day of testing: every artifact is recorded in the execution log when it is created, so that the removal list at the end is a query of the log and not an act of memory. Removing an artifact the test created is part of the authorized test. Removing or changing anything the test did not create is a separate Level 2 action that needs the owner's approval.

## Artifact removal list

One row per artifact. Keep the table with the execution log.

| Field | Content |
|---|---|
| `artifact_id` | Running id, for example `ART-007` |
| `test_case_id` | The case that created it |
| `type` | Account, credential, token, file, tool, scheduled job, firewall or security-group rule, cloud resource, container, test record, DNS entry |
| `location` | Host and path, account and resource identifier, application and record id |
| `created_utc` | When |
| `created_by` | Operator and identity |
| `removal_method` | How it is removed and by whom (tester or system owner) |
| `removed_utc` | When |
| `verified_by` | How removal was confirmed and who confirmed it |
| `status` | Removed, handed to owner, cannot remove (with reason and owner) |

## Checklist

### On the targets

- [ ] Test accounts, roles, service principals and group memberships created for or during the test are removed, or handed back to the owner for removal.
- [ ] Access keys, tokens, sessions and certificates issued during the test are revoked or expired, and their revocation is verified.
- [ ] Files, scripts and tools placed on any host, share, bucket or container are deleted, and the path is listed again to confirm.
- [ ] Scheduled jobs, services, startup entries and any other persistence are removed. Persistence exists only in a red-team engagement whose rules of engagement name it; anywhere else its presence is a deviation to report.
- [ ] Cloud resources launched for the test (instances, functions, storage, snapshots, test namespaces, test pods) are deleted and no longer billed.
- [ ] Network, firewall and security-group changes made for the test are reverted to the recorded prior state.
- [ ] Test data seeded into applications (users, orders, uploads, messages) is deleted or flagged for the owner.
- [ ] Configuration changed to demonstrate a finding is restored, and the restored value is compared with the recorded original.
- [ ] Marker files and marker records used as proof are removed.

### Credentials and secrets

- [ ] Every credential discovered during testing is listed by location and type for rotation by its owner, whether or not it was used.
- [ ] Test identities issued by the client are returned for disabling, with the time of last use.
- [ ] Nothing in the log, the evidence or the report contains a credential value.

### On the tester's side

- [ ] Client data held as evidence is the minimum needed, is redacted, and is stored where the rules of engagement say.
- [ ] Working copies outside the evidence store are deleted, including tool caches, proxy histories and scan databases.
- [ ] Listener, callback and marker endpoints used for testing are shut down.
- [ ] Source addresses used for testing are released or documented so later traffic from them is not mistaken for the test.
- [ ] The evidence set is hashed and listed in the EVIDENCE-MANIFEST, and the retention and destruction date is recorded.

### Closing the engagement

- [ ] The SOC deconfliction contact is told that testing has ended, with the end time, so later alerts are treated as real.
- [ ] Alerts and tickets raised by the test are identified and closed with a reference to the engagement.
- [ ] Temporary allow-list entries and monitoring exceptions granted for the test are removed.
- [ ] The system owner confirms in writing that the artifact list is complete and that the targets are in their expected state.
- [ ] Every item with status "cannot remove" has an owner, a reason and a date, and appears in the report.

## When cleanup fails

- An artifact cannot be removed with the tester's access: record it, tell the owner the same day, and do not ask for more privilege to finish the job.
- A target is unstable after removal: stop, notify the emergency contact and record the state. Recovery belongs to the owner.
- An artifact is found that the test did not create: leave it untouched, record it, and treat it as a possible sign of prior compromise. Notify the emergency contact.
