# Choosing a measurement tool

Standard-library facts were verified on 2026-12-08 against the pages listed under Sources, which documented Python 3.15 on that date. Follow the repository's `requires-python`: a tool that arrived in a later release is not available on an older runtime. Third-party tools named here (py-spy, pyperf, pytest-benchmark) were not verified against their documentation; read the version the repository pins before using an option.

## Order of preference

1. A tool the repository already uses: a benchmark suite, a profiler in the development dependencies, an existing dashboard or trace.
2. The standard library, which needs no installation.
3. A third-party tool. Installing one is an unverified installation under the pack's contract and needs approval first. State the tool, its source and why the first two options do not answer the question.

Attaching to a running process, profiling in production and generating load against a shared system are consequential actions that need authority for the exact target. Profiles, heap snapshots and traces can contain request data, credentials and file paths: keep them local, and redact before sharing.

## Pick by the type of problem

| The question | Tool | What to know |
|---|---|---|
| Is it slow because it computes or because it waits? Answer this first. | `time.perf_counter()` for wall-clock time and `time.process_time()` for CPU time around the same code | Wall time far above CPU time means waiting (I/O, a lock, a sleep, another service): a CPU profile will not show the cause. The two close together means computing. `process_time()` adds up every thread of this process and counts no child process, so CPU-bound work in a subprocess or a process pool looks like waiting: add the children's CPU time (the `children_user` and `children_system` fields of `os.times()` on Unix, or `resource.getrusage(resource.RUSAGE_CHILDREN)`, which is Unix-only; both cover only children that have ended and been waited for. On Windows those `os.times()` fields are always zero and `resource` does not exist, so measure inside the child process or use a per-process API the repository already has) or measure inside the worker. `time.thread_time()` (3.7) gives one thread's CPU time. |
| Where does CPU time go in a run that can be repeated on demand? | Deterministic (tracing) profiler: `python -m cProfile -o out.prof script.py`, then `pstats` sorted by cumulative and by own time. From 3.15 the same profiler is `profiling.tracing`, and `cProfile` stays as an alias. | It records every call, so call counts are exact. Its overhead inflates code that makes many small calls, so use it to rank functions and never quote its timings as a benchmark. The pure-Python `profile` module is deprecated from 3.15. |
| Where does time go in a process that is already running, or that cannot be restarted or slowed down? | Sampling profiler. From 3.15: `python -m profiling.sampling attach PID`, or `run script.py`. Before 3.15 there is none in the standard library; py-spy is the usual third-party one, if the environment already has it or its installation is approved. | Sampling has little overhead and gives proportions, not exact counts; short functions can be missed and small differences are noise. Attaching needs operating-system privileges. On Linux: root, `CAP_SYS_PTRACE`, or a Yama `ptrace_scope` of 0, which lets a process attach to another process of the same user (the usual default of 1 allows only a parent to attach, and changing it is a system setting that needs approval). On macOS: root or the debugger entitlement. On Windows: administrator rights or `SeDebugPrivilege`. `profiling.sampling` must run on the same Python minor version and the same build (free-threaded or standard) as the target. |
| What is allocating memory, or why does memory grow? | `tracemalloc`: start it early (`tracemalloc.start(nframe)`, `-X tracemalloc` or `PYTHONTRACEMALLOC`), take a snapshot at two points under a steady workload, and read `snapshot.compare_to(earlier, "lineno")`. Peak use: `get_traced_memory()` returns the current and peak traced sizes, and `reset_peak()`, added in 3.9, restarts the peak. | It sees memory blocks allocated by Python after tracing started. Memory an extension allocates itself does not appear, so also record process memory (RSS) from the operating system. Storing more frames costs more memory and CPU, so do not time a run that is being traced. |
| Is this small piece of code faster than that one? | `timeit`: `python -m timeit -s "setup" "statement"`, or `timeit.repeat`. Use pyperf or pytest-benchmark when the repository already has it. | `timeit` turns the garbage collector off while timing and repeats five times by default. Report the minimum and the whole spread. A micro-benchmark says nothing about the whole program: confirm the gain on the real workload. |
| Is the event loop being blocked? | asyncio debug mode (`asyncio.run(main(), debug=True)` or `PYTHONASYNCIODEBUG=1`) logs callbacks slower than 100 milliseconds. 3.14 adds `python -m asyncio ps PID`. 3.15 adds `profiling.sampling --async-aware`, which the documentation's option restrictions list as incompatible with `--native`, `--no-gc`, `--all-threads`, `--mode=cpu` and `--mode=gil`; its `--mode` entry also lists `--mode=exception` as incompatible, so use the default wall mode with it. | A blocking call inside a coroutine shows as latency in every other task, not in the one that caused it. |
| Are threads waiting on each other or on the GIL? | From 3.15, `profiling.sampling` run once per mode with `--mode=wall`, `--mode=cpu` and `--mode=gil`, and the results compared; these runs are without `--async-aware`, which is incompatible with the cpu, gil and exception modes. Before that, wall time against CPU time per thread, and lock wait time measured in the code. | Threads do not speed up CPU-bound pure-Python code on the default build, so a thread pool that shows no gain is expected there. |
| Is the time in the database? | The database's own evidence: the driver's or ORM's query log with timings, the number of queries per request (to find N+1 patterns), and the query plan (`EXPLAIN`) on an isolated database with representative data. | A Python profiler shows time inside the driver call and nothing about why the query is slow. Plan variants that execute the statement really run it, including writes: use them on isolated data only. Database semantics, indexing and pooling belong to the database engineering skill. |
| Is start-up or import time the cost? | `python -X importtime` | It prints the time each import took, including nested imports. |
| Is it a remote call, or the cost of an agent run? | Existing traces and metrics: time per call, number of calls, payload and context size, retries. | Count calls before timing them. A redundant call removed is worth more than a faster one. |

