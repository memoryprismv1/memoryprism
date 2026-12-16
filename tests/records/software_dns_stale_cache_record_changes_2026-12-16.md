# DNS Record Changes: Why Some Users Still Reach the Old Destination

**Test ID:** MP-SOFTWARE-2026-12-16-01  
**Date:** 2026-12-16  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided condition; standards/documentation-grounded  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** RFC and implementation-documentation review; no live DNS environment or traffic test

## Scenario and operating invariant

An operator changes a hostname's A, AAAA or CNAME record so that a service should move from an old destination to a new one. The authoritative zone now contains the new value, but some users continue reaching the old service while others reach the new one.

**Operating invariant:** the authoritative data change must be correct and consistently served by the authoritative servers; clients and recursive resolvers may continue using previously cached answers until their applicable cache lifetimes expire or the cache is otherwise refreshed. A DNS update is not a global cache-invalidation broadcast.

“DNS propagation” is a convenient label for this interval, but it hides the actual state held by different resolvers and clients.

## Selective Memory Prism inventory

| MP concept | Concrete feature in this system |
|---|---|
| Board | Authoritative nameservers, parent-zone delegation, recursive resolvers, stub/local caches, applications and the destination service. |
| Constraints | DNS answers are distributed and cached; a zone update does not synchronously invalidate caches elsewhere. Different records and layers have different TTLs and policies. |
| P-Memory | Cached resource records and negative answers preserve earlier resolution outcomes for their remaining lifetimes. |
| Flow Under Constraint | Queries and answers move through a chain of resolvers; each cache can answer locally or forward a query upstream. |
| Ledger | Cache retention trades query load and latency against freshness; lowering TTL increases query volume and does not retroactively shorten an already cached answer. |
| Editors (candidate) | Authoritative zone configuration, TTL values and resolver cache/serve-stale policies shape which answer is returned. These are configured policies, not autonomous correction. |

## Findings

### 1. The authoritative change and the cached answer are different states

The authoritative nameservers publish the current zone data. A recursive resolver that already cached the old record can continue returning that old answer until the TTL attached to the cached record expires. It does not need to ask the authoritative servers again for every client query.

This is not one central DNS cache slowly updating around the world. Each recursive resolver has its own cache state, and clients may use different resolvers. Windows DNS documentation describes recursive servers caching resource records learned from authoritative servers and reusing them for later matching queries. [1]

### 2. TTL counts from when the answer was cached, not when the operator edits the zone

Suppose a resolver cached an old A record at 10:00 with a TTL of 3,600 seconds. The operator changes the authoritative record at 10:20. That resolver can still use the old cached answer for the remaining TTL—up to 40 minutes in this simplified example.

Changing the record's TTL to 60 seconds at 10:20 does not rewrite the TTL already stored in remote caches. To make a planned migration faster, the operator lowers the TTL sufficiently in advance, waits out the previous higher TTL, then changes the address. [1][2]

A low TTL is not free: it can increase query traffic and dependence on authoritative DNS availability. It is a freshness-versus-load trade-off.

### 3. More than the A/AAAA record may be cached

A name may depend on a CNAME chain, delegation records, and other DNS data. Changing an A record does not necessarily change a cached CNAME or cached delegation. A nameserver migration is therefore different from changing only the destination address: resolvers can continue following previously cached NS delegation information even after the parent zone publishes a new delegation.

Troubleshooting must identify which exact record is old. “The DNS is stale” is not yet a diagnosis. [2]

### 4. Negative answers can outlive the condition that caused them

A resolver can cache a negative answer such as NXDOMAIN (the name does not exist) or NODATA (the name exists but has no record of the requested type). If a record is created after a resolver cached NXDOMAIN, that resolver may continue reporting that the name does not exist until the negative-cache lifetime expires.

RFC 2308 defines negative caching and derives its TTL from the zone's SOA information. RFC 9520 separately standardises caching of resolution failures such as SERVFAIL/timeouts, with a required cache lifetime of at least one second and no more than five minutes. These are distinct cases: an authoritative negative answer is not the same thing as a resolver failing to reach an authoritative server. [3][4]

### 5. Some resolvers deliberately serve stale data during upstream failure

Expiry does not always mean the resolver must immediately stop using an old answer. RFC 8767 permits a resolver to serve expired cached data when it cannot refresh from authoritative servers, as a resilience measure. BIND documents this as configurable behaviour: retaining stale data and returning stale answers are separate settings. [5][6]

This exception is conditional, not a general explanation for every old answer. A stale answer may be served when the resolver cannot reach authoritative servers and its policy permits it. It should be investigated separately from an ordinary unexpired cache entry.

### 6. The application may not be making a new DNS query

Even after a resolver would return the new address, an application can continue using an existing connection to the old destination. Some applications and runtimes also maintain their own DNS caches. Therefore, the observation “my browser still reaches the old service” does not prove that the recursive DNS answer is still old.

The path has multiple states:
- authoritative zone data;
- recursive resolver cache;
- local stub/OS resolver cache;
- application/runtime cache, where present;
- already-established network connection;
- routing and service behaviour after connection.

A diagnosis must locate the first layer that still holds or uses the old destination.

## Diagnostic sequence

1. Query each authoritative nameserver directly and confirm that all serve the intended record.
2. Query several recursive resolvers and compare answers and remaining TTLs.
3. Check the exact record type and any CNAME or delegation chain involved.
4. If the answer is NXDOMAIN, NODATA or SERVFAIL, inspect the response and SOA/negative-cache context rather than treating it as a positive stale A record.
5. Check local resolver state and application-specific DNS caching.
6. Confirm whether the client is reusing an existing connection.
7. If the resolver returns the old address only when authoritative servers are unreachable, inspect serve-stale policy and resolver logs.

