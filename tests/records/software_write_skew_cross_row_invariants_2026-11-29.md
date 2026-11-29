# Software Daily Test: Write Skew and Cross-Row Invariants — 2026-11-29

**Test ID:** MP-SOFTWARE-2026-11-29-01  
**Run type:** Standards-grounded scenario  
**Conditions:** single MP-guided documentation analysis; no baseline comparison  
**Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs; no live database or fault injection  
**Question:** Two administrators independently try to take one doctor off duty at almost exactly the same time. The rule is that at least one doctor must remain on call. Can the database accept both changes and leave nobody on call, even though each transaction checked the rule first?

## Scenario and operating invariant

There are two rows, one for each doctor, and both initially indicate on-call status. Each transaction reads both rows, verifies that at least one doctor remains on call after its proposed change, then updates a different row:

- Transaction A reads both doctors as on call and sets Doctor A off call.
- Transaction B reads the same initial state and sets Doctor B off call.

The operating invariant is: **at least one doctor must remain on call after every committed transaction schedule.**

The scenario tests whether a database's isolation level protects a cross-row invariant when concurrent transactions read overlapping data but write different rows.

## Selective pre-interpretation inventory

| MP concept | What I identify in this query |
|---|---|
| Architecture | Transactions, row versions, snapshots, read/write sets, commit processing and concurrency-control mechanism. |
| Constraints | The invariant that at least one doctor must remain on call; transaction isolation and write-conflict rules. |
| Board | Shared database state and concurrent transaction environment. |
| P-Memory | Committed row versions and durable state visible to later transactions. |
| Flow Under Constraint | Read/write dependencies between transactions, including a transaction reading a value another transaction later changes. |
| Ledger | Transaction memory, conflict tracking, locks, retries and throughput are resource costs of preserving consistency. |
| Stability | The invariant must survive concurrent commits, not merely hold in each transaction's initial snapshot. |

## Mechanism and evidence

### Snapshot isolation and write skew

Under snapshot isolation, both transactions can read a consistent snapshot in which both doctors are on call. They update different rows, so a write-write conflict on the same row need not occur. Both can therefore commit while the combined state leaves nobody on call. This is write skew: individually reasonable transactions produce a jointly invalid state because each transaction's decision depended on data that the other changed.

PostgreSQL's documentation distinguishes a stable Repeatable Read snapshot from Serializable execution. Its Repeatable Read implementation prevents several anomalies, but serialization anomalies remain possible. The documentation's isolation table explicitly marks serialization anomalies as possible under Repeatable Read and not possible under Serializable. [1]

### Serializable isolation

PostgreSQL Serializable isolation guarantees that successfully committed concurrent transactions have an effect equivalent to some serial (one-at-a-time) ordering. PostgreSQL's SSI implementation tracks read/write dependencies and can abort a transaction when the dependency pattern could produce a serialization anomaly. The rejected transaction must be retried from the beginning against the newer committed state. [1][2]

This is not equivalent to locking every read. SSI monitors dependencies and can allow more concurrency than a strategy that blocks broadly, though tracking and retrying have costs. The PostgreSQL documentation describes predicate/SIRead lock tracking and the need for general transaction retry handling. [1]

### Retry is part of correctness

PostgreSQL reports serialization failures with SQLSTATE `40001`. Its documentation says the complete transaction must be retried, including the logic that chooses SQL statements and values. Retrying only the last failed statement is not sufficient because the original decision was made against the old snapshot. PostgreSQL does not provide an automatic retry facility because it cannot guarantee the application-level logic is safe to replay. [2]

### Alternative protection: explicit coordination

A shared guard row or other explicit serialization mechanism can coordinate changes to the invariant. Locking only each doctor's individual row would not coordinate these two updates because they touch different rows. Any alternative must ensure all relevant write paths participate in the same protection mechanism.

A declarative database constraint is preferable when the invariant can be expressed directly. The particular cross-row “at least one doctor remains on call” condition is not a simple row-local check constraint. The design must not assume an application-side check alone makes the concurrent operation safe.

## Diagnostic comparison

