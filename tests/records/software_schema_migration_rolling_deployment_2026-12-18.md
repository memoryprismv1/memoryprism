# Database Schema Change During Rolling Deployment: Keeping Old and New Application Versions Compatible

**Test ID:** MP-SOFTWARE-2026-12-18-01  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A production service is deployed gradually. For a period, old and new application instances run at the same time against one database. The team must rename or replace a heavily used column without stopping traffic or losing updates.

Example: the existing `users.full_name` column is being replaced by `users.display_name`.

**Operating invariant:** every application version that can still receive traffic must be able to read and write safely against the schema state it can encounter. A migration is not complete merely because the DDL statement succeeded or the backfill job reported success.

This is a general scenario, not a prescription for one database or migration framework. GitLab's published procedures are used as concrete operational evidence; PostgreSQL's DDL documentation illustrates database-specific locking and rewrite costs.

## Selective MP inventory

| MP concept | Concrete feature |
|---|---|
| **Board** | One live database shared by old and new application instances during a rolling deployment. |
| **P-Memory** | Existing rows, schema versions and migration state left by earlier releases. |
| **Flow** | Application reads/writes, background backfill batches, deployment and rollback traffic. |
| **Ledger** | Database capacity consumed by backfill, WAL, locks, replication lag and the operational cost of maintaining compatibility. |
| **Translator** | A compatibility layer that maps old and new representations while both are in circulation. |
| **Constraints** | SQL locking, schema compatibility, transaction boundaries, data invariants and the finite rollback window. |

No active Editor or autonomous Audit is assumed. A monitoring check or threshold is not itself a corrective mechanism.

## Relevant states and constraints

Keep these states separate:

1. **Schema state:** which columns, indexes and constraints exist.
2. **Application state:** which versions are deployed and can still receive requests or background jobs.
3. **Data state:** which rows have been copied, which are current, and whether old/new representations agree.
4. **Migration-job state:** queued, running, retried, completed and verified are different states.
5. **Deployment state:** rollout complete does not prove every external worker, delayed job or long-lived process has stopped using the old schema.

A direct column rename is unsafe during overlap if old code still issues queries against the old name. GitLab's downtime-avoidance guidance explicitly notes this risk and documents staged rename procedures. For large tables it recommends batched background migration rather than copying all rows in one regular migration.

## A safe migration shape

The broad pattern is **expand → migrate → switch → contract**. The exact implementation depends on the database, framework and data invariant.

### 1. Expand the schema

Add the new column while retaining the old one. The database operation itself still needs review: PostgreSQL documents that many `ALTER TABLE` forms acquire `ACCESS EXCLUSIVE` locks, and some changes can rewrite the table and indexes. A syntactically small migration is not necessarily operationally cheap.

### 2. Deploy compatibility code

Deploy code that can coexist with the old schema and old application instances. Depending on the data model, this can mean reading both representations and writing both, or using a database-supported concurrent rename mechanism. If dual writes are used, they need a defined transaction/ordering rule so that a partial write or competing update cannot silently make the two columns disagree.

Do not assume that a generic dual-write recipe is always correct. GitLab's own column-renaming procedure uses a specific concurrent-rename helper and staged migrations; its documentation also calls out views, indexes and foreign keys as additional dependencies.

### 3. Backfill historical rows

Copy existing values in bounded batches. The job should be retry-safe and idempotent. A critical race is:

- Backfill reads an old value.
- A user updates the row through the new application.
- Backfill writes its earlier value afterwards.

A naive backfill can overwrite the newer user update. The job therefore needs a conflict rule, such as a conditional update based on version/timestamp or a write path that makes the new representation authoritative. The correct rule depends on the application's semantics.

Large backfills also consume database capacity. GitLab's guidance uses batched jobs for large/high-traffic data migrations, requires idempotence, and recommends monitoring database health and throttling work when necessary. A background job being queued or running does not mean the dataset is ready for new code to depend on it.

### 4. Verify before switching reads

Measure remaining nulls, mismatches and failed batches. Verify the backfill's final state, not only its job status. Check that old application instances, scheduled jobs and external consumers no longer depend on the old column.

Only then switch reads to the new representation and stop maintaining the old one.

### 5. Contract later

Drop the old column only after all consumers have moved and the rollback window has closed. A rollback is not automatically safe after new code has written values that the old version cannot represent. The migration plan must say whether rollback is still supported, whether reverse synchronization remains active, or whether recovery must roll forward.

## Failure and recovery analysis

| Failure | Why a green migration can hide it | Distinguishing evidence |
|---|---|---|
| Old instance queries removed column | Rolling deployment has not drained every old process | Version-aware query errors; old workers still active |
| Backfill overwrites a live update | Historical copy races with current writes | Row version/timestamp and old/new value history |
| Dual-write paths diverge | One write succeeds while the other fails, or order differs | Mismatch counts and transaction/error logs |
| Backfill retries corrupt state | Job is not idempotent or retry-safe | Re-running a batch changes already-correct rows |
| DDL blocks production traffic | Lock acquisition or table rewrite is expensive | Lock waits, long transactions, replication/WAL lag |
| Cutover happens too early | Job is queued or partly complete, but code assumes completion | Remaining-row count and migration completion state |
| Rollback cannot read current data | New-only writes occurred after old code was retired | Compatibility test against data written by the new version |

