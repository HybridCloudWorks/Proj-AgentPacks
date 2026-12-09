# Governance, maintenance and versioning

Pack version 1.0.0 follows agent-pack-prompt version 2.3. Edit only the files under `.apm/`; the client-specific files are produced from them when APM or the Code Workflow installer runs, so a hand edit to a generated file is lost at the next install.

## When to review the skills

Security guidance ages faster than most technical content. Review on three clocks.

| Clock | What to review |
|---|---|
| Quarterly | Every row in `FRAMEWORK_CURRENCY.md`. Re-read the issuer's page and update the skill text and the table. |
| Monthly | Items that were drafts, proposals, suspended or under review on the last check: the post-quantum deprecation timeline, the TLS guidance revision, the SSDF revision, the AI RMF successor draft (NIST SP 2400-101), the HIPAA Security Rule proposal, the CMMC review, the FedRAMP transition dates, CIRCIA. |
| On an event | The refresh triggers listed at the end of `FRAMEWORK_CURRENCY.md`: a new ATT&CK release, a new edition of an OWASP list, a PCI DSS revision, a CIS benchmark update, a provider renaming a security service or changing its testing policy. |

Review a skill outside those clocks when a user reports that it cited a superseded version, when a command example fails, or when a provider retires a feature the skill names.

Also review the three items that are not about dates:

- The dual-use boundary. Each skill describes methodology, decision rules, test-case classes and evidence with public identifiers. A change that adds exploit code, payload strings, evasion recipes, malware techniques or a step-by-step attack chain against a named product version is rejected, whatever its source.
- The classification of each tool use as Level 1 or Level 2. A change that moves an active technique to Level 1 needs the pack owner's approval.
- Each skill's standalone guardrail. It must still make sense when the contract instruction is not installed.

## How to update a fact everywhere it appears

A version-sensitive fact usually appears in three places: a `SKILL.md`, one or more files in that skill's `references/` folder, and `FRAMEWORK_CURRENCY.md`. Some appear in more than one skill, for example the ATT&CK release, the SP 800-53 release, the CSA matrix version, the provider testing policies and the HIPAA proposed rule status.

1. Verify the new fact on the issuing body's own site by reading the page directly. Record the URL and the date.
2. Find every occurrence from the pack folder:

   ```bash
   grep -rn "<old version, name or date>" .apm docs compatibility examples templates tests
   ```

   Search for the identifier in more than one spelling (for example `v4.0.1` and `4.0.1`, `Rev. 5` and `Revision 5`).
3. Change every occurrence in one commit, with the date checked beside each.
4. If the new version renumbers identifiers, re-key the reference files that list them and note the change in `DESIGN_DECISIONS.md`.
5. Update the row in `FRAMEWORK_CURRENCY.md`, or move the item out of its "Not verified" list if it has now been read directly.
6. Keep the retrieval-first instruction in the skill. A newer hard-coded version is still a version that will age.
7. Regenerate skill coverage and validate, as below.

Never update a fact from memory, from a third-party summary or from the reference collection.

## Changing the pack

1. Change the source under `.apm/` first.
2. Update `tests/capability-coverage.yml` and `tests/trigger-cases.yml`, which must name every skill. If the report format changes, update `tests/report-contract.yml` together with `tooling/completion_contract.py` and the contract instruction, so the three agree.
3. If a script's JSON format changes, update the skill's reference file that documents it, the matching template and fixture, and the script's unit tests.
4. Regenerate skill coverage.
5. Update the affected pages in `docs/` and the files in `compatibility/`. `SKILL_INVENTORY.md`, `compatibility/capability-map.yml` and the README list every skill by name.
6. Validate.
7. Build release archives with the repository's shared builder; archives are build outputs and are not committed.

## Regenerate skill coverage

`tests/skill-coverage.yml` is generated from the skills and must be regenerated whenever a skill is added, removed or renamed, or its description changes. From the folder that holds the repository's shared `tooling/`:

```bash
python tooling/skill_coverage.py cloud-cybersecurity-engineer-pack
python tooling/skill_coverage.py cloud-cybersecurity-engineer-pack --check   # fails when the file is stale
```

## Validation commands

From the folder that holds the repository's shared `tooling/`:

```bash
python tooling/validate_pack.py cloud-cybersecurity-engineer-pack --no-report                   # structure, content scan, consistency, unit tests
python tooling/validate_pack.py cloud-cybersecurity-engineer-pack --install-check --no-report   # also installs into a scratch project with APM
```

From the pack folder, the pack's own tests and each script's help:

```bash
python -m unittest discover -s tests -v
python tooling/completion_contract.py --help
python .apm/skills/security-engagement-scoping-and-authorization/scripts/scope_guard.py --help
```

From the repository root, when a pack is added or its version changes:

```bash
python tooling/root_manifest.py --check
python tooling/check_collisions.py --github --strict
```

`--install-check` needs APM installed. Report a check as passed only if you ran it and saw it pass. The validation status of a given build is in `VALIDATION_REPORT.md`, written by the repository tooling; this page claims no result.

## Versioning

Semantic versioning: major for incompatible changes to agents, skill names, the contract, the report fields or a script's JSON format; minor for new compatible capabilities; patch for corrections, including currency updates that change no identifier scheme. Skill names and the eight handoff artifact names are part of the public contract because users and other agents load and exchange them by name.

Changing the version means updating `apm.yml` and regenerating the repository's root manifest. Release tags are created by the repository owner.

## Ownership

The pack owner approves changes to the approval levels, the hard limits, the out-of-scope list, specialist permissions and the report contract. Changes to a skill's guardrails need the same review as changes to the contract, because each skill must stay safe when installed alone. A change that loosens what counts as authorization for an active test is a major change.

## Known limits

The local tests cannot show whether each client discovers the agents, whether delegation works, how a wired hook behaves, or how a model actually responds; those need trials in the real clients. Marking an agent as a specialist does not by itself isolate its access in every client. Installing into the user profile for every client relies on the Code Workflow installer, since an APM global install keeps Copilot agents at project level.

## Artifact categories with nothing environment-specific in them

Every canonical category is present. What the pack deliberately does not contain is anything tied to a real environment: no credentials, MCP registrations, account identifiers, target lists, signed authorizations or real findings, because a security pack is reused across organizations and such data is sensitive. The integration contract lists the inputs a user supplies for each engagement instead.
