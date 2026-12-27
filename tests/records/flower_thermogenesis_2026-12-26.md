# Flower Thermogenesis: Why Some Flowers Generate Their Own Heat

**Test ID:** MP-2026-12-26-01  
**Run type:** Assistant-generated synthesis · **Conditions:** single MP-guided inquiry · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

**Repository:** `memoryprismv1/memoryprism`  
**Main commit:** `590150c157119d1872a4dca4f6d043ff06c18fca` (2026-12-25T13:04:17Z)  
**Retrieved:** 2026-12-26T14:08:00Z  
**Fetched-file Git blob provenance:**

| File | Blob SHA |
|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` |
| `tests/records/DEVELOPMENT_LOG.md` | `7f79be02557618674a74fe8749ce2c8363b95c09` |

## Question

Why do some flowers generate heat, sometimes remaining much warmer than the surrounding air? What is that heat doing, and is there one general explanation?

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | Flower developmental/reproductive stage, ambient temperature, pollinator community and floral structure. |
| Constraints | Ambient heat loss, oxygen and substrate availability, and the temperature range in which pollen and floral tissue function. |
| Flow | Oxygen and respiratory substrate enter active tissue; heat moves from the spadix or floral chamber to surrounding air and visitors. |
| P-Memory candidate | Floral structure and biochemical machinery enabling thermogenesis persist through flowering; heat itself is not being treated as stored memory. |
| Ledger | Respiration consumes carbohydrate and oxygen; heating has an energetic cost that must be considered against plant reserves and duration. |

## Findings

**[Fact] Heat is metabolically generated.** In thermogenic flowers, high respiratory activity releases energy as heat. In Araceae such as skunk cabbage, mitochondrial alternative oxidase activity allows respiration to proceed with relatively little energy conserved as ATP, releasing more energy as heat. This differs from a flower merely absorbing sunlight.

**[Fact] Some species regulate temperature.** Eastern skunk cabbage (*Symplocarpus foetidus*) can maintain its spadix near 23°C across a wide ambient range, including below freezing. In Asian skunk cabbage (*S. renifolius*), a study found pollen germination and pollen-tube growth performed best near 23°C. This supports a reproductive benefit in that species, not a universal explanation for thermogenic flowers.

**[Fact] Heat can have different ecological functions.** It may help disperse floral odours, create a warm microclimate for insect visitors, or maintain conditions favourable to reproductive processes. In some species, heating does not peak during the flower's own sexual function and may instead benefit pollinator activity or development. There is no single purpose assignable to every thermogenic flower.

**[Reasonable inference]** Timing matters: heating outside a receptive or pollinator-active period may spend resources without the same reproductive return. Flower temperature, volatile release, pollinator activity and reproductive stage should therefore be examined together.

## Competing explanations

1. **Reproductive temperature control.** Prediction: reproductive performance tracks floral temperature; manipulating temperature changes pollen function.
2. **Pollinator interaction.** Prediction: visitor behaviour or development tracks temperature or heat-associated volatiles, even where pollen performance is not the main response.

A diagnostic experiment would measure floral temperature, volatile emission, pollinator visits and pollen performance across reproductive stages, then manipulate heating or temperature while controlling the other variables. Merely observing a warm flower and insect visits would not establish which effect caused the visits.

## Limits

- Thermogenesis is not universal among flowers.
- Temperature and pollen findings are species- and study-specific.
- Reviews document multiple ways flowers gain, retain or generate heat; they do not establish one evolutionary origin for all cases.
- Literature synthesis only; no plant was measured and no experiment was performed.

## Sources

- van der Kooi, C. J. (2019). “The thermal ecology of flowers.” *Annals of Botany*, 124(3), 343–353. https://doi.org/10.1093/aob/mcz073
- Seymour et al. (2009). “Effects of floral thermogenesis on pollen function in Asian skunk cabbage *Symplocarpus renifolius*.” https://pmc.ncbi.nlm.nih.gov/articles/PMC2781904/
- Ito et al. (2004). “Temperature-triggered periodical thermogenic oscillations in skunk cabbage.” https://pubmed.ncbi.nlm.nih.gov/15047873/
- “Plant mitochondria – past, present and future,” review section on alternative oxidase and thermogenesis. https://onlinelibrary.wiley.com/doi/full/10.1111/tpj.15495

## Score sheet

**Run type:** assistant-generated synthesis · **Conditions:** single MP-guided answer · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Mechanism and functions addressed without imposing one purpose. |
| IQ2 Mechanism and evidence | 2 | Mechanism and species-specific findings sourced and scoped. |
| IQ3 Evidence boundaries | 2 | Measured results separated from broader interpretation. |
| IQ4 Competing explanations | 2 | Two explanations given distinct predictions. |
| IQ5 Next question or action | 2 | Concrete manipulation could separate explanations. |
| IQ6 Clarity and economy | 1 | Several functions require some qualification. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Only useful concepts included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No editor, audit or intention invented. |
| MPF5 Source use | 2 | Consulted the current Memory Prism skill and checklist; interpretation follows the source. |
| MPF6 Reasoning audit used | 1 | Kept functions species-specific; no major alternative response tested. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no
