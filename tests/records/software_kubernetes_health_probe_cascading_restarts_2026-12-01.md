# Software Daily Test: Kubernetes Health Probes and Cascading Restarts — 2026-12-01

**Test ID:** MP-SOFTWARE-2026-12-01-01  
**Run type:** Assistant-generated official-documentation synthesis  
**Conditions:** single MP-guided condition; no baseline comparison  
**Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** Kubernetes documentation review; no live cluster or fault injection  
**Question:** Can a health-check mechanism intended to recover a failed application actually cause a healthy application to collapse?

## Scenario

Five application replicas depend on a database that becomes temporarily slow or unavailable. The application's liveness endpoint performs a database query. Probe timeouts occur across replicas; kubelet restarts them. Each restarted replica reconnects to the already overloaded database, while the remaining replicas absorb additional traffic. The probe/restart cycle may amplify the original dependency incident.

This is a constructed failure scenario, not an observed production incident.

## Selective pre-interpretation inventory

| MP concept | Concrete feature |
|---|---|
| Board | Cluster capacity, replica count, incoming traffic and dependency availability. |
| Constraints | CPU/memory limits, restart policy, probe thresholds and minimum serving capacity. |
| Flow Under Constraint | User requests, probe traffic, database calls and reconnect bursts. |
| Ledger | CPU, memory, connection slots and recovery capacity consumed during restart and warm-up. |
| Translator | Health endpoint converts application observations into probe success/failure signals. |
| Viability band | The operating range in which enough replicas remain available to serve traffic. |

## Findings

Kubernetes distinguishes three probe purposes:
- **Liveness** asks whether the container should be restarted. Repeated failures beyond the configured threshold cause kubelet to restart the container.
- **Readiness** asks whether the Pod should receive traffic. A failed readiness probe marks the Pod unready; it does not itself restart the container.
- **Startup** gives slow-starting applications time to initialise and gates liveness/readiness checks until startup succeeds.

These distinctions matter because an unavailable dependency is not necessarily evidence that the application process itself is irrecoverably stuck. If a database outage causes the liveness endpoint to fail, the platform may repeatedly restart processes that would otherwise recover when the database returns.

A more appropriate policy for some architectures is: database unavailable → readiness fails so the replica stops receiving ordinary traffic, while liveness continues to pass if the process is still functioning; process deadlock or unrecoverable internal failure → liveness fails. This is an illustrative policy, not a universal rule: dependency criticality and application semantics determine the correct health model.

Kubernetes documentation explicitly warns that incorrect liveness probes can cause cascading failures under high load. A restart consumes resources and may trigger connection establishment, cache warming and startup work. If remaining replicas are already overloaded, restarting more replicas can reduce capacity further and create a positive feedback loop. [1]

Startup probes address a different failure mode: preventing liveness/readiness checks from killing an application before it has completed legitimate startup. They are not a substitute for correctly separating process health from dependency readiness. [1][2]

## Memory Prism interpretation

The health endpoint is a Translator: it turns selected observations into a signal consumed by the orchestrator. It is not itself an audit of the whole service's viability. The probe configuration and restart policy are Constraints/Editors in the operational system. The Ledger is not merely request volume: restart and recovery work draw on finite CPU, memory, connection and replica headroom. Flow and accumulated recovery burden remain distinct.

## Diagnostic checks

1. Determine whether the failing condition is process failure, dependency unavailability, overload or slow startup.
2. Check whether liveness depends on external services whose outage should not restart the process.
3. Inspect readiness transitions and actual Service endpoint membership.
4. Correlate probe failures with restart count, CPU/memory pressure, connection churn and request latency.
5. Test the failure scenario under controlled dependency delay and verify that restarts do not amplify load.

## Limits

- This is a documentation-grounded scenario, not a live Kubernetes experiment.
- Probe behaviour and endpoint propagation can vary with Kubernetes version and surrounding service infrastructure.
- The suggested DB/readiness policy is illustrative; some applications cannot serve any useful traffic without the database.
- No recovery-capacity threshold or safe probe timing was measured.

## Sources

1. Kubernetes documentation, “Liveness, Readiness, and Startup Probes.” https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/
2. Kubernetes documentation, “Configure Liveness, Readiness and Startup Probes.” https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/

## Score sheet

| Dimension | Score | Rationale |
|---|---:|---|
| IQ1 Question engagement | 2 | Directly answers how recovery logic can worsen failure. |
| IQ2 Mechanism and evidence | 2 | Correctly separates probe purposes and explains restart feedback. |
| IQ3 Evidence boundaries | 2 | Labels scenario as constructed and no live test. |
| IQ4 Competing explanations | 2 | Distinguishes process failure, dependency outage, overload and startup delay. |
| IQ5 Next action | 1 | Gives diagnostic checks but does not execute fault injection. |
| IQ6 Clarity | 2 | Makes the probe distinction operationally clear. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first | 2 | Concrete inventory precedes analysis. |
| MPF2 Proportionate selection | 2 | Uses only relevant concepts. |
| MPF3 Concept fidelity | 2 | Keeps Translator, Ledger and Flow distinct. |
| MPF4 No invented mechanism | 2 | Ties restart consequences to documented Kubernetes behaviour and explicit scenario assumptions. |
| MPF5 Source use | 2 | Uses official Kubernetes documentation. |
| MPF6 Reasoning audit | 1 | Corrects the assumption that dependency failure equals process failure; no runtime test changes the design. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No.  
**Difference claimed:** No baseline or comparison condition was run.  
**SCORES:** IQ=11/12; MPF=11/12; scorer=self; blind=no.
