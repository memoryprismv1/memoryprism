# Browser Event Loop: When Microtasks Keep a Page from Rendering

**Test ID:** MP-SOFTWARE-2026-12-21-01  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Current HTML Living Standard review; no browser benchmark or live timing test

## Scenario and operating invariant

A browser application processes a stream of small updates. Each update schedules another continuation with `queueMicrotask()` or a resolved Promise. Every callback is short, but the chain keeps scheduling more microtasks. The page's visible progress indicator stops updating, and input handling appears delayed.

**Operating invariant:** application work must make progress without indefinitely preventing the browser from reaching rendering and other event-loop work. The interface must not imply that a visual update has happened merely because the application has queued one.

## Pre-research structural snapshot — fixed before external research

**Date:** 2026-12-21

- **Unit:** one window event loop during a period of repeated asynchronous work and attempted rendering.
- **Entities and relationships:** tasks, microtasks, JavaScript callbacks, DOM state, rendering opportunities, animation-frame callbacks and user input. Work is scheduled onto the loop; rendering also needs an opportunity to run.
- **Provisional model:** short callbacks can still create a long uninterrupted period if each callback schedules another callback that runs before the browser returns to ordinary task selection and rendering. The relevant cost is not only callback duration but the total uninterrupted chain.
- **Competing hypotheses:**
  1. **Single long task:** one callback or synchronous operation blocks the loop.
  2. **Microtask-chain starvation:** each microtask adds more microtasks, so the microtask checkpoint does not finish and the browser does not reach a rendering update.
  3. **Rendering workload:** the microtask chain finishes, but style, layout, paint or compositing work is too expensive to meet the desired frame rate.
- **Discriminating observations:** instrument individual callback durations and total checkpoint duration; compare a recursively queued microtask chain with the same work split across separate tasks; observe whether animation-frame callbacks run during the stall.
- **Unknowns:** browser-specific scheduling details, the size of a safe work chunk, and how rendering throttling or hidden-tab behaviour changes the observed symptoms.

### Selective MP inventory

| MP concept | Concrete feature in this question |
|---|---|
| Board | A window event loop coordinating script execution, input, networking and rendering |
| Constraints | Run-to-completion of the current JavaScript execution, microtask-checkpoint rules and rendering opportunities |
| Flow | Callbacks moving through task and microtask scheduling paths |
| P-Memory | Pending queued work and retained application state that affect what later callbacks execute |
| Ledger | Main-thread time available for application work, input handling, style/layout and painting |

## Post-research update — what changed

The starting model correctly identified a potentially unbounded chain, but the specification makes the boundary more precise: a microtask checkpoint continues while the microtask queue is non-empty. It dequeues and runs a microtask, then checks the queue again. Microtasks added by running microtasks are therefore included in the same checkpoint. A self-replenishing chain can keep that checkpoint open.

This is not the same as a normal task that is merely long. A long task delays everything because JavaScript is still running. A microtask chain can delay the next ordinary task and rendering even though it is made of many separately short callbacks.

The second correction is that a rendering opportunity is not a promise of a frame at a fixed interval. The user agent controls when rendering opportunities occur and may throttle or skip updates. The application can yield to the event loop, but it cannot force the browser to paint immediately.

## Scheduling behaviour established by the HTML Standard

### 1. Tasks and microtasks are not interchangeable queues

The HTML Standard gives each event loop one or more task queues and a separate microtask queue. Task queues are sets from which the browser selects a runnable task; they are not one global FIFO queue. Microtasks are processed through a distinct checkpoint algorithm. <Cite refs={["turn862669view1","turn614219view0"]}/>

After a task completes, the event loop performs a microtask checkpoint. During that checkpoint, the browser repeatedly dequeues and runs microtasks until the microtask queue is empty. A microtask that schedules another microtask adds more work to the same queue being drained. <Cite refs={["turn614219view0"]}/>

**Consequence:** recursively scheduling microtasks does not create a reliable yield point. The chain can keep the checkpoint from finishing, so the browser does not return to ordinary event-loop processing and the next rendering update is delayed.

### 2. Rendering is a separate event-loop activity

The standard describes rendering opportunities separately from the microtask checkpoint. A window event loop queues rendering work when a navigable may have a rendering opportunity; the user agent may skip rendering when the document is hidden, when an update would have no visible effect, or for other implementation reasons. <Cite refs={["turn614219view1"]}/>

When rendering does proceed, the update includes animation-frame callbacks, style and layout recalculation, and the steps that update the user-visible rendering. The order matters: a callback can update DOM state before a frame, but that does not mean the new pixels have already been presented. <Cite refs={["turn614219view1"]}/>

### 3. Why `requestAnimationFrame` is not a general-purpose yield

`requestAnimationFrame` schedules work for a rendering update. It is useful for work that needs to be coordinated with the next frame, such as reading or writing visual state. It does not turn a large computation into background work, and it does not guarantee that the browser will render at a particular fixed rate.

A microtask loop that never yields can prevent the browser from reaching the rendering step where animation-frame callbacks would run. Scheduling a callback with `requestAnimationFrame` from inside such a chain does not solve the starvation if the chain never releases the event loop.

### 4. The practical repair is to yield through tasks

If work can be divided, process a bounded chunk and then schedule continuation as a later task rather than as another microtask. This allows the event loop to select other runnable work and potentially reach a rendering opportunity between chunks. A timer or another task-producing mechanism can provide a yield boundary, but its delay is not an exact deadline and the browser still controls scheduling.

