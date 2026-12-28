# QUIC Connection Migration: Keeping a Connection When the Network Changes

**Test ID:** MP-SOFTWARE-2026-12-28-01  
**Run type:** Standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

**Repository:** `memoryprismv1/memoryprism`  
**Main commit:** `33ad7308daae2744a426b991d40fa2d139143b84` (2026-12-27T17:54:21Z)  
**Retrieved:** 2026-12-28T16:27:00Z  
**Fetched-file provenance (Git blob SHA · SHA-256):**

| File | Blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095` |
| `tests/records/DEVELOPMENT_LOG.md` | `8aa5937ce6d1e34e61733342c6e64b3f52df1f4b` | `37a010d2222bf87b1123e01bba8bf0a21ef1df1b89159e346eef23c523e8d670` |

## Scenario and operating invariant

A mobile client is streaming data over QUIC. It moves from Wi-Fi to cellular, or its NAT changes the public-facing UDP port. The application's connection should survive if the new network path is usable.

**Operating invariant:** a change in IP address or port must not automatically destroy the QUIC connection, but packets from a new path must not be trusted as proof of peer reachability merely because they carry a familiar connection identifier.

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | Client and server endpoints, UDP paths, NATs, middleboxes and the network conditions on each path. |
| Constraints | QUIC handshake state, peer migration permissions, address validation, connection-ID availability, anti-amplification/security rules and path-specific capacity. |
| Flow | Packets, acknowledgements, probes and application data move over old and new paths, potentially with different delay and loss. |
| P-Memory | The connection's cryptographic and transport state persists across a path change; connection IDs let endpoints associate packets with that connection. |
| Ledger | Path probing, retransmission, congestion recovery and keeping spare connection IDs consume network and implementation resources. |
| Identity | The connection is not identical to its current network 4-tuple; the connection ID helps identify it across address changes, while exposing stable identifiers can create cross-path linkability. |

## Findings from RFC 9000

**[Fact] Connection identity and network address are separate.** QUIC connection IDs allow an endpoint to associate packets with an existing connection even when the peer's IP address or port changes. The network path is not the connection itself.

**[Fact] A new path must be validated.** An endpoint can probe a new path with PATH_CHALLENGE and receive PATH_RESPONSE. If validation fails, that path is unusable; the connection need not end if another valid path remains. A detected peer-address change, including NAT rebinding, triggers path validation unless that address was previously validated.

**[Fact] Migration changes transport assumptions.** A new path may have different capacity, round-trip time and ECN behaviour. After confirming the new address, endpoints reset congestion-control and RTT estimates for the new path, except that a port-only change may retain them. Reusing old-path estimates on a substantially different path risks sending too aggressively.

**[Fact] Connection IDs have a privacy cost.** Reusing the same connection ID across network paths can let passive observers correlate activity. QUIC therefore requires endpoints not to reuse a connection ID across different local or destination addresses. If an endpoint runs out of available connection IDs, it may be unable to probe or migrate.

**Important boundary:** RFC 9000's base migration model has the client initiate migration. It does not permit the server to unilaterally move the connection to a new server address mid-connection under the specified version.

## Failure and recovery cases

1. **Wi-Fi disappears before cellular is usable:** keep the connection state while waiting for a path, if implementation policy allows; do not mistake a failed probe for proof that the connection itself is dead.
2. **NAT silently changes the source port:** treat the observed address change as a path event and validate it. A familiar connection ID is not by itself proof that the new source address belongs to the peer.
3. **PATH_RESPONSE is lost:** validation can be retried; a single lost probe should not immediately condemn the path. RFC guidance allows a timer that accounts for multiple probe timeouts.
4. **New path has much lower capacity:** reset path-specific congestion and RTT estimates rather than carrying forward an aggressive sending rate from Wi-Fi.
5. **Connection-ID pool exhausted:** migration and even responses to peer migration may become impossible until a usable identifier is supplied.

## Diagnostic test plan

A meaningful implementation test would independently vary intentional interface migration, NAT port rebinding, packet loss during path validation, reordered packets from the old path, connection-ID exhaustion, and a large bandwidth/RTT change. Observe whether the connection survives, whether the peer address changes only on eligible packets, whether probes are retried, whether congestion state is reset, and whether identifiers are retired without cross-path reuse.

## Limits

- This is a standards-grounded design analysis, not a live QUIC implementation test.
- RFC 9000 defines protocol requirements; implementation policy and operational behaviour can differ within the permitted choices.
- No claim is made that every mobile app or QUIC stack exposes migration identically to applications.

## Sources

- Iyengar, J. & Thomson, M. (2021). RFC 9000, “QUIC: A UDP-Based Multiplexed and Secure Transport,” especially Sections 5.1, 8.2 and 9. https://datatracker.ietf.org/doc/html/rfc9000

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains how a connection survives a network-address change. |
| IQ2 Mechanism and evidence | 2 | Connection IDs, path validation, congestion reset and privacy rules are sourced to RFC 9000. |
| IQ3 Evidence boundaries | 2 | Standards analysis is distinguished from a live implementation test. |
| IQ4 Competing explanations | 2 | Intentional migration and NAT rebinding are separated, with different operational clues and tests. |
| IQ5 Next question or action | 2 | The test matrix isolates path validation, state reset and identifier exhaustion. |
| IQ6 Clarity and economy | 1 | Several independent path-state rules make the explanation dense. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete system inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Only concepts useful to connection/path persistence are included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory, Identity and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No invented controller or detection capability. |
| MPF5 Source use | 2 | Current skill and checklist consulted; protocol claims grounded in RFC 9000. |
| MPF6 Reasoning audit used | 2 | Audit separated persistent connection state from path-specific congestion and reachability state. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=12/12; scorer=self; blind=no