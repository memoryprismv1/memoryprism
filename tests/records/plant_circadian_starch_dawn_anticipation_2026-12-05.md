# Plant Physiology: How Arabidopsis Times Starch Use to Dawn

**Test ID:** MP-2026-12-05-01  
**Date:** 2026-12-05  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Literature

## Question

How can a plant use stored carbohydrate through the night so that it remains available until dawn, even when the night is unexpectedly longer or shorter than usual?

## Selective Memory Prism inventory

| MP concept | Concrete feature in this inquiry |
|---|---|
| Board | Light/dark schedule, temperature and carbon availability under which the leaf must maintain metabolism |
| Constraints | Photosynthesis requires light; stored starch is finite; night duration is variable |
| Editors | Candidate: circadian and metabolic regulation differentially shape starch mobilisation rates |
| Ledger | Starch reserve, carbon demand for maintenance and growth, and the cost of exhausting reserves before dawn |
| Flow | Carbon fixed during the day and mobilised from starch into soluble sugars during the night |
| Accumulation | Daytime starch accumulation in chloroplasts |
| Memory (P-Memory) | Persistent circadian phase entrained by prior light/dark cycles; this is a biological state, not recollection |

## Mechanism and evidence

### 1. The plant does not simply burn starch at a fixed rate

In Arabidopsis, leaf starch accumulates during the light period and is degraded approximately linearly at night. In the studied carbon-limited conditions, the degradation rate adjusts so that most of the reserve is used close to dawn. The reserve supports metabolism and growth when photosynthetic carbon fixation is unavailable.

Scialdone et al. (2013) tested plants under altered light schedules and starch-metabolism mutations. When darkness began unexpectedly early, starch breakdown slowed; when night duration was extended, the rate adjusted. Their model describes a relationship between the amount of starch available and the expected time remaining until dawn.

This is not evidence that a plant consciously calculates or represents a quotient. “Arithmetic division” is a useful mathematical description of the input-output relationship, while the molecular implementation remains a biochemical mechanism.

### 2. The clock supplies timing, but metabolism also affects the clock

The circadian system provides an internal estimate of biological time, allowing metabolism to anticipate recurring dawn and dusk rather than merely react to light appearing. But the system is not a clock operating independently of resource state. Photosynthesis-derived sugars can feed back on circadian timing, and starch mobilisation is responsive to both reserve availability and expected night length.

This creates a coupled control problem:
- the clock provides a time-to-dawn signal;
- the starch pool represents available reserve;
- metabolic demand consumes carbon;
- regulatory pathways adjust mobilisation so supply lasts across the dark interval.

The exact molecular mechanism integrating starch amount and clock phase is not fully settled. Models include different ways of combining these signals; the observed dynamics do not prove one specific molecular calculator.

### 3. The Board can change during the night

An unexpected early dark period, an extended night, altered irradiance before dusk, and temperature changes are not equivalent disturbances. The plant's response depends on its carbon status and environmental regime. In carbon-limited Arabidopsis, starch degradation can remain paced to the anticipated dawn even after substantial changes in night temperature, while other growth and carbon-demand conditions can alter the relationship.

The same internal timing machinery therefore operates within a changing Board. The clock is not itself the Board; it is a persistent internal state that helps regulate activity under Board conditions.

## Findings

- [Established] Arabidopsis starch degradation is adjusted to night length and starch availability, with reserves commonly approaching exhaustion near dawn in the studied conditions.
- [Established] The circadian clock is involved in anticipating dawn; unexpected changes to the light schedule alter the rate of starch degradation.
- [Reasonable inference] The system's robustness depends on integrating a time estimate with the current resource pool and metabolic demand.
- [Open question] Which molecular signals implement the integration, and how their relative contributions change across genotypes, photoperiods, temperatures and carbon regimes.
- [Caution] Do not generalise this specific Arabidopsis starch-control result to all plants or all environmental conditions.

## Diagnostic next experiment

Compare wild type and selected clock/starch-metabolism mutants under (a) normal nights, (b) early unexpected darkness, (c) extended darkness, and (d) different daytime irradiance. Measure starch, soluble sugars, respiration/growth proxies and circadian phase through time. A model that uses both reserve level and expected dawn should predict rate changes better than a fixed-rate model or a clock-only model. Perturbing sugar signalling separately would help distinguish direct metabolic feedback from clock-only control.

## Sources

1. Scialdone et al. (2013), “Arabidopsis plants perform arithmetic division to prevent starvation at night,” *eLife* 2:e00669. https://doi.org/10.7554/eLife.00669
2. Graf et al. (2010), “Circadian control of carbohydrate availability for growth in Arabidopsis plants at night,” *PNAS*. https://pmc.ncbi.nlm.nih.gov/articles/PMC2889127/
3. “Interactions between circadian clocks and photosynthesis for the temporal and spatial coordination of metabolism” (2015 review). https://pmc.ncbi.nlm.nih.gov/articles/PMC4391236/
4. “The Starch Granule-Associated Protein EARLY STARVATION1 Is Required for the Control of Starch Degradation in Arabidopsis thaliana Leaves” (2016). https://academic.oup.com/plcell/article/28/6/1472/6098349
5. “Rising rates of starch degradation during daytime and trehalose 6-phosphate optimize carbon availability” (2022). https://academic.oup.com/plphys/article/189/4/1976/6569845

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Directly addresses dawn anticipation |
| IQ2 Mechanism and evidence | 2 | Primary experimental paper plus supporting studies |
| IQ3 Evidence boundaries | 2 | Separates measured dynamics from proposed molecular implementation |
| IQ4 Competing explanations | 2 | Distinguishes clock-only, resource-sensing and coupled models |
| IQ5 Next question or action | 2 | Specifies discriminating perturbation experiment |
| IQ6 Clarity and economy | 1 | Dense control-system explanation; some model detail could be clearer |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Selective inventory precedes interpretation |
| MPF2 Proportionate selection | 2 | Uses only concepts that clarify this process |
| MPF3 Concept fidelity | 2 | Ledger, Flow, Accumulation and P-Memory kept distinct |
| MPF4 No unsupported mechanism | 2 | Candidate editors labelled; no anthropomorphic calculation |
| MPF5 Source use | 2 | Framework and concept map consulted; domain sources checked |
| MPF6 Reasoning audit used | 2 | Corrected the tempting claim that plants literally calculate division |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Single assistant-generated literature synthesis; self-scored, same-context and unblinded. No new plant experiment or independent baseline.
