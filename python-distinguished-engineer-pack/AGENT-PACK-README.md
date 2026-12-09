# python-distinguished-engineer 2.6.0: artifact catalog

Every file in this pack, with its purpose and location. Contents are in the files themselves.

| ARTIFACT NAME | PURPOSE | LOCATION |
|---|---|---|
| agent-evaluation-engineer.agent.md | Canonical agent: Evaluation specialist for agentic systems written in Python or TypeScript; designs and runs scoped outcome and process evaluations, safety cases, rubrics, cost checks and human-review gates. | .apm/agents/agent-evaluation-engineer.agent.md |
| python-distinguished-engineer.agent.md | Canonical agent: Hands-on Distinguished Engineer for enterprise Python design, implementation, repository discovery and evidence-based delivery. | .apm/agents/python-distinguished-engineer.agent.md |
| python-performance-engineer.agent.md | Canonical agent: Measure Python and agent performance/cost bottlenecks with representative before-and-after evidence; writes only its own handoff and measurement output and leaves source files unchanged. | .apm/agents/python-performance-engineer.agent.md |
| python-security-reviewer.agent.md | Canonical agent: Inspect Python and agent trust boundaries, identity, secrets, dependency integrity and privacy; return located security findings without editing files. | .apm/agents/python-security-reviewer.agent.md |
| python-test-engineer.agent.md | Canonical agent: Implement focused Python unit, contract, integration, browser and regression tests using repository conventions. | .apm/agents/python-test-engineer.agent.md |
| agentic-security.instructions.md | Canonical instruction: Security boundaries for agents, MCP tools and AI workflows in Python and TypeScript: untrusted content, authorization outside the model, approvals, tenant isolation, limits, redaction and each language's dangerous APIs. | .apm/instructions/agentic-security.instructions.md |
| python-engineering-contract.instructions.md | Canonical instruction: Approval levels, specialist handoff rules and the completion report format for the Python Distinguished Engineer pack. Always on; the agents and prompts in this pack refer to it. | .apm/instructions/python-engineering-contract.instructions.md |
| python-packaging.instructions.md | Canonical instruction: Python packaging and dependency changes: build backend, requires-python, lockfiles, package identity and transitive compatibility. | .apm/instructions/python-packaging.instructions.md |
| python-security.instructions.md | Canonical instruction: Security review of Python code, containers and CI workflows: identity, authorization, untrusted input and output, secrets, deserialization and dependencies. | .apm/instructions/python-security.instructions.md |
| python-tests.instructions.md | Canonical instruction: Python test design and execution: the repository's runner, isolated fixtures, and unit, contract, integration, property and browser checks matched to risk. | .apm/instructions/python-tests.instructions.md |
| python.instructions.md | Canonical instruction: Baseline Python engineering conventions: discover the declared Python range and preserve the framework, package manager, typing, formatting and layout. | .apm/instructions/python.instructions.md |
| build-python-api.prompt.md | Canonical prompt: Build a Python API feature | .apm/prompts/build-python-api.prompt.md |
| build-python-mcp-server.prompt.md | Canonical prompt: Build a Python MCP server | .apm/prompts/build-python-mcp-server.prompt.md |
| debug-python-issue.prompt.md | Canonical prompt: Diagnose a Python defect | .apm/prompts/debug-python-issue.prompt.md |
| design-python-change.prompt.md | Canonical prompt: Design a Python change | .apm/prompts/design-python-change.prompt.md |
| evaluate-agent.prompt.md | Canonical prompt: Evaluate an agent workflow written in Python or TypeScript: scenarios, deterministic and judged checks, budgets, cost and a release recommendation | .apm/prompts/evaluate-agent.prompt.md |
| implement-python-feature.prompt.md | Canonical prompt: Implement a Python feature | .apm/prompts/implement-python-feature.prompt.md |
| investigate-repository.prompt.md | Canonical prompt: Investigate an unfamiliar Python repository | .apm/prompts/investigate-repository.prompt.md |
| modernize-python-code.prompt.md | Canonical prompt: Modernize Python safely | .apm/prompts/modernize-python-code.prompt.md |
| optimize-python-performance.prompt.md | Canonical prompt: Optimize Python performance from measurements | .apm/prompts/optimize-python-performance.prompt.md |
| refactor-python-code.prompt.md | Canonical prompt: Refactor Python code without changing its behavior | .apm/prompts/refactor-python-code.prompt.md |
| review-python-pull-request.prompt.md | Canonical prompt: Review a Python change | .apm/prompts/review-python-pull-request.prompt.md |
| validate-web-flow.prompt.md | Canonical prompt: Validate a web journey with Playwright in Python or TypeScript, with accessible locators, web-first assertions, isolated authentication and replayable evidence | .apm/prompts/validate-web-flow.prompt.md |
| python.md | Canonical skill | .apm/skills/agent-evaluation/references/python.md |
| typescript.md | Canonical skill | .apm/skills/agent-evaluation/references/typescript.md |
| SKILL.md | Canonical skill: Evaluate the outcomes and tool-use process of agentic systems written in Python or TypeScript, with scenario datasets, deterministic checks, rubrics, model judges and human review. Use when agent behavior, a release gate, a prompt, tool or model change, or reliability and safety evaluation is requested. | .apm/skills/agent-evaluation/SKILL.md |
| SKILL.md | Canonical skill: Instrument Python services and agent runs with useful metrics, traces, provenance and redaction. Use when operational diagnostics, service telemetry, agent tracing or run-cost visibility changes. | .apm/skills/agent-observability/SKILL.md |
| python.md | Canonical skill | .apm/skills/agentic-workflow-design/references/python.md |
| typescript.md | Canonical skill | .apm/skills/agentic-workflow-design/references/typescript.md |
| SKILL.md | Canonical skill: Design bounded, auditable agent applications and multi-step tool workflows in Python or TypeScript: state, tools, memory, budgets, cancellation and optional specialist handoffs, using autonomy only where it adds value. Use when an agent application or tool-calling workflow needs design or change in either language. | .apm/skills/agentic-workflow-design/SKILL.md |
| adr-template.md | Canonical skill | .apm/skills/architecture-decision-records/adr-template.md |
| SKILL.md | Canonical skill: Record significant Python, API, identity, persistence, cloud and agent architecture choices with alternatives. Use when a change affects durable public contracts, runtime minimums, core tooling, shared coupling, deployment, cost or difficult-to-reverse architecture. | .apm/skills/architecture-decision-records/SKILL.md |
| SKILL.md | Canonical skill: Implement and review Python MCP servers/clients with protocol, transport, schema, identity and tool boundaries. Use when python MCP resource, prompt, tool, transport, protocol test or supply-chain review is requested. | .apm/skills/mcp-python-engineering/SKILL.md |
| python.md | Canonical skill | .apm/skills/playwright-validation/references/python.md |
| typescript.md | Canonical skill | .apm/skills/playwright-validation/references/typescript.md |
| SKILL.md | Canonical skill: Validate web journeys with Playwright in Python or TypeScript, using accessible locators, web-first assertions, isolated authentication and diagnostic traces, and prove observable user outcomes. Use when a web flow, accessibility behavior, browser regression or UI-to-backend integration needs verification. | .apm/skills/playwright-validation/SKILL.md |
| SKILL.md | Canonical skill: Review Python and agent changes with located evidence, compatibility and operational readiness. Use when pR, branch, staged diff or requested pre-merge review is in scope. | .apm/skills/pull-request-review/SKILL.md |
| SKILL.md | Canonical skill: Engineer Python REST, webhook, event, streaming and library contracts with validation and reliable failure behavior. Use when a Python endpoint, event consumer or public integration contract is created or changed. | .apm/skills/python-api-engineering/SKILL.md |
| asyncio-runtime.md | Canonical skill | .apm/skills/python-async-engineering/references/asyncio-runtime.md |
| SKILL.md | Canonical skill: Build and diagnose Python async workers and services with bounded concurrency, cancellation and deterministic cleanup. Use when async I/O, worker lifecycle, task leaks, throughput, timeouts or concurrent shared state is affected. | .apm/skills/python-async-engineering/SKILL.md |
| SKILL.md | Canonical skill: Build Python CLI and subprocess automation with explicit arguments, exit codes and safe filesystem behavior. Use when cLI command, background automation, file processing or subprocess integration is requested. | .apm/skills/python-cli-automation/SKILL.md |
| SKILL.md | Canonical skill: Engineer Python transformations and pipelines with schema, precision, memory, lineage and recovery controls. Use when data ingestion, transformation, batch/stream processing or data-quality repair is requested. | .apm/skills/python-data-engineering/SKILL.md |
| SKILL.md | Canonical skill: Engineer Python persistence, transactions, schemas, pooling, migrations and recovery. Use when database access, query performance, consistency, cache behavior or schema migration changes. | .apm/skills/python-database-engineering/SKILL.md |
| runtime.md | Canonical skill | .apm/skills/python-language-engineering/references/runtime.md |
| SKILL.md | Canonical skill: Implement and review Python semantics, module boundaries, runtime behavior (imports, memory, threads and processes), resource lifetime, and compatible public interfaces. Use when a Python implementation, defect, library interface, or version-sensitive change needs hands-on work. | .apm/skills/python-language-engineering/SKILL.md |
| SKILL.md | Canonical skill: Maintain Python build metadata, dependency resolution, lockfiles, distributions and supply-chain compatibility. Use when dependencies, packaging, distribution, entry points, runtime versions or reproducibility change. | .apm/skills/python-packaging/SKILL.md |
| profiling-tools.md | Canonical skill | .apm/skills/python-performance-analysis/references/profiling-tools.md |
| SKILL.md | Canonical skill: Measure Python service, worker, data and agent latency, throughput, memory and cost bottlenecks with a baseline, a profiler chosen by problem type and a before-and-after comparison. Use when a measurable performance issue or explicit performance/cost objective exists. | .apm/skills/python-performance-analysis/SKILL.md |
| SKILL.md | Canonical skill: Design precise Python interfaces and resolve static typing errors while keeping runtime validation explicit. Use when public API typing, model boundaries, checker errors, stub quality, or modernization is in scope. | .apm/skills/python-static-typing/SKILL.md |
| testing.md | Canonical skill | .apm/skills/python-testing/references/testing.md |
| SKILL.md | Canonical skill: Design, write and repair Python tests with the repository's runner, choosing the test layer, fixtures, fakes and mocks, isolating state, and reproducing a failure before fixing it. Use when tests are added or changed, a defect needs a reproducing test, a suite is flaky or order-dependent, or behavior must be pinned before a refactor. | .apm/skills/python-testing/SKILL.md |
| python.md | Canonical skill | .apm/skills/secure-agent-engineering/references/python.md |
| typescript.md | Canonical skill | .apm/skills/secure-agent-engineering/references/typescript.md |
| SKILL.md | Canonical skill: Assess and harden agentic applications written in Python or TypeScript: prompt injection, tool misuse, memory poisoning, tenant isolation, unsafe code execution, supply chain, privacy and responsible AI, plus each language's own dangerous APIs. Use when agent, retrieval, browser, model output, MCP, dependency or durable-memory boundaries are in scope. | .apm/skills/secure-agent-engineering/SKILL.md |
| SKILL.md | Canonical skill: Assess and repair Python security boundaries, identity, secrets, data handling and supply chain. Use when security review or a Python change affects authentication, input/output, execution, storage or dependencies. | .apm/skills/secure-python-engineering/SKILL.md |
| apm.yml | APM manifest: name, version, targets. | apm.yml |
| capability-map.yml | Vendor compatibility metadata | compatibility/capability-map.yml |
| compatibility-matrix.yml | Vendor compatibility metadata | compatibility/compatibility-matrix.yml |
| optional-skills.yml | Vendor compatibility metadata | compatibility/optional-skills.yml |
| tool-permissions.yml | Vendor compatibility metadata | compatibility/tool-permissions.yml |
| vendor-sources.yml | Vendor compatibility metadata | compatibility/vendor-sources.yml |
| DESCRIPTION.md | What the pack is for and who uses it. | DESCRIPTION.md |
| AGENT_INVENTORY.md | Pack contract or inventory | docs/AGENT_INVENTORY.md |
| APPROVAL_MATRIX.md | Pack contract or inventory | docs/APPROVAL_MATRIX.md |
| DESIGN_DECISIONS.md | Pack contract or inventory | docs/DESIGN_DECISIONS.md |
| HANDOFF_CONTRACT.md | Pack contract or inventory | docs/HANDOFF_CONTRACT.md |
| INTEGRATION_CONTRACT.md | Pack contract or inventory | docs/INTEGRATION_CONTRACT.md |
| MAINTENANCE.md | Pack contract or inventory | docs/MAINTENANCE.md |
| PROMPT_INVENTORY.md | Pack contract or inventory | docs/PROMPT_INVENTORY.md |
| SKILL_INVENTORY.md | Pack contract or inventory | docs/SKILL_INVENTORY.md |
| SOURCE_TRACEABILITY.md | Pack contract or inventory | docs/SOURCE_TRACEABILITY.md |
| TOOL_PERMISSION_MATRIX.md | Pack contract or inventory | docs/TOOL_PERMISSION_MATRIX.md |
| agent-evaluation-workflow.md | Worked example | examples/agent-evaluation-workflow.md |
| final-completion-report.md | Worked example | examples/final-completion-report.md |
| mcp-server-workflow.md | Worked example | examples/mcp-server-workflow.md |
| playwright-validation-workflow.md | Worked example | examples/playwright-validation-workflow.md |
| python-api-feature-workflow.md | Worked example | examples/python-api-feature-workflow.md |
| copilot-instructions.md | Optional repository-level file | examples/repository/copilot-instructions.md |
| security-review-workflow.md | Worked example | examples/security-review-workflow.md |
| post-python-engineering.ps1 | Hook helper script | hooks/post-python-engineering.ps1 |
| post-python-engineering.sh | Hook helper script | hooks/post-python-engineering.sh |
| pre-python-engineering.ps1 | Hook helper script | hooks/pre-python-engineering.ps1 |
| pre-python-engineering.sh | Hook helper script | hooks/pre-python-engineering.sh |
| README.md | Hook helper script | hooks/README.md |
| python-engineering.copilot-hooks.sample.json | Reviewed hook sample, not installed | hooks/samples/python-engineering.copilot-hooks.sample.json |
| LICENSE | License terms. | LICENSE |
| PORTABLE_AGENT_SKILL_PACK_AUTHORING_PROMPT.md | The master prompt this pack was built to. | PORTABLE_AGENT_SKILL_PACK_AUTHORING_PROMPT.md |
| README.md | How to install and use the pack. | README.md |
| api_contract.py | Reusable template | templates/api_contract.py |
| completion-report.md | Reusable template | templates/completion-report.md |
| handoff.md | Reusable template | templates/handoff.md |
| mcp-tool-contract.md | Reusable template | templates/mcp-tool-contract.md |
| capability-coverage.yml | Local test or recorded evidence | tests/capability-coverage.yml |
| invalid-completion.json | Local test or recorded evidence | tests/fixtures/invalid-completion.json |
| valid-completion-report.md | Local test or recorded evidence | tests/fixtures/valid-completion-report.md |
| valid-completion.json | Local test or recorded evidence | tests/fixtures/valid-completion.json |
| guidance-invariants.yml | Local test or recorded evidence | tests/guidance-invariants.yml |
| report-contract.yml | Local test or recorded evidence | tests/report-contract.yml |
| skill-coverage.yml | Local test or recorded evidence | tests/skill-coverage.yml |
| test_behavior.py | Local test or recorded evidence | tests/test_behavior.py |
| trigger-cases.yml | Local test or recorded evidence | tests/trigger-cases.yml |
| completion_contract.py | Pack-specific helper code | tooling/completion_contract.py |
| guidance_invariants.py | Pack-specific helper code | tooling/guidance_invariants.py |
| hook_runner.py | Pack-specific helper code | tooling/hook_runner.py |
| requirements.txt | Pack-specific helper code | tooling/requirements.txt |
| validate_python_pack.py | Pack-specific helper code | tooling/validate_python_pack.py |
| VALIDATION_REPORT.md | Executed checks and what remains unverified. | VALIDATION_REPORT.md |

## Build outputs (dist/, not committed)

- copilot-python-distinguished-engineer.zip: 56 files generated by `apm install --target copilot`
- claude-python-distinguished-engineer.zip: 56 files generated by `apm install --target claude`
- codex-python-distinguished-engineer.zip: 38 files generated by `apm install --target codex`
- kiro-python-distinguished-engineer.zip: 56 files generated by `apm install --target kiro`
- gemini-python-distinguished-engineer.zip: 45 files generated by `apm install --target gemini`
- agent-skills-python-distinguished-engineer.zip: 33 files generated by `apm install --target agent-skills`
- python-distinguished-engineer-canonical.zip, python-distinguished-engineer-prompt.zip, python-distinguished-engineer-validation.zip, python-distinguished-engineer-skills.zip, python-distinguished-engineer-full-pack.zip, SHA256SUMS.txt
