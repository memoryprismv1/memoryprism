# Kubernetes Pod Eviction During Graceful Shutdown

**Test ID:** MP-SOFTWARE-2026-12-21-01  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided documentation synthesis  
**Context:** Same-context · **Scorer:** Self · **Blind:** No · **Execution:** Standards/docs

**Repository snapshot:** `main` at `3dedd3b584a7e944fc2b1efa37e55787878e4e28` (commit timestamp `2026-12-20T09:59:43Z`). **Retrieved:** `2026-12-21T08:40:22.116Z`.

## Scenario and operating invariant

A Kubernetes pod is being terminated while its application is still shutting down. The question is whether the platform guarantees a clean handoff to a replacement.

**Operating invariant:** A controller can restore the desired number of pod instances, but that does not by itself guarantee that the old process stopped cleanly, that in-flight work completed, or that external side effects occurred exactly once.

## Pre-research reasoning snapshot

| MP concept | Concrete feature in this inquiry |
|---|---|
| Board | Kubernetes API server, kubelet, scheduler, workload controller, node pressure and disruption policy. |
| Identity | Pod instance identity differs from workload membership; cluster-manager authority differs from application-owner authority. |
| Constraints | Grace period, resource pressure, PodDisruptionBudget and controller desired state. |
| Flow Under Constraint | Termination signal, endpoint state, request draining, process shutdown and replacement scheduling. |
| Accumulation Patterns | Terminating pods, pending disruptions, queued work and resource pressure may build up. |
| Legacy | Persistent volumes, external side effects and unfinished work may outlive the pod instance. |
| Ledger | Remaining CPU/memory, shutdown time, retry budget and replacement capacity. |

**Initial hypotheses**
1. An API-initiated eviction provides a policy-controlled handoff: disruption budget is checked and the pod receives its configured termination grace period.
2. Node-pressure eviction is a different path and may terminate the pod without respecting the PDB or configured grace period.
3. Even when pod replacement succeeds, application-level work may be incomplete or duplicated unless the application has its own draining, checkpointing or idempotency rules.

**Discriminating observations:** identify the eviction path; inspect pod conditions/events, termination timestamps, EndpointSlice state, controller replica state and application-level completion records.

**Unknowns:** how shutdown overruns are handled, how replacement overlaps with the old process, and which state survives replacement.

## Relevant system states and constraints

A pod is an instance, not the durable identity of the workload. A Deployment or StatefulSet expresses desired workload state and creates replacement instances through its controller. A replacement pod is a new instance; it does not inherit the old process's in-memory state merely because it serves the same workload.

The authority path matters:

- An application owner configures workload behaviour and may define a PodDisruptionBudget.
- A cluster manager or maintenance operation requests disruption.
- The API server applies the eviction policy for API-initiated eviction.
- The kubelet on the node carries out local process termination.

These actors and roles must not be collapsed into the pod name or UID.

## Evidence and failure behaviour

### API-initiated eviction

The Eviction API is a policy-controlled deletion path. It respects PodDisruptionBudgets and the pod's `terminationGracePeriodSeconds`. If the PDB would be violated, the request may be rejected or delayed. `kubectl drain` uses this API and retries rejected eviction requests until completion or timeout.

### Graceful termination

For ordinary graceful termination, Kubernetes marks the pod as terminating. The kubelet runs any configured `preStop` hook, sends the stop signal (typically SIGTERM), and allows the configured grace period. At expiry, remaining processes are forcibly terminated. The control plane updates EndpointSlice state so terminating endpoints are not treated as ready for regular traffic; applications that need connection draining or session completion still need to implement it.

This is not an atomic handoff. Endpoint state, process shutdown and controller replacement are related but separate transitions. A pod may stop receiving ordinary traffic while still needing to finish existing connections or application work.

### Node-pressure eviction

