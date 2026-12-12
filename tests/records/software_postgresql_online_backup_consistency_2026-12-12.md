# PostgreSQL Online Backup: Consistency While Writes Continue

**Test ID:** MP-SOFTWARE-2026-12-12-01  
**Date:** 2026-12-12  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A PostgreSQL database must be backed up while applications continue committing transactions. A filesystem copy can read different data files at different moments, so the raw copy may not represent one transaction-consistent instant.

**Operating invariant:** a completed backup must restore to a transactionally consistent database state at a defined recovery point, without requiring the production database to stop accepting normal work during the copy. The recovery point may be later than the beginning of the file copy, but only if all required recovery information is present and replayable.

This test is specifically about PostgreSQL physical base backups and continuous WAL archiving. It does not generalize the mechanism to every database or to logical dumps.

## Selective Memory Prism inventory

| MP concept | Concrete feature in this system |
|---|---|
| Board | Running PostgreSQL cluster, data directory, tablespaces, backup destination, WAL archive and recovery environment |
| Constraints | Concurrent page changes, checkpoint boundaries, WAL sequence continuity, storage capacity and recovery requirements |
| P-Memory | Data files, WAL records, backup label, tablespace map and backup history metadata preserve the state and recovery path |
| Flow | Transactions generate WAL; the base backup copies files; archiving transfers completed WAL segments; restore replays WAL |
| Ledger | Disk and archive capacity, I/O load, WAL generation rate, retention duration and recovery time |
| Architecture / Stability | Base backup plus required WAL and metadata form the recoverable unit |
| Optional lens — Working Lines | The dependency path from backup start through file copy and backup stop to the last required archived WAL segment |

## Relevant system states

These states must not be collapsed:

| State | Meaning | What it does not prove |
|---|---|---|
| Transaction committed on server | Database has committed the transaction according to its commit semantics | Its WAL is already safely present in the external archive |
| Base backup started | PostgreSQL has established the backup start boundary and checkpoint requirements | The copied files are already a standalone consistent backup |
| File copied | A file has been transferred to the backup destination | All files reflect one common instant |
| Backup stopped | PostgreSQL has generated the stop information and determined the final WAL requirement | The required WAL is already archived |
| WAL archived | Required WAL segments have been copied to archive storage | The archive is complete, durable, uncorrupted or retained indefinitely |
| Backup set complete | Base files, metadata and required WAL are present | The restore procedure has been tested successfully |
| Restore completed | PostgreSQL replayed WAL and entered normal operation | The restored application data satisfies every business-level invariant |

## Evidence and mechanism

### 1. Why an ordinary file copy is not enough

A running database updates pages as transactions execute. A long filesystem copy may read one relation file before a transaction and another after it. The resulting set of files can contain mutually inconsistent page states.

PostgreSQL's WAL records database changes and is already central to crash recovery. The physical-backup strategy uses that log to repair inconsistencies in the copied files during restore. The starting file copy therefore does not have to be a perfectly consistent snapshot, provided the backup protocol and required WAL are preserved.

### 2. The online backup boundary

The low-level PostgreSQL API establishes a backup interval:

1. Ensure WAL archiving is enabled and working.
2. Call `pg_backup_start()` and keep that database connection open.
3. Copy the required cluster files and tablespaces while normal database operation continues.
4. Call `pg_backup_stop()` in the same connection.
5. Preserve the returned `backup_label` and, where applicable, `tablespace_map` exactly.
6. Ensure the WAL segment identified as the last required segment has been archived.

PostgreSQL documents that online backups start at the beginning of a checkpoint. The default behaviour waits for a regularly scheduled checkpoint; requesting a fast checkpoint can reduce waiting time but increases immediate I/O demand. The stop function's default `wait_for_archive => true` waits for the required WAL to be archived on a primary with archiving enabled. Disabling that wait is safe only if the backup process independently verifies the required archive files.

The supported higher-level tool `pg_basebackup` packages much of this protocol. Its WAL inclusion/streaming options must be selected deliberately; the backup is not complete merely because the file-copy command returned success.

### 3. Recovery reconstructs consistency

