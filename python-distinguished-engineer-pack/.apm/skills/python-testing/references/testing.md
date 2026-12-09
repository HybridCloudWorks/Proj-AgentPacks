# Python testing decisions

Standard-library facts here (`unittest`, `unittest.mock`) were verified on 2026-12-08 against https://docs.python.org/3/library/unittest.mock.html, which documented Python 3.15 on that date. pytest, pytest-asyncio and Hypothesis facts were verified the same day against https://docs.pytest.org/en/stable/reference/fixtures.html, https://pytest-asyncio.readthedocs.io/en/stable/reference/configuration.html and https://hypothesis.readthedocs.io/en/latest/reference/api.html (including the built-in `ci` settings profile and when it is active); those pages did not state a release number, so check the repository's pinned versions before relying on an option.

## Find the runner first

- Read what CI runs, then the configuration: `[tool.pytest.ini_options]` in `pyproject.toml`, `pytest.ini`, `setup.cfg`, `tox.ini`, `noxfile.py`, a `Makefile` target, or a plain `python -m unittest` command.
- A repository on `unittest` gets `unittest.TestCase` tests. A repository on pytest gets plain functions and fixtures. pytest can run `unittest.TestCase` classes, which is not a reason to mix styles in new tests.
- Use fixtures, markers, factories and helper modules that already exist before writing new ones.
- A missing plugin or library is an approval question under the pack's contract, not something to install on the way.

## Which layer

| The risk is | Write | Because |
|---|---|---|
| Logic in a function or class that can be called directly | Unit test | Fast, and a failure points at one place |
| Behavior at a boundary: SQL the database must accept, a file format, an HTTP contract, serialization, dependency wiring | Integration test against the real component, or the closest isolated one the repository provides | A mock of the boundary only repeats the assumption being tested |
| A defect that was just fixed | Regression test that failed before the fix | It proves the fix and stops the defect returning |
| Code about to change whose intended behavior is undocumented or untested | Characterization tests | They pin what the code does today, so a refactor that changes it is caught |
| An invariant over many inputs: round trips, idempotence, ordering, an equivalence with a simpler implementation, a parser that must never crash | Property-based test | Generated inputs reach cases nobody thought to write |

Prefer the lower layer when both could catch the fault. Move up a layer only when the lower one cannot fail for the reason that matters. One integration test per boundary behavior is usually enough; do not repeat every unit case through the whole stack.

Browser journeys belong to the playwright-validation skill. Scoring what an agent or model does belongs to the agent-evaluation skill. This skill covers the Python test suite around them.

### Characterization tests

- Record what the code does now, including results that look wrong. Name the test for the observed behavior and add a comment when the behavior is suspect.
- Do not correct a suspect behavior in the same change. Report it; changing it is a product decision.
- Cover the paths the refactor will touch: typical input, boundaries, error paths, and any output format other code or other systems consume.
- These tests must pass before the change and pass unmodified after it. An edited expected value means behavior changed.

### Property-based tests

Hypothesis earns its cost when the property is easy to state and the input space is large or adversarial: encode then decode returns the input, sorting twice equals sorting once, an optimized function agrees with the obvious one. It does not earn it for a handful of known business cases (use a table of examples), for code dominated by I/O, or when the only property anyone can state is a copy of the implementation.

- Use it only where the repository already depends on Hypothesis. Adding it is a new dependency and needs approval.
- Each generated case must be fast and isolated. Hypothesis runs many cases per test (100 by default) and applies a per-case deadline (200 milliseconds by default, none on CI), so slow fixtures and shared state cause failures that are not product defects.
- Keep a failing input as a permanent case with `@example(...)`. Only `@example` carries a failure to CI. Locally Hypothesis replays earlier failures from its example database, a `.hypothesis/` directory by default, but its built-in `ci` profile, which is active by default when the `CI` environment variable is set to any value or when Hypothesis detects one of the vendor-specific CI variables it recognizes, turns the database off and derandomizes runs, so nothing is replayed there unless the repository configures a shared database. Follow the repository's rule on whether that directory is committed or ignored.
- Follow the repository's settings profiles for CI. Do not raise the example count or remove the deadline to hide a slow or flaky property.

## Fixtures

- Scope: start with the narrowest (function). Widen to class, module, package or session only for something expensive and effectively read-only, such as a started container or a compiled schema. pytest sets up higher-scoped fixtures before lower-scoped ones, and a wide fixture that tests mutate couples those tests to each other.
- When tests need variations of one object, return a factory from the fixture (a function that builds the object from arguments) instead of adding one fixture per variation.
- Put a fixture in the narrowest `conftest.py` that covers its users. A fixture is available to the tests in the scope where it is defined and below it.
- Hidden coupling to look for: `autouse` fixtures that change behavior a reader cannot see from the test, fixtures that depend on running in a particular order, fixtures that mutate module or class state, and long fixture chains where the test's real input is several files away. A reader should see what matters to the test in the test.
- Do teardown after `yield` in pytest, or with `addCleanup` in unittest, so it runs when the test fails.
- In `unittest`, `setUp` and `addCleanup` are the per-test tools. `setUpClass` and `setUpModule` are the wide scopes and carry the same coupling risk.

## Test doubles

