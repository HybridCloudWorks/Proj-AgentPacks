# CPython runtime: execution, imports, memory and concurrency choices

Verified on 2026-12-08 against the pages listed under Sources, which documented Python 3.15 on that date. Every version stated here is the first release that has the feature. Read the repository's `requires-python`, CI matrix and deployment runtime first: the lowest supported version decides what may be used, whatever the newest documentation shows. This file describes CPython; other implementations differ.

## How code runs

- CPython compiles source to bytecode and an interpreter loop evaluates it. On the default build a global interpreter lock (GIL) lets one thread run Python bytecode at a time. The interpreter offers to switch threads between bytecode instructions, at an interval set by `sys.setswitchinterval()`.
- Blocking I/O and many C extensions release the GIL while they wait or compute, which is why threads help I/O-bound work and some native computation, and do not speed up CPU-bound pure-Python code on the default build.
- Free-threaded build: an optional build with the GIL disabled, available since 3.13 (PEP 703) and officially supported since 3.14 (PEP 779). It is not the default build. Importing a C extension that is not marked as supporting free threading can switch the GIL back on, with a warning. Single-threaded code runs somewhat slower on it. Check the running process with `sys._is_gil_enabled()` (3.13 and later) and the build with `sysconfig.get_config_var("Py_GIL_DISABLED")`. Never assume it: target it only when the deployment runtime is that build and every extension in use supports it.

### What is atomic

- On the default build one bytecode instruction, and the C code it reaches, runs without another Python thread interleaving. Single operations on built-in types such as `L.append(x)`, `x = L.pop()`, `D[k] = v` and `D1.update(D2)` therefore behave atomically. Two caveats: an operation that replaces or removes an object can run that object's `__del__` when its reference count reaches zero, and a key with a user-defined `__hash__` or `__eq__` runs Python code inside the dict or set operation, so other threads can interleave there. When in doubt, use a lock.
- Operations that read and then write do not: `i = i + 1`, `D[k] = D[k] + 1`, `L.append(L[-1])`, `L[i] = L[j]`, and every check-then-act sequence such as `if k not in d: d[k] = ...`.
- On the free-threaded build the built-in `dict`, `list` and `set` use internal locks to give similar behavior, and the documentation recommends `threading.Lock` or another primitive over relying on those internal locks.
- Rule for both builds: state shared between threads and mutated by more than one single operation is guarded by a lock or handed over through a `queue.Queue`. "It worked under the GIL" is not a design.

## Imports

- `import` checks `sys.modules` first. A module is placed in `sys.modules` before its code runs, and its top-level code runs once per process.
- Import-time side effects (network calls, file I/O, reading configuration, starting threads, registering handlers) run for every importer: tests, tools, and every worker process started with the spawn or forkserver method. Keep top-level code to definitions and cheap constants; put effects behind a function or an `if __name__ == "__main__":` block.
- Circular imports follow from the rule above. While `a` is still executing, `b` can import `a` and receive the partly initialised module. `import a` followed by a later `a.name` works; `from a import name` fails if `name` is not bound yet. Fix the dependency: move the shared definitions to a third module, or import inside the function that needs it. An import needed only for annotations can sit under `if TYPE_CHECKING:`. Reordering imports until the error goes away leaves the cycle in place.
- A file run as a script is the module `__main__`. Importing the same file by its real name creates a second, distinct module object with its own globals, so module-level state is duplicated.
- If an import fails, only the failing module is removed from `sys.modules`; modules it imported successfully stay loaded.

## Memory

- Reference counting frees an object as soon as its last reference goes. That timing is a CPython detail: never rely on it to close files, sockets or locks; use `with`.
- Reference cycles are freed later by the cyclic garbage collector (`gc`). A cycle that holds a large buffer or an OS resource delays its release until a collection runs.
- `__slots__` removes the per-instance `__dict__`, which saves memory when there are very many instances. Costs: no attributes outside the declared slots, no weak references unless `__weakref__` is a slot, and every class in the inheritance chain must define slots to get the saving. `@dataclass(slots=True)` needs 3.10.
- Generators and iterators process a stream one item at a time and keep memory flat; `list(...)`, `sorted(...)` and reading a whole file hold everything at once. A suspended generator keeps its frame and locals alive until it finishes or `close()` is called, so close one that is abandoned early (`contextlib.closing`).
- `weakref` (`WeakValueDictionary`, `WeakSet`, `weakref.finalize`) lets a cache or registry refer to objects without keeping them alive. Several built-in types such as `list`, `dict`, `int`, `str` and `tuple` cannot be weakly referenced directly.

### How long-lived processes leak

A Python leak is almost always a reference that something still holds:

- Module-level or class-level dicts, lists and sets that only grow, including caches without a size limit (`functools.cache`, `lru_cache(maxsize=None)`), and `lru_cache` on a method, which keeps each cached `self` alive for as long as its entry stays in the cache.
- Listeners, callbacks, signal handlers and log handlers that are registered and never removed.
- Stored exceptions and tracebacks: a traceback holds every frame and each frame's locals.
- Background tasks, futures or threads kept in a collection after they finish, and queues with no size limit.
- Closures and bound methods that capture a large object.
- Native memory held by an extension, which Python-level tools do not see.

