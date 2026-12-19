# GitHub Actions Concurrency: When New Runs Cancel Older Work

**Test ID:** MP-SOFTWARE-2026-12-19-01  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Official documentation; no live workflow

## Scenario and operating invariant

A repository runs CI and deployment workflows whenever commits are pushed. Several runs may target the same branch or deployment environment while earlier runs are still executing.

The design question is not simply "how do I stop two jobs running together?" It is: **which work may be discarded, which work must be preserved, and what ordering or side-effect guarantees does the system actually provide?**

Two operating policies must be kept separate:

- **Supersedable validation:** an older check becomes less useful when a newer commit arrives; keeping only the latest pending check may be desirable.
- **Deployment work:** each approved release may need to be applied, or at least explicitly accounted for. Silently replacing a pending release may violate the operational requirement.

## Structural model before documentation review

A concurrency group is a named partition of workflow runs or jobs. Within a group, the platform limits simultaneous execution and applies a queue/cancellation policy.

The relevant run lifecycle is:

`dispatched → waiting → running → completed/cancelled`

The group key determines which runs compete. The policy determines what happens to a run that arrives while another is active. These are separate design choices.

The critical state distinctions are:
1. dispatched is not the same as admitted to run;
2. pending is not the same as running;
3. cancelled is not the same as rolled back;
4. completion order is not necessarily dispatch order;
5. a workflow being serialized does not by itself prove that its external side effects are transactionally safe.

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| **Board** | One GitHub repository's Actions scheduling environment; workflows and jobs in that repository may share concurrency groups. |
| **Constraints** | One running item per group; default one-pending replacement; optional bounded queue; case-insensitive group names; cancellation and expression rules. |
| **Flow** | Workflow/job runs move from dispatch to pending, execution, completion or cancellation; deployments may also change external systems. |
| **Ledger** | Runner time and compute consumed by redundant runs, plus the operational cost of interrupted or repeated deployment work. |

No P-Memory, Translator, Editor or Audit is needed to explain the documented scheduler behaviour. A concurrency key is a grouping rule; it is not itself evidence of a state-reading translator or an audit process.

## Documented behaviour

### 1. Default policy: one running and one pending

GitHub documents that at most one workflow or job in a concurrency group can run at a time. If a run is already active, a new run becomes pending. By default, a newly queued run replaces and cancels the existing pending run.

This is a **latest-pending-wins replacement policy**, not a durable FIFO queue. If runs A, B and C arrive while A is running:
- A continues running by default.
- B becomes pending.
- C arrives and replaces B; B is cancelled.
- C is the pending run after that replacement.

### 2. Cancelling the running item is a separate option

Setting `cancel-in-progress: true` also cancels the running workflow or job when a new run enters the same group. It is useful for supersedable checks, but should not be treated as a generic deployment safety mechanism.

A cancellation request does not reverse an API call, deployment action or database mutation that has already completed. That is a general consequence of external side effects, not a rollback guarantee supplied by concurrency groups. A deployment workflow must make its own steps safe under interruption and retry.

### 3. A larger pending queue preserves more work, but not a strict dispatch order

The current GitHub documentation supports `queue: max`, which permits up to 100 pending runs in a group. When full, additional runs are cancelled. It cannot be combined with `cancel-in-progress: true`.

GitHub also warns that processing order is based on when a run started waiting on the group, not when it was dispatched; actual start time can vary, so order is not guaranteed. Therefore, a queue can serialize work without promising that release N always deploys before release N+1 in dispatch order.

### 4. Group naming is part of correctness

Group names are case-insensitive. GitHub warns that workflows using the same group name can cancel each other's pending or running work, even when the workflows are different. A group key should therefore encode the resource that must be protected (for example, an environment) and should avoid accidental collisions.

A key containing a unique commit SHA would make each run its own group and defeat mutual exclusion for a shared deployment target. Conversely, a single group shared by unrelated environments would serialize work unnecessarily.

## Policy comparison

| Requirement | Appropriate starting policy | Important limitation |
|---|---|---|
| Keep CI current as commits arrive | Per-workflow/per-branch group with `cancel-in-progress: true` | Cancels useful work if the group key is too broad; cancellation is not a rollback. |
| Serialize production deployments and retain queued runs | Environment-specific group with `queue: max`; do not set `cancel-in-progress: true` | Up to 100 pending; dispatch order is not guaranteed. |
| Preserve every release in strict version order | Concurrency queue plus a deployment-side monotonic version/release guard | GitHub concurrency alone does not guarantee dispatch order or prevent an older release from overwriting a newer one. |

## Failure analysis