| Observation | PostgreSQL Repeatable Read | PostgreSQL Serializable |
|---|---|---|
| Both transactions read initial state | Possible | Possible |
| Both update different rows | Possible | Possible |
| Both commit despite write skew | Possible | Not if it creates a serialization anomaly |
| Invariant protection | Not guaranteed by snapshot stability alone | Serializable outcome guaranteed for committed transactions |
| Recovery | Depends on chosen coordination | Application retries aborted transaction |

This table is a documentation-grounded expectation, not a result from a live run.

## Findings and limits

Snapshot consistency is not serial consistency. A transaction can read a stable view and commit an individually valid update while the combined result violates an invariant. The database must account for read/write relationships across transactions, not only conflicting writes to the same row.

The example is a standards-grounded scenario. No PostgreSQL instance, two-session schedule, fault injection or retry implementation was run. The documentation supports the isolation-level distinction and retry requirement; the exact on-call example is an illustrative application of write skew.

A concrete follow-up implementation test would run the two-session schedule at Repeatable Read and Serializable, record commit/abort outcomes, inspect the final invariant, then add a full-transaction retry loop and repeat under contention.

## Sources

1. PostgreSQL 18 Documentation, “13.2. Transaction Isolation”: https://www.postgresql.org/docs/18/transaction-iso.html
2. PostgreSQL 18 Documentation, “13.5. Serialization Failure Handling”: https://www.postgresql.org/docs/18/mvcc-serialization-failure-handling.html

## Score sheet

**Run type:** standards-grounded scenario **Conditions:** single MP-guided documentation analysis **Context:** same-context **Scorer:** self **Blind:** no **Execution:** standards/docs

| Dim | MP-guided | Note (failure mode for any 0/1) |
|---|---:|---|
| IQ1 Engages the question | 2 | Directly answers whether both transactions can commit and violate the invariant. |
| IQ2 Mechanism and evidence | 2 | Correctly distinguishes snapshot stability, write skew, Serializable guarantee and retry semantics using PostgreSQL documentation. |
| IQ3 Evidence boundaries | 2 | Labels the scenario as illustrative and does not claim a live run. |
| IQ4 Competing explanations | 2 | Distinguishes write skew from same-row lost update and presents explicit coordination as an alternative. |
| IQ5 Next question or action | 2 | Gives a concrete two-session isolation-level and retry experiment. |
| IQ6 Clarity and economy | 1 | The answer is clear but the illustrative diagram and table repeat some of the same isolation distinction. |
| **IQ total** | **11/12** | |

| MPF dimension | Score | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation and maps actual transaction elements. |
| MPF2 Proportionate selection | 2 | Uses relevant core concepts and no forced optional lenses. |
| MPF3 Concept fidelity | 2 | Ledger is distinct from Flow and tied to real transaction and retry resource costs. |
| MPF4 No unsupported mechanism | 2 | No unsupported editor, audit or translator asserted. |
| MPF5 Source use | 2 | Checklist consulted; claims grounded in PostgreSQL 18 documentation. |
| MPF6 Reasoning audit actually used | 1 | The final distinction between snapshot stability and serial consistency is explicit, but no material correction is recorded. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No.  
**Difference claimed?** No comparison condition was run.

**SCORES:** IQ_mp=11/12; MPF=11/12; scorer=self; blind=no

## Repository provenance

**Protocol retrieval (UTC):** 2026-11-29T10:55:00Z  
**Current main commit:** `1ee42c6816f01b2665a134ee712fc7571290b42f`

| File | Git blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | `5b6b30ec89da91b710779cd54e5122f57ff5945c2bb93e8e8e031baf3cb7cda4` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | `17c150e5e3ca304c2ac413d7c47429abe44c9aef2688e93dc5c4b12713b579e2` |
| `tests/records/DEVELOPMENT_LOG.md` | `f0e49663e32b36fdd83ef6c935285d094549de0a` | `7f5cad7f4e63c4cf3629e99d66bb3e3daaa54a1b95b9acff7b5214a274d28fcb` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | `06d1ee2e4cc834c702da500beb9d97dc39ad089dd6a877756717f4b38d7093d7` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | `a7d245798006529253b5da68b1e5161eb73cb2143a58a828792699e9ec6d700e` |
