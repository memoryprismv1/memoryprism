# Software Daily Test: TLS Certificate Rotation Across Trust States — 2026-11-30

**Test ID:** MP-SOFTWARE-2026-11-30-01  
**Run type:** Assistant-generated synthesis  
**Conditions:** single MP-guided documentation analysis; no baseline comparison  
**Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** official documentation review; no live TLS deployment or failure injection  
**Question:** A service has several running instances and clients connect using TLS. Its server certificate is approaching expiry. A replacement has been issued, but restarting every instance simultaneously would interrupt service. How can the service move to the new certificate without breaking clients or taking the service offline?

## Scenario and operating invariant

A service has multiple instances behind a traffic-distribution layer. Clients validate the server certificate during TLS handshakes. A replacement certificate and private key have been issued.

The operating invariant is: **during rotation, healthy clients must continue to establish valid TLS connections to available service instances, and every newly served certificate must be valid for the intended service identity and trusted by the clients that connect to it.**

The scenario must distinguish a leaf/server certificate renewal from rotation of an intermediate issuer or root trust anchor. They have different client-side trust requirements and different transition procedures.

## Selective pre-interpretation inventory

| MP concept | What I identify in this query |
|---|---|
| Architecture | Server instances, TLS listeners, certificates, private keys, certificate authorities and client trust stores. |
| Constraints | Certificate validity, hostname matching, trust-chain validation, key matching and service availability. |
| Board | Clients and service instances, including their different trust configurations during rollout. |
| P-Memory | Deployed certificate and trust-chain configuration that determines which identities clients accept. |
| Flow Under Constraint | Distribution and adoption of certificates, trust bundles and configuration changes across instances and clients. |
| Ledger | Operational capacity, spare replicas, connection handling, monitoring and rollback resources. |
| Stability | Maintaining successful handshakes and service traffic throughout the transition. |

## Mechanism and evidence

### Case A — Replace a server/leaf certificate under an unchanged trusted authority

A typical safe sequence is:

1. Obtain the replacement certificate and matching private key.
2. Validate the certificate chain, hostname, validity period and key/certificate match.
3. Install the replacement material atomically or through a mechanism that cannot expose a mismatched partial pair.
4. Reload the TLS configuration, or roll instances if the application cannot reload.
5. Test a fresh TLS handshake against every serving instance and verify the certificate actually presented.
6. Keep the previous certificate available for rollback while it remains valid and safe to use.

Spring Boot documents a concrete reload mechanism. With a PEM SSL bundle configured with `reload-on-update=true`, a file watcher detects updates and reloads the SSL bundle. Compatible consumers, including Tomcat and Netty, can then use the updated certificate without restarting the application. Spring Boot does not itself request or renew the certificate; an external tool such as Certbot must update the files. [1]

This is an example of leaf-certificate reload, not a universal property of every TLS server or application.

### Case B — Rotate a root trust anchor

A root CA rotation changes what clients trust. Issuing a new server certificate under the new root is not enough if clients still trust only the old root.

Linkerd's documented manual procedure uses an overlap period:
1. Generate a new trust anchor.
2. Bundle the old and new public trust anchors.
3. Deploy the combined trust bundle.
4. Restart the control plane and meshed workloads so they adopt the bundle.
5. Issue and deploy a new identity issuer certificate signed by the new root.
6. Restart the control plane and workloads to adopt the new issuer.
7. Remove the old trust anchor only after the transition has completed and checks confirm the new trust state.

The overlap bundle allows certificates chaining to either anchor to validate during migration. Linkerd explicitly documents workload restarts as part of its procedure. Therefore, “without downtime” does **not** mean “without restarts”; it means the trust transition and restarts are sequenced so the service can remain available. [2]

Linkerd's automatic-rotation documentation further distinguishes issuer rotation from trust-anchor rotation and explains that workloads may continue using certificates signed by the old issuer until their workload certificates rotate. [3]

### Adoption is a separate state from issuance

A successful issuance or file update does not prove that the running service has adopted the new certificate. The relevant states include:
- **Issued:** a CA has created the replacement certificate.
- **Written:** the certificate and private key have been installed at the expected location.
- **Loaded:** the running TLS implementation has adopted the new material.
- **Served:** a fresh handshake to a specific instance presents the intended certificate.
- **Trusted:** the connecting client accepts the presented chain and hostname.

Monitoring only the certificate file can therefore give false confidence. A file watcher can also report a successful update while an incompatible consumer, stale replica or client trust configuration remains behind. Spring Boot documents the watcher/reload relationship; Linkerd documents explicit checks and rollout adoption for its mesh-specific process. [1][2]

The previous certificate may continue to be associated with already-established connections; the certificate used in a new handshake is a separate observable. This run did not test connection lifetime or session-resumption behaviour for any particular TLS implementation, so those details must be verified in the chosen service stack.