These steps are a proposed diagnostic procedure; they were not executed against a live domain in this run.

## Competing explanations

| Explanation | Prediction | Discriminator |
|---|---|---|
| Ordinary positive cache | Some recursive resolvers return the old value with a TTL counting down. | Compare authoritative answer with recursive answer and remaining TTL. |
| Negative cache | Some resolvers return NXDOMAIN/NODATA after the record has been created. | Inspect response code and SOA in the authority section; compare with authoritative data. |
| Cached delegation or alias | The old nameserver or CNAME path is still being followed. | Query each link in the delegation/alias chain directly. |
| Serve-stale policy | Resolver returns expired data when authoritative refresh fails. | Check resolver configuration, logs and upstream reachability. |
| Client/application cache or open connection | DNS queries already return the new address, but the application still reaches the old endpoint. | Force a fresh lookup/connection and compare with the existing session. |

## Memory Prism interpretation

The Board is distributed: the authoritative zone, recursive resolvers, local clients and applications do not share one instantaneous state. P-Memory is literal cached state. The old answer is not evidence that the authoritative update failed; it may be a valid answer from an earlier state whose cache lifetime has not ended.

Flow Under Constraint earns its place because the query path determines which stored state is consulted. The Ledger captures the trade-off: shorter retention improves freshness but increases query load and reliance on upstream availability. The reasoning audit prevents the misleading metaphor of “propagation” from collapsing distinct caches and connection state into one process.

## Limits

- Resolver cache policies differ; RFC 8767 stale serving is conditional and implementation/configuration dependent.
- This record does not claim that every browser or operating system maintains an independent DNS cache.
- DNS may be correct while routing, load balancer state, TLS, service discovery or an existing connection still directs traffic elsewhere.
- No live domain, resolver, browser or application was tested.

## Sources

1. Microsoft Learn. “DNS Queries and Lookups in Windows and Windows Server.” [Documentation](https://learn.microsoft.com/windows-server/networking/dns/queries-lookups). Recursive caching and TTL behaviour checked.
2. DNSimple. “How DNS Caching and TTL Affect DNS Changes.” Updated 26 October 2026. [Documentation](https://support.dnsimple.com/articles/how-dns-caching-and-ttl-affect-delegation-and-record-changes/). Positive cache, delegation cache, negative cache and pre-change TTL planning checked.
3. RFC 2308. “Negative Caching of DNS Queries (DNS NCACHE).” [RFC](https://www.rfc-editor.org/rfc/rfc2308.html). Negative answer caching and SOA-derived TTL checked.
4. RFC 9520. “Negative Caching of DNS Resolution Failures.” December 2023. [RFC](https://www.rfc-editor.org/rfc/rfc9520.html). Resolver failure caching requirements checked.
5. RFC 8767. “Serving Stale Data to Improve DNS Resiliency.” [RFC](https://www.rfc-editor.org/rfc/rfc8767.html). Conditional use of expired data when authoritative refresh fails checked.
6. Internet Systems Consortium. “BIND 9 Configuration Reference.” [Documentation](https://bind9.readthedocs.io/en/stable/reference.html). Separate stale-cache retention and stale-answer serving controls checked.

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided, standards/documentation-grounded  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the scenario | 2 | Explains why some users see the old destination after the authoritative change. |
| IQ2 Mechanism and evidence | 2 | Uses DNS RFCs and implementation documentation; distinguishes cache types. |
| IQ3 Evidence boundaries | 2 | Conditional stale serving and application behaviour are qualified; no live test is claimed. |
| IQ4 Competing explanations | 2 | Positive cache, negative cache, delegation, serve-stale and client connection are separated. |
| IQ5 Next question or action | 1 | Supplies a diagnostic sequence, but no live domain was available for execution. |
| IQ6 Clarity and economy | 2 | Replaces vague “propagation” with concrete state locations. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Uses only concepts that explain distributed cache state and freshness costs. |
| MPF3 Concept fidelity | 2 | Board, Constraints, P-Memory, Flow and Ledger are distinct. |
| MPF4 No unsupported mechanism | 2 | Resolver policies are configured; no autonomous audit or correction is invented. |
| MPF5 Source use | 2 | Skill/checklist consulted; RFCs and implementation documentation checked. |
| MPF6 Reasoning audit used | 1 | Audit separated DNS cache state from application connection reuse; no independent audit was run. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No baseline condition; no comparison claimed.  
**Scores:** IQ 11/12; MPF 11/12; self-scored, same-context, unblinded.

## Repository provenance

- Repository: `memoryprismv1/memoryprism`
- Current-main base: `8d555e579dc7f9492898979f661fde7584ada18b`
- Retrieval time (UTC): 2026-12-16 08:00
- `tests/daily/README.md`: blob `04d295a20c67ff0774d89711c07a475616bf503e`; SHA-256 `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`
- `tests/daily/SCORING.md`: blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; SHA-256 `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`
- `skill/memory-prism/SKILL.md`: blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; SHA-256 `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`
- `skill/memory-prism/references/checklist.md`: blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`; SHA-256 `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`
- `tests/records/DEVELOPMENT_LOG.md`: blob `946b43a1624ad97475d0c3ced0506ce638054dd9`; SHA-256 `7de5716b850258cc708295695ac35a7ea3022b1de081a86a30857ecfe8f4f875`.
- Documentation-grounded analysis only; no live DNS environment or traffic test was run.
