---
name: python-language-engineering
description: Implement and review Python semantics, module boundaries, runtime behavior (imports, memory, threads and processes), resource lifetime, and compatible public interfaces. Use when a Python implementation, defect, library interface, or version-sensitive change needs hands-on work.
---

# Python Language Engineering

## Activation and scope

A Python implementation, defect, library interface, or version-sensitive change needs hands-on work, including import, memory, thread or process behavior. Do not use to redesign unrelated modules or replace repository style tools; event-loop and cancellation design belongs to python-async-engineering, and measuring a bottleneck to python-performance-analysis.

## Inputs and dependencies

- Inputs: Relevant code and callers, acceptance criteria, supported interpreter range, CI commands.
- Dependencies: Repository interpreter and standard library; existing formatter, linter, tests; [references/runtime.md](references/runtime.md) for interpreter, import, memory, thread and process behavior with version gates.
- Owner: the primary Python Distinguished Engineer; use a specialist only when its isolated evidence helps the task.

## Workflow

1. Resolve requires-python against CI matrices, container images and deployment runtimes; record conflicts before selecting syntax. The lowest supported version decides which syntax and standard-library APIs may be used: gate each version-specific API by the release that introduced it, and use the older equivalent when the minimum is lower.
2. Read the code before changing it: follow the value from where it is created to where it is used, and name who owns each object, who may mutate it, which scope a name resolves in and when the object is released. Check for iterators consumed twice, what a decorator or descriptor changes about a call, mutable defaults, state shared at module or class level, and what an import executes. Prefer cohesive modules and composition; use descriptors, metaclasses or other object-model features only for a demonstrated need.
3. Keep I/O and other side effects out of import time, and fix a circular import by moving the shared definition, not by reordering imports. Give files, clients, locks, executors and generators one owner and release them with a context manager; do not rely on garbage collection for cleanup. Preserve exception causes and return contracts; do not hide errors behind successful-looking defaults.
4. Choose concurrency last and by evidence: sequential code unless a measured need exists; threads or async for work that waits on I/O; processes for CPU-bound Python; never threads or asyncio as a speed-up for CPU-bound Python code on the default build. Guard state shared between threads with a lock or a queue, do not rely on the default multiprocessing start method, and keep worker functions and arguments picklable. Also check timezone and encoding assumptions, serialization boundaries and accidental quadratic work.

## Output and validation

Focused patch or located review findings; compatibility decision with the minimum version each new API needs, tests, cleanup behavior and interface impact. Record exact checks run, observed failures and unavailable evidence. A draft, static check or local mock does not establish live behavior.

## Failure and guardrails

Unknown minimum interpreter, changed public contract, import side effects, resource leaks, unguarded shared state or unreproduced defect: report the gap and propose the check that would close it; do not guess. Preserve existing user work; stop only the dependent operation when a material input or required approval is missing, and continue useful authorized work. A specialist cannot self-approve or expand the assignment.

## Workflow connection

Within the complete pack, the optional `implement-python-feature.prompt.md` recipe connects this Skill to the primary workflow. This Skill is self-contained when installed individually; no external prompt or specialist is required. With the full pack installed, the `python-engineering-contract` instruction supplies the approval, handoff and completion rules.