Node-pressure eviction is not the same as API-initiated eviction. The kubelet may proactively terminate pods to reclaim memory, disk or inode resources. It does not respect a configured PodDisruptionBudget or the pod's `terminationGracePeriodSeconds`. Soft thresholds can use a configured maximum grace period; hard thresholds use zero seconds.

Therefore, the assumption that a PDB protects a workload from every eviction path is false. PDBs govern voluntary disruptions through the relevant API path; involuntary disruptions can still occur and count against the budget.

### Replacement does not settle application work

A workload controller may create a replacement pod to restore desired replica count. That repairs instance count, not necessarily application-level continuity. If the old process was handling a request, job or external side effect, the outcome may be unknown after termination. Durable queues, checkpoints, idempotency keys and reconciliation are application-level mechanisms, not guarantees supplied by pod replacement.

## Findings

- First identify **which eviction path** is in use. API-initiated eviction and node-pressure eviction have materially different guarantees.
- A PDB is not a universal shield. It applies to voluntary disruptions through the Eviction API; node-pressure eviction bypasses it.
- Graceful termination is time-bounded. When the grace period expires, remaining processes are killed.
- Endpoint readiness changes and process termination do not happen as one atomic event. Connection draining and completion of in-flight work require application design.
- A replacement pod restores workload capacity, not the old pod's memory or unfinished work.
- Pod identity, workload membership and actor authority are distinct. Treating a pod identifier as the whole identity model hides the governance boundary.

## Failure and recovery behaviour

For a controlled maintenance drain, inspect PDB status and use the Eviction API path. Give the application enough termination time, implement readiness/connection draining, and ensure durable work can be resumed or safely retried.

For node-pressure events, assume graceful shutdown may be shortened or absent. Use resource requests/limits and node monitoring to reduce the likelihood of pressure, but design the application to tolerate abrupt instance loss.

For work that may be interrupted, persist progress outside the pod and make retries idempotent or reconcilable. Do not infer successful completion from pod deletion or replacement.

## Limits

This is a Kubernetes documentation analysis and constructed scenario, not a live cluster test. No pods were evicted, no node-pressure event was induced, and no workload behaviour was measured. Exact behaviour can vary by Kubernetes version, kubelet configuration, workload controller and application shutdown implementation.

## Sources

- Kubernetes, *Termination of Pods*. https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/
- Kubernetes, *Node-pressure Eviction*. https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/
- Kubernetes, *Disruptions and PodDisruptionBudgets*. https://kubernetes.io/docs/concepts/workloads/pods/disruptions/
- Kubernetes, *API-initiated Eviction*. https://kubernetes.io/docs/concepts/scheduling-eviction/api-eviction/
- Kubernetes, *Safely Drain a Node*. https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided documentation synthesis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Separates controlled shutdown from eviction under pressure. |
| IQ2 Mechanism and evidence | 2 | Distinct Kubernetes paths and guarantees grounded in current docs. |
| IQ3 Evidence boundaries | 2 | Documentation analysis, no live cluster test. |
| IQ4 Competing explanations | 2 | Different eviction paths predict different protections and shutdown outcomes. |
| IQ5 Next question or action | 2 | Inspect eviction reason/path, PDB, termination and application completion state. |
| IQ6 Clarity and economy | 2 | Keeps platform and application guarantees distinct. |
| **IQ total** | **12/12** | Self-scored, single condition. |
| MPF1 Inventory first and concrete | 2 | Pre-research inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Identity, flow, accumulation, legacy and ledger each clarify a real boundary. |
| MPF3 Concept fidelity | 2 | Governance, membership, resource ledger and persistent structure kept distinct. |
| MPF4 No unsupported mechanism | 2 | No implied automatic audit or application-level recovery. |
| MPF5 Source use | 2 | Framework and concept map consulted; software application is treated as an extension where relevant. |
| MPF6 Reasoning audit used | 2 | Corrected the assumption that replica restoration equals successful handoff. |
| **MPF total** | **12/12** | Diagnostic self-assessment. |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**SCORES:** IQ_mp=12/12; MPF=12/12; scorer=self; blind=no.