If the work is CPU-heavy and does not need direct access to the window DOM, a worker is a stronger architectural option: it moves computation to another agent/event loop rather than repeatedly monopolising the window's JavaScript execution. The HTML Standard defines separate worker agents and event loops. <Cite refs={["turn862669view1"]}/>

## Failure and recovery model

| Pattern | What it guarantees | What it does not guarantee |
|---|---|---|
| Long synchronous callback | Runs to completion before later event-loop work | Responsiveness during the callback |
| Recursive microtask scheduling | Continuations run at microtask checkpoints | A rendering or input opportunity between continuations |
| Bounded work plus task yield | Returns control to event-loop scheduling between chunks | Immediate execution of the next chunk or an exact paint time |
| `requestAnimationFrame` | Callback is associated with a rendering update | A general-purpose background yield or fixed frame deadline |
| Web Worker | Computation runs on a separate worker event loop | Free communication, automatic DOM access or zero coordination cost |

The recovery design should therefore separate three things:
- **Application progress:** how much work has been completed.
- **Scheduling progress:** whether control has returned to the event loop.
- **Presentation progress:** whether the browser has actually had an opportunity to update the visible page.

A progress counter updated in JavaScript is not evidence that the user has seen the update. For observability, measure both callback/checkpoint duration and frame presentation behaviour rather than relying on a single “work completed” metric.

## Findings

1. A sequence of individually short microtasks can still starve a page because the browser drains the microtask queue until it is empty, including microtasks added during that drain.
2. The important boundary is completion of the microtask checkpoint, not the duration of any one callback.
3. Rendering is a separate event-loop activity and depends on a rendering opportunity; it is not automatically interleaved between microtasks.
4. `requestAnimationFrame` is tied to rendering and cannot rescue a chain that prevents the browser from reaching rendering.
5. Bounded chunks followed by a task-level yield allow other event-loop work to run between chunks. Workers are appropriate when substantial computation can be separated from the DOM.
6. The main correction to the initial model is the distinction between a chain of short callbacks and a chain that actually yields: only the latter gives the browser an opportunity to schedule other work between chunks.

## Diagnostic next step

Run a browser benchmark with three equivalent workloads: (a) one long synchronous loop, (b) recursive microtasks, and (c) bounded chunks separated by task-level yields. Record total completion time, longest uninterrupted main-thread interval, input-event delay and animation-frame gaps. Repeat in a visible and a background tab, because rendering opportunities can be throttled.

This is a proposed benchmark, not a test run here.

## Limits

The HTML Living Standard specifies interoperable scheduling behaviour but does not mandate a fixed frame rate or exact task-selection policy across task sources. This record does not claim that all browsers expose identical timing under load. No benchmark, browser automation or live performance trace was run.

## Sources

- WHATWG. “HTML Living Standard — Event loops,” including task queues, microtask checkpoints and rendering updates. https://html.spec.whatwg.org/multipage/webappapis.html
- WHATWG. “HTML Standard — Timers and user prompts,” including the recommendation to use `requestAnimationFrame()` for work intended to run before the next rendering cycle. https://html.spec.whatwg.org/dev/timers-and-user-prompts.html

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains why short callbacks can collectively prevent rendering. |
| IQ2 Mechanism and evidence | 2 | Uses the HTML Standard's checkpoint and rendering algorithms. |
| IQ3 Evidence boundaries | 2 | Specification guarantees are separated from browser-specific timing and unmeasured performance. |
| IQ4 Competing explanations | 2 | Long task, microtask starvation and expensive rendering are distinguished by observable predictions. |
| IQ5 Next question or action | 2 | Defines a three-condition benchmark and measurable outcomes. |
| IQ6 Clarity and economy | 1 | Several scheduling layers must be distinguished; some terminology is unavoidable but dense. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete event-loop entities and scheduling constraints precede interpretation. |
| MPF2 Proportionate selection | 2 | Inventory is limited to concepts that clarify scheduling, queued work and resource use. |
| MPF3 Concept fidelity | 2 | Callback Flow, the accumulated pending-work backlog, retained application state and the execution-time Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No fictional editor, audit or translator is introduced. |
| MPF5 Source use | 2 | The current checklist and concept map inform selective use; scheduling claims follow the standard. |
| MPF6 Reasoning audit used | 1 | The audit produced a material correction: a short callback chain is not necessarily a yield; no independent audit was run. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No demonstrated difference; only one condition was run.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no

## Repository provenance and pre-research audit trail

- Repository: `memoryprismv1/memoryprism`
- Main commit inspected before work: `3dedd3b584a7e944fc2b1efa37e55787878e4e28` (2026-12-20T09:59:43Z).
- Protocol and history cache retrieved on 2026-12-21; exact retrieval time not independently exposed by the connector.
- Pre-research structural snapshot was fixed in the chat before external domain research began.
- External standards research began only after the snapshot. The post-research section records corrections rather than rewriting it.

| Cached file at main commit | Git blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | not independently verified |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | not independently verified |
| `tests/records/DEVELOPMENT_LOG.md` | `a3161b9d55b1eba5d9a7814f26dfa1aae590a909` | not independently verified |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | not independently verified |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | not independently verified |
| `skill/memory-prism/references/concepts.md` | `707a93e2c593ae29ccccd0102a60fa0752af2b37` | not independently verified |

Git blob SHAs identify the exact cached repository objects. SHA-256 values are marked unavailable rather than guessed. The full development index was reviewed for subject-family overlap before topic selection. No live browser benchmark or application instrumentation was run.
