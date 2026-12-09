---
description: "Modernize Python safely"
agent: python-distinguished-engineer
---

# Modernize Python safely

## Inputs

Required: the modernization goal (syntax, typing, standard-library replacements, dependencies, packaging or runtime version); the supported-version range and whether raising its minimum is authorized; the consumers of the public API; and dependency and deployment constraints.

Use the user's current task, authorized repository, acceptance criteria and relevant existing evidence. Discover missing local facts before asking. Do not invent credentials or organizational policy.

## Workflow

### Method

1. Establish the supported-version range from `requires-python`, classifiers, the CI matrix, container images and deployment runtimes, and record any disagreement. The lowest supported version bounds every syntax and API choice.
2. Inventory what would change and classify each item: compatible across the whole range; needs a higher minimum version; changes behavior (a changed default, a removed standard-library module, a deprecation that became an error); or a dependency upgrade.
3. Identify the compatibility and migration risks of each item from the release notes and porting notes of the exact versions involved, and by running the tests with deprecation warnings shown or raised as errors where the suite allows.
4. Order the work as incremental, reversible steps. Each step keeps the tests passing on the whole supported range. Tool-driven mechanical rewrites get their own step, separate from behavior changes.
5. Give every public name being replaced a deprecation path: the old name keeps working, emits a `DeprecationWarning` that names the replacement, is documented, and has a stated removal version. Remove it only in an authorized breaking release.
6. Treat raising the minimum Python version, or removing a public name, as a breaking decision: record it and obtain authorization before acting.

### Skills

python-packaging for `requires-python`, dependencies and lockfiles; python-static-typing for annotation syntax and checker configuration; python-language-engineering for version-gated standard-library and runtime changes; python-testing for the safety net across interpreters; architecture-decision-records for a minimum-version or tooling decision.

### Boundaries

No syntax or API newer than the lowest supported version. Do not raise `requires-python`, drop a version from CI or take a major dependency upgrade without authorization. Modernize only the stated scope: no whole-file rewrites and no reformatting of unrelated code. Do not add an upgrade tool, formatter or linter without approval. Public behavior and signatures stay as they are unless a breaking change is authorized.

### Validation

Tests run on the lowest and the highest supported interpreter available locally; each version that could not be run is named as unverified. The configured type checker and linter pass. Where packaging changed, a build and install check runs. Record each command with its exit code.

## Expected output

The supported range with its evidence, the classified inventory, the risk list, the ordered steps with a rollback for each, the deprecation plan, the patch for the authorized steps, checks per interpreter, and the versions left unverified. State failures and unavailable checks honestly. Follow the `python-engineering-contract` instruction; existing authorization persists only within its scope.
