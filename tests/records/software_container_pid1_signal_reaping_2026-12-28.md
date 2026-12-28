# Container PID 1: Signal Handling, Orphan Adoption and Zombie Reaping

**Test ID:** MP-SOFTWARE-2026-12-28-01  
**Run type:** Standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

**Repository:** `memoryprismv1/memoryprism`  
**Main commit:** `33ad7308daae2744a426b991d40fa2d139143b84` (2026-12-27T17:54:21Z)  
**Retrieved:** 2026-12-28T16:28:54Z

**Fetched-file provenance**

| File | Git blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095` |
| `tests/records/DEVELOPMENT_LOG.md` | `8aa5937ce6d1e34e61733342c6e64b3f52df1f4b` | `37a010d2222bf87b1123e01bba8bf0a21ef1df1b89159e346eef23c523e8d670` |

## Scenario and operating invariant

A container runs an application that launches helper processes and worker grandchildren. When the orchestrator stops the container, shutdown sometimes consumes the entire grace period and ends in a forced kill. On long-running instances, zombie processes accumulate.

**Operating invariant:** the container's main process must receive and correctly handle the configured stop signal, propagate shutdown to the intended workload, collect terminated children, and exit within the configured grace period. A clean shutdown is not established merely because the container eventually disappears.

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | Linux PID namespace, container runtime, process tree, application entrypoint and configured stop timeout. |
| Constraints | PID 1's special signal rules, parent/child relationships, namespace visibility, and the fact that only a parent or subreaper can wait for its children. |
| Flow | Stop signal travels from runtime to namespace init and, if implemented, onward to application processes; child exit status flows back through `wait()`/`waitpid()`. |
| P-Memory | The process table retains a terminated child's PID and exit status as a zombie until it is waited for. |
| Ledger | Unreaped zombies consume process-table slots; shutdown consumes time from a finite grace period, and failure to reap can exhaust process capacity. |
| Identity | The PID namespace defines which process is PID 1 and which processes are visible and signal-addressable from inside the container. |

## Findings

### There are two different problems

**Signal delivery is not child reaping.** A container can have correct signal forwarding and still leak zombies. It can reap children correctly and still fail to deliver shutdown to the application.

### 1. Why PID 1 is special

The first process in a new Linux PID namespace becomes that namespace's init process and receives PID 1. It adopts orphaned processes from within the namespace, unless a nearer ancestor has been configured as a child subreaper.

Linux applies special signal rules to namespace init: processes inside that namespace can send it only signals for which it has installed a handler. An ancestor namespace can send signals subject to the same handler rule, except that SIGKILL and SIGSTOP are special cases. Thus an ordinary application running directly as PID 1 cannot assume that the usual default action for SIGTERM will terminate it.

The namespace init process also has a lifecycle role: if it terminates, the kernel terminates the remaining processes in that PID namespace. It is not simply an arbitrary process with a convenient number.

### 2. Why shell-form entrypoints can delay shutdown

Docker's shell form starts the command under `/bin/sh -c`. The shell becomes the container's main process, while the application is its child. Docker's own build check warns that the shell does not pass signals to the child automatically. The stop signal can therefore reach the shell without reaching the application that needs to shut down.

Exec form avoids this extra shell parent: the executable becomes PID 1. A wrapper script can also use `exec` to replace itself with the application.

But exec form is not a complete init system. It fixes the extra shell process and signal path; it does not automatically make an application reap orphaned grandchildren. And because the application is now PID 1, it must account for PID 1's signal semantics.

### 3. Why zombies accumulate

When a child terminates, the kernel keeps a small amount of information—such as its PID and exit status—until its parent collects that status with `wait()`, `waitpid()` or `waitid()`. Until then, the terminated child remains a zombie and occupies a process-table slot.

An orphan and a zombie are not synonyms:

- **Orphan:** a still-running child whose parent has exited. It is reparented to the namespace init process or a nearer subreaper.
- **Zombie:** a terminated child whose exit status has not yet been collected by its parent.

A process that launches children must reap its own terminated children. A container init process is useful because it can adopt orphaned descendants and reap them. It does not magically reap children that are still owned by another live parent and that parent refuses to collect.

### 4. What Docker does during stop

Docker sends the configured stop signal to the container's main process. By default this is SIGTERM. If the process has not exited by the end of the grace period, Docker sends SIGKILL. The timeout can be configured.

A slow stop therefore has at least two distinct explanations:

1. The application never received SIGTERM, perhaps because a shell is PID 1 and did not forward it.
2. The application received SIGTERM but needs more time to drain work, close connections or finish cleanup; the configured grace period is too short.

Exit code 137 after a timeout is consistent with a forced SIGKILL, but it does not by itself establish why graceful shutdown failed. Logs or tracing are needed to determine whether the application received the first signal and what it did afterward.

## Design and recovery

For a single foreground application:

- Prefer exec-form `ENTRYPOINT`/`CMD`, or have a wrapper script finish with `exec`.
- Ensure the application installs and tests an appropriate signal handler, and that its shutdown duration fits the runtime's grace period.
- Ensure it waits for every child it creates and handles SIGCHLD correctly.

For applications that spawn helpers or grandchildren:

- Use a small init such as Docker's `--init` (backed by Tini in the standard Docker installation), or an explicitly installed init such as Tini.
- The init process becomes PID 1, forwards signals to the child workload and reaps orphaned processes.
- If the workload starts multiple cooperating processes, verify whether signal forwarding to the process group is required; do not assume a single-child forwarder will manage every process topology.
- Keep application-level child reaping in place. A container init is not a substitute for correct ownership and waiting by live parent processes.

## Diagnostic matrix

| Test | What it separates | Expected observation |
|---|---|---|
| Shell-form entrypoint vs exec-form entrypoint | Signal path through a shell vs direct PID 1 | Check which process receives SIGTERM and whether the application logs it. |
| Exec-form app with and without an explicit SIGTERM handler | PID 1 signal rule vs entrypoint syntax | Direct PID 1 still needs correct signal handling. |
| Parent exits while a grandchild remains | Orphan adoption | The orphan should be reparented to PID 1 or the nearest subreaper. |
| Child exits while its parent remains alive | Child's own wait responsibility | It stays a zombie until that parent collects its status. |
| Same workload with Docker `--init` | Missing namespace init duties | Init should forward signals and reap orphaned descendants. |
| Grace period shorter and longer than measured cleanup | Signal-delivery failure vs insufficient time | Logs distinguish no signal handling from cleanup that simply exceeds the timeout. |

Useful observability: inspect the process tree and process states inside the namespace; look for state `Z`; record SIGTERM receipt and shutdown milestones; compare stop duration with the configured timeout; and inspect the final exit status. A zombie count alone does not reveal which live parent failed to reap it.

## Limits

- The behaviour described is Linux PID-namespace behaviour; other container platforms and operating systems may differ.
- Docker's `--init` implementation and process-group forwarding details should be checked against the deployed runtime and init version.
- The design analysis is based on Linux and Docker documentation. No container, orchestrator or process tree was run; no shutdown timings were measured.

## Sources

- Linux man-pages, `pid_namespaces(7)`: https://man7.org/linux/man-pages/man7/pid_namespaces.7.html
- Linux man-pages, `waitpid(2)`: https://man.archlinux.org/man/waitpid.2.en
- Docker Docs, `JSONArgsRecommended`: https://docs.docker.com/reference/build-checks/json-args-recommended/
- Docker Docs, `docker container stop`: https://docs.docker.com/reference/cli/docker/container/stop/
- Docker Docs, `docker container run` (`--init`): https://docs.docker.com/reference/cli/docker/container/run/
- Tini README: https://github.com/krallin/tini

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains both shutdown delay and zombie accumulation. |
| IQ2 Mechanism and evidence | 2 | Separates PID 1 signal rules, shell forwarding, orphan adoption and wait/reap semantics using primary documentation. |
| IQ3 Evidence boundaries | 2 | Runtime-specific details and untested behaviour are identified; no live test claimed. |
| IQ4 Competing explanations | 2 | Missing signal forwarding and insufficient shutdown time predict different logs and timings. |
| IQ5 Next question or action | 2 | Supplies a diagnostic matrix that isolates the failure layer. |
| IQ6 Clarity and economy | 1 | Several Linux process relationships are necessary to prevent common conflations; explanation remains technically dense. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Query-specific inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Board, Constraints, Flow, P-Memory, Ledger and Identity each explain a concrete part of the scenario. |
| MPF3 Concept fidelity | 2 | Constraints are separated from process behaviour; Flow, P-Memory and Ledger are not collapsed. |
| MPF4 No unsupported mechanism | 2 | Only kernel- and runtime-defined behaviour is attributed to processes; no inferred intent or audit. |
| MPF5 Source use | 2 | Current skill and checklist consulted; the mapping follows their distinctions. |
| MPF6 Reasoning audit used | 2 | Audit corrected the tempting but incomplete fix: exec form solves shell indirection, not child reaping; the init/reaper requirement is separate. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=12/12; scorer=self; blind=no