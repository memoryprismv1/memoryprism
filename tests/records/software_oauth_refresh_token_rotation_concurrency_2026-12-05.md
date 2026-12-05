# Software Security: OAuth Refresh-Token Rotation Under Concurrency and Lost Responses

**Test ID:** MP-SOFTWARE-2026-12-05-01  
**Date:** 2026-12-05  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A public OAuth client stores refresh token R0. On refresh, the authorization server issues R1 and invalidates R0. Multiple tabs or processes may refresh concurrently; a network response can also be lost after the server commits rotation.

Security objective: detect reuse of a stolen token. Availability objective: avoid destroying a legitimate session because its own requests raced or a successful response was lost.

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| Board | Public-client threat model, network reliability, multi-tab/device execution and server deployment topology |
| Constraints | Rotated token is invalidated; server cannot inherently identify which presenter is the attacker |
| Editors | Replay-detection and revocation rules shape which token families remain usable |
| Memory (P-Memory) | Server-retained relationship between successive tokens in a family |
| Flow | Refresh requests, responses, retries and token propagation among client processes |
| Accumulation | Token-family history and revocation state accumulated across rotations |
| Ledger | Reauthentication cost, server state/retention cost and security cost of tolerating a grace period |

## Relevant states

1. Client holds R0.
2. Client sends refresh request with R0.
3. Server atomically consumes R0 and issues R1.
4. Server commits R1 as active.
5. Response carrying R1 reaches client, or is lost.
6. Client stores R1 and future refreshes use it.

A failure between steps 3 and 5 leaves server and client in disagreement: the server considers R0 spent, while the client may still possess only R0. Retrying R0 can look exactly like replay.

## What the standard actually says

RFC 9700 (January 2025), §4.14, says public clients receiving refresh tokens must use sender-constrained refresh tokens or rotation to detect replay. With rotation, the server issues a new token on each successful refresh, invalidates the previous one and retains the relationship. If an attacker and legitimate client both use the compromised token, the server cannot determine which presentation is malicious; it revokes the active refresh token, stopping the stolen-token lineage at the cost of forcing the legitimate user to obtain a fresh authorization grant.

This is a security/availability trade-off, not attacker attribution.

RFC 9700 does not prescribe a universal concurrency grace window or idempotent-response cache. Such behavior is implementation policy and must not silently weaken replay detection. RFC 6819 notes that rotation creates complications in clustered environments if the currently valid token is not consistently known.

## Failure analysis

### A. Two legitimate client processes race

Both tabs read R0 and send refresh requests. If the server serializes them, one rotates to R1; the second presents now-invalid R0. A strict reuse policy can revoke the family and log out the legitimate user.

The race is not evidence of theft by itself. But token-only evidence may be indistinguishable from theft. A client-side single-flight lock (one refresh in progress, other tabs wait for the same result) prevents many self-inflicted races. It does not coordinate independent devices unless coordination is shared.

### B. Server commits rotation, response is lost

The server has R1; the client has R0. Retrying R0 is indistinguishable from replay under simple rotation. Ordinary HTTP retry logic does not solve this: retrying a state-changing operation can repeat the security event.

An idempotent transaction identifier and narrowly scoped authenticated recovery of the already-issued result could reduce this failure window. But that is additional protocol design, not generic permission to accept an old token again. It must prevent a thief holding R0 from obtaining R1.

### C. Genuine theft and replay

An attacker holding R0 can race the legitimate client. If both present it, the server sees reuse but cannot know which party is legitimate. Under RFC 9700's rotation response, the active token is revoked. Availability is sacrificed to stop the compromised lineage continuing.

### D. Cluster consistency

If server nodes do not share strongly consistent token-family state, two nodes may both accept R0 and issue separate successors. This branches token history and undermines replay detection. Atomic single-use consumption and consistent family state are correctness requirements, not optional monitoring.

## Competing approaches

| Approach | Benefit | Cost / failure mode |
|---|---|---|
| Strict one-use rotation | Strong reuse signal | Legitimate race or lost response can force reauthentication |
| Client-side single-flight | Prevents duplicate refreshes in coordinated client | Does not solve independent devices or lost response |
| Sender-constrained tokens (DPoP or mTLS where applicable) | Binds use to a cryptographic client instance | Key protection and deployment complexity |
| Carefully designed idempotent recovery | Can recover a committed result after response loss | Must not become a replay bypass; needs binding and short-lived protected state |

## Finding

The hard problem is not generating R1. It is maintaining trustworthy agreement about which successor is active when requests overlap, responses disappear, and multiple actors may possess the same predecessor.

Rotation detects reuse but does not attribute it. Client coordination reduces accidental collisions; sender constraint changes the evidence available to the server; any recovery window must be designed into the threat model, not added as a convenience patch.

## Diagnostic test plan

Use a test authorization server with an atomic token-family store. Inject: two simultaneous refreshes from one client; simultaneous refreshes from separate devices; a dropped response after R1 commits; delayed/reordered responses; two server nodes with shared versus stale family state; attacker replay before and after legitimate rotation.

Record accepted/rejected requests, active family token, revocation, client-held token, reauthentication requirement and whether an attacker can obtain a usable successor. Invariant: no old token yields a new usable successor to an unauthorised presenter; legitimate recovery is explicit and bounded.

## Sources

1. RFC 9700, *Best Current Practice for OAuth 2.0 Security*, §§2.2 and 4.14. https://www.rfc-editor.org/rfc/rfc9700.html
2. RFC 6749, *The OAuth 2.0 Authorization Framework*. https://www.rfc-editor.org/rfc/rfc6749
3. RFC 6819, *OAuth 2.0 Threat Model and Security Considerations*. https://datatracker.ietf.org/doc/html/rfc6819
4. RFC 10017, *OAuth 2.0 for Browser-Based Applications*, August 2026. https://www.rfc-editor.org/rfc/rfc10017.html

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Frames concurrency and lost-response edge cases |
| IQ2 Mechanism and evidence | 2 | RFC-grounded; separates requirements from design choices |
| IQ3 Evidence boundaries | 2 | No claim of live implementation |
| IQ4 Competing explanations | 2 | Separates benign race, lost response, theft and cluster inconsistency |
| IQ5 Next question or action | 2 | Fault-injection plan has measurable outcomes |
| IQ6 Clarity and economy | 1 | Dense interacting failure states |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Selective inventory precedes analysis |
| MPF2 Proportionate selection | 2 | Concepts directly support state/history analysis |
| MPF3 Concept fidelity | 2 | Constraints, Editors, Memory, Flow, Accumulation and Ledger distinguished |
| MPF4 No unsupported mechanism | 2 | No intent attributed to security machinery |
| MPF5 Source use | 2 | Framework and concept map consulted; standards checked |
| MPF6 Reasoning audit used | 2 | Separates reuse detection from attribution and availability |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Standards-grounded assistant-generated scenario; self-scored, same-context and unblinded. No live authorization server, concurrency test or fault injection.
