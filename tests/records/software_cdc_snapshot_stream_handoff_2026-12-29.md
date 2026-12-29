# CDC Snapshot-to-Stream Handoff: The Boundary That Must Not Lose a Change

**Test ID:** MP-SOFTWARE-2026-12-29-01  
**Run type:** Standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

**Repository:** memoryprismv1/memoryprism  
**Main commit:** fb7d0dfd90b0093b0da0a933eebe630c0feb9b56 (2026-12-28T16:42:34Z)  
**Retrieved:** 2026-12-29T16:47:00Z  
**Fetched-file provenance (Git blob SHA · SHA-256):**

| File | Blob SHA | SHA-256 |
|---|---|---|
| tests/daily/README.md | 04d295a20c67ff0774d89711c07a475616bf503e | bb46b8d9b72f7851bc60e8b3ad366bb66b570728e5f97779a3e806d9d465f40d |
| tests/daily/SCORING.md | 0b4f359fdeefdcdc55d55b94a94e8c8d801280a3 | ce6c8637889c94cccd9947cc39b11e6cfe318475a37f078e610e3ab11d0c3e46 |
| skill/memory-prism/SKILL.md | 23ce6795cee602ec2037cdd431ddf81fc8ae5480 | 393f68d8c45cf1f4296e2922225d505ee4ca6ca10c837610c1dc79d813160ff3 |
| skill/memory-prism/references/checklist.md | 1be28163166ea70104122ab2f3b6ebc73a92f98e | 7b2b5dd4c760c32f773a8636fbe43208e2970618e96edd8d8b5fd605692345d5 |
| tests/records/DEVELOPMENT_LOG.md | 18f16b8dcdde6f558707de8bfaf465cb09d43510 | 34cdcbe0bc26a213dd3e580f0969676d6b803809c5919a2f908b264b762675ea |

## Scenario and operating invariant

A new change-data-capture (CDC) consumer must copy an existing PostgreSQL database into a downstream store, then keep that store current by consuming the database's write-ahead-log (WAL) changes.

**Operating invariant:** the downstream state must represent a coherent source snapshot at a known log position, and every committed change after that boundary must eventually be applied. Re-delivery may occur after failures, so duplicate handling is part of correctness. A gap is data loss; uncontrolled overlap can create stale or double-applied state.

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | Source database, snapshot transaction, logical replication slot, connector, message broker and destination store. |
| Constraints | Snapshot isolation, WAL retention, slot position, transaction ordering, schema compatibility, consumer offsets and sink write semantics. |
| Flow | Snapshot rows and streamed change events travel through different paths and must converge in a consistent order. |
| P-Memory | The database WAL and replication slot retain a recoverable change history from a defined position; connector offsets record consumer progress. |
| Ledger | A lagging slot retains WAL and can consume substantial disk; snapshot scans and replay also consume source, network, broker and sink capacity. |
| Identity | Source transaction/log position and row key distinguish the change being applied from a later state of the same row. |

## Findings from PostgreSQL and Debezium documentation

**[Fact] The snapshot and stream need a shared boundary.** PostgreSQL logical decoding reads committed changes from WAL. A logical replication slot represents a persistent stream position. When created through the streaming replication interface, the slot can export a snapshot that shows the database state after which all changes are included in the stream. A consumer can read that snapshot and then apply the slot's changes without leaving a time gap.

Debezium's documented initial-snapshot workflow makes the handoff explicit: it starts a snapshot transaction, reads the source log position, scans tables and emits READ events, commits the transaction, and records successful snapshot completion in connector offsets. It then streams from the position recorded for the snapshot. The isolation mode matters: it determines whether reads see a single consistent database version and what concurrent writes can be visible.

**[Fact] The handoff is not just “copy tables, then start listening.”** If capture begins only after the copy, changes committed during the copy can be missed. If the stream is consumed without a consistent baseline, the destination can contain changes without the earlier rows they depend on. A slot/snapshot boundary is the mechanism that relates the two histories.

**[Fact] At-least-once delivery is a realistic failure model.** PostgreSQL documents that after a crash a logical slot can return to an earlier log sequence number, causing recent changes to be sent again. The decoding client must avoid harmful effects from processing the same message more than once. Therefore, “the source emits each change once in normal operation” is not an end-to-end exactly-once guarantee.

