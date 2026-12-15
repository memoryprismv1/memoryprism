# Distributed Locks: Preventing a Stale Worker from Writing After Lease Expiry

**Test ID:** MP-SOFTWARE-2026-12-15-01  
**Date:** 2026-12-15  
**Run type:** Standards/documentation-grounded scenario  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Official documentation and technical analysis; no live system or fault injection

## Scenario and operating invariant

Two workers share a resource that must not receive conflicting updates. A coordination service grants worker A a time-limited lease. A pauses for a long garbage-collection stop, VM suspension or network delay. Its lease expires. Worker B acquires the lock and starts a new operation. A later resumes and sends a write that was queued before or during its pause.

A lease service can correctly expire A's lease without being able to stop A's process or recall a network request already in flight.

**Operating invariant:** once the protected resource has accepted a newer ownership generation, it must reject operations from every older generation. A new owner must not begin protected work until the resource has installed its generation.

This defines the handoff at the protected resource, not merely at the time the lock service's lease timer expires.

## Selective Memory Prism inventory

| MP concept | Concrete feature in this system |
|---|---|
| Board | Lock service, worker processes, network, shared storage and recovery/restore environment. |
| Constraints | Processes and packets can be delayed; lease expiry does not revoke an already-running process or an in-flight write. |
| Editors (candidate) | Lease grant/revocation and resource-side fencing determine which worker's writes remain admissible. |
| P-Memory | The resource's persisted highest accepted fencing generation survives individual worker lifetimes. |
| Ledger | Lease renewals, retries, resource availability and retained idempotency state have operational costs. |
| Flow Under Constraint | Ownership tokens and write requests travel over independent paths and can arrive in a different order from their creation. |

## Findings

### 1. Lease expiry is not process revocation

The lock service can decide that A's lease has expired and grant B a new lease. It cannot guarantee that A has stopped executing. A may be paused and unaware of the expiry, or a write sent before expiry may be delayed in the network and arrive later.

A last-second client-side check of the lease is not enough: the process can pause between the check and the write. This is the core stale-owner race described by Martin Kleppmann. [1]

### 2. A fencing token makes ownership order visible to storage

Each successful acquisition receives a strictly increasing token. For example:

- A acquires the lease and receives token 41.
- A pauses; its lease expires.
- B acquires a new lease and receives token 42.
- The protected resource installs generation 42.
- B writes with token 42.
- A resumes and attempts to write with token 41; the resource rejects it.

The resource, not the worker, enforces the rule. It stores the current generation and atomically rejects writes carrying a lower generation. ZooKeeper exposes ordered updates and sequential ephemeral nodes; etcd provides an executable lease-expiry/fencing example in which storage rejects the old lease version. [2][3]

### 3. The handoff needs a resource-side linearization point

There is a subtle race if storage only remembers the highest token it has already seen. Suppose B has received token 42, but has not yet registered it with storage. A's delayed token-41 write could arrive first and be accepted because storage has not yet observed 42.

Therefore, the protocol must be:

1. Lock service grants B token 42.
2. B (or a trusted coordinator) atomically installs generation 42 at the protected resource.
3. Only after installation is confirmed may B begin protected writes.
4. Storage accepts only writes whose token equals the installed generation (or, where multiple same-owner writes are allowed, whose token is not older than the installed generation).

The generation installation is the handoff's linearization point. A write accepted before that point is ordered before B's ownership becomes usable. If the product requirement says that no old write may take effect after the lock service's expiry instant—even before storage can learn of the new generation—then the lock and resource need a stronger atomic coordination protocol. A lease timer alone cannot provide that cross-system guarantee.

### 4. Fencing is not a substitute for idempotency

A fencing token orders owners; it does not deduplicate repeated requests from the same owner. If B sends the same write twice with token 42, both may be accepted unless the operation is separately idempotent or version-checked.

For non-idempotent effects, pair fencing with an operation ID, deduplication record or conditional state transition. If the protected resource is an external API that cannot validate fencing tokens, place a validating gateway in front of it or use a different coordination design. A token checked only by the client is not fencing.

### 5. Recovery must not move the generation backwards

The resource's accepted generation must survive restart and restore. If a backup restores generation 41 after generation 42 was already issued, an old worker with token 41 could become admissible again. The token authority and the resource's durable generation therefore need a recovery contract: monotonicity must survive failover, snapshot restore and disaster recovery, or the resource must be re-fenced before accepting writes.

## Failure and recovery analysis

| Condition | Failure risk | Required behaviour |
|---|---|---|
| Worker pauses beyond lease TTL | Old worker resumes believing it still owns the resource. | Resource rejects its stale token after newer generation installation. |
| Old write is delayed in network | A request arrives after a new owner starts. | Validate token at the resource on every protected operation. |
| Old write arrives before new generation installation | Resource has not yet observed the newer token. | Do not let new owner start until installation succeeds; define installation as handoff point. |
| Generation-install response is lost | New owner cannot tell whether the fence was installed. | Retry idempotently or read back the current generation before proceeding. |
| Lock service fails over | Token may repeat or regress if authority is not durable/ordered. | Use a monotonic generation source with documented failover semantics. |
| Storage restarts or is restored | A stale snapshot may forget a newer generation. | Persist generation outside rollback-prone state or re-fence before reopening writes. |
| One logical operation writes several resources | Some resources may install the new generation while others do not. | Coordinate installation across the protected set or route writes through one authoritative gate. |
| Same owner retries a command | Duplicate side effect despite valid token. | Add operation-level idempotency or conditional update semantics. |
| External API cannot inspect token | Old worker can still cause an unvalidated side effect. | Use a fencing-aware adapter/gateway or avoid relying on the lease for correctness. |

