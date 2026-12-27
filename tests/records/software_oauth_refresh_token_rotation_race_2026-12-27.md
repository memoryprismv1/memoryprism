# OAuth Refresh-Token Rotation: Two Requests, One Credential

**Test ID:** MP-SOFTWARE-2026-12-27-01  
**Run type:** Standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

**Repository:** `memoryprismv1/memoryprism`  
**Main commit:** `32eed418ca1b9a7609eab3157592474cf205b204` (2026-12-26T14:12:40Z)  
**Retrieved:** 2026-12-27T17:50:00Z  
**Fetched-file Git blob provenance:**

| File | Blob SHA |
|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` |
| `skill/memory-prism/references/person-led.md` | `99214d120db75e2623bd070977fc904afdbc7f61` |
| `tests/records/DEVELOPMENT_LOG.md` | `2d672da68b64306fa00a9b16afea06b0c9376c87` |

## Scenario

A public OAuth client uses refresh-token rotation. Each successful refresh returns a new refresh token and invalidates the previous one. Two application requests try to refresh the same session at nearly the same time. The client may also lose the network response after the authorization server has already processed a refresh.

## Operating invariant

A refresh-token family must not permit an invalidated token to mint new access tokens. At the same time, ordinary concurrency and network ambiguity must not be casually mistaken for proof of theft. The system must preserve replay detection without creating avoidable session loss.

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | OAuth client, authorization server, token-family state store, resource servers and client execution contexts (tabs, processes or devices). |
| Constraints | Token validity, client binding, atomic state transition, network uncertainty and the replay-detection requirements for public clients. |
| Flow | Refresh request, token-family validation, rotation, response delivery and subsequent use of the replacement token. |
| P-Memory | The authorization server retains the relationship between a used refresh token and its successor so reuse can be detected. |
| Identity | The token family belongs to a grant/client context; possession of the old token alone does not identify which concurrent caller is legitimate. |
| Ledger | Session availability, reauthentication cost, token exposure and the operational cost of coordination and replay investigation. |

## What rotation does

RFC 9700 (January 2025) requires public clients that receive refresh tokens to use sender-constrained refresh tokens or refresh-token rotation to detect replay. With rotation, each successful refresh issues a replacement and invalidates the prior token, while the server retains enough relationship information to detect reuse.

If an invalidated token is presented again, the server can infer that the token may have been copied and replayed. It cannot reliably identify whether the legitimate client or an attacker made the later request. The safe response described by RFC 9700 is to revoke the active refresh token, forcing a new authorization grant.

## The concurrent-request race

Assume both requests carry token R1:

1. Request A reaches the authorization server first.
2. The server accepts R1, invalidates it and issues R2.
3. Request B arrives with R1.
4. B now presents an invalidated token. The server sees reuse and may revoke the active token family, including R2.

This is not necessarily an attacker. Both requests may have originated inside the legitimate application. But the server cannot infer that from the token value alone.

A second failure mode is a lost response:

1. The server processes R1 and issues R2.
2. The response containing R2 is lost before the client receives it.
3. The client still has R1 and retries.
4. The retry may be indistinguishable from a replay by an attacker.

The client therefore cannot assume that a timeout means the server did nothing.

## Design response

**Client-side coordination:** allow only one refresh operation in flight per token family. Concurrent callers should await the same operation and then use the returned access token. In a browser this may require coordination across tabs, not just a promise or mutex inside one tab. In a multi-process client, the coordination boundary must cover all processes that share the same refresh credential.

**Atomic server transition:** validate the presented token and change the token-family state as one atomic operation. Only one request should be able to consume a given active token. A multi-node authorization server must preserve that property across nodes; an in-memory lock on one instance is insufficient.

**Ambiguous outcome handling:** if the client does not know whether the refresh succeeded, it must not blindly replay the old token. Recovery behaviour must be explicitly defined by the authorization-server/provider contract. Depending on that contract, the client may recover the current session through a supported mechanism or require a new authorization grant. Do not assume a generic retry is safe.

**Security trade-off:** a provider may offer a narrowly bounded reuse/grace mechanism, but this is provider-specific policy, not a universal guarantee in RFC 9700. Any tolerance window weakens the distinction between accidental duplicate use and malicious replay. Its duration and semantics must be understood and tested rather than invented by the client.

## Diagnostic test plan

1. Two simultaneous refresh requests with the same active token: verify only one rotation succeeds and observe the documented result for the other.
2. Two tabs or processes attempt refresh together: verify coordination prevents a second request from presenting the consumed token.
3. Server commits rotation but the response is dropped: verify the client follows the documented recovery path and does not blindly replay the old token.
4. An attacker replays a previously used token after a legitimate rotation: verify the active token family is revoked as specified.
5. Requests reach different authorization-server nodes: verify token consumption remains atomic across the cluster.
6. Responses arrive out of order: verify the client cannot overwrite a newer stored token with an older result.
7. Logout or grant revocation races with refresh: verify revoked state cannot be replaced by a late refresh response.

Expected invariant: at most one successful state transition consumes a given active refresh token; replay of an invalidated token triggers the configured family-level security response; a lost response never causes the client to silently roll back to an older token.

## Limits

- RFC 9700 defines the security requirement and replay consequence; it does not prescribe a particular client mutex, cross-tab lock, database transaction or retry algorithm.
- The server's exact duplicate-request response and any grace/reuse interval are implementation-specific.
- A provider's documented behaviour must be checked before implementing recovery logic.
- Standards-grounded design analysis only; no authorization server, client SDK or distributed race was implemented or tested.

## Sources

- IETF, RFC 9700, *Best Current Practice for OAuth 2.0 Security*, especially Sections 2.2.2 and 4.14. https://www.rfc-editor.org/rfc/rfc9700.html
- Auth0 documentation, *Refresh Token Rotation*, including automatic reuse detection and token-family invalidation. https://auth0.com/docs/secure/tokens/refresh-tokens/refresh-token-rotation
- IETF, RFC 6819, *OAuth 2.0 Threat Model and Security Considerations*, historical discussion of parallel refresh-token use and clustered environments. https://www.rfc-editor.org/rfc/rfc6819.html

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Directly models concurrent refresh and lost response. |
| IQ2 Mechanism and evidence | 2 | RFC requirement separated from implementation-specific coordination. |
| IQ3 Evidence boundaries | 2 | Standard, vendor behaviour and proposed design are distinguished. |
| IQ4 Competing explanations | 2 | Legitimate duplicate use and malicious replay are both retained; token evidence alone cannot distinguish them. |
| IQ5 Next question or action | 2 | Race, loss, cross-node and replay tests have explicit expected invariants. |
| IQ6 Clarity and economy | 1 | Several state transitions are needed to make the security/availability trade-off clear. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Only relevant concepts included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory, Identity and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No autonomous audit or intent is attributed to token validation. |
| MPF5 Source use | 2 | Current Memory Prism skill and checklist consulted; interpretation follows them. |
| MPF6 Reasoning audit used | 2 | Audit added the lost-response case and cross-context coordination boundary. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=12/12; scorer=self; blind=no
