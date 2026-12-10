# Azure Cloud Architect Pack

Portable Agent/Skill package for the full Azure cloud-architecture lifecycle. This pack is broader than the Azure Expert Designer: it designs and reviews Azure foundations and workloads, supports controlled deployment and operations, and routes detailed Draw.io production to the separate diagram capability when needed.

## What is in the pack

- `apm.yml` and `.apm/`: the canonical source. One primary agent (`azure-cloud-architect`), twenty Skills, the always-on `azure-cloud-architect-contract` instruction, and ten workflow prompts in `.apm/prompts/`. Every vendor file is generated from here.
- `examples/`: six worked walkthroughs, each ending with a completion report in the contract's format. `iac-deployment-review-blocked.md` shows a blocked outcome and `architecture-diagram-workflow.md` an unverified one.
- `templates/`: `handoff/` holds `REQ.md`, `TOPOLOGY.json`, `CONSTRAINTS.json` and `ADR.md`, the four handoff artifacts under the names the optional hook checks; plus `completion-report.md` and `evidence-register.md`.
- `docs/`: design decisions, source traceability, and the prompt inventory with the Skill-to-prompt map.
- `compatibility/`, `hooks/` and `tests/`. Static Draw.io checks use the shared checker in the `diagram-validation-and-evidence` Skill, `python .apm/skills/diagram-validation-and-evidence/scripts/check_drawio.py --strict <file.drawio>`, which checks structure per page and every Azure icon against its catalog of draw.io's palettes (draw.io 32.8.2); `--find "<product>"` prints the palette style to copy. The validator also runs `tests/test_drawio_assets.py`, which runs that checker with `--strict` on `tests/fixtures/minimal.drawio` and checks what it does not decide for Azure: the palette icon style with `aspect=fixed` at 48 px, no cell parented to a `container=0` frame, no subnet inside a zone frame, and labelled scope icons and edges. The pack no longer ships its own Draw.io helper.

## Workflow prompts

| Prompt | Use it to |
|---|---|
| design-azure-workload.prompt.md | Design a workload and produce the REQ, TOPOLOGY, CONSTRAINTS and ADR handoff |
| design-azure-landing-zone.prompt.md | Design or audit platform and application landing zones |
| design-azure-hybrid-network.prompt.md | Design hub-spoke or Virtual WAN, hybrid connectivity, Private Link and DNS |
| plan-azure-migration-and-dr.prompt.md | Plan migration waves, DR tiers, cutover, rollback and rehearsal |
| review-iac-and-deployment-plan.prompt.md | Review Bicep, ARM or Terraform/AVM changes and their what-if or plan |
| review-azure-well-architected.prompt.md | Run a five-pillar and CAF review that returns prioritized gaps |
| estimate-azure-cost.prompt.md | Build an assumption-based cost model with budgets and FinOps controls |
| verify-azure-evidence.prompt.md | Check drift-prone facts against Microsoft Learn and authorized Azure MCP |
| troubleshoot-azure-issue.prompt.md | Diagnose a deployment, access, network or runtime failure from evidence |
| create-azure-architecture-diagram.prompt.md | Produce an editable Draw.io diagram from an approved topology |

Prompts appear as Copilot prompt files and Claude Code commands. The `agent` field is honoured by Copilot and dropped by Claude. Where a host has no prompts, invoke `azure-cloud-architect` directly. Details are in `docs/PROMPT_INVENTORY.md`.

## Build outputs

The archives are not committed. Build them from this pack's folder with the shared tooling:

```text
python ../tooling/build_pack.py .
```

It writes these files under `dist/`:

- `azure-cloud-architect-full-pack.zip` — every source file in the pack.
- `azure-cloud-architect-canonical.zip` — `apm.yml` and `.apm/`.
- `azure-cloud-architect-prompt.zip` — the pack-authoring prompt.
- `azure-cloud-architect-validation.zip` — `VALIDATION_REPORT.md`, `compatibility/`, `tests/` and `templates/`.
- `azure-cloud-architect-skills.zip` — one `skill.zip` per Skill, also under `dist/skills/<skill>/`.
- `<target>-azure-cloud-architect.zip` — one package for each target in `apm.yml`. This step needs the APM CLI; `--no-vendor` skips it.
- `SHA256SUMS.txt` — a checksum for every archive.

## Build and validate

Validation and build tooling is shared at the pack repository root, not copied into this pack. From this folder:

```text
python ../tooling/skill_coverage.py .                    # regenerates tests/skill-coverage.yml from the Skills
python ../tooling/validate_pack.py . --install-check     # shared validator; writes VALIDATION_REPORT.md
python ../tooling/build_pack.py .                        # shared builder; writes dist/
```

Validation is static and non-mutating. It does not prove a live Azure tenant, subscription, deployment, Entra/RBAC/Policy authorization, quota, regional availability, cost, security posture, or recovery result.

## MCP and official evidence

When the host supports it, prefer Microsoft Learn, Azure Architecture Center, CAF, WAF, AVM, and the official Azure MCP Server for current Azure documentation, resource guidance, best practices, and read-only evidence. Use Azure MCP tools only within explicit authorization and least-privilege boundaries. MCP availability is an integration capability, not a reason to bypass approvals.

## Optional hook

`hooks/architecture-review.ps1` checks a proposed handoff directory for the required REQ, TOPOLOGY, CONSTRAINTS, and ADR artifacts (`REQ.md`, `TOPOLOGY.json`, `CONSTRAINTS.json`, `ADR.md`). It is opt-in and non-mutating; it does not deploy or call Azure, and it checks presence, not content. Copying `templates/handoff/` gives a folder that already has the four names.
