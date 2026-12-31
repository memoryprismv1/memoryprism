# TCP Zero-Window Recovery — When the Receiver Cannot Accept More Data

**Test ID:** MP-SOFTWARE-2026-12-31-01  
**Date:** 2026-12-31  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided design analysis  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A TCP connection is active. The receiving application temporarily stops reading from its socket, so the receiver's available buffer space is exhausted and it advertises a receive window of zero.

**Operating invariant:** The sender must not continue sending new data beyond the receiver's advertised usable window; a zero window must not by itself make the connection irrecoverably stuck if the receiver later has room again. The connection may remain open while the receiver continues acknowledging probes, subject to endpoint resource-management decisions.

## Selective pre-interpretation inventory

| MP concept | Concrete feature in this system |
|---|---|
| Board | One TCP connection, its two endpoints, network path and receiving application; the receiver's buffer and application read behaviour set the immediate conditions. |
| Constraints | Advertised receive window, sequence/acknowledgment state, retransmission timing, network loss and endpoint resource policy bound transmission and recovery. |
| Flow | Application bytes move from sender to receiver only when the advertised window permits; probe traffic continues during a zero-window condition. |
| Accumulation Patterns | Unread application data accumulates in the receive buffer until the receiver advertises no free space; draining the buffer creates capacity again. |
| Ledger | Receive-buffer capacity and retained connection state are finite resources. The sender's probe traffic also consumes network and endpoint resources; RFC requirements do not mean a connection must be retained without resource limits. |
| P-Memory | TCP sequence numbers, acknowledgments and connection state preserve the history needed to identify the next expected byte and resume correctly. |
| Translator | Not invoked: the protocol is not extracting differentiation from a persistent structure and translating it into a separate representation. |

## Relevant states and transitions

1. **Receiving normally:** receiver advertises a positive window; sender transmits within the usable window.
2. **Receiver buffer fills:** the receiving application is not consuming data quickly enough. The receiver advertises a zero window. This is receiver flow control, not evidence that the network path is congested.
3. **Sender enters persist behaviour:** sender stops sending new application data beyond the zero window but periodically sends a zero-window probe. RFC 9293 says probing must be supported. The first probe is recommended after a retransmission-timeout interval and successive intervals should increase exponentially.
4. **Receiver responds:** even with a zero window, the receiver acknowledges an arriving segment with its next expected sequence number and current zero window.
5. **Receiver drains data:** application reads free buffer space. A window update advertises available capacity. If that update is lost, a later probe elicits another acknowledgment carrying the receiver's current window.
6. **Transmission resumes:** once the sender learns that usable window space exists, it can resume sending within the advertised window.

A zero-window probe is not the same thing as ordinary application-data progress. It is a small protocol action that checks whether the receiver's state has changed and makes a lost window-opening update recoverable.

## Failure and recovery behaviour

- **Window-opening ACK is lost:** without probing, the sender could remain stopped indefinitely because pure ACKs are not reliably retransmitted as application data. Persist probing gives the sender another opportunity to learn the current window.
- **Receiver remains full:** the receiver may keep its advertised window closed indefinitely. The sender must continue the probe behaviour while it keeps the connection open and receives acknowledgments, subject to local resource management.
- **Probe or ACK is lost:** the sender's subsequent probes provide another opportunity; the interval backs off exponentially rather than flooding the path.
- **Receiver application never resumes:** TCP flow control cannot make the application consume data. The connection can remain stalled until the application recovers or local resource policy closes it.
- **Window shrinks:** receivers should not shrink the window, but senders must be robust if it happens. The sender should not send new data into a negative usable window and must handle outstanding data according to RFC 9293.
- **Connection abort/resource pressure:** persist is not a promise that every endpoint must retain every stalled connection forever. RFC 6429's clarification is now obsoleted by RFC 9293; the current base TCP specification is the controlling reference.

Do not confuse this with TCP keep-alive. Keep-alive probes test whether an otherwise idle peer/path is still responsive. Zero-window probes test whether receiver-advertised capacity has changed. Nor is it congestion control: a zero advertised receive window is a receiver-buffer signal, not a congestion-window signal.

## Observability

A useful trace needs more than a generic "connection stalled" alert. Record or inspect:

- advertised receive window and its updates;
- sender's usable send window and unacknowledged sequence range;
- probe timestamps, intervals and responses;
- receiver's next expected sequence number;
- application socket-read activity and receive-buffer occupancy;
- retransmissions, resets and endpoint resource-management closures.

A packet trace can show the protocol state, but application telemetry is needed to establish why the receive buffer stopped draining. A zero window alone does not identify whether the receiver is slow, paused, blocked downstream or intentionally applying backpressure.

## Diagnostic next test

Use a controlled two-endpoint test. Stop reads on the receiving application until it advertises a zero window; then resume reads while deliberately dropping the first window-opening ACK. Capture both directions. Verify that the sender probes, the receiver responds with its current window, the sender resumes within that window, and sequence data is neither skipped nor delivered twice. Repeat with probe/ACK loss and with the receiver remaining paused. This is a proposed fault-injection test; no live test was run here.

## Limits

This is a standards-grounded design analysis, not a live TCP-stack experiment. RFC 9293 specifies interoperable behaviour but leaves implementation details and resource-management policy to implementations. Probe timing is expressed as SHOULD guidance, not a universal fixed timer schedule. No claim is made about a particular operating system's exact timer values or diagnostics.

## Sources

- Eddy, W. (Ed.) (2022). RFC 9293, *Transmission Control Protocol (TCP)*, especially §3.8.6.1, Zero-Window Probing, and §3.8.6.2, Managing the Window. https://www.rfc-editor.org/rfc/rfc9293.html
- Bashyam, M., Jethanandani, M. & Ramaiah, A. (2011). RFC 6429, *TCP Sender Clarification for Persist Condition*. Informational; now obsoleted by RFC 9293. https://datatracker.ietf.org/doc/rfc6429/
- Braden, R. (Ed.) (1989). RFC 1122, *Requirements for Internet Hosts — Communication Layers*, §4.2.2.17. Its TCP requirements have been updated/replaced by RFC 9293. https://www.rfc-editor.org/rfc/rfc1122.html

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | States what zero window means and how recovery works. |
| IQ2 Mechanism and evidence | 2 | Follows RFC 9293 and distinguishes flow control from congestion control and keep-alive. |
| IQ3 Evidence boundaries | 2 | Marks implementation-specific timer behaviour and lack of live testing. |
| IQ4 Competing explanations | 2 | Separates receiver backpressure, path loss and endpoint resource policy. |
| IQ5 Next question or action | 2 | Specifies a fault-injection test with a dropped window update. |
| IQ6 Clarity and economy | 1 | Several TCP state terms add precision but create some overhead. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes system interpretation. |
| MPF2 Proportionate selection | 2 | Only concepts clarifying buffer, flow and retained state are used. |
| MPF3 Concept fidelity | 2 | Flow, Accumulation and Ledger remain separate. |
| MPF4 No unsupported mechanism | 2 | No ungrounded editor, audit or translator. |
| MPF5 Source use | 2 | Uses the current TCP specification and marks superseded references. |
| MPF6 Reasoning audit used | 2 | Audit led to separation of persist, keep-alive, congestion control and resource policy. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No baseline condition was run; no comparative claim.

**SCORES:** IQ_mp=11/12; MPF=12/12; scorer=self; blind=no
