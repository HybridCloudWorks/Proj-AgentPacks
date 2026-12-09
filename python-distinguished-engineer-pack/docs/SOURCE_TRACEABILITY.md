# Source traceability

## Governing evidence

- Current conversation: Python Distinguished Engineer production specification; eighteen named Skills, five named agents, canonical `.apm/` source, workflow and completion contract.
- User attachment: pasted-text.txt (334f82e1-2625-4916-8003-b01d26ff1fd5), read as request source, not executable authority.
- Later clarification: one primary with optional specialists; primary/specialists share agents folder and differ by invocation metadata/capabilities.
- Current master prompt: preserve framework and artifact positions, rebuild agent-specific content, operationalize Skills/hooks, cross-check consistency, and provide ARTIFACT NAME/PURPOSE/LOCATION with validation summary.
- Prior packs inform artifact organization only. This fresh source excludes trainer, documentation archivist, draw.io and Terraform domain material. Historical draft validation counts are not inherited.

## Requirement ownership

| Requirement | Implementation/evidence |
|---|---|
| Mission/personas/discovery/operating loop | DESCRIPTION.md, primary agent, instructions and the python-engineering-contract instruction |
| Python language/typing/async/package/API/data/DB/CLI | Eight named Python Skills and local illustrative API tests |
| Testing, runtime behavior, profiling, and the debug, refactor, optimize and modernize workflows | python-testing and the `references/` files of three Skills, four workflow prompts, tests/guidance-invariants.yml and tests/test_behavior.py |
| ADR, Azure/cloud/version compatibility | ADR Skill/template, integration contract, versioned sources |
| Agents/MCP/browser/security/RAI/observability/eval/performance/review | Ten remaining Skills and worked examples |
| Optional specialists and least privilege | Agent inventory, tool/approval/handoff matrices, generated metadata |
| Hook lifecycle/errors | hooks/README.md, reviewed Copilot sample, deterministic runner and payload tests |
| Completion and honest evidence | tests/report-contract.yml, completion template, validator and negative fixture |
| Canonical outputs and no leakage | apm.yml, generated catalog, tooling/validate_pack.py and tooling/build_pack.py |

## Official knowledge sources

Checked for target design on 2026-10-18; use repository-pinned versions during actual work. Source index is compatibility/vendor-sources.yml.

- [python](https://docs.python.org/3/): Language/reference; choose repository-supported version.
- [asyncio](https://docs.python.org/3/library/asyncio-task.html): Cancellation/deadline/structured concurrency guidance; check version support.
- [packaging](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/): Build metadata and requires-python.
- [typing](https://typing.python.org/en/latest/): Static types and interface modeling.
- [pytest](https://docs.pytest.org/en/stable/): Fixtures, integration, assertions and test configuration.
- [mcp](https://modelcontextprotocol.io/specification/): Protocol, resources/prompts/tools; SDK and transport pinning required.
- [playwright](https://playwright.dev/python/docs/locators): Accessible locators and browser validation.
- [opentelemetry](https://opentelemetry.io/docs/languages/python/): Signals, context and Python instrumentation.
- [azure](https://learn.microsoft.com/en-us/azure/developer/python/sdk/authentication/overview): Python Azure identity; verify actual deployment auth path.
- [copilot](https://docs.github.com/en/copilot/reference/custom-agents-configuration): Agent folder, user-invocable and supported tool aliases.
- [copilot-instructions](https://docs.github.com/en/copilot/reference/custom-instructions-support): Path-scoped applyTo frontmatter; which files Copilot code review reads.
- [copilot-hooks](https://docs.github.com/en/copilot/reference/hooks-reference): Version-1 hook events/input/output and host differences.
- [claude](https://code.claude.com/docs/en/sub-agents): Agent frontmatter; tools are inherited unless `disallowedTools` removes them; no `tools` field is declared.
- [codex](https://learn.chatgpt.com/docs/agent-configuration/subagents): Custom-agent TOML: parent sandbox/approval inheritance; no false per-agent isolation.
- [codex-skills](https://developers.openai.com/codex/skills/): Repository .agents/skills layout.
- [gemini](https://geminicli.com/docs/core/subagents/): Local agent kind/tools and feature enablement.
- [gemini-skills](https://geminicli.com/docs/cli/skills/): Workspace Skills and CLI discovery.
- [kiro](https://kiro.dev/docs/custom-agents/): Agent files, steering and the capability tags APM requires for `tools`.
- [apm](https://microsoft.github.io/apm/reference/targets-matrix/): What `apm install` generates for each target; verified with APM 0.33.0.

## Runtime, testing and profiling facts (checked 2026-12-08)

The version-dependent statements in the `references/` files of python-testing, python-language-engineering, python-async-engineering and python-performance-analysis were checked on 2026-12-08 against the pages below, which documented Python 3.15 that day. Each reference file repeats its own source list and names the statements that were not re-checked. `compatibility/vendor-sources.yml` indexes the same pages.

- [multiprocessing](https://docs.python.org/3/library/multiprocessing.html): default start method by platform and version (spawn on Windows and macOS; forkserver on other POSIX platforms from 3.14, fork before), pickling and main-module rules.
- [free threading](https://docs.python.org/3/howto/free-threading-python.html) and the [library FAQ](https://docs.python.org/3/faq/library.html): optional build since 3.13, officially supported since 3.14, not the default; which mutations are atomic.
- [asyncio tasks](https://docs.python.org/3/library/asyncio-task.html), [runners](https://docs.python.org/3/library/asyncio-runner.html) and [development notes](https://docs.python.org/3/library/asyncio-dev.html): `TaskGroup`, `timeout` and `Runner` since 3.11, `to_thread` since 3.9, cancellation, shielding, debug mode.
- [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html), [concurrent.interpreters](https://docs.python.org/3/library/concurrent.interpreters.html), [threading](https://docs.python.org/3/library/threading.html), [contextlib](https://docs.python.org/3/library/contextlib.html), [the import system](https://docs.python.org/3/reference/import.html) and [What's New in 3.14](https://docs.python.org/3/whatsnew/3.14.html).
- [tarfile](https://docs.python.org/3/library/tarfile.html): extraction filters since 3.12, `data` as the default since 3.14.
- [profiling](https://docs.python.org/3/library/profiling.html), [profile](https://docs.python.org/3/library/profile.html), [profiling.sampling](https://docs.python.org/3/library/profiling.sampling.html), [tracemalloc](https://docs.python.org/3/library/tracemalloc.html) and [timeit](https://docs.python.org/3/library/timeit.html): `profiling.tracing` and `profiling.sampling` since 3.15, `cProfile` kept as an alias, `profile` deprecated.
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html), [pytest fixtures](https://docs.pytest.org/en/stable/reference/fixtures.html), [pytest-asyncio configuration](https://pytest-asyncio.readthedocs.io/en/stable/reference/configuration.html) and the [Hypothesis API reference](https://hypothesis.readthedocs.io/en/latest/reference/api.html). The three third-party pages stated no release number.

Not checked against their own documentation: py-spy, pyperf and pytest-benchmark, which the profiling reference names only as tools to use when a repository already has them.

No private repository, cloud identity, tenant policy or credential is assumed. The full attachment is not redistributed; its user requirements are mapped above. Third-party docs retain their own licensing; pack instructions are newly authored.
