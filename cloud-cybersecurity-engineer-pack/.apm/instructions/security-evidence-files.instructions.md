---
description: "Redaction and integrity rules for security evidence, findings registers and evidence manifests: no secret values or personal data, hashes kept in step, originals never altered."
applyTo: "**/evidence/**,**/findings*.json,**/evidence-manifest*.json,**/control-map*.json,**/risk-register*.json"
---

# Security evidence file instructions

When a change touches collected evidence, a findings register, a control map, a risk register or an evidence manifest, apply audit-evidence-and-attestation and security-findings-and-reporting.

- Redaction: never write a secret value, credential, token, private key or unredacted personal data into these files. Record its location and type. If collected output already contains one, stop, tell the user, and treat removal as a decision for the evidence owner, because the exposed secret also needs rotating.
- Integrity: collected evidence is a record. Do not edit, reformat, trim or rename an original evidence file. Put redacted or summarized copies beside it under a new name and list both in the manifest.
- Manifest: every evidence file has an entry with its SHA-256 hash, collector, source and modification time, and the manifest records one collection time for the run. After adding a file, build a new dated manifest and keep the old one, then verify, using the `evidence_manifest.py` script from the audit-evidence-and-attestation skill. Do not overwrite an existing manifest. A hash that no longer matches is reported, never quietly regenerated.
- Findings: each entry keeps the full finding format from the `cloud-cybersecurity-engineer-contract` instruction, with an evidence level that matches how the evidence was obtained. Do not raise a level, lower a severity or close a finding without the evidence that supports it. Check the register with the `findings_register.py` script from the security-findings-and-reporting skill.
- Conclusions: a control conclusion or a risk decision is changed only with its evidence and, for a risk acceptance, a named owner and an expiry. Never record that an organization is compliant or certified.
- Sharing: sending any of these files, or hashes and indicators from them, to an external service is Level 2 and needs approval first.
