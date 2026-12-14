# Event-Time Watermarks: Closing Windows Without Knowing the Future

**Test ID:** MP-SOFTWARE-2026-12-14-01  
**Date:** 2026-12-14  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided condition; standards/documentation-grounded scenario  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Official documentation review; no live stream processor or fault injection

## Scenario and operating invariant

A stream processor groups events into time windows—for example, counting sensor readings per minute. Events carry timestamps from when they occurred, but they may arrive late or out of order. The system must decide when to emit a window result without waiting forever.

**Operating invariant:** a result marked final must not silently exclude events that the system still promises to accept for that window. If late events can revise a result, the output contract must make that revision visible and consumers must be able to handle it.

This is a design invariant for the scenario, not a guarantee that every streaming framework provides by default.

## Selective Memory Prism inventory

| MP concept | Concrete feature in this system |
|---|---|
| Board | Event sources, partitions, network delays, processing operators, window boundaries and downstream consumers form nested operating conditions. |
| Constraints | Events can arrive out of order or arbitrarily late; an unbounded stream cannot reveal that no earlier event will ever arrive. |
| Editors (candidate) | Window policy and watermark strategy determine which late events still affect a result; this is configured system behaviour, not autonomous intent. |
| Ledger | Buffered events and retained window state consume memory/storage; waiting longer increases state retention and output latency. |
| Flow Under Constraint | Events and watermarks move through parallel channels; a lagging input can hold back downstream event-time progress. |
| Audits (candidate, not assumed) | Metrics and late-event side outputs can expose violations or lag, but a watermark alone is not an audit. |

## Findings

### 1. Event time and processing time answer different questions

- **Event time:** when the event actually occurred, usually recorded by the producing device.
- **Processing time:** when an operator processes the event according to its machine clock.

Processing-time windows are simpler and often lower latency, but their results depend on arrival and processing speed. Event-time windows aim to group events by when they happened, so replaying or receiving them in a different order can still produce the same window assignment once the relevant data has arrived. [1]

### 2. A watermark is a progress assertion, not a clock reading

A watermark at time *t* tells downstream operators that the source/stream is considered complete through *t*—in Flink's documented convention, no further event with timestamp less than or equal to *t* is expected.

The key word is **expected**. A watermark is a policy-backed assertion about progress, not proof that no late event can ever appear. The system needs this assertion because an unbounded stream cannot provide advance knowledge of its future. Flink's documentation describes bounded-out-of-orderness watermark strategies, where the system tolerates a configured delay before advancing event time. [1][2]

### 3. The trade-off is latency versus completeness

A short watermark delay closes windows sooner but risks treating more subsequently arriving events as late. A longer delay improves the chance that ordinary delayed events arrive before the window closes, but retains state and delays results.

A practical design can choose among:
- Emit promptly and accept a larger late-event rate.
- Wait longer and retain more state.
- Emit an early result and later revise it when accepted late events arrive.

The third approach changes the output contract: downstream consumers must distinguish provisional results from revisions or updates. [2]

### 4. Parallel inputs create a slowest-input problem

Flink generates watermarks independently at source subtasks. An operator consuming multiple inputs advances according to the minimum watermark among its active inputs. One stalled or slow partition can therefore hold back event-time progress downstream even when the other partitions are far ahead. [1]

An idle-input policy can prevent a truly idle input from holding progress indefinitely, but declaring an input idle is itself a correctness-sensitive decision: if it resumes with old timestamps, those records may be late relative to the watermark already propagated.

### 5. Late-event handling is an explicit state and output policy

In Flink's documented window API:
- Late events are dropped by default once the watermark has passed the relevant window.
- Side outputs can route dropped late events to a separate stream for inspection or separate processing.
- Allowed lateness retains window state for a configured interval; late arrivals during that interval can trigger another window result.
- Once the allowed-lateness horizon expires and state is discarded, later events can no longer revise that window through the normal window path. [2]

The system therefore has distinct states: window open; watermark passed; window retained for allowed lateness; window state expired. Treating all of these as simply “closed” hides important differences.

## Failure and recovery analysis

| Condition | What can happen | Required handling / observation |
|---|---|---|
| Normal bounded delay | Watermark trails event timestamps by the configured allowance. | Measure event-time lag and choose a delay from observed source behaviour, not guesswork. |
| One partition stalls | Minimum input watermark stops advancing. | Expose per-partition watermark progress and idle status; alert on sustained skew. |
| Event arrives behind watermark | It is late by the stream's current event-time definition. | Apply the documented late-data policy; count and sample late arrivals. |
| Late event arrives within allowed lateness | Retained window may fire again. | Emit an update/revision that consumers can reconcile idempotently. |
| Event arrives after state expiry | The normal window state is gone; it cannot revise that result through the configured path. | Route to a correction/backfill workflow if business requirements demand it. |
| Restart/replay | Reprocessed data may arrive in a different processing order. | Validate checkpoint/replay semantics and ensure downstream handling of revised outputs is safe. This run did not test a live restart. |

