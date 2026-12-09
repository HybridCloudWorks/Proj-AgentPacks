# asyncio at runtime: when to use it, cancellation, timeouts and cleanup

Verified on 2026-12-08 against the pages listed under Sources, which documented Python 3.15 on that date. Every version stated here is the first release that has the feature. Follow the repository's `requires-python`: an API newer than the lowest supported version is not available, whatever the current documentation shows. A repository on Trio or AnyIO follows that framework's rules for task groups and cancellation; this file covers asyncio.

## Is asyncio the right tool

Decide from measurement, in this order.

1. No measured need for concurrency, or the limit is one downstream resource: write sequential code.
2. Compare wall-clock time with CPU time for the slow path. `time.process_time()` covers every thread of this process and no child process, so work sent to a process pool or a subprocess shows as waiting here; measure it inside the worker.
   - Mostly waiting (network, database, disk, subprocess): I/O-bound. asyncio fits when the codebase is already async or must hold many connections at once, and async clients exist. In a synchronous codebase that needs a few calls in parallel, a `ThreadPoolExecutor` is the smaller change.
   - Mostly computing in Python: CPU-bound. asyncio does not make it faster, and a coroutine that computes without awaiting stalls every other task on the loop. Reduce the work first, then move it to a `ProcessPoolExecutor`. Threads help only for code that releases the GIL or on a free-threaded runtime.
3. Mixed: the loop handles I/O; blocking calls go to `asyncio.to_thread` (3.9); CPU-heavy calls go to a process pool through `loop.run_in_executor`.

A concurrency defect is not by itself a reason to rewrite with asyncio. Shared state mutated without a lock, an unbounded queue or a missing timeout are fixed where they are.

## Keeping the loop responsive

- One blocking call in a coroutine blocks every task: a synchronous HTTP or database client, `time.sleep`, large file reads, heavy parsing or compression, a `subprocess.run`.
- Find them with asyncio debug mode: `asyncio.run(main(), debug=True)`, the `PYTHONASYNCIODEBUG=1` environment variable, or Python Development Mode. Debug mode logs callbacks that take longer than 100 milliseconds (`loop.slow_callback_duration`) and raises when a non-thread-safe API is called from the wrong thread.
- Python 3.14 adds `python -m asyncio ps PID` and `python -m asyncio pstree PID`, which list the tasks of a running process. Attaching to another process needs operating-system privileges and belongs in an authorized environment only.
- Offload with `asyncio.to_thread` for blocking I/O. The thread pool is bounded, so a burst of offloaded calls queues; size it deliberately, and never offload from inside a lock other tasks need.

## Task ownership

- Every task has an owner that awaits it and handles its exception. The event loop keeps only a weak reference to a task: keep the result of `asyncio.create_task()` in a variable or a set (discarding it in a done callback), or the task can be garbage collected before it finishes.
- `asyncio.TaskGroup` (3.11) gives the owner for free: `async with` waits for every task in the group. When one task fails with anything other than `CancelledError`, the group cancels the remaining tasks, waits for them, and raises the failures together in an `ExceptionGroup`, handled with `except*` (3.11).
- Before 3.11 use `asyncio.gather` with explicit cancellation of the remaining tasks in a `finally` block, or the repository's own helper. Plain `gather` does not cancel the other awaitables when one fails.
- Bound fan-out with a semaphore or a fixed set of workers reading a bounded `asyncio.Queue`. An unbounded `create_task` per item moves the overload to the downstream system and to memory.

## Cancellation

- `task.cancel()` is a request. `CancelledError` is raised inside the task at its next `await`. Code between two awaits is never interrupted, and a task that never awaits cannot be cancelled.
- `CancelledError` derives from `BaseException` (since 3.8), so `except Exception` lets it through. A bare `except:` or `except BaseException` catches it: check those handlers.
- Catch it only to clean up, then re-raise. A coroutine that swallows it breaks `TaskGroup`, `asyncio.timeout` and every caller that is waiting for the cancellation to finish.
- Put cleanup in `finally` or in an `async with`. Cleanup that awaits can be cancelled again by a second request, so keep it short and bounded, and make it safe to run twice.
- After cancelling a task, await it. Cancellation is complete when the task has finished, not when `cancel()` returns.
- Decide what happens to work in flight at shutdown and write it down: drained, checkpointed or cancelled. From 3.11, `asyncio.run` and `asyncio.Runner` handle Ctrl-C by cancelling the main task and raising `KeyboardInterrupt` after that task finishes, so its `finally` blocks and context managers run. Before 3.11 `KeyboardInterrupt` is raised wherever the loop happens to be, so do not rely on that cleanup when 3.10 or lower is supported.
- Work offloaded with `asyncio.to_thread` or `run_in_executor` keeps running after the awaiting task is cancelled; only the wait is abandoned. A thread stops only cooperatively: give the function a `threading.Event` to check, or a timeout on its own blocking calls. A `ProcessPoolExecutor` future can be cancelled only before it starts.