On restore, PostgreSQL restores the base files, supplies the required WAL and enters recovery. WAL replay brings the files to a consistent state. Replay can continue to the latest available archived point or stop at a configured point in time.

This is why the recoverable object is not simply the directory tree. It is the base backup, its metadata, the required WAL sequence and the recovery configuration needed to connect them.

A logical `pg_dump` is a different backup type. It is not a filesystem-level base backup and cannot be combined with physical WAL replay as if it were one.

### 4. Competing interpretations of backup completion

| Interpretation | Prediction | What would disprove it |
|---|---|---|
| “The file copy finished, so the backup is complete.” | A restore should succeed without separately checking the WAL interval | Restore fails or cannot reach the intended recovery point because required WAL or metadata is missing |
| “The base files plus a complete WAL sequence and metadata form the recovery unit.” | Restoring and replaying the required WAL should reach a consistent state | A controlled restore with all documented dependencies present still fails; investigate omitted files, incompatible versions, corruption or incorrect procedure |
| “The backup is complete if the backup job reports success.” | Job status alone predicts recoverability | An isolated restore test fails despite a successful job status |

The second interpretation matches PostgreSQL's documented physical-backup model. The third is not a sufficient operational proof.

## Failure and recovery behaviour

| Failure | Consequence and required handling |
|---|---|
| WAL archive command repeatedly fails | WAL remains locally queued and is retried; monitor lag and disk growth |
| WAL filesystem fills | PostgreSQL can shut down; committed transactions are not thereby lost, but service availability is lost |
| Required archived WAL is missing | The base backup cannot be recovered through the missing interval |
| `pg_backup_stop` times out | Do not assume the backup is valid; verify the stop record and complete WAL set |
| `backup_label` or `tablespace_map` is absent or modified | Recovery may fail or restore tablespaces incorrectly |
| External tablespace omitted from file copy | Restored cluster is incomplete |
| Configuration files omitted | WAL restores database changes, not manual edits to configuration files |
| Backup is never restored in a test | Actual recoverability remains unknown |
| Incremental backup chain has a missing parent | The dependent incremental backup cannot be reconstructed; retain and track all required ancestors |

The archive system is itself a constrained subsystem. PostgreSQL retries failed archiving, but if the archive destination is unavailable or full, local WAL accumulates. If the archiver falls behind, the exposure to data loss in a disaster increases and local storage pressure grows.

## Findings

- **[Documented]** PostgreSQL can take a physical base backup while normal database operations continue.
- **[Documented]** WAL replay repairs internal inconsistencies in the copied files and produces a consistent restored state.
- **[Documented]** The backup requires a continuous sequence of WAL extending back at least to the backup start, together with the required backup metadata.
- **[Documented]** The `pg_backup_stop` result includes critical metadata and identifies the last WAL segment required for a complete backup.
- **[Documented]** Archiving failures cause retries and local WAL accumulation; insufficient storage can eventually take the database offline.
- **[Reasonable inference]** A successful backup should be defined by demonstrated restore capability, not by successful completion of a copy job.
- **[Open question]** What independent evidence is sufficient to certify that a backup set, its WAL and its metadata are complete, durable and restorable after the production system is unavailable?

## Diagnostic test plan

No live PostgreSQL cluster or backup was run. A discriminating test would use a disposable PostgreSQL 19 instance:

1. Enable WAL archiving to a separate destination and verify it is working before backup.
2. Run a workload that continuously updates related rows while transactions commit.
3. Start a physical base backup with `pg_basebackup` or the documented low-level API.
4. Continue the workload throughout file copying; record transaction IDs or application-level version markers.
5. Stop the backup and verify the backup metadata and every required WAL segment are present.
6. Restore into an isolated environment and allow WAL recovery to complete.
7. Check database integrity and application invariants, not just server startup.
8. Repeat after deliberately withholding one required WAL segment. The restore should fail to reach the intended recovery point.
9. Repeat with an archiver outage and monitor archive lag, local WAL growth, disk capacity and recovery after the archive destination returns.
10. Perform a point-in-time restore and verify that committed transactions before the target are present while transactions after it are absent.

Record PostgreSQL version, backup tool/API, backup start and stop LSNs, archive segment inventory, tablespace map, backup manifest, transaction markers, archive lag, storage usage, restore target, recovery duration and integrity checks.