## Competing design choices

| Design | Advantage | Cost / risk |
|---|---|---|
| Aggressive watermark | Low result latency and shorter state retention. | More late events; potentially incomplete early results. |
| Conservative watermark | More events arrive before the window advances. | Higher latency and larger retained state; cannot solve arbitrarily late data. |
| Early result plus revisions | Fast initial output and eventual correction for accepted late data. | Consumers need revision semantics, stable window identity and idempotent update handling. |

No watermark policy can simultaneously guarantee immediate final output and inclusion of arbitrarily delayed events in an unbounded stream. The product must choose a lateness contract or provide a separate correction path.

## Memory Prism interpretation

The central constraint is epistemic and operational: an unbounded stream cannot prove that no earlier event will arrive. The watermark is a configured boundary for action under that uncertainty. It does not detect lateness in the sense of an audit, nor does it make the data complete.

The Ledger is concrete: buffered events and retained window state cost memory, while waiting costs latency and downstream freshness. The Board is nested across partitions and operators; the minimum active-input watermark means one slow input can dominate the downstream system. Flow Under Constraint earns its place because event and watermark movement across channels determines what downstream operators can safely conclude.

The audit of the first draft corrected a misleading phrase—“watermark closes the window”—into distinct lifecycle states: watermark passed, allowed-lateness retention, and state expiry. This prevents an operational threshold from being mistaken for irreversible finality.

## Limits

- Documentation describes Flink semantics; other stream processors may differ.
- Watermark quality depends on timestamp assignment and source-specific delay assumptions.
- No live Flink job, restart, partition stall, or late-event injection was run.
- The record does not claim end-to-end exactly-once delivery or downstream idempotency merely from using watermarks.
- A watermark is not a global guarantee that all data has arrived; it is a progress assertion under the configured strategy.

## Sources

1. Apache Flink 2.3 documentation, “Timely Stream Processing.” Defines processing time, event time, watermarks, parallel-input minimum and late elements. [Documentation](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/). Accessed and checked.
2. Apache Flink documentation, “Streaming Analytics.” Explains bounded out-of-orderness, latency/completeness trade-off, late events, allowed lateness and side outputs. [Documentation](https://nightlies.apache.org/flink/flink-docs-master/docs/learn-flink/streaming_analytics/). Accessed and checked.

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided, documentation-grounded  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains how windows progress and what late data means. |
| IQ2 Mechanism and evidence | 2 | Matches Flink documentation; separates watermark semantics from universal guarantees. |
| IQ3 Evidence boundaries | 2 | Distinguishes documented behaviour, design inference and untested recovery claims. |
| IQ4 Competing explanations | 2 | Compares aggressive, conservative and revision-based policies. |
| IQ5 Next question or action | 1 | Gives operational metrics and tests, but no live run was performed. |
| IQ6 Clarity and economy | 2 | Separates lifecycle states and avoids treating watermarks as truth. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory is first and query-specific. |
| MPF2 Proportionate selection | 2 | Selected concepts are relevant; audit is explicitly only a candidate. |
| MPF3 Concept fidelity | 2 | Ledger, Flow, constraints and candidate editor remain distinct. |
| MPF4 No unsupported mechanism | 2 | Watermark is not described as sensing or auditing; no intent is assigned. |
| MPF5 Source use | 2 | Skill/checklist consulted; Flink documentation opened and checked. |
| MPF6 Reasoning audit used | 2 | Audit visibly changed the window lifecycle description and added a finality limitation. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No baseline condition; no comparison claimed.  
**Scores:** IQ 11/12; MPF 12/12; self-scored, same-context, unblinded.

## Repository provenance

- Repository: `memoryprismv1/memoryprism`
- Current-main base: `f053249863de1e056ea7b8e759fd302d29bfbe8c`
- Retrieval time (UTC): 2026-12-14 (exact retrieval timestamp retained in chat context)
- `tests/daily/README.md`: blob `04d295a20c67ff0774d89711c07a475616bf503e`; SHA-256 `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`
- `tests/daily/SCORING.md`: blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; SHA-256 `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`
- `skill/memory-prism/SKILL.md`: blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; SHA-256 `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`
- `skill/memory-prism/references/checklist.md`: blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`; SHA-256 `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`
- `tests/records/DEVELOPMENT_LOG.md`: blob `daaf974bbe7c73d178ff2f1d69afb05d66a7441d`; SHA-256 not recalculated in this run.
- The records below are literature/documentation syntheses. No new biological experiment, live streaming job, benchmark, or fault-injection test was run.
