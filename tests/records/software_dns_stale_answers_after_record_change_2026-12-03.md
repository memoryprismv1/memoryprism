# Software Daily Test: DNS Records Changed but Clients Still Reach the Old Address

**Test ID:** MP-SOFTWARE-2026-12-03-01  
**Date:** 2026-12-03  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/documentation review; no live DNS environment or packet capture

## Scenario and operating invariant

An operator changes a hostname's authoritative A record from 192.0.2.10 to 192.0.2.20. Some clients continue connecting to the old address for hours.

The intended invariant is: after the DNS change is published and the relevant cache state expires or is refreshed, new resolutions should return the new authoritative answer. The observed client connection is not itself proof of what the authoritative DNS currently contains.

## 1. Generic MP checklist applied before interpretation

| Checklist question | Concrete application |
|---|---|
| 1. What is being explained? | Clients continue using an old address after an authoritative DNS change |
| 2. What is the Board? | Authoritative nameservers, recursive resolvers, forwarders, OS stub caches, browser/application caches and client configuration |
| 3. What moves, accumulates and costs something? | DNS queries and responses; cached positive and negative answers; refresh traffic and connection attempts |
| 4. What makes the arrangement persist? | TTL-governed cached records, resolver cache policies, stale-answer fallback and local overrides |
| 5. Where does it change or fail? | TTL expiry, refresh attempts, authority unavailability, inconsistent authoritative servers and client cache boundaries |
| 6. What is the best next question? | Which layer is still supplying the old value, and what observation distinguishes that layer from the others? |

## 2. Selective MP inventory

| MP concept | Candidate mapping |
|---|---|
| Board | DNS authority hierarchy, recursive resolver fleet, local client configuration and network path |
| Constraints | TTLs, negative-cache TTL, resolver refresh policy, authority reachability and zone-update consistency |
| Editors | Cache admission, expiry and stale-serving policies filter which answers remain usable; the specific resolver implementation must be checked |
| P-Memory | Cached positive and negative answers persist earlier DNS observations |
| Flow | Queries move through stub, recursive and authoritative layers; responses return and may be cached |
| Accumulation | Copies of an answer may exist in multiple independent cache layers |
| Ledger | Cache reuse saves query traffic and latency; freshness failures impose costs through wrong routing, failed connections and troubleshooting |
| Translator | DNS resolver translates a name query into a returned address; monitoring tools can observe responses but do not automatically correct them |

## 3. First mechanism: ordinary positive caching

A recursive resolver can reuse an A record until its TTL expires. If it cached 192.0.2.10 shortly before the authoritative update, it may continue returning that address for the remainder of the cached TTL.

Example:

- 12:00 — Resolver caches 192.0.2.10 with TTL 3600 seconds.
- 12:05 — Operator changes the authoritative record to 192.0.2.20.
- 12:30 — Resolver may still return the cached old answer, now with a reduced remaining TTL.
- 13:00 — The cached record should no longer be reused as an ordinary unexpired answer; the resolver should seek a fresh authoritative answer.

The TTL is associated with the cached resource record. Updating the authoritative zone does not remotely erase copies already held by independent resolvers.

RFC 1035 describes TTL as the interval for which a resource record may be cached before the source should again be consulted.

Source:
- Mockapetris (1987), RFC 1035, https://www.rfc-editor.org/rfc/rfc1035.html

## 4. Second mechanism: stale-answer serving

TTL expiry does not guarantee that a resolver will immediately stop using the old value in every circumstance.

RFC 8767 specifies serve-stale behaviour: if a recursive resolver cannot reach authoritative servers to refresh expired data, it may return stale cached data to preserve availability. The RFC recommends that stale answers be returned with a positive TTL, with 30 seconds as the recommended value.

This creates a distinct case:

- The old answer has expired.
- The resolver attempts to refresh it.
- The authoritative servers cannot be reached or refreshed.
- The resolver returns the expired answer under its configured serve-stale policy.

A client receiving a positive TTL therefore does not, by itself, prove that the answer is fresh from the authoritative source.

Source:
- Lawrence, Kumari & Sood (2020), RFC 8767, https://www.rfc-editor.org/rfc/rfc8767.html

## 5. Third mechanism: negative caching

A related but different case occurs when a name or record did not exist when a resolver queried it.

