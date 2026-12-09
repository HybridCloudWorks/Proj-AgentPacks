---
name: python-testing
description: "Design, write and repair Python tests with the repository's runner, choosing the test layer, fixtures, fakes and mocks, isolating state, and reproducing a failure before fixing it. Use when tests are added or changed, a defect needs a reproducing test, a suite is flaky or order-dependent, or behavior must be pinned before a refactor."
---

# Python Testing

## Activation and scope

Tests are added or changed, a defect needs a reproducing test, a suite is flaky or order-dependent, or behavior must be pinned before a refactor. Do not use for browser journeys (playwright-validation covers them) or for scoring agent behavior (agent-evaluation covers it), and do not change product behavior or expected values so that a test passes.

## Inputs and dependencies

- Inputs: Behavior or defect under test, acceptance criteria, affected code and callers, existing tests and fixtures, the test command CI runs, supported interpreter range.
- Dependencies: The repository's runner (pytest or unittest), its configured plugins and fixtures, and the standard library's `unittest.mock`; [references/testing.md](references/testing.md) holds the decision detail. A new runner, plugin or test library needs approval.
- Owner: the primary Python Distinguished Engineer, or the test specialist when tests are delegated; neither redefines product expectations.

## Workflow

1. Discover before writing: the runner and the exact command CI uses, its configuration, fixture and naming conventions, markers, the async plugin and its mode, and whether property-based tests already exist. Write in that style. Do not assume pytest, and do not introduce a second runner, a new plugin or a new library without approval.
2. Choose the lowest layer that can fail for the reason that matters: a unit test for logic callable directly; an integration test when the risk sits at a boundary (database, filesystem, HTTP, serialization, wiring); a regression test for every fixed defect; characterization tests to pin current behavior before changing code whose intended behavior is uncertain; a property-based test when an invariant spans a large input space and the repository already uses Hypothesis.
3. Reproduce first. For a defect, write the smallest test that fails, confirm it fails for the stated reason (the assertion about the wrong behavior, not an import, fixture or setup error), then apply the fix and see the same test pass. Keep the test.
4. Isolate, and keep test doubles honest. Control time, randomness, environment variables, the filesystem (temporary paths), the network and global state so every test passes alone and in any order. Replace only a boundary the code under test owns, prefer a fake for a collaborator with behavior, give every mock a spec (`autospec`), and assert outcomes before call sequences. Follow the repository's async plugin and loop-scope conventions.

## Output and validation

Tests in the repository's style, the layer chosen and why, failing-then-passing evidence for a defect, exact commands with exit codes, skips and coverage gaps, and what the test doubles cannot establish. Record exact checks run, observed failures and unavailable evidence. A draft, static check or local mock does not establish live behavior.

## Failure and guardrails

Unknown runner, a test that cannot be made to fail, a flaky or order-dependent result, a missing test dependency, or a failing test that exposes a product defect. Never delete, skip, mark as expected-failure or loosen a failing test to get a green run; report the product defect instead. Preserve existing user work; stop only the dependent operation when a material input or required approval is missing, and continue useful authorized work. A specialist cannot self-approve or expand the assignment.

## Workflow connection

Within the complete pack, the optional `debug-python-issue.prompt.md` recipe connects this Skill to the primary workflow. This Skill is self-contained when installed individually; no external prompt or specialist is required. With the full pack installed, the `python-engineering-contract` instruction supplies the approval, handoff and completion rules.