## Timeouts

- `asyncio.timeout(seconds)` and `asyncio.timeout_at(when)` (3.11) are async context managers. On expiry they cancel the current task, turn the resulting `CancelledError` into `TimeoutError`, and that error is caught outside the `async with` block.
- `asyncio.wait_for(aw, timeout)` exists in every supported version and is the choice below 3.11. On timeout it cancels the awaitable and waits for that cancellation to complete, so the total wait can exceed the timeout. Since 3.11 it raises the built-in `TimeoutError`, of which `asyncio.TimeoutError` is an alias.
- Use two budgets: one deadline for the whole operation, and a shorter timeout for each attempt inside it. Retries stop when the overall deadline is reached.
- A timeout cancels; it does not undo. State what a timed-out call may have left behind (a request that still reached the server, a partial write) and whether a retry is safe.

## Shielding

- `asyncio.shield(aw)` keeps the inner awaitable running when the outer task is cancelled. The outer `await` still raises `CancelledError`.
- The shielded work now needs an owner: keep a reference to the inner task and make sure something awaits it and handles its result, or it becomes a leaked task.
- Shield one short critical step, such as committing a transaction or releasing a lease. Never shield a whole workflow: that turns cancellation and shutdown into a hang.

## Cleanup

- Connections, sessions, locks and pools are held in `async with`. For a varying number of them use `contextlib.AsyncExitStack` (3.7), closed with `aclose()`.
- An async generator left early (a `break`, an exception, or cancellation in the consumer) is not finalised at that point. Wrap it in `contextlib.aclosing()` (3.10) or call `aclose()` in a `finally` block so its own cleanup runs deterministically.
- `asyncio.run()` manages the loop, finalises asynchronous generators and closes the default executor when it returns (executor shutdown since 3.9). It cannot be called while another loop is running in the same thread. `asyncio.Runner` (3.11) does the same for several top-level calls. Code that drives a loop by hand must do this cleanup itself.
- Executors the code creates are shut down by the code: `with` or `shutdown(wait=True)`, and `cancel_futures=True` (3.9) to drop work that has not started.
- Test the unhappy paths: cancellation during I/O, a timeout, a full queue, an exception in one of several tasks, and that the connection or lock was released each time.

## Threads and the loop

Almost all asyncio objects are not thread-safe. From another thread, schedule a callback with `loop.call_soon_threadsafe()` or a coroutine with `asyncio.run_coroutine_threadsafe()`, which returns a `concurrent.futures.Future`. Do not share a loop, a client session or a connection between threads or between event loops.

## Version gates

| Feature | First version |
|---|---|
| `CancelledError` derives from `BaseException` | 3.8 |
| `asyncio.to_thread`; `asyncio.run` shuts down the default executor; `shutdown(cancel_futures=...)` | 3.9 |
| `contextlib.aclosing` | 3.10 |
| `asyncio.TaskGroup`, `asyncio.timeout`, `asyncio.timeout_at`, `asyncio.Runner`, `Task.uncancel`, `Task.cancelling`, `ExceptionGroup` and `except*` | 3.11 |
| `asyncio.run` and `asyncio.Runner` turn Ctrl-C into cancellation of the main task | 3.11 |
| `asyncio.eager_task_factory` (tasks start synchronously, which can change the order of execution) | 3.12 |
| `python -m asyncio ps` and `pstree`; `concurrent.futures.InterpreterPoolExecutor` | 3.14 |
| `TaskGroup.cancel()` | 3.15 |

`Task.uncancel()` is meant for asyncio's own internals and for libraries that build structured-concurrency primitives; application code rarely needs it.

## Sources

Fetched 2026-12-08:

- https://docs.python.org/3/library/asyncio-task.html (TaskGroup, timeouts, shield, to_thread, cancellation, create_task)
- https://docs.python.org/3/library/asyncio-runner.html (handling keyboard interruption, added in 3.11)
- https://docs.python.org/3/library/time.html (`process_time` is process-wide)
- https://docs.python.org/3/library/asyncio-dev.html
- https://docs.python.org/3/library/contextlib.html
- https://docs.python.org/3/library/concurrent.futures.html
- https://docs.python.org/3/library/threading.html
- https://docs.python.org/3/whatsnew/3.14.html (asyncio command-line introspection)

Not re-checked against a page on that date, stated from long-standing documented behavior: that plain `asyncio.gather` leaves the other awaitables running when one fails, the 3.8 version for `CancelledError` deriving from `BaseException`, `asyncio.TimeoutError` being an alias of `TimeoutError` from 3.11, `ExceptionGroup` and `except*` in 3.11, that a function offloaded to a thread keeps running after its awaiting task is cancelled, and where `KeyboardInterrupt` is raised before 3.11. Confirm these for the repository's Python version when a decision depends on them.
