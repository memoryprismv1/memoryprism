# TLS Certificate Rotation: What Happens to Long-Lived Connections?

**Test ID:** MP-SOFTWARE-2026-12-23-01  
**Date:** 2026-12-23  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided design analysis  
**Context:** Same-context · **Scorer:** Self · **Blind:** No · **Execution:** Standards/docs

## Scenario and operating invariant

A service rotates its TLS server certificate while clients retain long-lived connections and may later reconnect using TLS 1.3 session tickets.

**Operating invariant:** Every newly established connection must authenticate under the certificate and trust policy intended for that connection. Rotation must not be mistaken for retroactive replacement of authentication on already established connections, and session resumption must not silently preserve an authentication state the operator intended to retire.

## Pre-research structural snapshot

This snapshot was posted in chat before domain research and is preserved here without revision.

| MP concept | Initial identification |
|---|---|
| Board | Trust stores, certificate authorities, endpoint configuration, protocol and deployment rules |
| Flow | Handshakes, connection reuse, certificate distribution and client reconnection |
| Accumulation | Pools of established connections and cached trust/configuration state |
| Legacy | Old certificates and trust material that may remain consequential after rotation |
| Identity | Server identity, certificate identity, issuing authority and client identity must not be conflated |
| Editors | Certificate validation, expiry, trust policy, reload behaviour and connection lifecycle |
| Ledger | Connection capacity, handshake cost, rollout time and operational recovery budget |

**Provisional model:** rotating a certificate changes what new handshakes can authenticate, but existing connections may continue under the security properties established when they were created.

**Competing explanations:** clients revalidate during connection lifetime; only new handshakes validate; behaviour differs by protocol, implementation or session resumption.

**Discriminating observations:** observe existing versus newly established connections across rotation, expiry, revocation and trust-store changes.

**Unknown:** which parts of certificate state are consulted again after a connection is established, and which remain inherited.

## Standards and mechanism

[Fact] In TLS 1.3, the server's certificate chain is conveyed in the handshake Certificate message. The current TLS 1.3 specification (RFC 9846, July 2026) states that TLS 1.3 forbids renegotiation; a later ClientHello on an established TLS 1.3 connection is an unexpected message and the connection is terminated. Therefore a server cannot simply replace the certificate inside an already-established TLS 1.3 connection by initiating a new handshake. [1]

[Fact] TLS 1.3 session resumption is a distinct case. A resumed handshake authenticates using a pre-shared key derived from the earlier connection; the server does not send Certificate or CertificateVerify in that resumed handshake. A client may offer resumption, and the server may accept it or decline and fall back to a full handshake. [1]

[Reasonable inference] A certificate rotation therefore does not, by itself, guarantee that every subsequent connection presents and validates the newly rotated certificate. A client whose session ticket is accepted can resume using the earlier PSK authentication context without receiving the new certificate. Whether that is acceptable depends on the server's ticket lifetime, ticket-key management, resumption policy and the security event that prompted rotation.

[Fact] The Netherlands NCSC's December 2026 TLS guidance describes session resumption as restoring previously agreed settings from a session ticket and notes that TLS 1.3 does not support renegotiation. It also treats certificate revocation checks as a handshake-time activity and recommends short-lived certificates to reduce the window of misuse after compromise. [2]

## Design analysis

Separate four populations during rotation:

1. **Existing live connections:** already authenticated; they continue until closed or terminated by policy. A new server certificate does not rewrite their completed handshake.
2. **New full handshakes:** should receive the new certificate chain and validate it against the current trust policy.
3. **Resumed handshakes:** may authenticate through a previously issued PSK ticket and therefore may not see the new certificate at all.
4. **New connections that cannot resume:** fall back to a full handshake and receive the current certificate chain.

The server's certificate identity, the issuing CA/trust-anchor identity, and a client's own identity are different things. A certificate is a signed binding between a subject name and public key under an issuer's authority; it is not the same entity as the server process, service account, client principal or TLS session ticket.

A safe rotation procedure therefore needs more than replacing a file on disk:

- Load and verify the new certificate and key before making them active.
- Confirm that new full handshakes present the expected chain and hostname identity.
- Decide whether existing connections may drain naturally or must be closed, based on the reason for rotation.
- Decide whether old resumption tickets remain acceptable. If rotation follows compromise or a trust-policy change, invalidate or constrain old tickets as well as deploying the new certificate.
- Coordinate ticket-key rotation, ticket lifetime and connection draining so that old authentication state does not outlive the intended transition.
- Monitor full versus resumed handshake rates, certificate fingerprints, connection age and failures.

