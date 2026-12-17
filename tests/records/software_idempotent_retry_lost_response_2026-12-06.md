# Software Reliability: Retrying a Request After Its Response Is Lost

**Test ID:** MP-SOFTWARE-2026-12-06-01  
**Date:** 2026-12-06  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant
A client sends a request to create a payment, reservation or other resource. The server commits the operation, but the response is lost. The client cannot tell whether the operation happened and retries.

**Invariant:** one logical client intent must not produce duplicate committed effects merely because delivery or acknowledgement was uncertain. The system must also distinguish a retry from a genuinely new intent.

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| Board | Client/server network, concurrent requests, service topology, database transaction boundaries and downstream dependencies |
| Constraints | A timeout does not reveal whether the server committed; an unseen server outcome is unknowable to the client from the timeout alone |
| Editors | Idempotency protocol and uniqueness/transaction rules filter duplicate attempts |
| P-Memory | Retained association between caller scope, key, request fingerprint, operation state and prior result |
| Flow | Original request, retry, response, database writes and downstream messages |
| Accumulation | Durable request/result records, created resources and emitted events |
| Ledger | Storage/retention cost, coordination cost and the potentially large cost of duplicate payments or resource creation |

## Failure and recovery behaviour

### 1. A timeout creates an unknown outcome, not proof of failure
The server may have received nothing, may still be processing, or may have committed successfully while the response disappeared. Retrying without an identity for the original intent can create a second effect.

### 2. Reuse an identity for the same intent
The client generates an idempotency key for a logical operation and reuses it on retries. A new user action gets a new key. The server scopes the key to caller or tenant and operation, and associates it with a request fingerprint. Reusing a key with a different payload must not silently return or mutate the earlier operation.

The current IETF document is an Internet-Draft, not an RFC: draft-ietf-httpapi-idempotency-key-header-09, updated 21 November 2026. It describes key uniqueness, optional request fingerprints, published expiry policy, returning the prior result for a completed duplicate, and a conflict response for a concurrent duplicate. It also describes rejecting reuse of a key with a different payload.

### 3. Key state and the effect must be coordinated atomically
A dangerous implementation records the key as used and performs the business mutation in separate, non-atomic steps. A crash between them can leave a key marked complete without the effect, or an effect committed without the key record. AWS describes making the idempotency token and mutating operation part of one atomic ACID operation.

For effects inside one database, a transaction can bind the idempotency record, business row and stored response. For external effects (for example, charging a separate payment provider or publishing to a broker), one local transaction is not enough. The system needs a further protocol: downstream idempotency, an outbox/inbox or equivalent durable handoff, and reconciliation for ambiguous outcomes.

### 4. Concurrent retries need an explicit state transition
Two copies of the same request may arrive before the first finishes. The service must coordinate them around the same scoped key. The current draft proposes a conflict response for a concurrent duplicate. An implementation may instead wait or return an in-progress status, but must not run the business effect twice.

### 5. Retention is part of correctness
If the idempotency record expires while a delayed retry can still arrive, the old request may be treated as new and run again. Retention must match the operation's retry and late-arrival horizon. Permanent retention is not free: it consumes storage and creates key-collision and data-management concerns. The API must document expiry behaviour.

## Competing approaches

| Approach | Protects | Does not solve |
|---|---|---|
| Fresh key on every retry | Nothing about duplicate intent | Every retry looks new |
| Stable key plus request fingerprint | Recognises same intent and detects payload mismatch | Does not itself make mutation atomic |
| Unique key row and business mutation in one transaction | Prevents duplicate local effects | Does not atomically cover a separate external service |
| Outbox/inbox plus downstream idempotency | Carries deduplicated intent across service boundaries | Requires retention, replay and reconciliation policies |
| Query/reconcile after timeout | Can discover a prior effect if query is authoritative | May remain ambiguous while work is in flight or visibility is delayed |

## Finding
An idempotency key is not an “exactly once” switch. It is an identity for one logical intent. Correctness depends on preserving that identity across retries, binding it to payload and caller, atomically recording it with local effects, and extending deduplication across external boundaries.

The achievable guarantee is scoped: duplicate attempts can be made to produce one logical effect within the documented state-retention and downstream protocol. A generic network retry cannot guarantee end-to-end exactly-once execution by itself.

## Diagnostic fault-injection plan
Use a service that creates a resource and emits a downstream event. Inject failures: before request arrival; after key reservation but before mutation; after commit but before response; during concurrent duplicates; after local commit but before downstream publication; and after idempotency-state expiry with a delayed retry.

Record key, caller scope, request fingerprint, operation state, resource count, downstream-effect count, response and retry result. Assert that same-key/same-payload retries do not multiply effects; same-key/different-payload requests are rejected; concurrent requests do not both execute; and expiry behaviour matches the published contract.

## Observable decision trail
1. Initial assumption under test: adding an idempotency key makes retries safe.
2. Documentation check: the current IETF draft separates first requests, completed duplicates, concurrent duplicates and payload mismatch.
3. Correction: the key identifies intent; the server must atomically couple key state to the mutation.
4. Boundary check: local database atomicity does not extend automatically to external services; downstream idempotency and durable handoff are separate requirements.
5. Further correction: retention expiry can reopen the duplicate-effect window; it is a correctness parameter, not merely storage cleanup.

This is an ordered summary of observable research decisions, not a verbatim internal-reasoning transcript.

## Sources
1. Jena, Dalal & Tishkin, The Idempotency-Key HTTP Header Field, draft-ietf-httpapi-idempotency-key-header-09, 21 November 2026. Internet-Draft, not an RFC. https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-idempotency-key-header-09
2. Malcolm Featonby, “Making retries safe with idempotent APIs,” Amazon Builders' Library. https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/
3. RFC 9110, HTTP Semantics, §9.2.2. https://www.rfc-editor.org/rfc/rfc9110.html

## Score sheet
**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Addresses lost-response retry |
| IQ2 Mechanism and evidence | 2 | Current draft and AWS design guidance checked |
| IQ3 Evidence boundaries | 2 | Scoped deduplication distinguished from end-to-end exactly-once |
| IQ4 Competing explanations | 2 | Separates no-arrival, in-flight, committed/lost-response and downstream failure |
| IQ5 Next question or action | 2 | Fault-injection plan has observable invariants |
| IQ6 Clarity and economy | 1 | Transaction and cross-service boundaries make this dense |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation |
| MPF2 Proportionate selection | 2 | Included concepts contribute to state, history or resource cost |
| MPF3 Concept fidelity | 2 | Constraints, Editors, P-Memory, Flow, Accumulation and Ledger distinguished |
| MPF4 No unsupported mechanism | 2 | No unsupported audit or translator asserted |
| MPF5 Source use | 2 | Framework and checklist consulted; current draft and AWS source checked |
| MPF6 Reasoning audit used | 2 | Corrected “key equals exactly once” shortcut and exposed retention/external-effect limits |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Standards-grounded assistant-generated scenario; self-scored, same-context and unblinded. No live service, database transaction or fault injection.

SCORES: IQ=11/12; MPF=12/12; scorer=self; blind=no
