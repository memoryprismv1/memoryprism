# Browser WebSocket Lifecycle: What Happens When a Tab Is Frozen?

**Test ID:** MP-SOFTWARE-2026-12-23-01  
**Date:** 2026-12-23  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided design analysis  
**Context:** Same-context · **Scorer:** Self · **Blind:** No · **Execution:** Standards/docs

## Scenario and operating invariant

A browser page has an open WebSocket to an application server. The user switches away; the browser or operating system may freeze the page to reclaim resources, and may later resume or discard it. The application must not assume that page execution, the network connection, and the server's view of the client all change state together.

**Operating invariant:** The application must treat page lifecycle and transport connectivity as separate state dimensions. After suspension or restoration, it must establish whether the transport is usable and whether application state, authorization and subscriptions are current before relying on live updates.

## Pre-research snapshot

**Unit:** One browser page and its WebSocket connection, from normal operation through suspension and resumption.

**Pre-research structural model**

- The page, browser process, network connection and remote server are distinct participants.
- Suspension may stop or delay page execution without necessarily producing an immediate, matching network event.
- The server and client may therefore hold different beliefs about whether the connection is usable.

**Competing hypotheses**
1. Suspension preserves the connection, and communication resumes normally.
2. The network connection fails independently while the page is suspended.
3. The browser or operating system terminates or changes the connection, with recovery requiring a new connection.

**What would distinguish them:** browser lifecycle events, WebSocket close events, server-side connection state, and whether messages sent during suspension are delivered, lost or cause reconnection.

**Not yet established:** browser-specific suspension behaviour, timing, and what the WebSocket protocol itself guarantees versus what browsers and operating systems implement.

This snapshot was shown before standards and documentation research.

## Structural inventory

| MP concept | Concrete feature |
|---|---|
| Board | Browser and operating-system resource policies, page lifecycle state, network conditions, server timeouts and back/forward-cache eligibility. |
| Flow | WebSocket messages and application heartbeats, plus page lifecycle transitions and reconnect traffic. |
| Ledger | CPU, memory and network budgets that motivate freezing/discarding; server connection capacity and application heartbeat cost. |
| P-Memory / Legacy | A back/forward-cache snapshot can preserve the page's JavaScript heap across a freeze; a discarded page is gone. State that must outlive the page needs an explicit durable store. |
| Identity (candidate) | Lifecycle governance belongs to the browser/OS; application membership and authorization belong to the server. A logical user/session or channel member is not the same entity as one transient WebSocket connection. Reconnection may need to re-establish authorization and subscriptions. |
| Accumulation Patterns (candidate) | The WebSocket API has no backpressure. If messages arrive faster than application code processes them, buffered work can consume memory. Whether and how incoming work accumulates during a particular browser freeze is implementation-dependent and was not established by the sources reviewed. |

Identity is a conditional design concern here, not a claim that the WebSocket protocol defines application membership. The sources establish lifecycle and transport behaviour, not a particular authentication or room-membership scheme.

## Standards and mechanism

A browser page can be **hidden** without being **frozen**. In Chromium's Page Lifecycle model, a frozen page has its freezable tasks suspended: JavaScript timers and callbacks do not run until it resumes. A hidden page may later be frozen, discarded or terminated. Discarding can happen without a final page event, so an application cannot rely on a last-minute callback to save state.

An open WebSocket does not make the page and server share one atomic lifecycle:

1. **Background but not frozen:** page JavaScript may continue to run, subject to browser throttling and policy. The connection may remain usable.
2. **Frozen:** page JavaScript tasks stop. An application-level heartbeat driven by a page timer stops too. The browser's networking implementation and the remote server may continue to observe or process the transport independently; exact behaviour is browser- and circumstance-dependent.
3. **Transport failure while frozen:** the server or network can close or lose the connection while the page is unable to process the corresponding event. The page may not learn about it until it resumes.
4. **Discard:** the page and its in-memory JavaScript state are removed. There may be no final event. A later visit is a new load, not a continuation of the old in-memory runtime.
5. **Back/forward-cache restoration:** the browser may restore a frozen snapshot, including its JavaScript heap. That does not prove the old WebSocket is still a usable transport.

