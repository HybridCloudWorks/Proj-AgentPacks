---
description: "Baseline Python engineering conventions: discover the declared Python range and preserve the framework, package manager, typing, formatting and layout."
applyTo: "**/*.py,**/pyproject.toml"
---

# python instructions

Discover the declared Python range from requires-python, CI, containers and deployment; record disagreement. Preserve framework, manager, typing, formatting and source layout unless the requested outcome or a documented correctness/security issue justifies change. Annotate public boundaries; validate external data at runtime separately. Use cohesive modules, context-managed resources, explicit errors/chaining, safe serialization and no import-time I/O. Bound subprocesses, I/O, retries, queues and concurrency; propagate cancellation after cleanup. Version public contracts and document migrations/operations. Use relevant Skills rather than repeating their procedures.

Keep each change inside its task: edit the lines the task needs instead of rewriting the file, leave untouched code and unrelated files unformatted, do not rename or move unrelated components, and do not change a public signature without authorization. Report any edit outside the task's scope.
