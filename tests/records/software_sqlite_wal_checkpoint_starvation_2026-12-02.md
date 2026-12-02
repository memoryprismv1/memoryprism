# Software Daily Test: SQLite WAL Growth and Checkpoint Starvation — 2026-12-02

**Test ID:** MP-SOFTWARE-2026-12-02-01  
**Run type:** Assistant-generated official-documentation synthesis  
**Conditions:** single MP-guided condition; no baseline comparison  
**Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** official documentation review; no live database or workload  
**Question:** How can a SQLite database in Write-Ahead Logging mode keep growing even though checkpoints are regularly attempted?

## Scenario and operating invariant

An application uses SQLite in WAL mode. Writers continue appending transactions, automatic or manual checkpoints are attempted, but the WAL file keeps growing and read performance degrades.

The operating invariant is that a checkpoint must not overwrite database pages that an active reader may still need for its consistent snapshot. Readers and a writer can coexist in WAL mode, but only one writer can append at a time. [1]

## Selective pre-interpretation inventory

| MP concept | Concrete feature |
|---|---|
| Board | SQLite WAL concurrency and the active database connections. |
| Constraints | Reader end marks, checkpoint locking and the single-writer rule. |
| Flow Under Constraint | Transactions appended to the WAL and frames copied back into the database. |
| P-Memory | WAL frames and the snapshot position retained by an open read transaction. |
| Ledger | Disk capacity, checkpoint I/O, sync operations and read-performance costs. |
| Translator | Checkpoint status and frame counts, which expose progress but do not themselves complete maintenance. |

## Findings and evidence

When a read transaction begins, it records an end mark identifying the last valid commit visible to that reader. A checkpoint can copy WAL content into the database while readers are active, but it must stop before overwriting pages that could invalidate a reader's snapshot. A long-running reader can therefore prevent a checkpoint from completing. [1]

If new readers overlap so that at least one reader is always active, no checkpoint may reach the point where the WAL can be reset. Writers continue appending, so the WAL can grow without bound. SQLite calls this **checkpoint starvation**. [1]

The distinction between checkpoint progress and WAL reuse is important:

- A checkpoint can copy some frames without completing.
- A completed checkpoint does not necessarily shrink the physical WAL file.
- In normal operation SQLite can recycle the file by overwriting it from the beginning.
- A long-running or continuously overlapping set of readers can prevent reset/reuse, allowing continued growth.

SQLite's documentation also identifies disabled automatic checkpointing and very large write transactions as other causes of an excessively large WAL. These must be ruled out before diagnosing reader starvation. [1]

## Checkpoint modes and observability

SQLite exposes checkpoint modes with different blocking behaviour:

| Mode | Documented behaviour |
|---|---|
| PASSIVE | Checkpoints as much as possible without waiting for readers or writers; may remain incomplete. |
| FULL | Waits for a writer to finish and readers to reach the latest snapshot, subject to busy handling. |
| RESTART | Adds waiting until readers no longer need the WAL, so the next writer can restart it. |
| TRUNCATE | Performs RESTART behaviour and truncates the WAL to zero bytes on successful completion. |

The C interface `sqlite3_wal_checkpoint_v2()` can return the total number of frames in the WAL and the number checkpointed. These values help distinguish a large recycled file from a checkpoint that is not completing. [2]

## Failure and recovery behaviour

A diagnostic sequence should:

1. Record WAL file size and the log/checkpointed frame counts over time.
2. Inspect application connections for long-lived read transactions and identify their age.
3. Check whether automatic checkpointing has been disabled or its threshold changed.
4. Check for unusually large write transactions.
5. Observe whether a period with no active readers allows a checkpoint to complete and the WAL to be reused.
6. If operationally appropriate, test RESTART or TRUNCATE in a controlled environment, accounting for their potential to block readers.

A large WAL file alone is not proof of starvation: SQLite normally recycles the WAL without truncating its physical size. Read performance can nevertheless deteriorate as the WAL grows because readers may need to examine more WAL content. [1]

## Memory Prism interpretation

The useful distinction is between writes, checkpoint progress and WAL reset eligibility. They are separate states, not one generic notion of “checkpointing.”

The Ledger is concrete: disk space, I/O and sync work are consumed by ongoing writes and maintenance. Flow is the movement of frames; accumulated WAL size is a separate state. A checkpoint status report is a Translator of progress, not the maintenance action itself.

## Limits

- This is an official-documentation synthesis, not a live SQLite experiment.
- No WAL growth rate, reader age or checkpoint duration was measured.
- The diagnostic sequence is proposed, not executed.
- Behaviour depends on the actual SQLite version, workload, checkpoint configuration and connection lifetimes.

## Sources

1. SQLite, “Write-Ahead Logging.” https://www.sqlite.org/wal.html
2. SQLite, “Checkpoint a database” — `sqlite3_wal_checkpoint_v2()`. https://www.sqlite.org/c3ref/wal_checkpoint_v2.html

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** official documentation

| Dim | MP-guided | Note (failure mode for any 0/1) |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains why attempted checkpoints do not guarantee WAL reset. |
| IQ2 Mechanism and evidence | 2 | Uses SQLite's description of end marks, checkpoint progress and reset. |
| IQ3 Evidence boundaries | 2 | Separates documented behaviour from an unexecuted diagnostic plan. |
| IQ4 Competing explanations | 1 | Names disabled auto-checkpointing and large writes, but does not develop distinct predictions for each. |
| IQ5 Next question or action | 2 | Provides a concrete diagnostic sequence and identifies the measurements. |
| IQ6 Clarity and economy | 2 | Distinguishes progress, completion, reset and physical truncation. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Concepts are selected for the actual mechanism. |
| MPF3 Concept fidelity | 2 | Ledger, Flow, Accumulation and Translator remain distinct. |
| MPF4 No unsupported mechanism | 2 | Does not invent an audit or imply that the checkpoint status performs maintenance. |
| MPF5 Source use | 2 | Official SQLite documentation consulted. |
| MPF6 Reasoning audit used | 2 | Audit corrected the initial shortcut: a large WAL is not automatically starvation because normal recycling does not require truncation. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No baseline or comparison condition was run.  
**SCORES:** IQ_mp=11/12; MPF=12/12; scorer=self; blind=no
