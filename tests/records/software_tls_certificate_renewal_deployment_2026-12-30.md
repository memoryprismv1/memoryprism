# TLS Certificate Renewal: Issuance Is Not Deployment

**Test ID:** MP-SOFTWARE-2026-12-30-01  
**Run type:** Standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

**Repository:** memoryprismv1/memoryprism  
**Main commit:** a4e0a72eb49e8e9854c98aee3256a9f26a577983 (2026-12-29T16:53:49Z)  
**Retrieved:** 2026-12-30T13:08:00Z  
**Fetched-file provenance (Git blob SHA · SHA-256):**

| File | Blob SHA | SHA-256 |
|---|---|---|
| tests/daily/README.md | 04d295a20c67ff0774d89711c07a475616bf503e | bb46b8d9b72f7851bc60e8b3ad366bb66b570728e5f97779a3e806d9d465f40d |
| tests/daily/SCORING.md | 0b4f359fdeefdcdc55d55b94a94e8c8d801280a3 | ce6c8637889c94cccd9947cc39b11e6cfe318475a37f078e610e3ab11d0c3e46 |
| skill/memory-prism/SKILL.md | 23ce6795cee602ec2037cdd431ddf81fc8ae5480 | 393f68d8c45cf1f4296e2922225d505ee4ca6ca10c837610c1dc79d813160ff3 |
| skill/memory-prism/references/checklist.md | 1be28163166ea70104122ab2f3b6ebc73a92f98e | 7b2b5dd4c760c32f773a8636fbe43208e2970618e96edd8d8b5fd605692345d5 |
| tests/records/DEVELOPMENT_LOG.md | d35cc478a51e2a3196b09a01f7da9ea624cedcbf | SHA-256 not independently computed; blob SHA recorded |

## Scenario and operating invariant

A service uses ACME to renew its TLS certificate automatically. The certificate authority issues a replacement, but the service must install the matching certificate and private key, make the serving process adopt them, and verify that clients actually receive the new certificate.

**Operating invariant:** every externally reachable TLS endpoint for the intended hostname must continue presenting a valid certificate chain whose identity matches the requested hostname, with the corresponding private key available to the serving process. A successful ACME issuance is not proof that the endpoint has adopted the replacement.

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | ACME client, certificate authority, secret/key storage, deployment host or container, TLS terminator, load balancer and clients. |
| Constraints | Certificate validity interval, SAN/hostname match, key/certificate pairing, trust chain, process reload semantics, permissions and rollout topology. |
| Flow | Order, authorisation, issuance, artifact installation, process adoption and externally observed handshakes are separate transitions. |
| P-Memory | The current certificate, private key, deployment configuration and process-loaded TLS state persist across requests and restarts. |
| Ledger | Renewal retries, certificate inventory, key protection, reloads, monitoring and overlap periods consume operational capacity. |
| Identity | The requested DNS identifiers and the certificate's SANs define which service identity the certificate can authenticate. |

## Findings from standards and implementation documentation

### 1. ACME issues a new immutable certificate

RFC 8555 describes the ACME order process: request a certificate, prove control of the requested identifiers, submit a certificate signing request, then retrieve the issued certificate. A certificate resource is immutable. Renewal is a new order, not an in-place extension of the old certificate.

This means issuance is one state transition in a larger system. It does not guarantee that a local file was replaced, that a process re-read it, or that a load-balanced fleet has converged.

### 2. Renewal timing is now more than a fixed percentage

RFC 9773 (June 2025) defines ACME Renewal Information (ARI). A supporting CA can provide a suggested renewal window; the client chooses a random time within that window and follows the specified Retry-After and error-backoff behaviour. The extension is designed partly to spread renewal load and help CAs coordinate urgent replacement or revocation.

ARI is a scheduling signal, not a deployment protocol. A client should stop querying renewal information for a certificate once it considers that certificate replaced, and must not query it after expiry.

### 3. Deployment is a separate adoption boundary

A safe deployment sequence for a typical file-backed TLS terminator is:

1. Obtain the replacement certificate and its chain.
2. Check its validity dates, hostname/SAN coverage, chain and correspondence with the intended private key.
3. Stage the certificate and key as a matched version; do not expose a half-updated pair.
4. Test the service configuration against the staged files.
5. Make the new version active and reload the TLS terminator.
6. Verify the certificate presented by the actual public endpoint, for each relevant hostname and serving instance.
7. Retain a known-good previous version for rollback until the new version is confirmed.

