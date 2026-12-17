# DNS Negative Caching: Newly Created Names and Stale NXDOMAIN Answers

**Test ID:** MP-SOFTWARE-2026-12-17-01  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A hostname such as `shop.example.com` is queried before its DNS record exists. A resolver receives NXDOMAIN and caches the negative answer. The operator then creates the hostname's A record, but some users still receive NXDOMAIN.

**Operating invariant:** an unexpired negative answer may be reused only within its defined scope and lifetime. Once it expires, it must not continue to be treated as current.

This scenario assumes the parent zone is already delegated. Registering a brand-new domain introduces an additional parent-zone delegation step, which is treated separately below.

## Selective MP inventory

| MP concept | Concrete feature |
|---|---|
| **P-Memory** | The resolver's cached knowledge that a name did not exist. |
| **Board** | The DNS hierarchy: authoritative zone, recursive resolver and client-side resolver/cache. |
| **Ledger** | Query load, cache capacity and the latency cost of repeatedly asking upstream servers. |
| **Constraints** | Negative TTL rules and the scope of the cached answer. |

## Relevant system states and constraints

DNS negative answers include two distinct cases:

- **NXDOMAIN:** the queried name does not exist.
- **NOERROR/NODATA:** the name exists, but the requested record type does not.

RFC 2308 specifies different cache keys: NXDOMAIN is cached for the name and class; NODATA is cached for the name, type and class.

For a negative answer, the authoritative server includes the zone's SOA record in the authority section. The negative TTL is the smaller of the SOA record's TTL and its MINIMUM field. The resolver decrements this TTL while the answer remains cached; at zero, the cached negative answer must no longer be reused.

## Failure and recovery sequence

1. A resolver queries `shop.example.com`.
2. Authoritative DNS returns NXDOMAIN.
3. The resolver caches that negative answer with its negative TTL.
4. The operator creates the A record.
5. Authoritative DNS now returns the positive record.
6. A resolver with an unexpired negative cache entry may still return NXDOMAIN.
7. After the negative TTL expires, the resolver can query again and obtain the positive answer.

The cache is not claiming the authoritative data has not changed. It is reusing an earlier answer within its permitted lifetime.

## NXDOMAIN cut

DNS names form a tree. RFC 8020 specifies that a cached NXDOMAIN can also make names below that nonexistent node unreachable. A resolver implementing this behaviour can answer NXDOMAIN for descendants without querying upstream. Thus, a negative answer can affect more than one exact hostname.

The cached answer is time-bounded; the subtree is not declared nonexistent forever. CNAME/DNAME chains also require care because the name that actually does not exist may be the final target, not the original query name.

## Competing explanations

| Explanation | Distinguishing prediction |
|---|---|
| Negative cache still valid | Some resolvers return NXDOMAIN while others already return the new record; the negative TTL is still counting down. |
| Authoritative publication or delegation incomplete | Direct queries to authoritative servers still disagree, or the record is absent from some authoritative servers. |
| Different cached answer or scope | The name exists but the requested type is missing (NODATA), or a cached NXDOMAIN applies to a parent node. |
| Resolution failure rather than nonexistence | The response is SERVFAIL, timeout or another failure rather than NXDOMAIN. |

RFC 9520 treats resolution failures separately from NXDOMAIN and NODATA. It requires resolvers to cache resolution failures for at least one second and no more than five minutes. Implementations may use different cache keys for different failure types.

## Diagnostic sequence

1. Query each authoritative nameserver directly; establish whether the new record is published consistently.
2. Query more than one recursive resolver; compare the response and remaining negative TTL.
3. Distinguish NXDOMAIN, NODATA and resolution failure.
4. Check the queried name and any parent name that could trigger NXDOMAIN cut.
5. Wait for the relevant negative TTL to expire, or clear the relevant cache where the operator controls it.

For a newly registered domain, also verify that the registry's parent-zone delegation is published. A correct record on the domain's authoritative server cannot compensate for a missing or stale delegation above it. This is distinct from a cached negative answer for a hostname inside an already delegated zone.

## Findings

- Negative answers have defined caching scope and TTL behaviour (RFC 2308).
- NXDOMAIN can affect descendants through NXDOMAIN cut (RFC 8020).
- Resolution failures are a separate cache category with separate limits (RFC 9520).
- Different resolvers can recover at different times because they hold independent cache state.
- Updating authoritative state does not synchronously erase every resolver's prior knowledge.

## Limits

This is a standards-grounded scenario, not a live DNS test. No resolver implementation, cache-expiry timeline or propagation behaviour was measured. Standards describe required or recommended behaviour; they do not prove that every deployed resolver behaves identically.

## Sources

- Andrews, M. (1998), RFC 2308, “Negative Caching of DNS Queries.” https://datatracker.ietf.org/doc/html/rfc2308
- Bortzmeyer, S. & Huque, S. (2016), RFC 8020, “NXDOMAIN: There Really Is Nothing Underneath.” https://www.rfc-editor.org/rfc/rfc8020.html
- Wessels, D., Carroll, W. & Thomas, M. (2023), RFC 9520, “Negative Caching of DNS Resolution Failures.” https://www.rfc-editor.org/rfc/rfc9520.html

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Scenario and invariant stated directly. |
| IQ2 Mechanism and evidence | 2 | RFC requirements and scope accurately distinguished. |
| IQ3 Evidence boundaries | 2 | Standards analysis separated from live implementation behaviour. |
| IQ4 Competing explanations | 2 | Alternatives tied to observable predictions. |
| IQ5 Next question or action | 2 | Diagnostic sequence is concrete and discriminating. |
| IQ6 Clarity and economy | 1 | Multiple negative-cache categories make this somewhat dense. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Four concepts directly bear on the scenario. |
| MPF3 Concept fidelity | 2 | Cached state, board, ledger and protocol constraints kept distinct. |
| MPF4 No unsupported mechanism | 2 | No fictional audit, translator or autonomous correction asserted. |
| MPF5 Source use | 2 | Relevant standards opened and applied. |
| MPF6 Reasoning audit used | 1 | The registration/delegation boundary was added, but no further material correction was required. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No demonstrated difference; only one condition was run.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no