The Page Lifecycle guidance recommends closing open WebSockets when a page enters the frozen state and reopening them when it resumes. For navigation and back/forward-cache handling, MDN demonstrates closing on `pagehide` and reconnecting on `pageshow` when the page is restored. These are lifecycle-aware patterns, not a promise that every browser uses identical events or policies.

The protocol itself defines Ping and Pong control frames. An endpoint receiving a Ping must respond with a Pong, and Ping can be used as a keepalive or responsiveness check. However, browser JavaScript does not expose a direct API for an application to send or receive these protocol control frames. Application-level heartbeat messages are separate data messages. If a page's timer is frozen, that application-level heartbeat cannot run until execution resumes.

The browser WebSocket API also does not provide backpressure. MDN warns that if messages arrive faster than the application can process them, buffering can consume memory or make the device unresponsive. That is a general API limit; the exact amount and location of buffering during a frozen page are not specified by the sources reviewed.

## Failure and recovery

- **Stale open flag:** application state says the socket was open before freeze, but the remote endpoint or network has since closed it. On resume, do not equate the old JavaScript object's state with proof of end-to-end liveness.
- **Heartbeat gap:** page-driven heartbeats stop during freeze. The server may time out the session; protocol-level Ping/Pong and application-level heartbeats must not be conflated.
- **Missed application events:** a reconnect does not itself prove that messages sent while disconnected were replayed. If the application requires continuity, it needs an application-level cursor, sequence number, replay or snapshot/resynchronisation protocol.
- **Duplicate reconnect:** handling both `resume` and `pageshow`, or both `close` and lifecycle events, can accidentally create multiple connections. Make connection establishment idempotent and track one current connection generation.
- **Discarded page:** in-memory state is gone. Persist state that must survive discard before the page is frozen, using a storage mechanism appropriate to its durability requirements.
- **Identity and membership:** a new transport connection is not automatically the same thing as a still-authorized logical member. Re-establish the principal/session and required subscriptions under the application's own policy; do not use a socket object as the sole identity record.
- **Backlog growth:** if messages continue to arrive faster than they can be processed, buffering can grow. Use application-level flow control, bounded queues, coalescing or resynchronisation where the product semantics permit it.

## Findings

- A hidden tab is not necessarily frozen, and a frozen page is not necessarily discarded.
- Freezing suspends page tasks; it does not create a guaranteed, synchronised close event at the server.
- A WebSocket can become unusable independently of the page's ability to observe that fact.
- The recommended robust pattern is explicit lifecycle handling: save necessary state, close or otherwise deliberately manage connections before freezing/navigation, then reconnect and reconcile on resume/restoration.
- Transport reconnection and application-state recovery are separate operations.
- The browser/OS governs page lifecycle; the server governs application authorization and membership. A transient socket is not the user's durable identity.
- Backpressure and buffering are real concerns, but the exact inbound buffering behaviour during freeze remains browser-specific and was not verified here.

## Diagnostic next test

Use a small test application in multiple browser engines. Record page lifecycle events, WebSocket `open`/`close`/`error` events, server-observed connection state, heartbeat sequence numbers, message sequence numbers and reconnect count. Exercise: background without freezing, explicit freeze where supported, network loss during freeze, restoration from back/forward cache, and tab discard/reload.

The discriminating result is whether the browser preserves, closes or leaves the transport apparently open but unusable in each case, and whether the application can detect the gap and recover without duplicate connections or missing application state.

## Sources

