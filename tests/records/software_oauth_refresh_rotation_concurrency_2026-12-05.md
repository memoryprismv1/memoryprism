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

A public OAuth client stores one refresh token. When it refreshes, the authorization server issues a replacement and invalidates the old token. The client may have multiple tabs or processes refreshing concurrently, and network responses can be lost after the server has committed the rotation.

The security objective is to detect reuse of a stolen refresh token. The availability objective is to avoid destroying a legitimate session because the client's own requests raced or a successful response was lost.

## Selective Memory Prism inventory

| MP concept | Concrete feature in this inquiry |
|---|---|
| Board | Public-client threat model, network reliability, multi-tab/device execution and authorization-server deployment topology |
| Constraints | A rotated token is invalidated; the server cannot inherently identify which presenter is the attacker |
| Editors | Replay-detection and revocation rules shape which token families remain usable |
| Memory (P-Memory) | Server-retained relationship between successive tokens in a token family |
| Flow | Refresh requests, responses, retries and token propagation among client processes |
| Accumulation | A token-family history and revocation state accumulated across rotations |
| Ledger | Availability cost of reauthentication, server state/retention cost and security cost of tolerating a grace period |

## Relevant system states

Keep these states distinct:
1. Client holds token R0.
2. Client sends refresh request with R0.
3. Server atomically consumes R0 and issues R1.
4. Server commits R1 as the active token.
5. Response carrying R1 reaches the client, or is lost.
6. Client stores R1 and future refreshes use it.

A failure between steps 3 and 5 leaves the server and client with different state: the server considers R0 spent, while the client may still possess only R0. Retrying R0 can look exactly like replay.

## What the standard actually says

RFC 9700 (January 2025), section 4.14, says public clients receiving refresh tokens must use sender-constrained refresh tokens or rotation to detect replay. With rotation, the authorization server issues a new token on each successful refresh, invalidates the previous one, and retains the relationship. If both an attacker and legitimate client use the compromised token, the server cannot determine which presentation is malicious; it revokes the active refresh token, stopping the attack at the cost of forcing the legitimate user to obtain a fresh authorization grant.

That is an explicit security/availability trade-off, not a promise that rotation can identify the attacker.

RFC 9700 does not prescribe a universal concurrency grace window or idempotent-response cache. Such behavior is implementation policy and must not silently weaken replay detection. Earlier OAuth threat-model material explicitly notes that rotation may cause problems in clustered environments because the currently valid token must be consistently known.

## Failure analysis

### A. Two legitimate client processes race

Both tabs read R0 and send refresh requests. If the server serializes the operations, one succeeds and rotates to R1; the second presents now-invalid R0. A strict reuse policy can revoke the family, logging out the legitimate user.

The race is not evidence of theft by itself. But from the server's token-only evidence, it may be indistinguishable from theft. A client-side single-flight lock (one refresh in progress, with all tabs waiting for the same result) prevents many self-inflicted races. It is not sufficient against multiple devices or independent client instances unless coordination is shared.

### B. Server commits rotation, response is lost

The server has R1; the client has R0. A retry with R0 is indistinguishable from a replay under a simple rotation scheme. This is not solved by ordinary HTTP retry logic: retrying a state-changing operation can repeat the security event.

A robust design can reduce this failure window through an idempotent transaction/request identifier and a narrowly scoped, authenticated way to recover the already-issued result for the same logical operation. But this is additional protocol design, not a generic permission to accept an old token again. Any recovery mechanism must prevent a thief with R0 from using it to obtain R1.

### C. Genuine theft and replay

An attacker who has copied R0 can race the legitimate client. If both present it, the server sees reuse but cannot know which party was first or legitimate. Under RFC 9700's described rotation response, the active token is revoked. This sacrifices availability to stop the stolen-token lineage from continuing.

### D. Cluster consistency

If authorization-server nodes do not share a strongly consistent token-family state, two nodes may both accept R0 and issue separate successors. This can create branching token histories and undermine replay detection. Atomic single-use consumption and consistent family state are therefore core correctness requirements, not optional monitoring.

## Competing design approaches

| Approach | Benefit | Cost / failure mode |
|---|---|---|
| Strict one-use rotation | Simple, strong reuse signal | Legitimate race or lost response can force reauthentication |
| Client-side single-flight coordination | Prevents duplicate refreshes within a coordinated client | Does not solve independent devices or lost response |
| Sender-constrained refresh tokens (e.g. DPoP or mTLS where applicable) | Binds use to a cryptographic client instance | Key protection, device lifecycle and deployment complexity |
| Carefully designed idempotent recovery | Can recover a committed result after response loss | Must not become a replay bypass; requires binding and short-lived protected state |

## Finding

The hard problem is not generating R1. It is maintaining a trustworthy agreement about which successor is active when requests overlap, responses disappear, and multiple actors may possess the same predecessor.

The strongest general conclusion is that rotation alone detects reuse, but does not attribute it. Client coordination reduces accidental collisions; sender constraint changes the evidence available to the server; and any recovery window must be designed as part of the threat model rather than added as a convenience patch.

## Diagnostic test plan

Build a test authorization server with an atomic token-family store. Inject:
- two simultaneous refreshes with R0 from the same client;
- simultaneous refreshes from separate devices;
- a dropped response after the server commits R1;
- delayed and reordered responses;
- two server nodes with shared versus stale family state;
- attacker replay before and after legitimate rotation.

For each run, record accepted/rejected requests, active token family, revocation, client-held token, reauthentication requirement and whether an attacker can obtain a usable successor. The key invariant: no old token should yield a new usable successor to an unauthorised presenter, while legitimate recovery behavior must be explicit and bounded.

## Sources

1. RFC 9700, *Best Current Practice for OAuth 2.0 Security*, especially §§2.2 and 4.14. https://www.rfc-editor.org/rfc/rfc9700.html
2. RFC 6749, *The OAuth 2.0 Authorization Framework*, refresh-token client binding and confidentiality requirements. https://www.rfc-editor.org/rfc/rfc6749
3. RFC 6819, *OAuth 2.0 Threat Model and Security Considerations*, refresh-token rotation and clustered deployment considerations. https://datatracker.ietf.org/doc/html/rfc6819
4. RFC 10017, *OAuth 2.0 for Browser-Based Applications*, August 2026; refresh-token rotation, sender constraint, lifetime and persistent-token-theft limitations. https://www.rfc-editor.org/rfc/rfc10017.html

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Frames concurrency and lost-response edge cases |
| IQ2 Mechanism and evidence | 2 | RFC-grounded; distinguishes standard requirements from design choices |
| IQ3 Evidence boundaries | 2 | No claim of live implementation; explicit limits |
| IQ4 Competing explanations | 2 | Separates benign race, lost response, theft and cluster inconsistency |
| IQ5 Next question or action | 2 | Fault-injection plan has measurable outcomes |
| IQ6 Clarity and economy | 1 | Several interacting failure states make this dense |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Selective inventory precedes analysis |
| MPF2 Proportionate selection | 2 | Concepts directly support state and history analysis |
| MPF3 Concept fidelity | 2 | Constraints, Editors, Memory, Flow, Accumulation and Ledger distinguished |
| MPF4 No unsupported mechanism | 2 | No intent attributed to security machinery |
| MPF5 Source use | 2 | Framework and concept map consulted; standards checked |
| MPF6 Reasoning audit used | 2 | Separated token reuse detection from attacker attribution and availability |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Standards-grounded assistant-generated scenario; self-scored, same-context and unblinded. No live authorization server, concurrency test or fault injection.
