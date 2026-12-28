# Antlion Pits: A Trap Kept Near the Edge of Collapse

**Test ID:** MP-2026-12-28-01  
**Run type:** Assistant-generated synthesis · **Conditions:** single MP-guided inquiry · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

**Repository:** `memoryprismv1/memoryprism`  
**Main commit:** `33ad7308daae2744a426b991d40fa2d139143b84` (2026-12-27T17:54:21Z)  
**Retrieved:** 2026-12-28T16:27:00Z  
**Fetched-file provenance (Git blob SHA · SHA-256):**

| File | Blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095` |
| `tests/records/DEVELOPMENT_LOG.md` | `8aa5937ce6d1e34e61733342c6e64b3f52df1f4b` | `37a010d2222bf87b1123e01bba8bf0a21ef1df1b89159e346eef23c523e8d670` |

## Question

How does an antlion larva build a sand pit that is steep enough to trap prey, yet stable enough not to collapse—and why does it keep throwing sand?

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | Loose granular substrate, grain-size distribution, moisture, slope geometry and the larva's small working area. |
| Constraints | Angle of repose, friction and cohesion between grains, gravity, and the mechanical limits of the larva's sand-throwing movements. |
| Flow | Sand is displaced outward during construction and maintenance; prey and disturbed grains move downslope toward the centre. |
| P-Memory | The existing pit geometry is a physical residue of earlier excavation and maintenance, but it is continually altered by prey impacts and granular rearrangement. |
| Ledger | Construction and repeated maintenance require energy; the trap's capture benefit must justify that recurring expenditure. |

## Findings

**[Fact]** Pit-building antlion larvae construct conical sand traps. The slope is not simply made as steep as possible: prey entering the pit should trigger a slide toward the larva waiting at the bottom, while the structure must remain standing between captures.

A 2021 experimental and finite-element study examined the larva's sand-throwing behaviour. Its results support a maintenance function: sand accumulating at the pit centre is repeatedly removed, restoring a steep slope close to the granular material's failure condition. This keeps the trap effective and allows prey-induced slides to carry prey toward the centre.

The key mechanical trade-off is therefore not “stable versus unstable” as a binary. A shallow slope may fail to deliver prey; a slope beyond the material's stability limit collapses too readily. The larva maintains a geometry close to the boundary while repeatedly removing material that would otherwise flatten the centre.

**[Reasonable inference]** The pit is a maintained structure, not a one-time construction. The larva's repeated flicks are part of the operating cost of keeping the trap in its useful geometry. The 2021 study directly tested the sand-throwing/maintenance mechanism; it does not establish that every antlion species uses identical pit geometry or maintenance rates.

## What would distinguish the mechanisms?

The 2021 work links sand removal to slope restoration and prey relocation. A useful extension would vary grain-size distribution and prey disturbance independently, then measure slope angle, collapse frequency, prey movement and the number of maintenance throws. If prey disturbance is the main driver, maintenance should rise after prey-induced central accumulation. If substrate properties dominate, pit geometry and maintenance rates should vary systematically with grain composition even at matched prey disturbance.

## Limits

- The cited experiment concerns particular pit-building antlion larvae and laboratory conditions; it should not be universalised to all species or substrates.
- The paper combines laboratory experiments with finite-element modelling; the model is not itself an additional field observation.
- No new experiment or independent replication was performed for this synthesis.

## Sources

- Büsse, S. et al. (2021). “Sand-throwing behaviour in pit-building antlion larvae: insights from finite-element modelling.” *Journal of the Royal Society Interface*, 18(182), 20210539. https://doi.org/10.1098/rsif.2021.0539. PubMed record and abstract: https://pubmed.ncbi.nlm.nih.gov/34520690/

## Score sheet

**Run type:** assistant-generated synthesis · **Conditions:** single MP-guided inquiry · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains both construction geometry and repeated sand throwing. |
| IQ2 Mechanism and evidence | 2 | Granular failure and maintenance claims are grounded in the experimental/model study. |
| IQ3 Evidence boundaries | 2 | Species and laboratory scope are stated; no new experiment claimed. |
| IQ4 Competing explanations | 2 | Separates prey-disturbance-driven maintenance from substrate-driven variation and gives discriminating predictions. |
| IQ5 Next question or action | 2 | A factorial substrate/prey-disturbance test would separate the effects. |
| IQ6 Clarity and economy | 1 | The stability-boundary explanation needs some technical qualification. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Query-specific inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Only relevant concepts are included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No unsupported sensing, audit or intention is attributed. |
| MPF5 Source use | 2 | Current skill and checklist consulted; domain claims tied to the study. |
| MPF6 Reasoning audit used | 2 | Audit sharpened the distinction between initial excavation and recurring maintenance. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=12/12; scorer=self; blind=no