## Competing design choices

| Design | Appropriate when | Limitation |
|---|---|---|
| Lease only | Duplicate work is merely inefficient and occasional overlap is tolerable. | Does not make stale writes safe. |
| Lease plus resource-side fencing | A shared resource can atomically validate and persist generations. | Requires resource cooperation and a defined installation handshake. |
| Database transaction / conditional update | The invariant can be enforced close to the data. | May remove the need for a distributed lock entirely. |
| Idempotent operation key | Retries may duplicate the same logical command. | Does not order two different owners or prevent stale overwrite by itself. |

A lock should not be introduced automatically. If a unique constraint, compare-and-set or transaction can enforce the invariant directly at the resource, that may be simpler than adding a lease service and recovery protocol.

## Acceptance tests

1. A obtains token 41, pauses, and its lease expires.
2. B obtains token 42 and installs it at storage.
3. B's token-42 write succeeds.
4. A resumes; its token-41 write is rejected.
5. A's old request is delayed until after B installs token 42; it is rejected on arrival.
6. A's old request arrives before B installs token 42; it may be accepted, but B must not start protected work until installation completes. The test verifies the chosen handoff ordering.
7. B's install succeeds but its response is lost; retry/read-back does not regress or corrupt the generation.
8. Lock-service failover cannot issue a token lower than a previously issued generation.
9. Storage restart/restore cannot reopen acceptance of an older generation.
10. Duplicate B requests with the same token are deduplicated when the operation is non-idempotent.

These are proposed acceptance tests, not executed tests.

## Memory Prism interpretation

The Board is distributed across components with independent clocks, pauses and failure modes. Lease expiry changes the coordination service's state; it does not alter the state of a paused worker or recall a packet. The resource-side generation is persistent memory of the latest accepted authority. Fencing is an active admission rule at the resource, not an attribute the client can enforce on itself.

The audit of the initial design exposed an incomplete safety story: comparing a request only with the highest token previously *written* leaves a gap before the new token reaches storage. Requiring an explicit generation-installation handshake makes the handoff boundary visible. The Ledger includes availability cost: storage must be reachable to install the new generation, and a new owner may have to wait rather than proceed unsafely.

## Limits

- The scenario describes one protected resource; multi-resource atomicity needs a separate design.
- Token generation and resource installation must be backed by a concrete consistency model.
- Fencing cannot undo a stale external side effect already performed by a system that does not validate tokens.
- Fencing does not deduplicate retries by the current owner.
- No live ZooKeeper, etcd or storage service was run; no process pause, network delay or failover was injected.

## Sources

1. Kleppmann, M. (2016). “How to do distributed locking.” [Article](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html). Explains stale lease holders, arbitrary process/network delays and resource-side fencing; opened and checked.
2. Apache ZooKeeper, “Recipes and Solutions.” [Documentation](https://zookeeper.apache.org/doc/current/recipes.html). Describes ordered updates, ephemeral sequential nodes and lock recipes; opened and checked.
3. etcd, `contrib/lock/README.md`. [Source](https://github.com/etcd-io/etcd/blob/main/contrib/lock/README.md). Executable example of lease expiry and storage-side version/fencing validation; opened and checked.
4. Apache ZooKeeper Programmer's Guide, “Sequence Nodes — Unique Naming.” [Documentation](https://zookeeper.apache.org/doc/r3.5.7/zookeeperProgrammers.html). Documents monotonically increasing sequence numbers; checked.

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the scenario | 2 | States the stale-owner race and the resource safety invariant. |
| IQ2 Mechanism and evidence | 2 | Grounds lease expiry, fencing and ordered tokens in technical sources. |
| IQ3 Evidence boundaries | 2 | Separates documented mechanisms, design requirements and unexecuted tests. |
| IQ4 Competing explanations | 2 | Compares lease-only, fencing, transactional and idempotency approaches. |
| IQ5 Next question or action | 1 | Supplies concrete acceptance tests, but no live fault-injection run was performed. |
| IQ6 Clarity and economy | 2 | Makes the handoff race and token/idempotency distinction explicit. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes system interpretation. |
| MPF2 Proportionate selection | 2 | Uses only concepts that explain the scenario. |
| MPF3 Concept fidelity | 2 | Board, constraints, persistent state, editor and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No client-side enforcement or autonomous audit is invented. |
| MPF5 Source use | 2 | Skill/checklist consulted; primary technical documentation opened and checked. |
| MPF6 Reasoning audit used | 2 | Audit found the pre-install race and added an explicit handoff protocol. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No baseline condition; no comparison claimed.  
**Scores:** IQ 11/12; MPF 12/12; self-scored, same-context, unblinded.

## Repository provenance

- Repository: `memoryprismv1/memoryprism`
- Current-main base: `ad9a37628844d18710efd4e18468a24d0f18004b`
- Retrieval time (UTC): 2026-12-15 08:23
- `tests/daily/README.md`: blob `04d295a20c67ff0774d89711c07a475616bf503e`; SHA-256 `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`
- `tests/daily/SCORING.md`: blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; SHA-256 `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`
- `skill/memory-prism/SKILL.md`: blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; SHA-256 `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`
- `skill/memory-prism/references/checklist.md`: blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`; SHA-256 `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`
- `tests/records/DEVELOPMENT_LOG.md`: blob `a1785e9a64eb1efa2d77ee564550b418ca7d3316`; SHA-256 `773732cf38d1e2be1d8f0a21dd2f024ecce2fb8c90238d3356b1e6d4fd6fd315`.
- Documentation-grounded design scenario only; no live implementation or fault injection was run.