- Chrome Developers, “Page Lifecycle API,” updated 2026-10-16. https://developer.chrome.com/docs/web-platform/page-lifecycle-api — lifecycle states, frozen-task behaviour, freeze/resume, discard and guidance to close WebSockets.
- MDN, “Writing WebSocket client applications.” https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API/Writing_WebSocket_client_applications — close on `pagehide`, reconnect on `pageshow`, and handling close/error events.
- MDN, “WebSocket API (WebSockets).” https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API — two-way browser/server communication and lack of backpressure.
- IETF RFC 6455, “The WebSocket Protocol,” §§5.5.2–5.5.3. https://datatracker.ietf.org/doc/rfc6455/ — Ping/Pong protocol control frames and keepalive purpose.
- IETF RFC 7977, “WebSocket as a Transport for MSRP,” §6. https://www.ietf.org/ietf-ftp/rfc/rfc7977.txt.pdf — notes that the browser WebSocket API does not let applications control periodic protocol Ping frames.
- web.dev, “Back/forward cache,” updated 2026-10-16. https://web.dev/articles/bfcache — browser differences, page snapshots, lifecycle restoration and current WebSocket/bfcache behaviour.

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dimension | Score | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Preserves the question about suspension and an open socket. |
| IQ2 Mechanism and evidence | 2 | Separates page lifecycle, transport state, protocol heartbeat and application recovery. |
| IQ3 Evidence boundaries | 2 | Browser variation and unverified freeze buffering are explicit. |
| IQ4 Competing explanations | 2 | Preserves connection survival, independent network failure and browser/OS termination. |
| IQ5 Next question or action | 2 | Specifies a multi-engine lifecycle and fault test with observable outputs. |
| IQ6 Clarity and economy | 1 | Multiple state layers and conditional identity/backlog concerns add overhead. |
| **IQ total** | **11/12** | Self-scored, not independent. |
| MPF1 Inventory first and concrete | 2 | Pre-research snapshot shown before standards research; concrete inventory precedes interpretation. |
| MPF2 Proportionate selection | 1 | Identity and Accumulation are useful conditional concerns, but their exact runtime role is not established by the sources. |
| MPF3 Concept fidelity | 2 | Flow, Ledger, P-Memory/Legacy and candidate lenses are kept distinct. |
| MPF4 No unsupported mechanism | 2 | Governance and membership are explicitly conditional; no browser intention or guaranteed network behaviour is invented. |
| MPF5 Source use | 2 | Framework concepts checked against the current concept reference; protocol and lifecycle claims grounded in standards/docs. |
| MPF6 Reasoning audit used | 2 | Corrects the initial temptation to equate page suspension with socket closure and separates transport recovery from application recovery. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**What was not done:** No live browser matrix, server, network fault injection or performance test was run. This is a standards/documentation-grounded design analysis.

## Retrieval provenance

- Current main commit: `1ce0476750f5ad6085d849e029871d5a74267ca2`
- Main commit timestamp: `2026-12-22T08:16:46Z`
- Source retrieval timestamp: `2026-12-23T12:12:00Z`
- Current-main source blobs and SHA-256:
  - `tests/records/DEVELOPMENT_LOG.md`: blob `34e133420cdc643763657994a050d462ac980ea0`; SHA-256 `2938b9ac43b54410dc11862c5ca3edd309e6205850e92ae9b42d9aad5830948b`
  - `tests/daily/README.md`: blob `04d295a20c67ff0774d89711c07a475616bf503e`; SHA-256 `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`
  - `tests/daily/SCORING.md`: blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; SHA-256 `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`
  - `skill/memory-prism/SKILL.md`: blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; SHA-256 `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`
  - `skill/memory-prism/references/checklist.md`: blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`; SHA-256 `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`
  - `skill/memory-prism/references/concepts.md`: blob `707a93e2c593ae29ccccd0102a60fa0752af2b37`; SHA-256 `331414da115f7d6eb3a7887144765428cafcae03f95fdba66c70f4e5e587ce03`
