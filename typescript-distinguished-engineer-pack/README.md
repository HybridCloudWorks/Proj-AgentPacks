# TypeScript Distinguished Engineer Agent/Skill Pack

This pack creates a Distinguished Engineer for enterprise TypeScript and JavaScript delivery. It is designed for an existing repository: inspect first, preserve local conventions, make the smallest coherent change, validate it, and report evidence honestly.

Shared with the Python Distinguished Engineer pack: the skills agentic-workflow-design, playwright-validation, secure-agent-engineering and agent-evaluation, the agent-evaluation-engineer specialist, the agentic-security instruction and the evaluate-agent and validate-web-flow prompts. Both packs ship identical copies, so installing both leaves one consistent version, and either pack can handle code in either language. Each shared skill picks the language from the code and keeps a separate TypeScript and Python reference.

## Build outputs

The archives are not committed. Build them from this pack's folder with the shared tooling:

```text
python ../tooling/build_pack.py .
```

It writes these files under `dist/`:

- `typescript-distinguished-engineer-full-pack.zip` — every source file in the pack.
- `typescript-distinguished-engineer-canonical.zip` — `apm.yml` and `.apm/`.
- `typescript-distinguished-engineer-prompt.zip` — the pack-authoring prompt.
- `typescript-distinguished-engineer-validation.zip` — `VALIDATION_REPORT.md`, `compatibility/`, `tests/` and `templates/`.
- `typescript-distinguished-engineer-skills.zip` — one `skill.zip` per Skill, also under `dist/skills/<skill>/`.
- `<target>-typescript-distinguished-engineer.zip` — one package for each target in `apm.yml`. This step needs the APM CLI; `--no-vendor` skips it.
- `SHA256SUMS.txt` — a checksum for every archive.

## Canonical source

```text
.apm/
├── agents/
│   ├── typescript-distinguished-engineer.agent.md
│   ├── typescript-security-reviewer.agent.md
│   ├── typescript-test-engineer.agent.md
│   └── agent-evaluation-engineer.agent.md
└── skills/
    ├── typescript-distinguished-engineer-orchestration/
    ├── typescript-strict-engineering/
    ├── javascript-node-runtime-engineering/
    ├── api-contract-and-integration-engineering/
    ├── enterprise-architecture-and-adr/
    ├── mcp-typescript-engineering/
    ├── agentic-workflow-design/
    ├── agent-state-and-context-engineering/
    ├── playwright-validation/
    ├── layered-testing-and-test-engineering/
    ├── secure-agent-engineering/
    ├── agent-observability-and-telemetry/
    ├── agent-evaluation/
    ├── pull-request-review-and-delivery/
    ├── frontend-react-engineering/
    ├── dependency-supply-chain-and-reproducibility/
    ├── performance-reliability-and-operability/
    ├── cloud-integration-and-identity/
    ├── agentic-cost-and-budget-controls/
    └── requirements-and-change-planning/
```

The generated Copilot target also contains `.github/agents`, `.github/instructions`, `.github/prompts`, a `.github/skills/README.md` compatibility note, and discoverable `.agents/skills`.

## Operating model

The primary agent uses PERCEIVE, PLAN, ACT, VERIFY, and REFLECT. It asks for a plan before broad, destructive, security-sensitive, or architecturally significant work. It may inspect the approved workspace and run local non-destructive checks without additional approval. Deployment, merge, publishing, production changes, access or secret changes, external communication, material cost, external uploads, and destructive actions require explicit approval showing target, parameters, effect, risks, and rollback.

Specialists are advisory and return findings, evidence, tests, limitations, and next action. They do not silently change scope. See `docs/AGENT_HANDOFF_CONTRACT.md`, `docs/TOOL_PERMISSION_MATRIX.md`, and `docs/APPROVAL_MATRIX.md`.

## Install and use

1. Run `python tooling/build_pack.py`.
2. Copy the target for the chosen host into the repository, or install the canonical `.apm` source through the host's pack workflow.
3. Start with repository discovery and the narrowest applicable Skill.
4. Run `python tooling/validate_pack.py --write-report` and each installed Skill through `quick_validate.py`.
5. Read `VALIDATION_REPORT.md` before treating the pack as deliverable.

Do not treat static pack validation as proof that a user's repository compiles, tests pass, a cloud deployment works, an MCP authorization policy is effective, or production state changed.

## Supporting material

- `.apm/instructions/` - shared repository, TypeScript, testing, security, and evidence rules, plus the always-on `typescript-distinguished-engineer-contract` instruction.
- `.apm/prompts/` - twelve repeatable workflows for design, implementation, review, MCP, web, agent design and evaluation, diagnosis, refactoring, optimization, modernization, and release readiness. `docs/PROMPT_INVENTORY.md` maps each prompt to its skills and worked example.
- `examples/` - seven synthetic worked walkthroughs (design and implementation, and agent design and evaluation, are paired); the refactor, optimize and modernize prompts have none yet. Each ends with a completion report in the contract's format, and between them they use all five completion statuses, including blocked and unverified outcomes.
- `templates/` - handoff, completion, ADR, evaluation, tool contract, workflow, and PR-review templates.
- `tooling/` - pack-specific helpers: repository inventory, command guard, completion-report validator, evaluation-scenario validator, and the skill guidance checker. `tests/test_behavior.py` runs them. Shared validation and build tooling lives at the pack repository root.
- `hooks/` - local read-only pre/post review checks; they do not publish or mutate external systems.
- `docs/` - decisions, source traceability, matrices, workflow example, and governance.