| Failure | Structural cause | Evidence or control needed |
|---|---|---|
| A required release disappears | Default policy replaces an existing pending run | Inspect cancelled run history; choose queue policy based on whether every release must be processed |
| Two environments block each other | Group key omits environment identity | Inspect evaluated group names and use separate environment keys |
| Different workflows cancel each other's pending work | Group names collide across workflows | Include workflow identity where isolation is intended; share only when deliberate |
| A deployment is interrupted halfway | Running item is cancelled after side effects have begun | Make deployment steps retry-safe; use explicit completion/health verification and recovery |
| Releases apply in unexpected order | Queue order is not dispatch-order guaranteed | Check the release version at the deployment boundary; reject stale versions |
| A concurrency setting appears ineffective | Unique key values prevent runs from entering the same group | Inspect the resolved key for each event and matrix/job context |

## Diagnostic next step

In a disposable repository, create a workflow that logs its run ID, commit SHA, group key, start time and completion/cancellation state, then deliberately hold the first run open while triggering two more.

Run the same sequence under:
1. default policy;
2. `cancel-in-progress: true`;
3. `queue: max`.

Then repeat with two workflows sharing a group name and with two environment-specific group names. Confirm which runs remain pending, which are cancelled, and whether observed order follows dispatch order.

For deployment safety, add a test action that records a monotonically increasing release number and rejects a lower number after a higher one has been applied. This tests the separate invariant that concurrency itself does not supply: stale work must not overwrite newer deployed state.

This is a proposed test plan. No GitHub Actions workflow was created or executed for this record.

## Findings

1. Concurrency groups are not simply locks: the queue policy can discard pending work, cancel running work, or retain a bounded queue.
2. The default is replacement of the pending run, not preservation of every event.
3. `cancel-in-progress` is appropriate only when interrupting the active work is safe.
4. `queue: max` preserves up to 100 pending runs but does not guarantee dispatch-order execution.
5. The group key is part of the correctness model: it defines which jobs compete and which jobs can affect each other's pending work.
6. Serial execution, cancellation, rollback and release ordering are four distinct guarantees. The concurrency feature supplies only the first three in limited scheduling senses; it does not supply transactional rollback or a strict release-order invariant.

## Limits

This is a standards-grounded analysis of GitHub's current documentation, not a live workflow experiment. Queue behaviour and supported syntax can change; the cited documentation is the authority for the documented behaviour at retrieval time. External deployment actions may have provider-specific cancellation and recovery semantics that this record does not test.

## Sources

- GitHub Docs, "Control the concurrency of workflows and jobs." https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency
- GitHub Docs, "Concurrency." https://docs.github.com/en/actions/concepts/workflows-and-actions/concurrency
- GitHub Docs, "Workflow syntax for GitHub Actions." https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** official documentation

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Starts from the different requirements for supersedable CI and durable deployment work. |
| IQ2 Mechanism and evidence | 2 | Queue, cancellation, group scope and ordering claims follow current GitHub documentation. |
| IQ3 Evidence boundaries | 2 | Documented rules, general side-effect inference and proposed tests are labelled separately. |
| IQ4 Competing explanations | 2 | Policy alternatives are tied to different workload requirements and failure outcomes. |
| IQ5 Next question or action | 2 | A concrete three-policy test sequence and release-version guard are specified. |
| IQ6 Clarity and economy | 1 | Several independent guarantees must be separated; the record is denser than a quick configuration answer. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Query-specific structural model and inventory precede documentation-derived interpretation. |
| MPF2 Proportionate selection | 2 | Only Board, Constraints, Flow and Ledger materially clarify the scenario. |
| MPF3 Concept fidelity | 2 | Scheduling constraints, run flow and resource ledger remain distinct; no false memory mapping. |
| MPF4 No unsupported mechanism | 2 | No editor, translator or audit is invented. |
| MPF5 Source use | 2 | Current checklist consulted; framework mapping is bounded and official platform documentation supplies system behaviour. |
| MPF6 Reasoning audit used | 1 | The audit exposed the conflation of serialisation, cancellation, rollback and ordering; no live run was available to test the design. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No demonstrated difference; only one condition was run.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no

## Repository provenance

- Repository: `memoryprismv1/memoryprism`
- Current `main` commit inspected: `c11020612f1697381f8a40118f4b3c2cde959b63` (commit timestamp `2026-12-18T09:48:33Z`).
- Retrieval timestamp: `2026-12-19T09:24:42Z` (UTC).
- Cached protocol/framework files (Git blob SHA; SHA-256):
  - `tests/daily/README.md`: `04d295a20c67ff0774d89711c07a475616bf503e`; `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`
  - `tests/daily/SCORING.md`: `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`
  - `tests/records/DEVELOPMENT_LOG.md`: `b5818ea985c204277edcb49aee8004bc27862b2e`; `f94e6f08e7f146187e1eee32425c751f80b6c51b470fa8f4039311b2ed6fd9a4`
  - `skill/memory-prism/SKILL.md`: `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`
  - `skill/memory-prism/references/checklist.md`: `1be28163166ea70104122ab2f3b6ebc73a92f98e`; `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`

The development log was checked through 18 December 2026; GitHub Actions concurrency does not appear as a prior topic. This is an assistant-generated standards-grounded scenario. No workflow, CI run, deployment or independent evaluation was performed.