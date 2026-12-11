# Database Replication: What Does a Successful Write Promise to the Next Read?

**Test ID:** MP-SOFTWARE-2026-12-11-01  
**Date:** 2026-12-11  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

An application accepts a user's update on a primary database node and returns success. The user's next read is routed to a replica that has not yet applied the update and returns the previous value.

**Operating invariant:** after the application tells the user that a write succeeded, a causally subsequent read in that user's interaction must not return a state older than that write. It may return a later state if another write has since occurred. This is a read-your-writes guarantee, not a promise that replication is instantaneous or that the user's exact value remains unchanged.

This test grounds the scenario in MongoDB replica-set semantics. It does not claim that every database implements replication or causal sessions in the same way.

## Selective Memory Prism inventory

| MP concept | Concrete feature in this system |
|---|---|
| Board | MongoDB replica set, current primary and secondaries, network partitions, driver routing, client session and configured concerns |
| Constraints | Asynchronous oplog application, majority/quorum requirements, replica lag, failover and finite request timeouts |
| P-Memory | The oplog and replicated database state preserve earlier writes; session operationTime/clusterTime preserve causal position across subsequent operations |
| Flow | Write reaches primary and its oplog; secondaries fetch/apply oplog entries; session metadata carries the causal point to the next read |
| Ledger | Stronger acknowledgement and waiting for lagging replicas cost latency and can reduce availability during quorum loss |
| Architecture / Stability | Read preference chooses a member; read concern defines acceptable data visibility; causal session ties the later read to the earlier write |
| Optional lens — Working Lines | The critical path is write acknowledgement → session causal time → secondary catches up → read becomes eligible to return |

## Relevant system states

These states are not interchangeable:

| State | Meaning | What it does not prove |
|---|---|---|
| Request received | Primary received the write command | The write has been applied |
| Applied on primary | Primary changed its local data and records the operation in its oplog | The write has reached a majority or is durable against failover |
| Acknowledged under write concern | The configured acknowledgement condition was met | Every secondary has applied the write to its queryable data |
| Present in a secondary oplog | Secondary has received the operation in its replication log | The secondary has already applied it to its data view |
| Applied on selected secondary | That member's data view includes the operation | A later read is causally tied to it unless the read protocol enforces that |
| Returned to application | The read response reached the application | It is the exact value last written; a later concurrent write may be visible |

## Evidence and mechanism

### 1. Why the stale read occurs

MongoDB secondaries replicate the primary's oplog and apply operations asynchronously. A read sent to a secondary can therefore observe a state that lags the primary. Read preference controls which member serves the read; it does not by itself create a causal dependency between the write and the read.

A successful write response is meaningful only in relation to the configured write concern. For example, `w: 1` acknowledges the primary, while `w: "majority"` requests acknowledgement that the calculated majority of data-bearing voting members has durably written the change to its local oplog. Those members then apply changes asynchronously. Majority acknowledgement is not a statement that every replica has already applied the change to its queryable data.

### 2. A MongoDB read-your-writes solution

Use a causally consistent client session for the write and subsequent read, with:

- write concern `"majority"` for the write;
- read concern `"majority"` for the read;
- the same client session for both operations; and
- only one thread at a time executing operations in that session.

MongoDB documents read-your-writes as a causal-consistency guarantee under those conditions. The guarantee applies across replica-set members: a write followed by a majority read from a secondary in the same causally consistent session reflects the earlier write.

The driver tracks operation time and cluster time for acknowledged operations in the session. For reads in causally consistent sessions, the driver automatically sets `afterClusterTime`. The selected member must perform the read after its oplog reaches that causal time. If it has not caught up, it waits rather than returning a pre-write state. The application should set an appropriate request deadline and handle a timeout as an inability to satisfy the requested guarantee—not silently retry with a weaker read concern.

For a new client session, the causal link does not appear by magic. MongoDB supports advancing a session's operation time and cluster time from another session, which provides a mechanism for carrying causal context across a boundary. If the application discards that context, it has also discarded the guarantee.

### 3. Simpler routing and stronger guarantees are different choices

If secondary reads are not required, reading from the primary with majority read concern is MongoDB's documented consistency-oriented read preference. It can be simpler operationally, but the application still needs to define the write acknowledgement it promises and account for failover.