The exact reload semantics, connection-pool behaviour and ticket invalidation controls are implementation-specific. RFC 9846 defines protocol behaviour; it does not specify a universal deployment mechanism for every server, proxy, load balancer or TLS library.

## Findings

- Certificate rotation affects new full TLS handshakes, not the authentication already completed on established connections.
- TLS 1.3 does not support renegotiation, so an established connection cannot simply be given a replacement server certificate midstream.
- TLS 1.3 PSK session resumption omits the Certificate and CertificateVerify messages; a resumed connection can therefore inherit an earlier authentication context.
- A rotation plan must explicitly address existing connections and resumption tickets, not just certificate files.
- Certificate identity, issuer/trust-anchor identity, service identity and client identity must remain distinct.

## Diagnostic next test

In a controlled test service, establish three client populations before rotation: a live long-lived connection, a client holding a resumable session ticket, and a client forced to perform a full handshake. Rotate the server certificate and record the certificate fingerprint and handshake type for each population. Then repeat after ticket invalidation and after expiry/revocation of the old certificate.

Expected distinction: the live connection should not receive a new server certificate; a successful PSK-resumed handshake should not carry a new Certificate message; a full handshake should present the rotated chain. The test should then verify that the deployment's ticket policy produces the intended outcome after a security-driven rotation.

## Sources

1. Rescorla (2026), RFC 9846, *The Transport Layer Security (TLS) Protocol Version 1.3*, especially Sections 2.2, 4.5.1 and 4.7. https://www.rfc-editor.org/rfc/rfc9846
2. Netherlands National Cyber Security Centre (2026), *Transport Layer Security (TLS): Security guidelines 2026-12 version 1.0*, Sections 1.8.3–1.8.5 and 3.7.4–3.7.5. https://www.ncsc.nl/api/media/sites/default/files/TLS%20guidelines%202026-12%20EN%20v1.0.pdf

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dimension | Score | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Separates live connections, new full handshakes and resumed handshakes. |
| IQ2 Mechanism and evidence | 2 | Grounded in current TLS 1.3 standard and current security guidance. |
| IQ3 Evidence boundaries | 2 | Protocol requirements separated from implementation-specific behaviour. |
| IQ4 Competing explanations | 2 | Full handshake, resumption and implementation differences are separated. |
| IQ5 Next question or action | 2 | Concrete three-population test with expected observations. |
| IQ6 Clarity and economy | 1 | Several identity and ticket distinctions add detail. |
| **IQ total** | **11/12** | Self-scored, not independent. |
| MPF1 Inventory first and concrete | 2 | Snapshot was posted before research and preserved unchanged. |
| MPF2 Proportionate selection | 2 | Identity, Accumulation, Legacy and Ledger each map to actual features. |
| MPF3 Concept fidelity | 2 | Flow, accumulation, legacy, identity and ledger are kept distinct. |
| MPF4 No unsupported mechanism | 2 | No ungrounded audit, agency or automatic revocation claim. |
| MPF5 Source use | 2 | Current RFC and current NCSC guidance consulted. |
| MPF6 Reasoning audit used | 2 | Corrected the initial model by separating full handshakes from PSK resumption. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**What was not done:** No live TLS server, client, proxy or load balancer was configured. No certificate was rotated and no packet capture or fault-injection test was performed.

## Retrieval provenance

- Current main commit: `1ce0476750f5ad6085d849e029871d5a74267ca2`
- Main commit timestamp: 2026-12-22T08:16:46Z
- Source retrieval date: 2026-12-23
- Current-main source blobs:
  - `tests/records/DEVELOPMENT_LOG.md`: `34e133420cdc643763657994a050d462ac980ea0`
  - `tests/daily/README.md`: `04d295a20c67ff0774d89711c07a475616bf503e`
  - `tests/daily/SCORING.md`: `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`
  - `skill/memory-prism/SKILL.md`: `23ce6795cee602ec2037cdd431ddf81fc8ae5480`
  - `skill/memory-prism/references/checklist.md`: `1be28163166ea70104122ab2f3b6ebc73a92f98e`
  - `skill/memory-prism/references/concepts.md`: `707a93e2c593ae29ccccd0102a60fa0752af2b37`
- SHA-256: not computed; no SHA-256 value is claimed.
