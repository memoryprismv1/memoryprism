# HTTP Caching: Why an Updated Page Can Still Appear Old

**Test ID:** MP-SOFTWARE-2026-12-10-01  
**Date:** 2026-12-10  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

An origin server updates a page or API representation, but some users continue receiving the earlier version. The system uses one or more HTTP caches between the client and the origin.

**Operating invariant:** a cache may reuse a stored response only when HTTP caching rules permit it: the response is fresh, stale use is explicitly permitted, or it has been successfully validated. A cache must also select a representation that matches the request's cache key.

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| Board | Client, browser cache, intermediary/shared cache, origin server, network path and HTTP protocol |
| Constraints | Cache keys, freshness lifetime, request method, `Vary`, cache directives and validation rules |
| Editors | Origin response directives and cache validation determine which stored representation remains eligible for reuse |
| P-Memory | Stored response body plus metadata: age, freshness information, validators and request fields used for selection |
| Flow | Requests move through cache layers; responses or validation results travel back; invalidation may be triggered by unsafe methods |
| Accumulation | Multiple stored representations and old metadata can remain in caches at different layers |
| Ledger | Reuse saves origin requests, bandwidth and latency; validation and re-fetching spend network and origin capacity to reduce staleness |

## Mechanism and evidence

### 1. “The origin changed” does not mean every cache has changed

An HTTP cache stores a response and can reuse it while it is fresh. Freshness is calculated from the response's age and freshness lifetime. The origin can specify freshness using `Cache-Control: max-age` or `Expires`. During that permitted period, a cache can serve the stored representation without contacting the origin.

A recently updated origin and a still-fresh cached response can therefore coexist without the cache violating the protocol. The configuration may simply permit the old representation to remain reusable for a while.

### 2. Expired does not automatically mean forbidden

When a stored response is stale, the cache generally needs to validate it before reuse. Conditional requests can carry validators such as `ETag` in `If-None-Match` or `Last-Modified` in `If-Modified-Since`. The origin can say the representation is unchanged, allowing the cache to reuse its stored body with updated metadata, or return a replacement representation.

RFC 9111 also allows stale responses in defined circumstances, such as when the origin is unreachable or when the client/origin explicitly permits stale use. Directives such as `must-revalidate` prohibit ordinary stale reuse. “Stale” is a freshness state, not by itself proof of a protocol violation.

### 3. The cache key can select the wrong variant

A URI alone is not always the whole cache key. If a response includes `Vary: Accept-Language`, for example, the cache must account for the nominated request header when deciding whether a stored response matches a new request. If the response varies by language, device format or another request field but the origin omits the appropriate `Vary` information, a cache can reuse a representation produced for a different request variant.

This is different from a freshness lifetime that is too long. Shortening `max-age` may not fix a cache-key mismatch.

### 4. There may be several independent caches

A browser, a reverse proxy and a content delivery network can each retain their own copy. A successful update or purge at one layer does not prove every other layer has discarded or revalidated its copy. The response's `Age` header helps show how long a stored response has been resident in caches, but it does not by itself identify every layer or explain a mismatch.

## Competing explanations

| Candidate cause | Expected evidence | Discriminating check |
|---|---|---|
| Freshness lifetime is longer than intended | Old response is still fresh; age is within the declared lifetime | Inspect `Cache-Control`, `Expires`, `Date` and `Age` at each layer |
| Stale response is being served under an allowed policy | Response is stale, but a directive or disconnected condition permits reuse | Inspect request and response cache directives and origin reachability |
| Cache-key/variant mismatch | Response corresponds to a different request-header variant | Compare request headers and the response's `Vary` field |
| Multiple cache layers disagree | Different paths or clients receive different versions/ages | Bypass one layer at a time and compare headers |
| Origin itself serves old content | A cache-bypassed request still receives the old representation | Request origin directly and compare its validator/body |

## Finding