| Collaborator | Use |
|---|---|
| Pure logic, value objects, code in the same module | The real thing |
| A boundary the code owns (its repository class, its gateway to a payment provider, its clock) | A fake: a small working implementation, for example an in-memory repository |
| A boundary where only one call or one error matters | A mock or stub with a spec |
| A third-party client used directly all over the code | Wrap it in an adapter the code owns, then fake the adapter; mocking the library's internals ties tests to its implementation |

- Mock at the boundary you own. Patching a function deep inside a library, or a private helper of the unit under test, tests the mock.
- Patch where the name is looked up, not where it is defined: if `b.py` does `from a import SomeClass`, patch `b.SomeClass`.
- Give mocks a spec. `create_autospec(obj)` and `patch(..., autospec=True)` build a mock with the same attributes and call signatures as the real object, so a call with the wrong arguments raises `TypeError` instead of passing. A bare `Mock` accepts any attribute and any call, so the test keeps passing after the real interface changes.
- Limits of autospec: it only knows attributes that exist on the class, so instance attributes created in `__init__` are missing unless the class also declares them; and it reads the attributes of the real object, which can run code in properties and descriptors. Add `spec_set=True` when the code must not set unknown attributes.
- `AsyncMock` (Python 3.8 and later) stands in for coroutine functions.
- Over-mocking shows as: more patch lines than assertions; assertions only on `assert_called_with` and never on a result or state; a mock that returns a mock; tests that break on a refactor that kept behavior; the unit under test itself being patched. The fix is a fake, a seam the code owns, or a higher-layer test, not more mocks.
- A mock proves how the code calls a collaborator, never that the collaborator accepts the call. Say so in the report when the real boundary was not exercised.

## Isolation

| Source of leakage | Control |
|---|---|
| Time | Pass a clock or a "now" value into the code and supply a fixed one in the test; where that seam is missing, patch the time function in the module under test. Use a time-freezing library only when the repository already has one. Never wait with a real `sleep`. |
| Randomness | Pass a seeded `random.Random(seed)` or fixed values. Print the seed when a test generates data so a failure can be replayed. |
| Environment variables | pytest `monkeypatch.setenv` and `delenv`; unittest `mock.patch.dict(os.environ, {...})`. Both restore the previous state. |
| Filesystem | pytest `tmp_path`, a temporary directory unique to each test; unittest `tempfile.TemporaryDirectory()` with cleanup. Never write inside the repository tree or to a fixed path under the system temp directory. |
| Network | No real network in unit tests: fake the client the code owns. Integration tests reach only local or explicitly approved targets. Use a socket-blocking plugin only when the repository already has one. |
| Global state | Module-level caches, singletons, registries, `sys.modules`, the working directory, logging configuration and locale: restore each in teardown, or move the state behind a fixture that builds a fresh instance. |
| Order | Each test builds what it needs. Check by running a test alone and by running the suite in another order; use a random-order plugin only when the repository already has one. |
| Shared external resources | A unique name per test or per worker (a schema, a queue, a key prefix), so parallel runs do not collide. |

A test that passes only after another test has run, or fails only in the full suite, has an isolation defect. Find the shared state. Do not pin the order, and do not add a retry.

## Async tests

- Use what the repository uses: `unittest.IsolatedAsyncioTestCase` (standard library, Python 3.8 and later), pytest-asyncio, or the AnyIO pytest plugin. Do not add another async plugin beside it.
- pytest-asyncio has two modes. Its default is `strict`, where async tests and fixtures must be marked explicitly; `auto` treats them as asyncio without marks. Read `asyncio_mode` in the configuration before writing a test.
- Loop scope decides which tests and fixtures share an event loop (`asyncio_default_fixture_loop_scope` and `asyncio_default_test_loop_scope` in current pytest-asyncio). An async fixture used from a test running on a different loop fails in confusing ways. Match the repository's setting, and do not widen the scope to make one test pass.
- Test cancellation and timeouts on purpose: cancel the task and assert that cleanup ran and that `CancelledError` propagated; force a deadline with a tiny timeout around an awaitable that never finishes. Avoid real sleeps longer than a few milliseconds.
- Never call `asyncio.run` inside a test that already runs on a loop, and never share a client or connection across loops.
- Every task a test starts must be finished or cancelled and awaited before the test returns. A warning about a destroyed pending task or a coroutine that was never awaited is a failure to investigate.

## Reproducing a failure

1. Capture the failure exactly: the command, the full traceback or wrong output, the interpreter and dependency versions.
2. Write the smallest test that shows it, at the lowest layer that can.
3. Run it and read why it fails. It must fail on the assertion about the defect, with the same exception or wrong value as the report. A failure from an import error, a missing fixture or a typo proves nothing.
4. Only then change the code. Run the same test again without editing it, then the neighbouring tests.
5. Keep the test as the regression test, named for the behavior and not for a ticket number alone.

If the failure will not reproduce, say so and report what was tried. A fix without a reproduction is a hypothesis. For a failure that comes and goes, look for the uncontrolled input in the isolation table and make it deterministic; run the test repeatedly to measure the failure rate before and after.

## What not to do

- Do not remove, skip or expected-fail a failing test, or relax its assertion, to make a run pass. If the test is wrong, show why from the requirement and have the owner of the behavior agree.
- Do not change production behavior from a test-writing task; report the defect.
- Do not assert on log wording, private attributes or call order unless that is the contract.
- Do not report a test as passing unless it ran. Record the command, the exit code, and every skip with its reason.