Confirm with measurement, not by reading code: take `tracemalloc` snapshots under a steady workload and compare them. Process memory (RSS) can stay high after objects are freed because allocators keep freed memory for reuse, so track Python allocations and RSS as separate numbers.

## Choosing a concurrency model

Work through this in order. Do not start from "use asyncio".

1. Is there a measured need? If the work is small, strictly ordered, or limited by one downstream resource (a rate limit, a single connection, a lock), plain sequential code is the right answer. It is the easiest to test and debug, and concurrency would only queue in front of the same limit.
2. Classify the dominant cost by measuring wall-clock time against CPU time. `time.process_time()` counts every thread of this process and no child process, so CPU-bound work done in a subprocess or a process pool looks like waiting from the parent: add the children's CPU time (the `children_user` and `children_system` fields of `os.times()` on Unix, or `resource.getrusage(resource.RUSAGE_CHILDREN)`, which is Unix-only; both cover only children that have ended and been waited for. On Windows those `os.times()` fields are always zero and `resource` does not exist, so measure inside the child process or use a per-process API the repository already has) or measure inside the worker. Mostly waiting on network, disk, a database or a subprocess is I/O-bound. Mostly executing Python bytecode is CPU-bound. CPU time spent inside a native library that releases the GIL behaves like I/O-bound work for this decision.
3. I/O-bound:
   - The codebase is already async, or it must hold many connections open at once, and async client libraries exist for what it calls: asyncio, or the repository's async framework.
   - The codebase is synchronous, the libraries block, and the number of simultaneous operations is modest: a `ThreadPoolExecutor`. Do not convert a synchronous codebase to async for a few parallel calls.
4. CPU-bound in Python:
   - First remove work: a better algorithm or data structure, a vectorised or native library, caching with a correct invalidation rule.
   - Then use processes: `ProcessPoolExecutor`. Costs are process start-up, pickling every argument and result, and memory per worker; they pay off for chunks of work that are large compared with that overhead.
   - Threads give CPU parallelism for Python code only on a free-threaded runtime (see above).
   - Subinterpreters (`concurrent.futures.InterpreterPoolExecutor`, `concurrent.interpreters`, both 3.14) run in one process with a GIL per interpreter. Arguments and results are pickled, and many third-party extension modules do not support multiple interpreters yet. Consider them only when the minimum supported version is 3.14 and the dependencies are confirmed to work.
   - asyncio does not make CPU-bound code faster. A coroutine that computes without awaiting blocks every other task on the loop.
5. Mixed: keep the event loop for I/O, send blocking calls to threads (`asyncio.to_thread`, 3.9) and CPU-heavy calls to a process pool (`loop.run_in_executor`).
6. Whatever the model: bound the concurrency (pool size, semaphore, queue size), define who cancels and who cleans up, and measure before and after. More workers than the downstream system can serve makes things slower.

## Threads

- Guard shared mutable state with `threading.Lock`, using `with lock:`. Use `RLock` only when the same thread must re-enter. Keep critical sections short, avoid blocking I/O or callbacks into unknown code while holding a lock, and take multiple locks in one fixed order.
- Prefer handing work and results over a `queue.Queue`, which is thread-safe and can be bounded, to sharing objects. `threading.local` and `contextvars` hold per-thread and per-context state.
- `ThreadPoolExecutor`: use it as a context manager so it is shut down. An exception in a submitted call is stored in its future and is raised only by `future.result()`; a future nobody reads loses its error. A task that waits on another future from the same pool can deadlock when no worker is free.
- A thread cannot be killed, stopped or interrupted from outside. Cancellation is cooperative: pass a `threading.Event`, check it at safe points, and give every blocking call a timeout so the check is reached. `Future.cancel()` only prevents a call that has not started.
- Daemon threads are stopped abruptly at interpreter exit without running cleanup. For work that holds files, transactions or connections, use a non-daemon thread and signal it to stop.
- Most asyncio objects are not thread-safe. From another thread use `loop.call_soon_threadsafe()` or `asyncio.run_coroutine_threadsafe()`.

## Processes

Default start method of `multiprocessing` and `ProcessPoolExecutor`:

| Platform | Python 3.8 to 3.13 | Python 3.14 and later |
|---|---|---|
| Windows | spawn (the only method available) | spawn |
| macOS | spawn (fork was the default before 3.8) | spawn |
| Linux and other POSIX | fork | forkserver, where the platform can pass file descriptors over Unix pipes |