The staged-version/atomic-switch sequence is an implementation design recommendation, not a requirement imposed by ACME. The exact mechanism depends on the service and secret-management platform.

NGINX documents a useful example of process adoption: on a reload, the master checks configuration syntax and attempts to apply the new configuration. If that fails, it rolls back and continues with the old configuration. If successful, it starts new workers and gracefully shuts down old workers after they finish current requests. This protects request continuity, but it does not by itself prove that every load-balanced node has adopted the expected certificate.

## Failure and recovery cases

1. **Issuance succeeds, installation fails:** the old certificate remains active. Alert on remaining validity, retry installation, and do not mark renewal complete.
2. **Certificate and key are mismatched or partially replaced:** configuration validation should fail before activation. Keep the last known-good pair available.
3. **Reload command returns but new workers have not adopted the change:** distinguish command acceptance from completed reload and from externally observed certificate state.
4. **One node in a fleet is missed:** some clients may reach a node still serving the old certificate. Verify per node or through repeated probes that cover the load-balancer pool.
5. **The new certificate is installed but has the wrong SAN or chain:** the endpoint may serve a newly issued certificate that is still unusable for the intended identity. Validate hostname and chain, not just expiry.
6. **The renewal job is failing repeatedly:** respect backoff, monitor the remaining validity window and escalate before expiry. ARI errors have fallback and retry behaviour; they should not silently disable renewal.
7. **The old certificate is revoked or compromised:** rollback to it is not a safe recovery. The deployment must use a different valid certificate/key pair and verify the externally served result.

## Observability and diagnostic plan

Track these states separately:

- **Renewal scheduling:** current certificate identity, expiry, ARI suggested window, next attempt and retry/backoff state.
- **Issuance:** ACME order status, authorisation result, issued serial number and validity dates.
- **Installation:** staged artifact version, key/certificate match, SAN/chain validation and file/secret version.
- **Adoption:** reload result, active worker/process generation and per-node deployment version.
- **External outcome:** TLS handshakes to the real endpoint, recording served serial/fingerprint, SAN and notAfter for each hostname and node where possible.

A fault-injection test should make issuance succeed while deliberately failing the install or reload step. The expected result is that the system reports “issued, not deployed,” keeps serving the old valid certificate, retries or alerts, and does not report completion until an external handshake confirms the new certificate.

## Limits

- This is a standards-grounded design analysis, not a live ACME client, certificate store, NGINX or load-balancer test.
- RFC 8555 and RFC 9773 define ACME behaviour; they do not prescribe a universal local deployment transaction.
- NGINX reload behaviour is an implementation example, not a guarantee for other TLS terminators.
- Certificate/key staging, fleet rollout and external verification are design recommendations whose exact guarantees depend on the deployment architecture.

## Sources

- RFC 8555 (2019), “Automatic Certificate Management Environment (ACME),” especially Sections 7.4 and 7.4.2. https://www.rfc-editor.org/rfc/rfc8555.html
- RFC 9773 (June 2025), “ACME Renewal Information (ARI) Extension.” https://www.rfc-editor.org/rfc/rfc9773.html
- NGINX documentation, “Controlling nginx.” https://nginx.org/en/docs/control.html
- NGINX documentation, “Command-line parameters.” https://nginx.org/en/docs/switches.html

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Separates renewal scheduling, issuance, installation, adoption and endpoint verification. |
| IQ2 Mechanism and evidence | 2 | ACME/ARI requirements and NGINX reload behaviour are grounded in official documentation. |
| IQ3 Evidence boundaries | 2 | ACME is not misrepresented as a deployment protocol; NGINX is labelled an example. |
| IQ4 Competing explanations | 2 | Issuance, file-pair, reload and fleet-convergence failures are separated. |
| IQ5 Next question or action | 2 | A deliberate post-issuance install/reload failure tests the completion invariant. |
| IQ6 Clarity and economy | 1 | The deployment path has several distinct states and verification points. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete system inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Concepts included only where they clarify the certificate lifecycle. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory, Identity and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No unsubstantiated automatic controller or self-correction is assumed. |
| MPF5 Source use | 2 | Current skill/checklist consulted; protocol claims tied to RFCs and NGINX docs. |
| MPF6 Reasoning audit used | 2 | Audit exposed the gap between a successful reload request and externally observed certificate adoption. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=12/12; scorer=self; blind=no
