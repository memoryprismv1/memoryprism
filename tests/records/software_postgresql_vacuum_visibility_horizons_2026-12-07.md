# PostgreSQL Vacuuming: When Old Row Versions Cannot Yet Be Reclaimed

**Test ID:** MP-SOFTWARE-2026-12-07-01  
**Date:** 2026-12-07  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A PostgreSQL table receives frequent updates and deletes. Disk use grows, autovacuum runs, but some old row versions remain and the table does not shrink at the operating-system level. A long-running transaction or replication slot may be holding back cleanup.

**Invariant:** a row version must remain available while any transaction may still need to observe it; once it is no longer needed, maintenance should make its space reusable without compromising concurrent readers or transaction-ID safety.

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| Board | PostgreSQL MVCC snapshot rules, transaction-ID space, active sessions, replication slots, table/index layout and workload |
| Constraints | A tuple cannot be removed while it may still be visible to a relevant snapshot; transaction IDs are finite-width |
| Editors | VACUUM actively removes reclaimable dead tuple versions and updates visibility/freeze metadata; eligibility is constrained by the oldest relevant transaction horizon |
| P-Memory | Tuple versions preserve prior committed states for concurrent snapshots; visibility map and frozen status retain structural facts used by later scans |
| Flow | Inserts, updates, deletes, vacuum scans and index cleanup |
| Accumulation | Dead tuple versions, dead index entries and reusable free space |
| Ledger | Disk capacity, vacuum I/O/CPU, extra temporary disk for table rewrites, and the cost of holding old versions |

## Mechanism and evidence

### 1. UPDATE and DELETE do not immediately erase the previous tuple

PostgreSQL uses multiversion concurrency control (MVCC). An update creates a new row version; the older version may still be visible to a transaction whose snapshot predates the update. Deleting a row similarly marks it deleted without immediately removing the physical version. The old version becomes reclaimable only when no relevant transaction can still see it.

A long-running transaction can retain an old snapshot and delay removal of row versions. Replication slots can also retain xmin horizons and delay cleanup. Therefore “dead” does not necessarily mean “safe to erase now”.

### 2. Standard VACUUM reclaims for reuse; it usually does not shrink the file

Standard VACUUM removes eligible dead tuple versions from tables and indexes and marks space reusable by future rows. It generally does not return that space to the operating system, except in limited end-of-file truncation cases. This explains why a table can stop accumulating dead rows yet remain physically large.

VACUUM FULL rewrites the table into a new compact file, requires an ACCESS EXCLUSIVE lock and temporarily needs extra disk space. It is not simply a stronger background vacuum; it has a different operational cost and availability profile.

### 3. Autovacuum can run but still be unable to remove versions

Autovacuum schedules vacuum and analyze work based on changed-row thresholds and related settings. It cannot make old row versions removable while snapshots or replication consumers still require them. A worker can run and still be unable to reclaim versions held behind the visibility horizon.

VACUUM also maintains the visibility map. Pages known to contain only tuples visible to all relevant transactions can be skipped by later vacuum operations, and index-only scans can avoid heap fetches when the visibility map says a page is all-visible.

### 4. Vacuum has another job: preventing transaction-ID wraparound

PostgreSQL transaction IDs are 32-bit and wrap around. Without freezing old row versions, sufficiently old transactions could eventually appear to be in the future under the system's modular comparison rules. VACUUM freezes eligible old tuples and advances the oldest unfrozen transaction horizon. Anti-wraparound vacuuming can be forced even if ordinary autovacuum is disabled.

Long-running transactions and prepared transactions can hold back cleanup and freezing. Replication slots can also hold back relevant horizons. “Autovacuum is on” is therefore not proof that the system is safe; transaction ages and xmin horizons must be inspected.

## Distinguishing symptoms

| Observation | Possible explanation | Inspect |
|---|---|---|
| Dead tuples accumulate and autovacuum rarely runs | Trigger thresholds, disabled tracking, worker capacity or scheduling | Per-table autovacuum settings, worker activity and logs |
| Autovacuum runs but dead tuples remain | Old snapshots or replication horizons retain versions; work may also be incomplete | Long-running transactions, backend xmin, replication-slot xmin |
| Dead tuples are cleaned but file stays large | Space is reusable internally, not returned to OS | Relation size over time and free-space reuse |
| Rewrite shrinks relation but causes disruption | VACUUM FULL / rewrite lock and resource costs | Lock waits, free disk capacity, maintenance window |
| XID age rises despite ordinary vacuuming | Freeze horizon not advancing; possible blockers | relfrozenxid, datfrozenxid, prepared transactions, replication slots |