## Observable decision trail

1. Rejected the assumption that a file copy made during writes must itself be a consistent database snapshot.
2. Identified WAL as the mechanism that lets PostgreSQL repair the copied files during recovery.
3. Separated backup start, file-copy completion, backup stop, WAL archival and restore completion.
4. Corrected the backup unit from “copied directory” to “base backup plus metadata plus required WAL.”
5. Identified archive lag and storage exhaustion as operational failures, not merely backup-job errors.
6. Distinguished a successful backup operation from demonstrated recoverability.
7. Limited the result to PostgreSQL physical backups; logical dumps and other database products have different mechanisms.

This is an ordered summary of observable research decisions, not a verbatim internal-reasoning transcript.

## Sources

1. PostgreSQL 19 Documentation, “Continuous Archiving and Point-in-Time Recovery (PITR).” WAL recovery model, base backups, incremental backup dependencies, low-level backup API, archive failure behaviour and restore procedure. https://www.postgresql.org/docs/current/continuous-archiving.html
2. PostgreSQL 19 Documentation, “pg_basebackup.” Tool behaviour, backup modes and WAL inclusion options. https://www.postgresql.org/docs/current/app-pgbasebackup.html
3. PostgreSQL 19 Documentation, “Backup Manifest Verification.” Verification of backup manifests and file checksums. https://www.postgresql.org/docs/current/app-pgverifybackup.html

## Source-access note

The PostgreSQL 19 continuous-archiving documentation was opened and checked, including its backup, archive, recovery and caveat sections. The `pg_basebackup` and `pg_verifybackup` documentation links are official documentation references; their detailed pages were not separately opened in this session. Claims about the low-level API and WAL recovery are grounded in the opened continuous-archiving page.

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | States the required restore-consistency invariant |
| IQ2 Mechanism and evidence | 2 | Explains online copy, WAL repair, metadata and recovery using PostgreSQL documentation |
| IQ3 Evidence boundaries | 2 | PostgreSQL physical-backup scope and no-live-test boundary are explicit |
| IQ4 Competing explanations | 2 | Copy completion, backup-set completeness and restore proof are distinguished |
| IQ5 Next question or action | 2 | Controlled restore and missing-WAL tests discriminate the claims |
| IQ6 Clarity and economy | 1 | Several backup states and recovery dependencies make the explanation dense |
| **IQ total** | **11/12** | |

| Dim | MP-guided | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | System-specific inventory precedes interpretation |
| MPF2 Proportionate selection | 2 | Concepts selected for the actual backup/recovery path |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory, Ledger and Architecture remain distinct |
| MPF4 No unsupported mechanism | 2 | No imaginary editor, audit or translator is introduced |
| MPF5 Source use | 2 | Framework/checklist consulted; official PostgreSQL documentation opened and checked |
| MPF6 Reasoning audit used | 2 | Audit exposed the copy-complete versus restore-complete distinction and archive-capacity failure |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** PostgreSQL 19 documentation synthesis; self-scored, same-context and unblinded. No live backup, restore, WAL fault injection or independent evaluation was performed. Findings are not a generic backup prescription for other database systems.

## Repository provenance

- Repository: `memoryprismv1/memoryprism`
- Branch base: `c5568ff935b970c7bd75b3bdd51c1a91a9a3b6af` (latest commit found on 2026-12-12; created 2026-12-11T09:29:37Z).
- Retrieval timestamp for cached framework/protocol files: 2026-12-12T09:32:00Z.
- `tests/daily/README.md`: blob `04d295a20c67ff0774d89711c07a475616bf503e`; SHA-256 `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`.
- `tests/daily/SCORING.md`: blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; SHA-256 `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`.
- `skill/memory-prism/SKILL.md`: blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; SHA-256 `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`.
- `skill/memory-prism/references/checklist.md`: blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`; SHA-256 `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`.
- `tests/records/DEVELOPMENT_LOG.md`: blob `d99c75dd41f1b66e4755cd090767c3a47c2ec6a1`.
- Record created on branch `daily-tests/2026-12-12-assistant-only`; no files on `main` were edited directly.
