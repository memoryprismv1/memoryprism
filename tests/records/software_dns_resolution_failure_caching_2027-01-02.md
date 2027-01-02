# DNS Resolution-Failure Caching: Preventing a Resolver Retry Storm

**Test ID:** MP-SOFTWARE-2027-01-02-01  
**Date:** 2027-01-02  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided design analysis  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A recursive DNS resolver serves a popular application. All authoritative name servers for one zone become unreachable. Client requests continue arriving at high volume. If the resolver starts a fresh upstream resolution for every client request, it can multiply traffic toward an already-failing zone and its ancestors.

**Operating invariant:** Once the resolver has determined that a query cannot be resolved because no available server supplied useful data, it must cache that resolution failure for a bounded interval and suppress matching upstream retries until the cache entry expires. The cache must not turn a genuine authoritative answer such as NXDOMAIN into a generic outage failure.

## Selective pre-interpretation inventory

| MP concept | Concrete feature in this system |
|---|---|
| Board | A recursive resolver, its client population, authoritative server set, delegation hierarchy, transports and DNSSEC validation path. |
| Constraints | DNS response semantics, retry limits, cache-duration bounds, query identity and memory limits constrain resolver behaviour. |
| Flow | Client queries fan into upstream iterative queries; retries and ancestor-zone lookups can multiply that flow during an outage. |
| Accumulation Patterns | Repeated failures for the same query or unreachable server can accumulate in the resolver's failure cache; uncached retries can instead accumulate upstream load. |
| Ledger | Resolver CPU, memory, network traffic and authoritative-server capacity are consumed by retries and cache maintenance. |

## Keep three kinds of result separate

The most important distinction is between a valid negative answer and a failure to obtain an answer.

1. **Positive answer:** the requested record data was obtained. It is cached according to the record TTL.
2. **Authoritative negative answer:** the server says the name does not exist (**NXDOMAIN**) or the name exists but the requested record type does not (**NOERROR/NODATA**). RFC 2308 defines negative caching for these answers. The negative TTL is derived from the SOA record; NXDOMAIN is cached for the name and class, while NODATA is specific to the name, type and class.
3. **Resolution failure:** the resolver receives no useful answer from any available server for the query. Causes can include SERVFAIL, REFUSED, timeouts, unreachable servers, delegation loops, alias loops, FORMERR and DNSSEC validation failures. RFC 9520 explicitly distinguishes this class from NXDOMAIN and NODATA.

A timeout from one server is not automatically a resolution failure if another available server returns useful data. The resolver's failure state is reached only after the available choices fail to provide useful information.

## Required failure-cache behaviour

RFC 9520 (December 2023) updates the earlier negative-caching rules. It requires resolvers to implement a cache for resolution failures:

- When a new query matches a cached resolution failure, the resolver **MUST NOT** send corresponding outgoing queries until the cache entry expires.
- A resolver **MUST** cache resolution failures for at least one second and **MUST NOT** cache them for longer than five minutes.
- The minimum duration should be operator-configurable. Implementations may use different keys for different failure types; for example, a DNSSEC validation failure may be keyed by query name, type and class, while an unresponsive server may be keyed by server IP address.
- RFC 9520 recommends linear or exponential backoff for persistent failures, with a configurable maximum that remains within the five-minute limit.
- The cache must have resource-exhaustion protections. An attacker should not be able to fill it without bound by generating failures for many different names or types.
- A resolver must limit retries to a server address over a given transport to no more than two retries (three queries total) before considering that address unresponsive for that query. Different transports may be tried when appropriate.

The cache is not merely a performance optimisation. It prevents repeated failed work from turning an outage into a self-amplifying traffic problem.

## Failure and recovery behaviour

- **No failure cache:** repeated client requests trigger repeated upstream work. Under load, the resolver can create a retry storm and add pressure to the failing authoritative infrastructure.
- **Cache too briefly:** recovery is quick when the authority returns, but a high request rate can resume upstream traffic almost immediately and repeatedly.
- **Cache too long:** upstream load is reduced, but clients may continue receiving failure results after the underlying problem has been fixed. RFC 9520's five-minute maximum bounds this delay.
- **Cache key too broad:** unrelated names or query types may be suppressed by one failure entry. Keying must match the actual failure scope.
- **Cache key too narrow:** the resolver may continue retrying a shared unreachable server through many different names. Server-scoped failure state can be appropriate for server unreachability, while query-specific state is appropriate for other failures.
- **No in-flight request coalescing:** many simultaneous identical requests can all start the same resolution before the failure is known. Coalescing outstanding queries is a complementary protection; it does not replace the post-failure cache.
- **Authoritative service recovers:** once the failure entry expires, the resolver can retry. Backoff should allow recovery without sending an uncontrolled burst.

## Related mechanism: serve-stale is not failure caching

RFC 8767 defines a separate resilience mechanism. If a resolver has previously cached usable DNS data whose TTL has expired, and it cannot refresh that data from authoritative servers, it may serve the stale record under the RFC's conditions. It assigns a positive TTL to stale records in responses (30 seconds is recommended) and continues attempting refresh.

