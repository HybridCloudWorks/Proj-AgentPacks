---
description: "Refactor Python code without changing its behavior"
agent: python-distinguished-engineer
---

# Refactor Python code without changing its behavior

## Inputs

Required: the code to refactor and the goal (what should become easier: reading, testing, reuse, a later change); the behavior that must stay the same; the public API and its known consumers; the existing tests for the area; and whether any behavior or interface change is authorized.

Use the user's current task, authorized repository, acceptance criteria and relevant existing evidence. Discover missing local facts before asking. Do not invent credentials or organizational policy.

## Workflow

### Method

1. Map current behavior: callers, the public surface (exported names, `__all__`, documented entry points, command-line and serialized formats), side effects and error behavior.
2. Check the safety net. Run the existing tests. Where existing behavior is uncertain or not covered, write characterization tests that pin what the code does now, including odd edge cases and errors, and see them pass before changing the code. Record a surprising behavior and report it; do not correct it during the refactor.
3. Plan small steps that can each be reverted on their own. Keep mechanical steps (rename, move, extract, inline, with no change in logic) separate from steps that restructure logic, and never combine the two in one step or commit. A step that changes behavior is not part of the refactor unless it is explicitly authorized, and then it gets its own step and commit.
4. Apply one step, run the tests, then continue. When a test fails, revert the step; do not adjust its assertions or expected values.
5. Propose separately any behavior change found on the way, such as a defect or dead code with an observable effect.

### Skills

python-testing for characterization tests and the safety net; python-language-engineering for semantics, imports and resource lifetime; python-static-typing to keep signatures and types consistent; architecture-decision-records when a durable module boundary or public contract would move.

### Boundaries

Behavior is preserved: the same inputs give the same outputs, errors and side effects. Public APIs are preserved (names, signatures, import paths, exception types and serialized formats) unless a breaking change is explicitly authorized; when a public name must move, keep a compatible alias and a deprecation path. Edit only the stated scope: no reformatting of untouched code, no unrelated renames or moves, no dependency or tool changes. Do not weaken or delete tests; a changed expected value is a behavior change and needs authorization.

### Validation

The characterization tests and the existing tests pass with unchanged assertions and expected values before the first step and after every step; import-path edits in tests that an authorized move forces are listed in the report. The configured type checker and linter pass. The public surface is unchanged, or each difference is one that was authorized. Record each command with its exit code.

## Expected output

The step list with each step marked mechanical or logic-restructuring (and any authorized behavioral step), the test import paths edited for an authorized move, the characterization tests added, the diff, a public-API impact statement, checks and results, behaviors found but left unchanged, and how to revert each step. State failures and unavailable checks honestly. Follow the `python-engineering-contract` instruction; existing authorization persists only within its scope.