## Security exception: compromise is not ordinary expiry

An overlap strategy is useful for a planned migration, but it is not automatically appropriate when a private key is compromised. Continuing to trust a compromised key during a graceful overlap can preserve an attacker's ability to authenticate with it. Emergency revocation and client-side distrust may require a more disruptive cutover than routine expiry management.

The exact response depends on the certificate hierarchy, revocation model, clients and threat model. The reviewed Linkerd procedure concerns planned trust-anchor/issuer rotation and should not be treated as a universal compromise-response runbook.

## Findings

The central problem is not simply replacing a file. It is coordinating a change in identity and trust across issuers, serving processes and clients.

- For a leaf certificate under an unchanged CA, application-supported reload or rolling instance replacement may be sufficient.
- For a root trust-anchor change, clients must trust the new anchor before relying on certificates issued beneath it. A temporary bundle containing both roots provides an overlap window.
- Deployment completion, certificate issuance, process adoption, what a fresh handshake serves, and what a client trusts are distinct states and must be checked separately.
- “No downtime” does not imply “no restarts”; Linkerd's documented procedure includes staged workload restarts.

## Limits and unresolved questions

- This is an official-documentation synthesis, not a live TLS rotation.
- No certificate was generated, deployed, revoked or tested against a running service.
- Spring Boot's reload behaviour applies to documented compatible consumers and configured PEM bundles, not every server.
- Linkerd's procedure is specific to its control-plane/data-plane identity model.
- Existing connection behaviour, session resumption, client trust-store propagation and rollback timing were not experimentally measured.
- A compromised-key response needs a separate threat-specific procedure.

A diagnostic implementation test would use multiple service replicas and clients with old-only, dual and new-only trust stores. Rotate a leaf certificate first, then separately rotate a root anchor. At each stage, record issuance, file state, loaded configuration, certificate presented by fresh handshakes, client validation, active-connection behaviour, rollout health and rollback outcome.

## Sources

1. Spring Boot Reference Documentation, “SSL”: https://docs.spring.io/spring-boot/reference/features/ssl.html
2. Linkerd Documentation, “Manually Rotating Control Plane TLS Credentials”: https://linkerd.io/docs/tasks/manually-rotating-control-plane-tls-credentials/
3. Linkerd Documentation, “Automatically Rotating Control Plane TLS Credentials”: https://linkerd.io/docs/tasks/automatically-rotating-control-plane-tls-credentials/

## Score sheet

**Run type:** assistant-generated synthesis **Conditions:** single MP-guided documentation analysis **Context:** same-context **Scorer:** self **Blind:** no **Execution:** standards/docs

| Dim | MP-guided | Note (failure mode for any 0/1) |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains how planned certificate rotation can preserve service availability. |
| IQ2 Mechanism and evidence | 2 | Separates leaf renewal from root-anchor rotation and grounds procedures in official docs. |
| IQ3 Evidence boundaries | 2 | Explicitly states no live deployment and scopes Spring Boot and Linkerd procedures. |
| IQ4 Competing explanations | 2 | Distinguishes leaf reload, rolling replacement, root trust migration and emergency compromise response. |
| IQ5 Next question or action | 2 | Proposes a concrete staged multi-client/multi-replica test with observable states. |
| IQ6 Clarity and economy | 1 | Necessary state distinctions and two rotation cases make the explanation longer than ideal. |
| **IQ total** | **11/12** | |

| MPF dimension | Score | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation and maps actual certificate and deployment elements. |
| MPF2 Proportionate selection | 2 | Uses only concepts that clarify trust-state migration. |
| MPF3 Concept fidelity | 2 | Ledger remains distinct from Flow and is tied to rollout, capacity and monitoring resources. |
| MPF4 No unsupported mechanism | 2 | Does not invent an editor, audit or translator; adoption is tied to actual process and client checks. |
| MPF5 Source use | 2 | Framework checklist consulted; technical procedures grounded in official Spring Boot and Linkerd docs. |
| MPF6 Reasoning audit actually used | 1 | Corrects the shortcut that “no downtime” means no restarts and separates certificate hierarchy cases, but no live result changed the design. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No.  
**Difference claimed?** No comparison condition was run.

**SCORES:** IQ_mp=11/12; MPF=11/12; scorer=self; blind=no

## Repository provenance

**Protocol retrieval (UTC):** 2026-11-30T09:15:00Z  
**Current main commit:** `529a9aec140591a10b1a908fa4781eb43123760e`

| File | Git blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79` |
| `tests/records/DEVELOPMENT_LOG.md` | `238553fafa960eb156f3ad3d067e0060d7c1bfb2` | `13aa744b98529e79fd5d258f106f6ec48d8720bec58968e8849fbd71483fc643` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095` |