That is different from caching a failed lookup. Serve-stale reuses previously obtained data; the RFC 9520 failure cache suppresses repeated attempts that have already failed. Neither mechanism turns a current authoritative NXDOMAIN response into stale positive data.

## Observability and controls

Monitor failure-cache hits and misses, cache occupancy and evictions, retries by server and transport, upstream query volume, SERVFAIL/REFUSED/timeout rates, DNSSEC validation failures, and recovery time after authorities become reachable. Track in-flight coalescing separately from completed failure-cache hits.

The resolver should make its failure-cache keying and duration policy observable to operators. A cache that cannot be inspected can hide whether clients are seeing a fresh upstream failure or a cached one.

## Diagnostic next test

In a controlled test environment, configure a recursive resolver with multiple upstream authorities for a test zone. Make all authorities unreachable, then send repeated identical queries at a measured rate. Verify that the resolver stops issuing matching upstream queries while a failure entry is live, and that the cache expires within the configured bounds. Restore one authority and measure recovery after expiry. Repeat with different names and query types to verify key scope, and with concurrent requests to determine whether in-flight coalescing prevents duplicate work before the first failure is cached.

This is a proposed test. No resolver or live DNS zone was operated here.

## Limits

This is an RFC-grounded design analysis, not a live resolver test. RFC 9520 deliberately leaves implementation details of the failure cache unspecified, including how different failure classes are keyed. The correct key and duration therefore depend on resolver architecture and failure scope. The five-minute cap applies to resolution-failure caching under RFC 9520; it should not be confused with the SOA-derived negative TTL for authoritative NXDOMAIN/NODATA answers or the stale-data retention policy in RFC 8767.

## Sources

- Wessels, D. et al. (2023). [RFC 9520: Negative Caching of DNS Resolution Failures](https://www.rfc-editor.org/rfc/rfc9520.html), especially Sections 2 and 3.
- Andrews, M. (1998). [RFC 2308: Negative Caching of DNS Queries](https://www.rfc-editor.org/rfc/rfc2308.html), especially Sections 3–6.
- Lawrence, D., Kumari, W. & Sood, P. (2020). [RFC 8767: Serving Stale Data to Improve DNS Resiliency](https://www.rfc-editor.org/rfc/rfc8767.html), especially Sections 4–7.

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | States the outage/retry-storm problem and the required invariant. |
| IQ2 Mechanism and evidence | 2 | Separates RFC 2308 negative answers, RFC 9520 failures and RFC 8767 stale data. |
| IQ3 Evidence boundaries | 2 | Distinguishes normative requirements from implementation choices and states no live test. |
| IQ4 Competing explanations | 2 | Treats key scope, cache duration, coalescing and serve-stale as distinct mechanisms. |
| IQ5 Next question or action | 2 | Gives a controlled experiment with measurable retry and recovery outcomes. |
| IQ6 Clarity and economy | 1 | The three cache-related RFC mechanisms create some unavoidable terminology density. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete resolver, server, transport and load features precede interpretation. |
| MPF2 Proportionate selection | 2 | Selected concepts clarify retries, cached state and resource costs. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, Accumulation and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No unsupported editor, audit or translator is asserted. |
| MPF5 Source use | 2 | Framework checklist consulted; normative claims tied to the RFCs. |
| MPF6 Reasoning audit used | 2 | The audit forced a correction separating authoritative negative answers from failures to resolve. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No baseline condition was run; no comparative claim.

**SCORES:** IQ_mp=11/12; MPF=12/12; scorer=self; blind=no

## Repository provenance

**Repository provenance:** fetched from `main` at 2027-01-02 12:10 UTC; base commit `1988fb006dd3de5cbb29287caff4ddae16889ab0`. Cached protocol files (Git blob SHA / SHA-256): `tests/daily/README.md` `04d295a20c67ff0774d89711c07a475616bf503e` / `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`; `tests/daily/SCORING.md` `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` / `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`; `skill/memory-prism/SKILL.md` `23ce6795cee602ec2037cdd431ddf81fc8ae5480` / `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`; `skill/memory-prism/references/checklist.md` `1be28163166ea70104122ab2f3b6ebc73a92f98e` / `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`; `tests/records/DEVELOPMENT_LOG.md` `8b1480ea265b26794a1bff224d77948ddd848cea` / `75ac0dfedcb1439b957aa4b9997ae0364381829b377f121e89bf85c099b7ce8e`; latest normal record `6bf4318d0a6bf9dd59dbe5eeb3686c79eeff943e` / `5c4300edcb9dce9bc3574fe0e01faebd967a34c2721aeaf2938d6551a72bcb0a`; latest software record `765c29e931824993ffa0bd4d27a9ae538642d4ff` / `e7c1dadc06f0745f519d3b3230da619d13ae1651e879509c97bf1c4402b9fc0d`.
