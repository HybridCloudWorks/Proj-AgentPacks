---
name: python-performance-analysis
description: Measure Python service, worker, data and agent latency, throughput, memory and cost bottlenecks with a baseline, a profiler chosen by problem type and a before-and-after comparison. Use when a measurable performance issue or explicit performance/cost objective exists.
---

# Python Performance Analysis

## Activation and scope

A measurable performance issue or explicit performance/cost objective exists. Do not use it for a functional defect, or to tidy code with no stated objective. Do not report faster code from intuition or a single unrepresentative timing: no performance claim without measurement.

## Inputs and dependencies

- Inputs: Representative workload/data, environment, baseline, SLOs, resource and cost limits.
- Dependencies: Profiler and benchmark tooling the repository already has, then the standard library, and an approved isolated workload generator; [references/profiling-tools.md](references/profiling-tools.md) selects the tool by problem type. Installing a profiler or benchmark tool needs approval.
- Owner: the primary Python Distinguished Engineer; use a specialist only when its isolated evidence helps the task. A performance specialist, which writes only its own handoff and measurement output, measures and recommends; the primary changes code.

## Workflow

Follow the steps in this order; do not skip one or change code before step 5.

1. Establish a baseline. State the workload (inputs, data size, concurrency), the environment (interpreter and build, hardware, dependency versions), the metric (latency percentiles, throughput, peak memory or cost) and the target. Measure it with warm-up and repetitions and record the spread.
2. Reproduce the bottleneck in an isolated, repeatable harness on that workload. If it does not reproduce, report that and stop before changing code.
3. Select the profiling tool by the type of problem: a deterministic CPU profile, a sampling profiler for a live process, allocation tracking, a micro-benchmark, wall-clock against CPU time, or database and query time. Prefer a tool the repository already has, then the standard library.
4. Identify the dominant cost from the profile and state its share of the total. Test the usual suspects against that evidence: algorithm and allocation, serialization, network and database round trips (N+1), pooling, batching, queueing, event-loop blocking and saturation. For agent workloads count redundant retrieval, model and tool calls and measure context length, caching correctness and invalidation, and whether budgets are bounded.
5. Implement one targeted improvement to the dominant cost when code changes are authorized. For a measurement-only request, or as the performance specialist, change nothing: stop here and return the recommendation with its evidence, and report steps 6 and 7 as not run, unless the primary supplies an applied candidate to measure. Do not trade correctness, isolation, security or cache validity for speed or cost.
6. Measure the result under the same workload, environment and method as the baseline, with the profiler detached, and report before and after with repetitions and variance. A difference inside the run-to-run variation is not an improvement.
7. Check correctness and regressions: run the tests and security checks that cover the changed path, compare outputs with the baseline run, and state how far the workload represents production. Shared-system load or capacity changes need scoped approval.

## Output and validation

Baseline, reproduction, tool chosen and why, measured dominant cost, experiment/patch, before/after results with workload and variance, trade-offs, rollback and remaining uncertainty. Record exact checks run, observed failures and unavailable evidence. A draft, static check or local mock does not establish live behavior.

## Failure and guardrails

No representative baseline, bottleneck not reproduced, noisy experiment, changed workload, cost overrun or unsafe shared load: report the measurement as inconclusive and do not claim an improvement. Preserve existing user work; stop only the dependent operation when a material input or required approval is missing, and continue useful authorized work. A specialist cannot self-approve or expand the assignment.

## Workflow connection

Within the complete pack, the optional `optimize-python-performance.prompt.md` recipe connects this Skill to the primary workflow. This Skill is self-contained when installed individually; no external prompt or specialist is required. With the full pack installed, the `python-engineering-contract` instruction supplies the approval, handoff and completion rules.