**[Reasonable inference]** A robust sink should make event application idempotent or coordinate sink writes and source-offset progress transactionally. A useful event identity can include source partition/slot and log position, with transaction and row identity as needed. Simply storing a wall-clock timestamp or the latest observed row value is not enough to prove that no event was skipped.

## Failure and recovery cases

1. **A row changes while the initial snapshot is running:** the snapshot must remain tied to its consistent point; the later committed change is represented by the stream. Verify the connector's configured isolation mode and snapshot implementation rather than assuming every connector behaves identically.
2. **The connector stops before snapshot completion:** Debezium documents that it restarts the initial snapshot if it fails before successful snapshot completion.
3. **The connector crashes after writing to the destination but before its offset is durably recorded:** the event may be delivered again. The sink must tolerate replay.
4. **The offset is advanced before the destination write is durable:** a crash can skip an event on restart. This is the dangerous ordering; offset progress must not outrun durable application.
5. **The consumer is stopped or falls behind:** the replication slot can retain WAL needed for future decoding. Long lag or a stalled slot can create disk-pressure risk on the source.
6. **The destination is rebuilt but the connector resumes from an old offset:** the destination and source position no longer describe the same state. Reinitialisation needs a coordinated snapshot/offset/slot reset, not an isolated restart.

## Diagnostic test plan

Use a test database with known rows and a consumer that records snapshot and stream events. Commit inserts, updates and deletes around the snapshot boundary; force connector restarts before and after snapshot completion; crash after the sink write but before offset persistence; then restart and inspect the resulting destination.

Observe:
- Whether every row in the chosen snapshot appears in the destination.
- Whether every post-boundary committed transaction is eventually represented.
- Whether replay produces duplicates and whether the sink handles them safely.
- Whether offsets ever advance beyond durable sink application.
- Whether slot lag, restart_lsn, confirmed_flush_lsn and source WAL disk usage remain bounded.
- Whether a rebuild or connector reset leaves the destination and source position aligned.

A practical recovery rule is to prefer replay plus idempotent application over trying to infer missing changes from current row values. If the required WAL has already been removed, the consumer may need a new consistent snapshot and a coordinated reset.

## Limits

- This is a standards/documentation-grounded design analysis, not a live PostgreSQL, Debezium, Kafka or sink test.
- Exact snapshot and duplicate behaviour depends on connector version, snapshot isolation mode, replication-slot setup and sink/offset integration.
- No end-to-end exactly-once claim is made. The protocol's replay behaviour and the sink's durability boundary must be tested together.

## Sources

- PostgreSQL 16 Documentation, “Logical Decoding Concepts,” especially Replication Slots and Exported Snapshots. https://www.postgresql.org/docs/16/logicaldecoding-explanation.html
- Debezium Documentation, “PostgreSQL connector,” especially Snapshots, Streaming Changes, WAL Disk Space Consumption and snapshot isolation configuration. https://debezium.io/documentation/reference/connectors/postgresql.html

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Focuses on the snapshot/log boundary and correctness invariant. |
| IQ2 Mechanism and evidence | 2 | PostgreSQL slot/snapshot semantics and Debezium workflow are sourced to their documentation. |
| IQ3 Evidence boundaries | 2 | Version/configuration dependence and lack of a live test are explicit. |
| IQ4 Competing explanations | 2 | Missing changes, duplicate replay and offset/sink ordering failures are separated. |
| IQ5 Next question or action | 2 | The fault-injection sequence tests the exact boundary and recovery paths. |
| IQ6 Clarity and economy | 1 | The failure cases require several interacting persistence positions. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete source-to-sink inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Only relevant concepts are included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory, Identity and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No invented controller or automatic correction mechanism is assumed. |
| MPF5 Source use | 2 | Current skill/checklist consulted; protocol claims grounded in official docs. |
| MPF6 Reasoning audit used | 2 | Audit separated source replay position from downstream durable-application position and exposed the offset-before-sink data-loss case. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=12/12; scorer=self; blind=no