## Findings

1. The difficult part is not the column operation alone; it is maintaining compatibility across overlapping application, schema and data states.
2. Backfill is a concurrent workload, not a one-time administrative copy. Its ordering relative to live writes must be explicit.
3. Retry safety and completion verification are separate requirements. A retryable job can still be wrong if it overwrites newer data.
4. Database-specific DDL behaviour matters: lock levels, rewrites, indexes, constraints and views can dominate deployment risk.
5. Rollback is bounded by what data the old application version can still understand. Removing the old column is a later state transition, not a cleanup detail to combine casually with the initial deployment.

## Diagnostic next step

Use a staging copy with representative table size and traffic. Keep one old application instance alive while deploying the new version; run the backfill in small batches; update selected rows concurrently; deliberately retry a batch; and pause before cutover.

Observe:
- Whether old and new versions both remain functional.
- Whether backfill can overwrite a newer user update.
- Whether retrying a batch changes already-correct rows.
- Whether mismatch/null counts reach zero.
- Lock wait time, transaction duration, WAL growth and replica lag.
- Whether rollback remains possible after new-version writes.

The decisive result is not “migration succeeded.” It is that every supported intermediate state preserves the data invariant and can be observed. No staging or production system was run for this record.

## Limits

This is a standards-grounded design scenario, not a live migration, fault-injection run or benchmark. GitLab documentation describes GitLab's own migration framework and should not be treated as a universal implementation recipe. PostgreSQL lock and rewrite behaviour is version-specific; other databases differ.

## Sources

- GitLab, “Avoiding downtime in migrations.” https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/
- GitLab, “Batched background migrations.” https://docs.gitlab.com/development/database/batched_background_migrations/
- PostgreSQL 19 documentation, “ALTER TABLE.” https://www.postgresql.org/docs/current/sql-altertable.html
- Sato, D. (2014), “Parallel Change,” Martin Fowler. https://martinfowler.com/bliki/ParallelChange.html

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Scenario and compatibility invariant stated directly. |
| IQ2 Mechanism and evidence | 2 | Deployment pattern tied to GitLab and PostgreSQL documentation. |
| IQ3 Evidence boundaries | 2 | Vendor-specific procedure separated from general pattern; no live run claimed. |
| IQ4 Competing explanations | 2 | Failure modes are tied to distinct observable evidence. |
| IQ5 Next question or action | 2 | Staging sequence deliberately exposes overlap, race and retry behaviour. |
| IQ6 Clarity and economy | 1 | Several interacting states and operational caveats make this dense. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete inventory precedes the analysis. |
| MPF2 Proportionate selection | 2 | Each selected concept maps to a real feature; unused concepts are omitted. |
| MPF3 Concept fidelity | 2 | Flow, Ledger, Constraints and Translator are kept distinct. |
| MPF4 No unsupported mechanism | 2 | No fictional autonomous editor, audit or correction is asserted. |
| MPF5 Source use | 2 | Framework checklist and domain standards/docs were consulted and applied. |
| MPF6 Reasoning audit used | 1 | Audit added the stale-backfill race and rollback boundary; the generic migration sequence remains implementation-dependent. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No demonstrated difference; only one condition was run.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no

## Repository provenance

- Repository: `memoryprismv1/memoryprism`
- Current `main` commit inspected: `dfac5b3f429c42fb3185a1bd8eca306ed615796c` (merge of PR #56; commit timestamp `2026-12-17T09:35:19Z`).
- Retrieval timestamp: `2026-12-18T09:46:32Z`.
- Cached protocol/framework files (Git blob SHA; SHA-256):
  - `README.md`: `943560eecd8fa104b6f10fc00667886dfe041b83`; `745791885ac1d337b152a2cfe4671c4d6a0c65c05bd9618a9d5d0a9ae96316f2`
  - `tests/daily/README.md`: `04d295a20c67ff0774d89711c07a475616bf503e`; `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`
  - `tests/daily/SCORING.md`: `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`
  - `tests/records/DEVELOPMENT_LOG.md`: `05e647c892923e48878fcb397f243a0f01ba585d`; `d9e8157e3c2034e32ba0e5aec96fd43705b80e746d3068bca223c3467aed4f85`
  - `skill/memory-prism/SKILL.md`: `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`
  - `skill/memory-prism/references/checklist.md`: `1be28163166ea70104122ab2f3b6ebc73a92f98e`; `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`

The topic index was checked through 17 December 2026. Neither subject appears as a prior record. These are assistant-generated single-condition syntheses; the user did not lead or review the inquiries. No comparative performance claim is made.