Do not confuse read-your-writes with linearizability. MongoDB documents linearizable reads separately: they use `linearizable` read concern on the primary with majority write concern, and have additional restrictions and latency costs. A causal session gives ordering for related operations; it does not isolate the session from unrelated concurrent writes.

### 4. What a timeout or failover means

A write-concern timeout is not proof that the write was rolled back. MongoDB states that when the primary has applied the modification but the requested write concern is not met before `wtimeout`, the server returns a write-concern error without undoing successful data modifications already made. The data may exist on some members and continue replicating.

Retryable writes allow drivers to retry supported acknowledged single-document operations under specified conditions, but this is not a general exactly-once guarantee for arbitrary application workflows. The application must distinguish a known failure from an unknown outcome and use operation identity/idempotency or reconciliation where a repeated action could have additional effects.

A majority write concern's durability details also depend on replica-set configuration: with `writeConcernMajorityJournalDefault: false`, majority acknowledgement does not wait for the on-disk journal and can have different crash/rollback behaviour. The actual deployment configuration is part of the contract.

## Failure and recovery behaviour

| Condition | Expected behaviour if read-your-writes is required |
|---|---|
| Secondary has not reached the session's causal time | Causal read waits for the oplog to reach the required time; it must not return an older state |
| Secondary does not catch up before the request deadline | Return a timeout/error or use an explicitly designed stronger fallback; do not silently downgrade to a stale read |
| Majority cannot be reached for the write | Do not report the requested majority-acknowledged success; treat a write-concern error as potentially applied but not confirmed at the requested level |
| Client loses the write response | Outcome may be unknown; use retryable-write semantics where supported and application-level idempotency/reconciliation for broader workflows |
| Primary election occurs | Driver/server selection and retry behaviour must be handled; a former primary can temporarily serve stale reads in documented partition scenarios |
| Another client writes the same document after the user's write | The user's read may include that later write; read-your-writes forbids going behind the user's write, not seeing subsequent changes |

## Findings

- **[Documented]** MongoDB secondary reads can be stale because replication is asynchronous.
- **[Documented]** MongoDB causal sessions provide read-your-writes across replica-set members when the associated writes use majority write concern and reads use majority read concern.
- **[Documented]** The driver automatically carries the causal point through session metadata; a secondary whose oplog has not reached the required time waits before servicing the read.
- **[Documented]** Majority write acknowledgement and secondary application to queryable data are separate states. Majority acknowledgement does not mean every replica has caught up.
- **[Documented]** A write-concern timeout does not undo modifications already applied on the primary; the outcome may remain uncertain at the requested acknowledgement level.
- **[Inference]** The right application contract is not “all replicas are instantly current.” It is “this user's next causally dependent read will not go behind the acknowledged write; if that cannot be satisfied within the request budget, the application reports that it could not satisfy the contract.”
- **[Open question]** Whether secondary reads are worth the added causal wait and session propagation complexity depends on the workload's latency, availability and locality requirements.

## Diagnostic test plan

No live replica set or fault-injection harness was run. A discriminating test would use a disposable MongoDB replica set with a controlled secondary delay:

1. Write a versioned value on the primary with majority write concern in a causally consistent session.
2. Immediately read from a secondary with majority read concern in the same session.
3. Verify that the read does not return a version older than the write. Record whether it waits for the secondary to reach the session's causal time.
4. Repeat without the causal session as a negative control; under asynchronous replication, a stale secondary result is permitted.
5. Repeat with the causal read deadline shorter than the induced lag. The read should fail/timeout rather than return the old value.
6. Introduce a concurrent later write from another client. Verify that the original session's read may return that later value while still never returning a state older than its own write.
7. Inject a write-concern timeout after primary application. Confirm that the application does not treat the error as proof of rollback; inspect the primary and secondaries and exercise the chosen idempotency/reconciliation path.
8. Trigger a primary election and record which operation outcomes are known, unknown or retried.

Record MongoDB version, driver/version, replica-set topology, writeConcernMajorityJournalDefault, read preference, read/write concerns, session identity, operation/cluster times, replication lag, wait duration, timeout and retry results.

## Observable decision trail