## Finding

PostgreSQL vacuuming is not merely garbage collection on a timer. It is constrained reclamation in a multiversion system. Old versions persist because another reader may still need them; once safe, vacuum makes their space reusable. The system must also freeze old tuples before transaction-ID wraparound. The important diagnostic distinction is between vacuum not running, vacuum running but blocked by an old visibility horizon, and vacuum succeeding while the file remains physically large.

## Diagnostic investigation plan

On a test instance, create a table with repeated updates while holding a long-running repeatable-read transaction open. Observe dead tuple estimates, vacuum activity, relation size and the oldest xmin. End the old transaction, vacuum again and compare cleanup. Repeat with a replication slot retaining an xmin horizon. Separately track the age of relfrozenxid and datfrozenxid.

Distinguish trigger failure, eligibility blocked by an old snapshot, cleanup completed but storage only reusable, and freeze-horizon risk. Do not run VACUUM FULL as the first diagnostic action; it changes lock and disk-space conditions and can conceal the original mechanism.

## Observable decision trail
1. Initial framing: growing table size might mean autovacuum is not running or not keeping up.
2. Documentation check: PostgreSQL retains obsolete tuple versions for MVCC visibility; standard VACUUM marks their space reusable rather than generally shrinking the file.
3. Correction: a running vacuum does not prove all dead-looking versions are eligible; old transaction and replication horizons can hold cleanup back.
4. Second mechanism found: vacuum also maintains visibility information and freezes old XIDs to prevent wraparound, so its purpose is broader than reclaiming storage.
5. Operational correction: VACUUM FULL is a rewrite with an exclusive lock and extra disk requirement, not a routine escalation.

This is an ordered summary of observable research decisions, not a verbatim internal-reasoning transcript.

## Sources
1. PostgreSQL 19 Documentation, “Routine Vacuuming.” https://www.postgresql.org/docs/19/routine-vacuuming.html
2. PostgreSQL 19 Documentation, “VACUUM.” https://www.postgresql.org/docs/19/sql-vacuum.html
3. PostgreSQL 19 Documentation, “Vacuuming” configuration. https://www.postgresql.org/docs/19/runtime-config-vacuum.html

## Repository provenance
- Retrieved: 2026-12-07T09:19:00Z
- Main commit: `0e9319d20a25612158cf67dc303d5198823b9661`
- Protocol: `tests/daily/README.md` blob `04d295a20c67ff0774d89711c07a475616bf503e`; `tests/daily/SCORING.md` blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`
- Framework: `skill/memory-prism/SKILL.md` blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; checklist blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`
- Prior records consulted: 6 Dec normal blob `e1a0f3308449f0f2177ad6a5297f7a03f9edcc15`; software blob `2adf349dfc703df9a47bc39307b58115c62333de`

## Score sheet
**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains why old versions remain and why files do not shrink |
| IQ2 Mechanism and evidence | 2 | PostgreSQL 19 docs support the distinctions |
| IQ3 Evidence boundaries | 2 | Mechanisms, diagnostic hypotheses and proposed test separated |
| IQ4 Competing explanations | 2 | Separates trigger, visibility-horizon and physical-file explanations |
| IQ5 Next question or action | 2 | Reproducible test isolates long transaction and slot effects |
| IQ6 Clarity and economy | 1 | MVCC and freeze requirements make this dense |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation |
| MPF2 Proportionate selection | 2 | Each included concept contributes to the issue |
| MPF3 Concept fidelity | 2 | Constraints, Editors, P-Memory, Flow, Accumulation and Ledger distinct |
| MPF4 No unsupported mechanism | 2 | No audit or translator invented |
| MPF5 Source use | 2 | Skill and checklist consulted; official PostgreSQL docs opened |
| MPF6 Reasoning audit used | 2 | Corrected “autovacuum off/slow” as the only explanation |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Single assistant-generated documentation synthesis; self-scored, same-context and unblinded. No live PostgreSQL instance, workload or fault injection.

SCORES: IQ=11/12; MPF=12/12; scorer=self; blind=no
