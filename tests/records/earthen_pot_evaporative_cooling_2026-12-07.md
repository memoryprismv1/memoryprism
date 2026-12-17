# Earthen Water Pots: Evaporative Cooling and Its Limits

**Test ID:** MP-2026-12-07-01  
**Date:** 2026-12-07  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Literature

## Question
How does an unglazed earthen pot cool its water, and why does the effect change with humidity, airflow and pot construction?

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| Board | Ambient temperature and humidity, air movement, radiative surroundings, pot geometry and water supply |
| Constraints | Vapour-pressure gradient, wet surface area, capillary permeability and ambient wet-bulb condition |
| Architecture | Fired-clay pore network and wall thickness determine how water reaches the outer surface |
| Flow | Liquid water migrates through pores; vapour leaves the wet surface; heat enters from air and surroundings |
| Ledger | Water is consumed by evaporation; heat is gained from warmer surroundings and removed as latent heat |
| P-Memory | Candidate: persistent pore structure left by clay composition and firing shapes later capillary flow |

## Mechanism and evidence

An unglazed pot cools because some water seeps through its porous wall and evaporates from the outside. Evaporation requires latent heat. That energy is drawn from the wet wall and water-pot system, while warmer surrounding air and radiation continue to supply heat. The water approaches a temperature where incoming heat balances energy removed by evaporation.

The wall provides a route and surface for evaporation; the phase change carries away energy. It is not simply that clay is intrinsically cold.

### Humidity

Rajvanshi and Lele's 1983 earthen-pot study measured pot and water temperatures, ambient humidity and wind, and water loss. It reported approximately 30% porosity for its pots and found evaporation highest when relative humidity was lowest. Its fitted temperature relation was specific to the tested geometry and porosity. The paper's abstract says cooling was “only humidity controlled”, but its mass-transfer treatment includes a transfer coefficient; that statement should not be stretched into a universal claim that airflow and construction never matter.

A controlled-humidity study of a small porous clay vessel found the cooling effect increased from 4.7°C at 60% relative humidity to 8.3°C at 15%, at 23°C ambient temperature. In a prototype cool-chamber test in Kolkata at 34.5–35°C, the cooling effect peaked around 7°C in mid-afternoon and later declined to 4.5°C. These are measurements for that vessel and chamber, not a guarantee for every household matka.

### Airflow and construction

Air movement can remove humid air near the wet surface and increase evaporation, but it also increases convective heat transfer from warm air to the cooler pot. The net result depends on conditions and design. Rehman et al. (2020) built an experimentally validated heat-and-mass-transfer model for pot-in-pot and pot-in-dish coolers, fitting 17 field trials within 4% and 6% respectively. Their work confirms that geometry and service environment belong in the model; the abstract alone does not establish a universal direction or magnitude for wind's net effect.

Clay mixture and firing determine pore structure, which affects water seepage and the wet area available for evaporation. Dissolved salts may be left behind as water evaporates; outward seepage can also leach deposits. Whether a particular pot clogs or clears depends on pore structure and water chemistry, not on an assumed self-cleaning mechanism.

## Findings

- **[Established]** Evaporation from the wetted exterior removes latent heat and cools the pot-water system.
- **[Established]** Lower relative humidity generally increases the evaporation driving force; controlled tests show greater cooling at lower RH.
- **[Established]** Pot geometry and environmental heat/mass transfer affect performance; the published cooler model was validated against 17 field trials.
- **[Reasonable inference]** Pore architecture and firing history shape water supply to the evaporating surface and the tendency for deposits to obstruct it.
- **[Open question]** For a particular household pot, the relative contributions of humidity, airflow, pore structure, wall thickness, water chemistry and radiation require measurements.

## Diagnostic measurement
For one pot, log ambient dry-bulb temperature, relative humidity, wind speed, water temperature, outer-wall temperature and pot mass at regular intervals. Compare shaded and sun-exposed placements, and still versus ventilated air while keeping water level and starting temperature controlled. Mass loss estimates evaporation; temperature differences show net cooling. Wet-bulb temperature is a useful environmental reference.

## Observable decision trail
1. Initial simplification: treat the effect as evaporation cooling the water.
2. Primary-study check: the 1983 paper's humidity-focused abstract should not be read as proof that every other transfer variable is irrelevant.
3. Cross-check: the 2020 validated model treats heat and mass transport and multiple cooler geometries; its abstract supports design dependence but not a universal wind-effect claim.
4. Scope correction: numerical cooling results belong to particular vessels and climates, not every household pot.
5. Material correction: salt deposition is not automatically self-clearing; leaching depends on the actual water and ceramic.

This is an ordered summary of observable research decisions, not a verbatim internal-reasoning transcript.

## Sources
1. Rajvanshi, A.K. & Lele, R.W. (1983), *Analysis of an Earthen Pot Water Cooler*. Nimbkar Agricultural Research Institute / IIT Bombay. https://nariphaltan.org/matka.pdf
2. Rehman, D., McGarrigle, E., Glicksman, L. & Verploegen, E. (2020), “A heat and mass transport model of clay pot evaporative coolers for vegetable storage,” *International Journal of Heat and Mass Transfer* 162, 120270. https://doi.org/10.1016/j.ijheatmasstransfer.2020.120270
3. Mittal, A., Kataria, T., Das, G.K. & Chatterjee, S.G. (2006), “Evaporative Cooling of Water in a Small Vessel Under Varying Ambient Humidity,” *International Journal of Green Energy* 3(4):347–368. https://doi.org/10.1080/01971520600704654

## Repository provenance
- Retrieved: 2026-12-07T09:19:00Z
- Main commit: `0e9319d20a25612158cf67dc303d5198823b9661`
- Protocol: `tests/daily/README.md` blob `04d295a20c67ff0774d89711c07a475616bf503e`; `tests/daily/SCORING.md` blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`
- Framework: `skill/memory-prism/SKILL.md` blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; checklist blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`
- Prior records consulted: 6 Dec normal blob `e1a0f3308449f0f2177ad6a5297f7a03f9edcc15`; software blob `2adf349dfc703df9a47bc39307b58115c62333de`

## Score sheet
**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains mechanism and condition dependence |
| IQ2 Mechanism and evidence | 2 | Separates humidity, airflow, heat transfer and pore structure |
| IQ3 Evidence boundaries | 2 | Study-specific values and inference labelled |
| IQ4 Competing explanations | 2 | Airflow's mass-transfer benefit and convective heating both retained |
| IQ5 Next question or action | 2 | Gives a controlled measurement plan |
| IQ6 Clarity and economy | 1 | Multiple cooler geometries add density |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete pre-interpretation mapping |
| MPF2 Proportionate selection | 2 | Only relevant concepts included |
| MPF3 Concept fidelity | 2 | Flow, Ledger and constraints distinct |
| MPF4 No unsupported mechanism | 2 | No unsupported active Editor or Translator asserted |
| MPF5 Source use | 2 | Checklist and skill consulted; primary sources checked |
| MPF6 Reasoning audit used | 2 | Corrected humidity-only simplification and universal airflow assumption |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Single assistant-generated literature synthesis; self-scored, same-context and unblinded. No new pot experiment; results are design- and climate-specific.

SCORES: IQ=11/12; MPF=12/12; scorer=self; blind=no
