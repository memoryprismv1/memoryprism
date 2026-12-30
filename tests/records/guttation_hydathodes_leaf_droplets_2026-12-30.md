# Guttation: Why Leaves Grow Their Own Droplets

**Test ID:** MP-2026-12-30-01  
**Run type:** Assistant-generated synthesis · **Conditions:** single MP-guided inquiry · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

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

## Question

Why do droplets sometimes appear at the tips and edges of leaves overnight, and how can we tell whether they came from inside the plant or condensed out of the air?

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | An intact leaf connected to a watered root system, under humid conditions where leaf water loss is low. |
| Constraints | Leaf anatomy, hydathode location, xylem pressure, soil water availability, humidity and transpiration rate. |
| Flow | Water and dissolved substances move through xylem and can leave through hydathodes. |
| Ledger | Exudation can remove water and solutes; pressure and osmotic balance are involved, while the plant also spends resources maintaining transport and tissue function. |
| P-Memory | Hydathode anatomy is a persistent developmental structure at vein endings; it is not evidence of a separate sensing or control mechanism. |

## Findings

**[Fact]** Guttation is the release of liquid from an intact plant through specialised structures called **hydathodes**, commonly found at leaf tips or margins near the ends of veins. It is often visible overnight or in the early morning, when humidity is high and transpiration is reduced.

The droplets are not simply water vapour that condensed on a cold leaf. They originate within the plant and are usually xylem/apoplastic fluid. Dew, by contrast, forms when atmospheric water vapour condenses on a surface. A useful visible clue is distribution: guttation often appears at repeated leaf tips or margins; dew can occur across exposed surfaces. Neither clue is absolute on its own.

### How the liquid gets out

Hydathodes include a water pore and underlying loosely packed tissue (the epithem), connected to the leaf's vascular system. When water uptake continues while transpiration is weak, positive pressure in the xylem can drive fluid out through these openings.

The familiar explanation invokes **root pressure**: ion accumulation in root xylem lowers water potential, water enters osmotically, and positive pressure develops. But that is not the whole story for every plant. A review of positive xylem pressure distinguishes pressure supplied by fine roots from pressure involving water stored in woody roots and stems. The source and timing are not always easy to separate experimentally. It is safer to say that guttation is associated with positive xylem pressure than to claim every guttation event is powered solely by root pressure.

Hydathodes are also more than passive escape holes. The review literature describes roles in osmotic balance, nutrient retrieval and exclusion of some unwanted compounds from xylem sap. Their open connection to vascular tissue can also provide an entry route for specialised pathogens. The relative importance of these functions varies; they should not be treated as one universal purpose.

### What distinguishes the competing explanations?

- **Guttation:** droplets originate at hydathodes, often at leaf tips or margins; the liquid is plant fluid and may leave mineral or salt residues as it evaporates.
- **Dew:** droplets form by condensation from atmospheric moisture and can occur on many exposed surfaces, not only at vein endings.
- **Mixed conditions:** dew can form on a leaf that is also guttating. Finding droplets alone does not prove which process supplied every drop.

A stronger distinction combines position with fluid origin: droplets sampled directly from a hydathode can be analysed for dissolved solutes, while dew collected from an adjacent non-hydathode surface provides a comparison. A controlled humidity/soil-water comparison could further separate atmospheric condensation from internally driven exudation.

## Limits

- Hydathode structure and function vary among plant groups; not every leaf-edge droplet is guttation.
- Positive xylem pressure is associated with guttation, but the pressure source can differ and is not always directly measured in intact plants.
- Droplet chemistry can be modified by reabsorption in hydathode tissue, evaporation and surface contamination.
- This is a literature synthesis. No plant was instrumented, sampled or experimentally manipulated.

## Sources

- Cerutti, A. et al. (2019). “Mangroves in the Leaves: Anatomy, Physiology, and Immunity of Epithemal Hydathodes.” *Annual Review of Phytopathology*, 57, 91–116. https://doi.org/10.1146/annurev-phyto-082718-100228
- Schenk, H. J., Jansen, S. & Hölttä, T. (2021). “Positive pressure in xylem and its role in hydraulic function.” *New Phytologist*, 230(1), 27–45. https://doi.org/10.1111/nph.17085
- Singh, S. (2020). “Mechanism of Guttation.” In *Guttation: Fundamentals and Applications*, Cambridge University Press, pp. 30–54. https://doi.org/10.1017/9781108487023.005
- Royal Horticultural Society. “How Plants Lose Water and Stay Balanced.” https://www.rhs.org.uk/advice/understanding-plants/how-plants-lose-water

## Score sheet

**Run type:** assistant-generated synthesis · **Conditions:** single MP-guided inquiry · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Separates leaf-produced droplets from atmospheric dew and explains the route out. |
| IQ2 Mechanism and evidence | 2 | Hydathodes and positive xylem pressure are sourced; pressure origins are qualified. |
| IQ3 Evidence boundaries | 2 | Species variation, measurement limits and absence of a new experiment are explicit. |
| IQ4 Competing explanations | 2 | Guttation, dew and mixed conditions have distinct expected distributions and fluid origins. |
| IQ5 Next question or action | 2 | Comparing hydathode fluid with adjacent surface dew would distinguish source. |
| IQ6 Clarity and economy | 1 | Several hydathode functions and pressure sources make the explanation denser than the initial question. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Query-specific inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Only relevant concepts are included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No sensing, editor or audit is inferred from the presence of hydathodes. |
| MPF5 Source use | 2 | Current skill/checklist consulted; framework concepts applied selectively. |
| MPF6 Reasoning audit used | 1 | Audit corrected the too-simple root-pressure-only account; the precise pressure source remains unresolved in some cases. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no