1. Initial simplification: treat “write returned success” as if every replica must already have the value.
2. Documentation check: MongoDB's replication model is asynchronous; a secondary can be behind after a successful primary write.
3. State correction: separate primary application, majority oplog acknowledgement, secondary oplog receipt and secondary application.
4. Causal mechanism identified: session metadata and `afterClusterTime` tie the next read to the write; a lagging member waits rather than serving an older causal state.
5. Scope correction: the guarantee requires majority read and write concerns, a causally consistent session and serial use of that session; it is not a blanket guarantee for unrelated sessions.
6. Failure correction: a write-concern timeout does not undo an already-applied modification, so error handling must preserve unknown outcomes.
7. Contract correction: read-your-writes is weaker than global linearizability and permits a later concurrent write to be observed.

This is an ordered summary of observable research decisions, not a verbatim internal-reasoning transcript.

## Sources

1. MongoDB Manual 8.3, “Read Isolation, Consistency, and Recency” — causal session guarantees, majority concerns, single-thread-per-session requirement and read-your-writes. https://www.mongodb.com/docs/manual/core/read-isolation-consistency-recency/
2. MongoDB Manual 8.3, “Read Concern” — majority visibility, `afterClusterTime` behaviour, read-your-writes and linearizable-read distinctions. https://www.mongodb.com/docs/manual/reference/read-concern/
3. MongoDB Manual 8.3, “Write Concern” — majority acknowledgement, oplog semantics, journaling configuration and write-concern timeout behaviour. https://www.mongodb.com/docs/manual/reference/write-concern/
4. MongoDB Manual 8.3, “Replication” — primary/secondary roles, asynchronous replication, lag and failover. https://www.mongodb.com/docs/manual/replication/
5. MongoDB Manual 8.3, “Read Preference Use Cases” — stale secondary reads, consistency-oriented primary reads and availability trade-offs. https://www.mongodb.com/docs/manual/core/read-preference-use-cases/
6. MongoDB Manual 8.3, “Retryable Writes” — supported retryable operations and driver retry behaviour. https://www.mongodb.com/docs/manual/core/retryable-writes/

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Defines the exact post-write read invariant |
| IQ2 Mechanism and evidence | 2 | Separates acknowledgement, oplog replication, application and read visibility using current official docs |
| IQ3 Evidence boundaries | 2 | MongoDB-specific guarantees and no-live-test boundary are explicit |
| IQ4 Competing explanations | 2 | Stale read, causal wait, timeout and later concurrent write have distinct predictions |
| IQ5 Next question or action | 2 | Fault-injection plan tests lag, timeout, failover and ambiguous write outcome |
| IQ6 Clarity and economy | 1 | Correctness requires several MongoDB-specific state and concern distinctions |
| **IQ total** | **11/12** | |

| Dim | MP-guided | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Concrete system inventory precedes interpretation |
| MPF2 Proportionate selection | 2 | No forced lenses; Working Lines earns its place in the causal path |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory, Architecture and Ledger remain distinct |
| MPF4 No unsupported mechanism | 2 | No imaginary observer, editor or audit is asserted |
| MPF5 Source use | 2 | Framework/checklist consulted; official MongoDB 8.3 docs opened and checked |
| MPF6 Reasoning audit used | 2 | Audit corrected the “all replicas instantly updated” assumption and exposed timeout ambiguity |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** MongoDB-specific standards/documentation synthesis; self-scored, same-context and unblinded. No live replica set, controlled lag, failover or fault-injection test was run. A different database or driver may expose different consistency controls.

## Repository provenance

- Repository: `memoryprismv1/memoryprism`
- Branch base (current `main` when the branch was created): `53d7502f19cfe3fa1fbb21e45b5627cd7418b764` (commit timestamp `2026-12-10T08:52:30Z`).
- Framework/protocol cache: main commit `7631e7cf26b06ff8c339e67be7990bdf8b7453cf` (2026-12-09T09:25:02Z).
- Retrieval timestamp for cached framework/protocol files: 2026-12-11T09:18:00Z.
- `tests/daily/README.md`: blob `04d295a20c67ff0774d89711c07a475616bf503e`; SHA-256 `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`.
- `tests/daily/SCORING.md`: blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; SHA-256 `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`.
- `skill/memory-prism/SKILL.md`: blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; SHA-256 `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`.
- `skill/memory-prism/references/checklist.md`: blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`; SHA-256 `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`.
- Record created on branch `daily-tests/2026-12-11-assistant-generated`; no files on `main` were edited directly.
