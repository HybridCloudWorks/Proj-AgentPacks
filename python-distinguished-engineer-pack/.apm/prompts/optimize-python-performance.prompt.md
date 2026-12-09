---
description: "Optimize Python performance from measurements"
agent: python-distinguished-engineer
---

# Optimize Python performance from measurements

## Inputs

Required: the objective (the metric and its target: latency percentile, throughput, peak memory or cost); a representative workload and data; the environment to measure in; existing measurements, if any; resource and cost limits; and whether code changes are authorized or measurement only.

Use the user's current task, authorized repository, acceptance criteria and relevant existing evidence. Discover missing local facts before asking. Do not invent credentials or organizational policy.

## Workflow

### Method

Follow these steps in order, as python-performance-analysis defines them.

1. Establish a baseline for the stated workload and environment, with repetitions and the spread.
2. Reproduce the bottleneck in an isolated, repeatable harness. If it does not reproduce, stop and report.
3. Select the profiling tool by the type of problem: CPU profile, sampling of a live process, allocation tracking, micro-benchmark, wall-clock against CPU time, or database and query time.
4. Identify the dominant cost and its share of the total.
5. Implement one targeted improvement to that cost when code changes are authorized. For a measurement-only request, or when the performance specialist is doing the work, change nothing: stop here and return the recommendation with its evidence, and report steps 6 and 7 as not run, unless the primary supplies an applied candidate to measure.
6. Measure the result under the same workload, environment and method as the baseline.
7. Check correctness and regressions.

### Skills

python-performance-analysis for the method and tool selection; python-async-engineering when the event loop or concurrency limits are the cost; python-database-engineering for query time; python-data-engineering for pipelines and memory; agent-observability for agent run cost and traces; python-testing for the regression checks. The python-performance-engineer specialist measures and recommends without editing source files, writing only its own handoff and measurement output; the primary applies the change.

### Boundaries

Change only the dominant cost the measurement shows, one improvement at a time. No speculative rewrites, and no change to behavior or public interfaces without authorization. Do not add a cache that can return stale or cross-tenant data. Installing a profiler or benchmark tool needs approval; prefer what the repository has, then the standard library. No load against, or attachment to, a shared or production system without authority for that exact target. Profiles and traces can hold sensitive data: keep them local and redact before sharing.

### Validation

Before and after are measured with the same workload, environment and method, with repetitions and variance. Tests covering the changed path pass and outputs match the baseline run. No performance claim without a measurement; a difference inside the noise is reported as no improvement. Record each command with its exit code.

## Expected output

The baseline, the reproduction, the tool chosen and why, the dominant cost, the change, a before-and-after table with workload and variance, correctness checks and results, trade-offs, limits of the workload against production, and rollback. State failures and unavailable checks honestly. Follow the `python-engineering-contract` instruction; existing authorization persists only within its scope.