An NXDOMAIN or NODATA response can be cached. RFC 2308 specifies how the SOA record supplies the negative-cache TTL. If the record is created shortly afterwards, a resolver can continue returning the cached negative answer until that negative-cache period expires.

This does not explain a stale old A record, but it explains why a newly created hostname may remain unavailable even though the authoritative zone now contains it.

Source:
- Andrews (1998), RFC 2308, https://www.rfc-editor.org/rfc/rfc2308.html

## 6. Other explanations that must not be confused with resolver caching

| Possible cause | Discriminating observation |
|---|---|
| Authoritative nameservers disagree | Query every authoritative server directly; compare answers and zone serials |
| Recursive resolver cache | Direct authoritative answer is new, but one recursive resolver still returns old value with a remaining TTL |
| Serve-stale | Resolver returns old data after expiry because authoritative refresh failed and stale serving is enabled |
| OS, browser or application cache | Recursive resolver returns new value, but the affected client application still uses old value |
| Local override or hard-coded address | DNS query is correct, but the client connection uses a different configured address |
| Negative cache | Resolver returns NXDOMAIN or NODATA even though the name or record has since been created |

The word "propagation" often hides these different mechanisms. A DNS update is not a single global cache-invalidation event.

## 7. Diagnostic sequence

A useful investigation compares the layers rather than repeatedly flushing everything and losing the evidence.

1. Query each authoritative nameserver directly, without recursion. Establish whether all authorities return the new answer.
2. Query the affected recursive resolver and record the returned answer and TTL.
3. Query a second independent recursive resolver for comparison.
4. Query from the affected client and compare its resolver result with the recursive resolver's result.
5. Inspect OS, browser and application caches or local host overrides if the client still behaves differently.
6. If an expired answer is being returned, inspect resolver logs and serve-stale configuration to determine whether refresh failed.

Expected distinctions:
- Authority old: investigate zone publication or authoritative replication.
- Authority new, recursive old with TTL remaining: ordinary cache lifetime is a strong explanation.
- Authority new, recursive old after expiry: investigate stale serving or resolver implementation.
- Recursive new, application old: investigate client-side state or a hard-coded destination.

## 8. Full checklist audit

| Checklist area | Audit result |
|---|---|
| Observation and scale | Separated authoritative data, recursive response and actual client connection |
| Board and constraints | Identified independent authority, resolver and client layers |
| Flow and accumulation | Distinguished query flow from persistent cached copies |
| Ledger | Identified the trade-off between query cost/latency and stale-routing cost; did not quantify operational cost |
| Persistence | TTL, negative caching and serve-stale are distinct persistence mechanisms |
| Change, interpretation and failure | Resolver refresh is a technical process; no unsupported audit or autonomous correction claim |
| Best next question | Which exact layer returns the old answer, and is the answer still within TTL or being served stale? |

## Findings

An authoritative DNS update does not invalidate every cached copy. Ordinary positive caching can explain old answers until the cached TTL expires. Serve-stale can extend that period when a resolver cannot refresh authoritative data. Negative caching can delay the appearance of newly created names or records. Authoritative inconsistency and client-side caches are separate explanations.

The diagnostic mistake would be to call all of these "DNS propagation" and assume one timer explains them.

## Limits

Standards-grounded scenario only. No live domain, resolver, client, packet capture or production DNS configuration was inspected. The exact behaviour depends on the resolver and client implementations.

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains the old-address observation |
| IQ2 Mechanism and evidence | 2 | Positive cache, serve-stale and negative cache distinguished with RFCs |
| IQ3 Evidence boundaries | 2 | Scenario and untested live behaviour stated |
| IQ4 Competing explanations | 2 | Authority, resolver, client and local configuration separated |
| IQ5 Next question or action | 2 | Layer-by-layer diagnostic sequence |
| IQ6 Clarity and economy | 1 | Many layers make the explanation longer than the core TTL answer |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Checklist and inventory precede interpretation |
| MPF2 Proportionate selection | 2 | Relevant concepts selected; no forced lens quota |
| MPF3 Concept fidelity | 1 | Ledger is present but costs are not quantified |
| MPF4 No unsupported mechanism | 2 | No unsupported audit or intentional editor asserted |
| MPF5 Source use | 2 | Checklist and standards consulted |
| MPF6 Reasoning audit used | 2 | Split "propagation" into independently testable layers |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No demonstrated difference; no non-MP baseline was run.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no