“Cache invalidation failed” is too broad to diagnose the problem. An old representation can be served because it is still fresh, because stale reuse is permitted, because a request matched the wrong variant, or because another cache layer still holds a valid copy. The useful first split is **freshness**, **validation**, **cache-key selection** and **layer location**.

The protocol does not promise that an origin update instantly propagates to every cache. The application must choose freshness and validation policies that fit how quickly its data is allowed to change.

## Diagnostic next step

For one affected URL, capture the same request through the normal route and directly against the origin. Record status, body hash, `Date`, `Age`, `Cache-Control`, `ETag`, `Last-Modified`, `Vary` and any cache-specific diagnostic headers. Repeat with a conditional request and with a request that bypasses one intermediary at a time. This identifies whether the old representation is fresh, stale-but-permitted, selected under the wrong key, or retained at a particular layer.

No live cache, CDN or application was tested for this record.

## Observable decision trail

1. Rejected the assumption that an origin update automatically invalidates all copies.
2. Separated freshness from stale-response permission.
3. Added conditional validation as a separate mechanism from full refetch.
4. Added cache-key variation as an independent cause.
5. Added multiple cache layers so an apparent invalidation failure is not assigned to the wrong component.

This is an ordered summary of observable research decisions, not a verbatim internal-reasoning transcript.

## Sources

1. Fielding, R. et al., [RFC 9111: HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.html), especially Sections 4.1–4.3 and 5.2.2 (June 2022).
2. [RFC 9111 at the IETF Datatracker](https://datatracker.ietf.org/doc/html/rfc9111).

## Repository provenance

- Source repository: `memoryprismv1/memoryprism`.
- Current `main` commit checked: `7631e7cf26b06ff8c339e67be7990bdf8b7453cf`.
- Protocol/framework files consulted: `tests/daily/README.md`, `tests/daily/SCORING.md`, `skill/memory-prism/SKILL.md`, and `skill/memory-prism/references/checklist.md`.
- Retrieval timestamp: 2026-12-10T08:46:00Z (UTC; recorded during this preparation).
- Current `main` commit: `7631e7cf26b06ff8c339e67be7990bdf8b7453cf`.
- Cached protocol/framework Git blob SHAs:
  - `tests/daily/README.md`: `04d295a20c67ff0774d89711c07a475616bf503e`
  - `tests/daily/SCORING.md`: `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`
  - `skill/memory-prism/SKILL.md`: `23ce6795cee602ec2037cdd431ddf81fc8ae5480`
  - `skill/memory-prism/references/checklist.md`: `1be28163166ea70104122ab2f3b6ebc73a92f98e`
- SHA-256 of the cached protocol/framework source files was not computed in this run; their Git blob SHAs identify the exact retrieved contents.

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains why old content can remain visible |
| IQ2 Mechanism and evidence | 2 | Follows RFC 9111 freshness, validation and selection rules |
| IQ3 Evidence boundaries | 2 | Standards explanation; no live cache behaviour claimed |
| IQ4 Competing explanations | 2 | Distinguishes freshness, stale permission, key mismatch and layer location |
| IQ5 Next question or action | 2 | Header/body capture and layer bypass are diagnostic |
| IQ6 Clarity and economy | 2 | Separates four mechanisms without overloading the explanation |
| **IQ total** | **12/12** | |

| Dim | MP-guided | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Concrete inventory precedes interpretation |
| MPF2 Proportionate selection | 2 | Concepts selected for the caching system |
| MPF3 Concept fidelity | 2 | Constraints, Editors, P-Memory, Flow, Accumulation and Ledger distinguished |
| MPF4 No unsupported mechanism | 2 | No unsupported audit or translator asserted |
| MPF5 Source use | 2 | Framework checklist consulted; RFC checked |
| MPF6 Reasoning audit used | 2 | Corrected the blanket “invalidation failure” explanation |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Assistant-generated standards synthesis; self-scored, same-context and unblinded. No live cache/CDN test; vendor-specific caches may add implementation-specific headers and policies.