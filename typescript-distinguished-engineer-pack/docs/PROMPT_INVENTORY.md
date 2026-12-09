# Prompt inventory

The pack ships twelve prompts in `.apm/prompts/`. Each one starts a workflow for the primary agent, `typescript-distinguished-engineer`. All of them rely on the always-on `typescript-distinguished-engineer-contract` instruction for approvals, handoffs and the completion report.

Every prompt names the skills responsible for its workflow, and the skills column below repeats them. Four prompts are full workflow contracts, with sections for inputs, investigation method, responsible skills, modification boundaries, validation and expected output: diagnose-failure (debug), refactor-typescript-code, optimize-typescript-performance and modernize-typescript-code. `tests/test_behavior.py` checks that this table and the prompt files agree.

| Prompt | Skills the workflow applies | Expected output | Worked example |
|---|---|---|---|
| design-typescript-change.prompt.md | requirements-and-change-planning, enterprise-architecture-and-adr, typescript-distinguished-engineer-orchestration | Verified facts and assumptions, acceptance criteria, options compared with a recommendation, implementation slices, tests, telemetry, rollback, approval and ADR needs | examples/design-and-implement-feature.md |
| implement-typescript-feature.prompt.md | typescript-strict-engineering, javascript-node-runtime-engineering, api-contract-and-integration-engineering, frontend-react-engineering, layered-testing-and-test-engineering | A scoped diff with tests, the checks run and their results, criteria marked verified or unverified, a completion report | examples/design-and-implement-feature.md |
| review-typescript-pull-request.prompt.md | pull-request-review-and-delivery, typescript-strict-engineering, javascript-node-runtime-engineering, secure-agent-engineering, dependency-supply-chain-and-reproducibility | Prioritized findings located by file and line, with impact, remediation and confidence; checks run and skipped; a review verdict | examples/review-pull-request.md |
| build-typescript-mcp-server.prompt.md | mcp-typescript-engineering, secure-agent-engineering, typescript-strict-engineering, agentic-cost-and-budget-controls | Capability classification, tool contracts, approval design, implementation, protocol and negative tests, rollback | examples/build-mcp-server.md |
| design-agentic-system.prompt.md | agentic-workflow-design, agent-state-and-context-engineering, agentic-cost-and-budget-controls, agent-observability-and-telemetry, enterprise-architecture-and-adr | A workflow specification, an ADR, budgets and termination rules, and the evidence that can prove completion | examples/design-and-evaluate-agentic-system.md |
| evaluate-agent.prompt.md | agent-evaluation, secure-agent-engineering (shared with the Python pack) | A versioned scenario set; a rubric with deterministic and model-judged criteria labelled separately; results, cost and latency, limitations | examples/design-and-evaluate-agentic-system.md |
| validate-web-flow.prompt.md | playwright-validation (shared with the Python pack) | Journey assertions and results per browser project, failure diagnostics, accessibility and data-exposure checks | examples/validate-web-flow.md |
| diagnose-failure.prompt.md | javascript-node-runtime-engineering, typescript-strict-engineering, layered-testing-and-test-engineering, agent-observability-and-telemetry, performance-reliability-and-operability | The recorded evidence, hypotheses tested one at a time, a fix with a regression test, and any cause not yet confirmed | examples/diagnose-failure.md |
| refactor-typescript-code.prompt.md | typescript-strict-engineering, javascript-node-runtime-engineering, layered-testing-and-test-engineering, requirements-and-change-planning | Baseline test result, characterisation tests, steps marked mechanical or behavioural, the public surface checked, every out-of-scope edit | None yet |
| optimize-typescript-performance.prompt.md | performance-reliability-and-operability, javascript-node-runtime-engineering, typescript-strict-engineering, layered-testing-and-test-engineering, agent-observability-and-telemetry | Objective, baseline, the tool and its finding, the dominant cost, one change, before and after figures under the same workload, the correctness check | None yet |
| modernize-typescript-code.prompt.md | javascript-node-runtime-engineering, typescript-strict-engineering, dependency-supply-chain-and-reproducibility, layered-testing-and-test-engineering, enterprise-architecture-and-adr, requirements-and-change-planning | Inventory, applicable changes with sources and dates, compatibility and migration risks, reversible increments, results per supported version | None yet |
| release-readiness.prompt.md | pull-request-review-and-delivery, dependency-supply-chain-and-reproducibility, performance-reliability-and-operability, cloud-integration-and-identity | Evidence tied to the release commit, missing evidence and residual risk, a review verdict; nothing published or deployed | examples/release-readiness.md |

In the examples, specialists join only where independent work adds value:

- `typescript-security-reviewer`: feature, pull request review, MCP server, release readiness.
- `typescript-test-engineer`: feature, web flow.
- `agent-evaluation-engineer`: agentic system evaluation in TypeScript or Python; shared with the Python pack.

## Installation

APM deploys prompts as GitHub Copilot prompt files and as Claude Code commands. Claude drops prompt frontmatter keys it does not support, such as `agent`. At user scope (`apm install -g`), Claude Code and Copilot receive the prompts; Codex receives none.

The verified vendor notes do not record how Gemini CLI or Kiro receive prompts, so this inventory makes no claim for them.