- From 3.14, fork is not the default on any platform. From 3.15.1 the default falls back to spawn when there is no writable temporary directory, which forkserver needs. Since 3.12, forking a process that has several threads raises a `DeprecationWarning`, because forking a multithreaded process is unsafe.
- Do not depend on the default. Choose a method with `multiprocessing.get_context("spawn")` (or another) and pass it as `mp_context`, and write code that works under spawn, which behaves the same on every platform.
- Under spawn the child is a fresh interpreter; under forkserver it is forked from a clean server process. In both the child does not inherit the parent's state, and the main module is imported again. So: guard the entry point with `if __name__ == "__main__":`; define worker functions at the top level of an importable module (no lambdas, closures or functions typed into a REPL); make every argument and result picklable; do not expect globals changed in the parent after import to be visible in the child. Import-time side effects run again in every worker.
- Pickling limits: open files, sockets, locks, database connections and generators are not picklable. Create those inside the worker, for example in the pool's `initializer`. Large arguments and results are copied through a pipe on every call, so send a path or a key in place of the data where that is possible.
- A worker that dies (killed, out of memory, a crash in native code) breaks the pool: pending futures raise `BrokenProcessPool` and the pool must be recreated. `max_tasks_per_child` (3.11) recycles workers to limit growth; it is incompatible with fork.
- Shut down with the context manager or `shutdown(wait=True)`; `cancel_futures=True` (3.9) drops work that has not started. Running tasks are not interrupted. `terminate_workers()` and `kill_workers()` exist from 3.14. Avoid `Process.terminate()` on a process that uses shared locks, queues or pipes, because it can leave them broken.
- Remove every item a child put on a `multiprocessing.Queue` before joining that child, or the join can deadlock.
- Calling executor or future methods from inside a function submitted to a `ProcessPoolExecutor` deadlocks.

## Resource cleanup

- Anything with a lifetime is owned by a `with` block or by an object with a documented `close()`. `try`/`finally` is the fallback. `__del__` is not a cleanup mechanism.
- A varying number of resources, or resources acquired conditionally: `contextlib.ExitStack` (3.3). It unwinds in reverse order and closes those already entered when a later one fails. `pop_all()` hands the open resources to a new owner once setup has succeeded. `AsyncExitStack` (3.7) is the async form and is closed with `aclose()`.
- Executors: shut down explicitly or use `with`. An executor created per request and never shut down leaks threads or processes.
- Async generators that may be left before they finish: wrap them in `contextlib.aclosing()` (3.10) or call `aclose()`.
- Cleanup must run when the block is left by an exception, by cancellation or by a timeout. Test that path.

## Version gates

Use a feature only when the repository's lowest supported Python has it. Otherwise use the older equivalent or a guarded code path, and say so in the change.

| Feature | First version |
|---|---|
| `asyncio.to_thread`; `Executor.shutdown(cancel_futures=...)` | 3.9 |
| `contextlib.aclosing`; `@dataclass(slots=True)` | 3.10 |
| `asyncio.TaskGroup`, `asyncio.timeout`, `asyncio.Runner`; `ExceptionGroup` and `except*`; `ProcessPoolExecutor(max_tasks_per_child=...)`; `contextlib.chdir` | 3.11 |
| `tarfile` extraction filters (`filter="data"`), also backported to security releases of older versions: test with `hasattr(tarfile, "data_filter")`, not the version number | 3.12 |
| Optional free-threaded build; `sys._is_gil_enabled()` | 3.13 |
| Free-threaded build officially supported; forkserver as the POSIX default start method; `InterpreterPoolExecutor` and `concurrent.interpreters`; `tarfile` extraction defaults to the `data` filter (earlier versions behave as `fully_trusted`, so pass `filter="data"` explicitly while 3.13 or lower is supported) | 3.14 |
| `profiling.tracing` and `profiling.sampling`; the pure-Python `profile` module deprecated, with `cProfile` kept as an alias | 3.15 |

No `tarfile` filter makes an untrusted archive safe to extract without inspecting it first.

## Sources

Fetched 2026-12-08:

- https://docs.python.org/3/faq/library.html (thread-safe mutations; the GIL; free-threading status)
- https://docs.python.org/3/howto/free-threading-python.html
- https://docs.python.org/3/library/threading.html
- https://docs.python.org/3/library/multiprocessing.html (start methods; programming guidelines)
- https://docs.python.org/3/library/time.html (`process_time` is process-wide), https://docs.python.org/3/library/os.html#os.times (the children fields; zero on Windows) and https://docs.python.org/3/library/resource.html (`RUSAGE_CHILDREN`)
- https://docs.python.org/3/library/concurrent.futures.html
- https://docs.python.org/3/library/concurrent.interpreters.html
- https://docs.python.org/3/library/contextlib.html
- https://docs.python.org/3/library/tarfile.html
- https://docs.python.org/3/library/asyncio-task.html and https://docs.python.org/3/library/asyncio-dev.html
- https://docs.python.org/3/library/profiling.html
- https://docs.python.org/3/reference/import.html
- https://docs.python.org/3/whatsnew/3.14.html

Not re-checked against a page on that date, stated from long-standing documented behavior: the Memory section (reference counting, the cyclic collector, `__slots__`, generators, `weakref`), the version given for `@dataclass(slots=True)`, `ExceptionGroup` and `except*`, the circular-import and `TYPE_CHECKING` guidance, the statement that blocking I/O releases the GIL, and that a user-defined `__hash__` or `__eq__` runs inside a dict or set operation. Confirm these against the documentation for the repository's Python version when a decision depends on them.
