# HTTP Cache Freshness, Revalidation and Stale Responses

**Test ID:** MP-SOFTWARE-2026-12-25-01 · **Date:** 2026-12-25  
**Run type:** Standards-grounded scenario · **Conditions:** Single MP-guided design analysis · **Context:** Same-context · **Scorer:** Self · **Blind:** No · **Execution:** Standards/docs

## Scenario and operating invariant
A public product-catalogue API sits behind a CDN. The origin sometimes slows down or becomes unavailable. The service wants fast responses during brief outages, but must not quietly serve dangerously old data for decisions requiring current state.

**Invariant:** A cached representation may be reused only when its cache key matches and HTTP freshness/validation rules or explicit stale-serving permission allow it. Availability policy must not silently override correctness.

## Pre-research inventory

| MP concept | Initial identification |
|---|---|
| Board | Client, CDN/shared cache, origin, request headers, network and deployment config |
| Constraints | Cache key, Vary, freshness lifetime, validators and response directives |
| Flow | Request through cache; conditional validation may yield 304 or replacement representation |
| P-Memory (candidate) | Stored response body and validators persist between requests |
| Ledger | Cache storage, origin load, network round trips, latency and staleness risk |
| Identity (candidate) | URI, method and Vary dimensions identify the applicable representation |

**Competing explanations:** stale content must always be discarded; stale content can be reused after validation or explicit bounded permission; or any origin failure permits stale fallback. The standards distinguish these.

## Standards and mechanism
RFC 9111 defines freshness using a response's freshness lifetime and current age. A fresh response can be reused without contacting the origin. A stale response normally needs validation before reuse unless stale service is explicitly permitted or the cache is disconnected under specified conditions.

If a response contains Vary, the cache must ensure the nominated request headers match before reusing it. Otherwise a language, encoding or content-negotiation variant could be served to the wrong request.

A cache can revalidate with an ETag/If-None-Match or Last-Modified/If-Modified-Since conditional request:
- **304 Not Modified:** update stored metadata and reuse the existing body.
- **Full response:** use the replacement representation.
- **5xx during validation:** RFC 9111 permits forwarding the error or treating it as a failed origin response; stale reuse is still subject to the stale-serving rules.

RFC 5861 defines two independent Informational extensions:
- stale-while-revalidate=N: serve stale for a bounded extra interval while attempting asynchronous validation.
- stale-if-error=N: permit stale service during an error, within the configured staleness limit.

RFC 5861 is Informational, not Internet Standards Track. Implementation support must be checked against the selected cache product. A must-revalidate response cannot be served stale contrary to the directive. no-cache requires successful validation before reuse; it does not prohibit storage. no-store prohibits storage.

The consequence of error matters. A product description or non-critical catalogue image may tolerate a short stale window. Inventory availability, price authorization or checkout eligibility should not inherit that policy merely because they share a host; their correctness requirements differ.

## Updated inventory

| MP concept | Evidence-grounded reading |
|---|---|
| Board | CDN/intermediate caches, client request, origin availability and endpoint correctness |
| Constraints | Cache-key matching, Vary, freshness lifetime, validators and directives |
| Flow | Request/conditional request, origin validation, 304 metadata update or full replacement |
| P-Memory | Stored representation and validators persist, but reuse is conditional |
| Ledger | Cache-hit savings/origin load trade against staleness risk, validation traffic, storage and latency |
| Identity | URI, method and Vary dimensions determine applicability |

No Editor is needed to explain protocol behaviour. Cache directives constrain reuse; they do not establish an autonomous audit process.

## Design and failure handling
1. Separate endpoints by consequence. Permit bounded stale service only where the data owner accepts the risk.
2. Use validators and correct 304 handling; preserve Vary dimensions in the cache key.
3. Bound stale windows and verify support in the deployed cache.
4. Respect hard directives: must-revalidate forbids stale reuse; no-cache requires validation; no-store prohibits storage.
5. Expose cache status, Age, validator outcome, origin result and whether the response was stale. Missing Age does not prove the origin was contacted.
6. Test fresh hit, stale/304, changed representation/200, origin 5xx, timeout, must-revalidate, no-cache, no-store and Vary mismatch.

## Findings
1. Staleness is a state, not an unconditional instruction to discard or reuse.
2. Revalidation can update metadata and reuse the stored body when the origin confirms the representation is unchanged.
3. stale-while-revalidate and stale-if-error trade freshness for latency/availability only within configured limits and subject to prohibiting directives.
4. must-revalidate, no-cache and no-store are not synonyms.
5. Cache policy should be endpoint-specific: old catalogue copy and old checkout state do not have the same cost of error.

## Limits and next diagnostic step
Standards-grounded design analysis only; no live CDN/browser test, latency measurement or origin failure was run. RFC 5861 is Informational; implementation support and precedence must be verified against the chosen cache product.

A diagnostic integration test should run the transition matrix against the selected cache, capture body hash, Age/cache-status headers, origin logs and timestamps, and verify stale data is returned only for endpoints/windows explicitly permitted by policy.

## Sources
- Fielding, R. et al. (2022), RFC 9111, “HTTP Caching,” Standards Track. https://www.rfc-editor.org/rfc/rfc9111.html
- Nottingham, M. (2010), RFC 5861, “HTTP Cache-Control Extensions for Stale Content,” Informational. https://datatracker.ietf.org/doc/html/rfc5861

## Score sheet

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages scenario | 2 | Availability balanced against correctness. |
| IQ2 Mechanism/evidence | 2 | RFC 9111 and RFC 5861 status correctly distinguished. |
| IQ3 Evidence boundaries | 2 | No live system claim. |
| IQ4 Competing explanations | 2 | Discard, revalidate, permitted stale and prohibited stale separated. |
| IQ5 Next action | 1 | Integration matrix specified, not run. |
| IQ6 Clarity/economy | 2 | Direct operational distinctions. |
| **IQ** | **11/12** | Self-scored. |
| MPF1 Inventory first | 2 | Concrete inventory precedes analysis. |
| MPF2 Selective use | 2 | Only relevant concepts included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory, Identity and Ledger distinct. |
| MPF4 No invented mechanism | 2 | No invented cache auditor. |
| MPF5 Source use | 2 | Checklist and relevant RFCs consulted. |
| MPF6 Reasoning audit | 2 | Corrects assumption that origin failure automatically permits stale reuse. |
| **MPF** | **12/12** | Self-scored. |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Comparison:** Single MP-guided condition; no baseline or performance difference claimed.  
**Not done:** No live cache/CDN/browser test, latency measurement or independent blind scoring.

**Repository provenance:** main 83ec774fd988d95ac714fbebe5da49189cdb3ecb; commit time 2026-12-24T14:27:31Z; protocol retrieval 2026-12-25T13:02Z UTC.