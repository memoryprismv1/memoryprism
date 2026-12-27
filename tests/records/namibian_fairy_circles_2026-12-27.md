# Namibian Fairy Circles: Why Are the Bare Patches So Regular?

**Test ID:** MP-2026-12-27-01  
**Run type:** Assistant-generated synthesis · **Conditions:** single MP-guided inquiry · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

**Repository:** `memoryprismv1/memoryprism`  
**Main commit:** `32eed418ca1b9a7609eab3157592474cf205b204` (2026-12-26T14:12:40Z)  
**Retrieved:** 2026-12-27T17:50:00Z  
**Fetched-file Git blob provenance:**

| File | Blob SHA |
|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` |
| `skill/memory-prism/references/person-led.md` | `99214d120db75e2623bd070977fc904afdbc7f61` |
| `tests/records/DEVELOPMENT_LOG.md` | `2d672da68b64306fa00a9b16afea06b0c9376c87` |

## Question

Why do some dry grasslands in Namibia contain thousands of remarkably regular, mostly bare circular patches, each surrounded by vegetation?

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | Arid grassland, rainfall regime, soil texture and infiltrability, plant community and spatial scale. |
| Constraints | Water limitation, soil properties, plant survival and the rates at which water moves through the soil. |
| Flow | Rainwater infiltrates and moves through soil; plants draw water from shared and overlapping soil volumes. |
| Accumulation Patterns | Repeated plant growth and dieback may produce a persistent, spatially ordered pattern rather than isolated gaps. |
| Ledger | Water is the limiting resource; plant growth and maintenance draw down local soil moisture. |

## Findings

**[Fact]** Fairy circles are regularly spaced bare patches in arid grassland, commonly surrounded by taller grasses. The Namibian circles are not simply isolated holes: their spacing and persistence across large areas are part of the phenomenon that needs explaining.

**[Leading explanation: vegetation self-organisation]** Neighbouring grasses compete for limited soil water. Plant growth changes local water availability, and water movement through the soil couples neighbouring patches. Under suitable soil and rainfall conditions, these interactions can generate a repeating pattern of vegetated rings and bare centres without a central organism deliberately arranging the circles.

A 2024 spatial and temporal study mapped multiple Namibian sites and followed plots across rainfall seasons. It found the most regular patterns in deep aeolian sands with rapid, relatively homogeneous infiltration. After substantial rainfall following drought, many mature circles began to revegetate; the authors interpret this as evidence that rainfall, soil infiltrability and biomass-water feedbacks help drive the pattern.

**[Competing explanation: termite engineering]** The termite hypothesis proposes that *Psammotermes allocerus* foraging and nest-building remove or suppress grasses within patches, while interactions among colonies help explain spacing. Some studies report associations between termites and young circles and laboratory evidence of root browsing. However, termite presence does not consistently explain the location, persistence or landscape-wide regularity of all circles.

The 2025 review considers vegetation self-organisation the more coherent general explanation at present, but explicitly says that its underground water and nutrient mechanisms still lack direct empirical demonstration. It also identifies weaknesses in the termite explanation and calls for manipulative experiments rather than treating either theory as conclusively established.

## Competing predictions and discriminating evidence

1. **Vegetation self-organisation:** soil-water measurements should show systematic water depletion and redistribution associated with the vegetated matrix and circle edges. Manipulating water availability or infiltration should alter circle dynamics and spacing, even when termite activity is controlled.
2. **Termite engineering:** experimentally changing termite access or colony activity should alter the formation or persistence of bare patches, with vegetation changes spatially tracking termite activity.

The key distinction is between explaining why grass fails inside one patch and explaining why many patches become regularly spaced. The latter requires a mechanism operating across neighbouring patches or colonies.

A strong field design would combine long-term drone mapping with soil-moisture and infiltration measurements, plant survival tracking, termite activity mapping, and replicated manipulations of water availability and termite access. These would need to be run across sites with different soil types; one site cannot establish a universal cause.

## Limits

- The current literature does not establish one universally accepted causal mechanism.
- Rainfall response and soil infiltrability support the vegetation-feedback account, but do not by themselves prove every step of the proposed underground mechanism.
- Termites may contribute locally without being the universal cause of the landscape pattern.
- Literature synthesis only; no new field measurements or experiments were performed.

## Sources

- Cramer, M. D. & Tschinkel, W. R. (2025). “Fairy circle research: Status, controversies and the way forward.” *Perspectives in Plant Ecology, Evolution and Systematics*, 67, 125851. https://doi.org/10.1016/j.ppees.2025.125851
- “Spatio-temporal dynamics of fairy circles in Namibia are driven by rainfall and soil infiltrability” (2024). *Landscape Ecology*. https://doi.org/10.1007/s10980-024-01924-x
- Getzin et al. (2022). “Plant water stress, not termite herbivory, causes Namibia’s fairy circles.” *Perspectives in Plant Ecology, Evolution and Systematics*. https://doi.org/10.1016/j.ppees.2022.125698
- Jürgens et al. (2014). “Herbivory by subterranean termite colonies and the development of fairy circles in SW Namibia.” *Ecological Entomology*. https://doi.org/10.1111/een.12157

## Score sheet

**Run type:** assistant-generated synthesis · **Conditions:** single MP-guided answer · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Addresses both the local bare patch and landscape regularity. |
| IQ2 Mechanism and evidence | 2 | Competing mechanisms and study-specific findings are sourced and scoped. |
| IQ3 Evidence boundaries | 2 | Leading explanation is not presented as settled proof. |
| IQ4 Competing explanations | 2 | Vegetation and termite hypotheses have distinct predictions. |
| IQ5 Next question or action | 2 | Combined field mapping and manipulations could separate the mechanisms. |
| IQ6 Clarity and economy | 1 | The pattern requires explaining both local vegetation failure and landscape-scale spacing; some complexity remains. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Query-specific inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Only relevant concepts included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, Accumulation and Ledger are kept distinct. |
| MPF4 No unsupported mechanism | 2 | No editor, audit or intention is inferred from the pattern. |
| MPF5 Source use | 2 | Current Memory Prism skill and checklist consulted; interpretation follows them. |
| MPF6 Reasoning audit used | 2 | Audit sharpened the distinction between patch-level grass loss and landscape-level regular spacing. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=12/12; scorer=self; blind=no
