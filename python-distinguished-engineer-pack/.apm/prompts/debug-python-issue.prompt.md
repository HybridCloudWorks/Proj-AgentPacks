---
description: "Diagnose a Python defect"
agent: python-distinguished-engineer
---

# Diagnose a Python defect

## Inputs

Required: the observed failure (traceback, wrong output, log or failing test) and how it was observed; the expected behavior; the environment where it happens (Python version and build, operating system, dependency versions); the last version or commit known to work, if any; and whether a fix is requested or diagnosis only.

Use the user's current task, authorized repository, acceptance criteria and relevant existing evidence. Discover missing local facts before asking. Do not invent credentials or organizational policy.

## Workflow

### Method

1. Reproduce safely: in an isolated environment, with synthetic or sanitized fixtures, and without production systems, data or credentials. Record the exact command and result. If it does not reproduce, say so and collect more evidence; do not guess at a fix.
2. Reduce to a minimal reproduction: remove inputs, configuration and code paths one at a time until the smallest case that still fails remains.
3. Read the traceback from the frame that raised outward, including chained exceptions and exception groups. Inspect the actual state at the failure (arguments, locals, configuration, installed versions) with the debugger or targeted logging; do not assume it.
4. When a known-good version exists, bisect between it and the failing version with the reproduction as the test (`git bisect`) before forming theories.
5. Test one hypothesis at a time: state it, predict what a check will show, run the check and record the result. Change one variable per experiment and revert experiments that did not help.
6. Separate the confirmed cause from hypotheses. A cause is confirmed when the reproduction fails with it and passes without it. Everything else is reported as a hypothesis with the evidence for and against it.
7. When a fix is authorized: first write a regression test and see it fail for the confirmed cause, then make the smallest fix, then run that test and its neighbours.

### Skills

python-testing for the reproducing and regression test; python-language-engineering for semantics, imports, memory, threads and processes; python-async-engineering for hangs, cancellation and event-loop behavior; agent-observability for logs, traces and metrics; secure-python-engineering when the defect has security impact. A slow path with correct results is a performance problem: use the `optimize-python-performance` prompt.

### Boundaries

A diagnose-only request authorizes analysis, not implementation. A fix changes only what the confirmed cause requires, plus its regression test: no refactoring, reformatting, renames or dependency upgrades alongside it. Remove temporary logging and instrumentation. Never edit, skip or delete a failing test to make it pass. No reproduction against production or shared systems without authority for that exact target.

### Validation

The regression test was seen to fail before the fix and pass after it; the original reproduction now passes; the related tests ran. Record each command with its exit code. A check that did not run is reported as unverified.

## Expected output

Reproduction steps and the minimal reproduction, the evidence examined, the cause labelled confirmed or hypothesis with the experiment that supports it, hypotheses ruled out, the minimal proposed fix or requested patch with its regression test, checks and results, limits and recovery. State failures and unavailable checks honestly. Follow the `python-engineering-contract` instruction; existing authorization persists only within its scope.
