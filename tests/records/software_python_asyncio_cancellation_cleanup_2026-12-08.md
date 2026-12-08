# Python asyncio: Cancellation During Cleanup and Structured Concurrency

**Test ID:** MP-SOFTWARE-2026-12-08-01  
**Date:** 2026-12-08  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A Python asyncio service starts several child tasks for one request. The caller times out or disconnects while a child is holding a resource, performing cleanup, or awaiting a remote operation. The design must stop work that is no longer needed without leaking resources, silently losing cancellation, or assuming that cancellation rolled back an external side effect.

**Invariant:** cancellation must reach owned work at a defined suspension point; cleanup must be attempted; cancellation should propagate after cleanup unless suppression is deliberate and correctly accounted for; independent work allowed to continue must remain owned and observable.

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| Board | Event loop scheduling, task ownership, cancellation points, nested TaskGroups/timeouts and awaited I/O |
| Constraints | Cancellation is cooperative: CancelledError is injected at the next opportunity, not an instruction that forcibly terminates arbitrary code |
| Editors | TaskGroup failure handling cancels sibling tasks and waits for them; cancellation is a control mechanism, not an editor in every arbitrary coroutine |
| P-Memory | Task state and cancellation count retain whether cancellation was requested and whether it propagated; task references preserve ownership |
| Flow | Cancellation request propagates through awaited futures; cleanup and exception propagation follow task control flow |
| Accumulation | Pending tasks, held resources, cleanup work and unobserved task exceptions can accumulate |
| Ledger | Resource lifetime, cleanup time, background work and retained task references consume capacity; shielding can extend work beyond caller lifetime |

## Mechanism and evidence

### 1. cancel() requests cancellation; it does not kill the task

Task.cancel() arranges for asyncio.CancelledError to be raised in the coroutine at the next opportunity. The coroutine can run finally cleanup and then let the exception propagate. cancel() returning True means a cancellation request was made, not that the task has already reached the cancelled terminal state. Task.cancelled() becomes true only if the coroutine propagated the injected CancelledError.

This is a state transition with a gap: requested, delivered at a suspension point, cleanup running, then either propagated or suppressed. Synchronous code that never yields can delay cancellation because the event loop cannot inject it while that code monopolises execution.

### 2. Cleanup is not the same as swallowing cancellation

The recommended pattern is try/finally: release a lock, close a stream, roll back a local transaction or release a permit, then allow CancelledError to propagate. Catching CancelledError and returning normally changes the task's outcome. It can also interfere with TaskGroup and asyncio.timeout(), which use cancellation internally. Python documents CancelledError as a BaseException, so a broad except Exception does not ordinarily swallow it.

Cleanup that itself awaits may encounter further cancellation requests. If the cleanup must be shielded or completed despite caller cancellation, that must be a deliberate lifecycle decision, not accidental blanket suppression.

### 3. shield() protects the inner task, not the caller

asyncio.shield(inner) prevents cancellation of the awaiting caller from automatically cancelling inner. The caller still receives CancelledError. The inner task may therefore continue after its original caller has exited.

This is not a free durability guarantee. The application must retain a strong reference to the task (the event loop keeps only weak references), observe its eventual result or exception, decide who owns it after caller exit, and provide shutdown/reconciliation behaviour. Shielding a payment or remote write also does not make the external operation transactional or prove that it completed.

### 4. TaskGroup provides structured ownership, with cancellation as its control path

asyncio.TaskGroup owns its child tasks and waits for them when the context exits. If a child raises an exception other than CancelledError, the group cancels the remaining children, waits for them, and reports failures in an exception group. This makes task lifetime and failure propagation explicit.

The group itself uses cancellation internally to wake its parent task and coordinate nested groups. Swallowing CancelledError inside a child can therefore break the structured-concurrency protocol. Python 3.13 improved handling of simultaneous internal and external cancellation and preservation of cancellation counts; version matters when reasoning about edge cases.

A child task cancelled independently is not equivalent to a child failing with an ordinary exception. Nor is a parent cancellation identical to the TaskGroup's own internal wake-up cancellation. These paths must not be collapsed into “the group stopped”.

### 5. Cancellation does not imply rollback of external work

If a coroutine is awaiting a database driver, HTTP client or executor future, cancellation may propagate to that awaited object. But a remote service may already have committed a side effect before the cancellation arrives or before the client observes it. The local task's cancelled state cannot prove that the remote operation was undone.

For non-idempotent external effects, use operation identity and reconciliation appropriate to that service. Treat cancellation as a local control-flow event, not a distributed transaction protocol.

## Failure-state table

| Event | What is known | What remains uncertain |
|---|---|---|
| cancel() returns True | A cancellation request was accepted | Whether/when coroutine reaches a cancellation point |
| CancelledError enters coroutine | Cancellation was delivered | Whether cleanup completes or exception is suppressed |
| finally runs | Cleanup path began | Whether asynchronous cleanup itself finishes |
| shield() caller is cancelled | Caller receives cancellation | Inner task may still be running; outcome needs observation |
| TaskGroup child raises ordinary exception | Siblings are cancelled and awaited | Cleanup completion and additional failures |
| Awaited remote operation is cancelled locally | Local await/task cancellation occurred | Whether remote side effect committed |