## Making the numbers mean something

- Workload: fix the inputs, data size, concurrency and configuration, and write them down. A result holds for that workload only.
- Environment: the same machine, interpreter build and dependency versions for the baseline and the change. Note anything else running on the machine. A laptop on battery, a shared CI runner and a container with a CPU limit all change the result.
- Warm up before measuring (caches, connection pools, lazy imports), unless cold start is the thing being measured.
- Repeat. Report the number of runs and their spread: minimum, median and a high percentile for latency, or the range for throughput and memory. One run is an anecdote.
- Alternate baseline and candidate runs where possible, so drift affects both.
- A difference smaller than the run-to-run variation is not a result. Report it as no measurable change.
- A profiler changes what it measures. Take the baseline and the after measurement without the profiler attached, using the same harness.

## Reading a profile

- Sort by own time to find where the work happens, and by cumulative time to find which call path leads there.
- State the dominant cost as a share of the total, for example "62% of wall time in JSON encoding, called once per row". If the largest item is a small share, there is no single bottleneck: say that before proposing a broad rewrite.
- Check call counts. A cheap function called a million times points at the algorithm or the loop around it, not at the function.
- Change one thing, then measure again. Two changes measured together cannot be attributed.

## Sources

Fetched 2026-12-08:

- https://docs.python.org/3/library/profiling.html (choosing a profiler; profilers are not benchmarks)
- https://docs.python.org/3/library/profile.html (deprecation of `profile`; `cProfile` as an alias)
- https://docs.python.org/3/library/profiling.sampling.html (privileges; the `--async-aware` option restrictions name five options, and the `--mode` entry adds the exception mode)
- https://docs.python.org/3/library/tracemalloc.html
- https://docs.python.org/3/library/timeit.html
- https://docs.python.org/3/library/time.html (`process_time`, `thread_time`), https://docs.python.org/3/library/os.html#os.times (the children fields; zero on Windows) and https://docs.python.org/3/library/resource.html (`RUSAGE_CHILDREN`)
- https://docs.python.org/3/library/asyncio-dev.html and https://docs.python.org/3/whatsnew/3.14.html (asyncio debug mode and `python -m asyncio ps`)

Not re-checked against a page on that date, stated from long-standing documented behavior: the exact `python -m cProfile -o` command line and `pstats` sorting, and `python -X importtime`.
