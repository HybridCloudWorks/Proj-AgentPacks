# Prompt inventory

| Prompt | Expected output |
|---|---|
| investigate-repository.prompt.md | Facts with paths, version/toolchain conflicts, interface map, unknowns and proposed validation commands. |
| design-python-change.prompt.md | Design/ADR, interface/data impact, risk/approval classification, implementation/test plan and rollout/recovery. |
| implement-python-feature.prompt.md | Scoped diff, criterion status, commands/results, compatibility/dependency/migration/operations impact and completion report. |
| review-python-pull-request.prompt.md | Prioritized located findings with evidence/impact/remediation/blocking status; checks actually run and review limits. |
| build-python-api.prompt.md | Versioned contract, runtime validation, typed implementation, auth/error/idempotency tests, telemetry and rollback. |
| build-python-mcp-server.prompt.md | Tool schema/effects/authz/approval contract, implementation, protocol/negative tests, redaction, eval and rollback. |
| debug-python-issue.prompt.md | DEBUG. Minimal reproduction, cause labelled confirmed or hypothesis, minimal proposed fix or requested patch with a regression test that failed first, checks, limits and recovery. |
| refactor-python-code.prompt.md | REFACTOR. Characterization tests, steps marked mechanical or logic-restructuring (and any authorized behavioral step), behavior-preserving diff, public-API impact statement, checks and per-step revert. |
| optimize-python-performance.prompt.md | OPTIMIZE. Baseline, reproduction, tool chosen by problem type, dominant cost, one targeted change, before-and-after measurements with workload and variance, correctness checks and rollback. |
| modernize-python-code.prompt.md | MODERNIZE. Supported-version range with evidence, classified inventory and risks, incremental reversible steps, deprecation plan, checks per interpreter and versions left unverified. |
| validate-web-flow.prompt.md | Shared with the TypeScript pack. Journey assertions in the existing suite's language, visible error and keyboard behavior, sanitized evidence, persistence checks and cleanup. |
| evaluate-agent.prompt.md | Shared with the TypeScript pack. Versioned dataset, deterministic, judged and human scoring kept apart, failures, budget evidence, draft thresholds and release recommendation, in the system's own language. |

The four workflow prompts (debug, refactor, optimize, modernize) each state required inputs, a method, the responsible skills, modification boundaries, validation and the expected output; `tests/test_behavior.py` checks that structure.

APM installs these as Copilot prompt files, Claude commands (the `agent` key is dropped) and Gemini commands. Codex and Kiro receive no prompts; their users invoke the primary agent directly.