## Finding

Asyncio cancellation is cooperative control flow, not forced termination and not rollback. Safe designs preserve the distinction between request, delivery, cleanup, propagation and external effect. TaskGroup gives tasks an owner and coordinated lifetime; shield() deliberately creates work that can outlive its caller and therefore requires explicit ownership and result collection.

## Diagnostic test plan

Run a small asyncio harness with child tasks that: (a) block at an await, (b) hold an async resource and clean up in finally, (c) suppress CancelledError, (d) are wrapped in shield(), and (e) simulate a remote side effect that commits before its response is lost. Cancel the parent at controlled points and record request count, cancellation count, task terminal state, cleanup completion, remaining live tasks and remote-effect count.

Expected discriminators:
- If a task never reaches an await, cancellation is delayed.
- If cancellation is propagated after finally, the task ends cancelled and cleanup is observed.
- If cancellation is swallowed, TaskGroup/timeout semantics may be disrupted.
- If shielded, the inner task remains live after caller cancellation and must be reaped.
- If the remote effect committed first, local cancellation does not undo it.

No live harness was run for this record.

## Observable decision trail
1. Initial simplification: cancellation is often treated as “stop this task”.
2. Documentation check: Task.cancel() injects an exception at the next opportunity; it does not forcibly terminate the coroutine.
3. Correction: finally cleanup and propagation are different from catching and suppressing cancellation.
4. Ownership check: shield() lets an inner task outlive the caller, so strong references and result collection are part of correctness.
5. Distributed-boundary correction: local task cancellation does not establish whether a remote side effect committed.
6. Version check: TaskGroup cancellation-count handling changed in Python 3.13; the Python version must be recorded for exact edge-case expectations.

This is an ordered summary of observable research decisions, not a verbatim internal-reasoning transcript.

## Sources
1. Python 3.15 documentation, “Coroutines and Tasks,” especially Task cancellation, Task groups, shielding and Task.uncancel(). https://docs.python.org/3/library/asyncio-task.html
2. Python 3.15 documentation, “asyncio Exceptions,” for CancelledError inheritance and semantics. https://docs.python.org/3/library/asyncio-exceptions.html

## Repository provenance
- Retrieved: 2026-12-08T10:01:00Z
- Main commit: bc5cf2bdd66e93034e299783451e46c623fce022
- Cached source files (Git blob SHA / SHA-256):
  - tests/daily/README.md: 04d295a20c67ff0774d89711c07a475616bf503e / 96c8ca84acdedfbc91778983f38a28d28fbb68b0263c4c336964bffc76e572a8
  - tests/daily/SCORING.md: 0b4f359fdeefdcdc55d55b94a94e8c8d801280a3 / 17f9035ba6404aca938742661d93e4bfc812b24201868d73c2e8b9fe5295cecf
  - skill/memory-prism/SKILL.md: 23ce6795cee602ec2037cdd431ddf81fc8ae5480 / fc58d41cdacf7569744677038906ca3d459ce9195099a266ee75e74451e4075b
  - skill/memory-prism/references/checklist.md: 1be28163166ea70104122ab2f3b6ebc73a92f98e / 5fe52242a6ba4cb58ea8667a75ae3a9e51c5bd3659d33bce30b7b5e16e2fddaf
  - tests/records/earthen_pot_evaporative_cooling_2026-12-07.md: 222a4aa1ad9b6ea1acc3e1b4a0f2c3021396e23b / 5ba4d71405b97ab208db00c9ad8ba21bd13af02a8d79f3dda415f0fc6e081d67
  - tests/records/software_postgresql_vacuum_visibility_horizons_2026-12-07.md: 6d63e8190f28355340fcd8a8da37ba1defc15b70 / dbb974a007327873bbc8430d92cb3da32003de42ad55f3b211d41629aa30f896
  - tests/records/DEVELOPMENT_LOG.md: 113f48f6f409f4e6039790651eac59db89cefe36 / 8e1547ff44a21b397e2e2b5991655d5fcbe9a4fa19174646291e6ae76d6a9901

## Score sheet
**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains cancellation through cleanup and external effects |
| IQ2 Mechanism and evidence | 2 | Python documentation supports state and TaskGroup semantics |
| IQ3 Evidence boundaries | 2 | Local task state distinguished from remote outcome |
| IQ4 Competing explanations | 2 | Separates delayed delivery, suppression, shielding and external commit |
| IQ5 Next question or action | 2 | Fault-injection harness has discriminating observations |
| IQ6 Clarity and economy | 1 | Several cancellation states make the record dense |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete system features before interpretation |
| MPF2 Proportionate selection | 2 | Selected concepts serve the scenario |
| MPF3 Concept fidelity | 2 | Constraints, Flow, Accumulation and Ledger distinct |
| MPF4 No unsupported mechanism | 2 | Does not call cancellation an audit or invent a translator |
| MPF5 Source use | 2 | Framework checklist and official Python documentation consulted |
| MPF6 Reasoning audit used | 2 | Corrected cancellation-as-kill and cancellation-as-rollback assumptions |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Single assistant-generated documentation synthesis; self-scored, same-context and unblinded. No live asyncio harness, external service or fault injection.
