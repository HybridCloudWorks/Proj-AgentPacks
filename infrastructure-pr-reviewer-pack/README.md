# Infrastructure PR Reviewer Pack

A portable, evidence-driven review pack for infrastructure-as-code, configuration management, deployment automation, platform manifests, and CI/CD pull requests.

The canonical source is vendor-neutral. GitHub Copilot receives additional code-review setup collateral because the supplied source package was designed for Copilot pull-request review. Claude Code, OpenAI Codex, and Gemini CLI receive native Agent and Skill layouts with equivalent review semantics.

## Canonical architecture

```text
infrastructure-pr-reviewer
└── review-infrastructure-pr
    ├── review-terraform-opentofu
    ├── review-bicep-arm
    ├── review-powershell-automation
    ├── review-ansible-automation
    ├── review-cicd-deployment
    ├── review-kubernetes-packaging
    └── verify-infrastructure-evidence
```

The orchestration Skill owns the complete changed-line review protocol, universal gates, severity model, de-duplication, and final output. Technology Skills load only when their stack appears in the change. The evidence Skill owns non-deploying static checks and interpretation of plan, preview, render, test, policy, and CI evidence.

## Prompts

Seven workflow prompts in `.apm/prompts/`, all bound to `infrastructure-pr-reviewer` and all returning the report defined by the always-on `infrastructure-pr-reviewer-contract` instruction:

- `review-infrastructure-pull-request`: complete review of a PR or diff
- `re-review-infrastructure-pull-request`: re-review after a new push
- `assess-existing-environment-impact`: identity, ownership, replacement and deletion against existing state
- `review-deployment-pipeline`: CI/CD trust boundary, identity and artifact provenance
- `trace-cross-tool-handoffs`: a multi-tool execution chain and each boundary in it
- `verify-review-evidence`: safe local checks and artifact integrity
- `request-review-evidence`: the evidence a PR must attach before it can be cleared

`docs/PROMPT_INVENTORY.md` maps each prompt to its Skills, expected output and worked example, and records which clients receive prompts.

## Examples and templates

`examples/` holds six synthetic walkthroughs, each ending in a contract-format report: a Terraform `count` to `for_each` migration, a GitHub Actions to Bicep to PowerShell to Ansible chain, a fork-plan trust boundary in GitHub Actions, a Kustomize and Argo CD prune change that stops with insufficient evidence, an Ansible re-review, and a Bicep change cleared with verified evidence.

`templates/` holds the documents the Skills produce: the completion report, the changed-line coverage ledger, the evidence record, the technology adapter return, the review handoff, and the re-review reconciliation. They are human-facing and are not installed; the installed report structure lives in the `review-infrastructure-pr` Skill's `assets/review-report-template.md` and the contract instruction.

## Build outputs

The archives are not committed. Build them from this pack's folder with the shared tooling:

```text
python ../tooling/build_pack.py .
```

It writes these files under `dist/`:

- `infrastructure-pr-reviewer-full-pack.zip` — every source file in the pack.
- `infrastructure-pr-reviewer-canonical.zip` — `apm.yml` and `.apm/`.
- `infrastructure-pr-reviewer-prompt.zip` — the pack-authoring prompt.
- `infrastructure-pr-reviewer-validation.zip` — `VALIDATION_REPORT.md`, `compatibility/`, `tests/` and `templates/`.
- `infrastructure-pr-reviewer-skills.zip` — one `skill.zip` per Skill, also under `dist/skills/<skill>/`.
- `<target>-infrastructure-pr-reviewer.zip` — one package for each target in `apm.yml`. This step needs the APM CLI; `--no-vendor` skips it.
- `SHA256SUMS.txt` — a checksum for every archive.

## APM

`apm.yml` and `.apm/` are the authored package. Run `apm install` in an environment with Microsoft APM to generate `apm.lock.yaml`, deploy supported primitives, and audit drift. Commit the generated lockfile after dependency resolution.

## Safety posture

The reviewer is read-only by default. It may inspect repository and pull-request evidence and run explicitly safe, non-deploying checks. It must not edit files, apply infrastructure, invoke target-side configuration, acquire production credentials, or claim approval authority.

In Claude Code an APM-installed reviewer has no file-editing, delegation or MCP tools while the work runs as that agent (a subagent, or `claude --agent`). It keeps a shell, so `gh` and `git` reads still work. A skill or prompt used from another session keeps that session's tools, and other clients get no tool limit from the pack.
