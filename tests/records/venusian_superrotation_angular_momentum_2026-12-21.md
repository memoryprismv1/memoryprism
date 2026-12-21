# Venusian Superrotation: How the Atmosphere Outruns the Planet

**Test ID:** MP-2026-12-21-01  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Published spacecraft observations and literature synthesis; no new atmospheric measurements or model run

## Question

Why does Venus's atmosphere rotate far faster than the solid planet beneath it, and what keeps that circulation going?

## Pre-research structural snapshot — fixed before external research

**Date:** 2026-12-21

- **Unit:** the global atmosphere, with attention to the cloud layer where the strongest superrotation is observed.
- **Entities and relationships:** the rotating planet, atmospheric layers, zonal winds, meridional circulation, waves, turbulence and solar heating. These processes redistribute angular momentum vertically and between latitudes.
- **Provisional model:** the atmosphere's rapid east-west circulation cannot be explained by local winds alone. It requires angular momentum to be transported and redistributed through the atmosphere; the maintenance mechanism must balance processes that would otherwise weaken the fast equatorial flow.
- **Competing hypotheses:**
  1. **Mean-circulation route:** a large-scale circulation transports angular momentum toward the equator and upper atmosphere.
  2. **Wave/tide route:** thermal tides and other atmospheric waves transport angular momentum and help sustain the fast cloud-top winds.
  3. **Coupled route:** mean circulation, waves and turbulence act together, with different contributions at different latitudes and heights.
- **Discriminating observations:** measure wind and temperature structures across altitude and latitude; identify where waves carry angular momentum; compare observed circulation with the distribution expected from mean circulation alone.
- **Unknowns:** the relative contribution of each mechanism, how the balance changes over time, and how far cloud-top observations constrain the deeper atmosphere.

### Selective MP inventory

| MP concept | Concrete feature in this question |
|---|---|
| Board | A slowly rotating solid planet beneath a deep, strongly heated atmosphere, with altitude- and latitude-dependent conditions |
| Constraints | Angular-momentum conservation, atmospheric stratification, radiative heating and the available circulation pathways |
| Flow | Atmospheric transport of angular momentum between latitudes and altitudes |
| P-Memory | The evolving wind and temperature structure inherited from earlier circulation and wave activity |
| Ledger | Energy supplied by solar heating and the work required to maintain atmospheric motion against dissipative processes |

## Post-research update — what changed

The initial snapshot correctly treated the problem as angular-momentum redistribution rather than simply a fast wind. Research sharpened the balance: a thermally driven meridional circulation tends to homogenise angular momentum around the planet's rotation axis, while waves and turbulence redistribute it in ways that can counteract that tendency. The mechanisms are not competing single-cause explanations; they act together and can oppose one another in different regions.

The pre-research model also treated the atmosphere too globally. The evidence is strongest for the cloud layer, where Akatsuki observations have been used to examine the maintenance of the fastest winds. It would be an overreach to claim that the same diagnosed balance fully explains every atmospheric level.

## Mechanisms and evidence

### 1. The scale of the mismatch

Venus's atmosphere rotates around 60 times faster than the solid surface. This is atmospheric superrotation: the atmosphere's zonal circulation outruns the planet's underlying rotation. The contrast is not a small local jet but a large-scale circulation problem. <Cite refs={["turn862669view0"]}/>

### 2. Mean circulation alone does not maintain the observed state

The Akatsuki-based analysis by Horinouchi and colleagues found that a thermally induced circulation in latitude and height acts to homogenise angular momentum around the rotational axis. Left as the only relevant transport process, that tendency would not maintain the observed concentration of rapid motion near the cloud-top equator.

Atmospheric waves and turbulence counteract this tendency. Thermal tides transport angular momentum in a way that helps maintain the low-latitude rotation peak near cloud top. Other planetary-scale waves and large-scale turbulence can act in the opposite direction. The paper also proposes that hydrodynamic instabilities adjust the angular-momentum distribution at mid-latitudes. <Cite refs={["turn862669view0"]}/>

This is a spatially differentiated balance, not a single conveyor belt carrying momentum in one direction everywhere.

### 3. The mechanism is variable, not a fixed steady-state machine

A 2026 data-assimilation study reports pronounced long-term variability and north–south asymmetry in Venusian superrotation. Its reconstructed circulation identifies regime-dependent changes in thermal tides and mean meridional circulation. The assimilation influence persists through observational gaps for up to about a month before decaying. This is a model-based reconstruction constrained by intermittent cloud-top wind observations, not a direct continuous measurement of the full atmosphere. <Cite refs={["turn650490search1"]}/>

A separate December 2026 study combines roughly 18 years of cloud-tracked winds with radio-occultation temperature retrievals and reports that periods associated with a low-albedo state coincide with higher cloud-top zonal wind speeds and stronger upper-cloud thermal tides. The reported association does not by itself establish that solar activity or albedo changes cause the stronger winds. <Cite refs={["turn650490search9"]}/>

### 4. What remains unsettled

The evidence supports a coupled wave–circulation account, but it does not close the problem. The magnitude and direction of angular-momentum transport vary by altitude, latitude and time. Different waves can oppose one another, and intermittent observations leave gaps in the three-dimensional picture. The relative contribution of the mechanisms remains an active research question rather than a settled universal partition.

## Findings

1. Venus's atmosphere rotates about 60 times faster than its solid surface; the phenomenon is global atmospheric superrotation, not simply a local wind maximum.
2. The central accounting quantity is angular momentum. The question is how it is transported and redistributed through the atmosphere.
3. Thermally driven meridional circulation tends to homogenise angular momentum, while atmospheric waves and turbulence counteract or modify that tendency.
4. Thermal tides help maintain the rapid low-latitude cloud-top winds; other waves and turbulence can act in the opposite direction.
5. The balance varies with altitude, latitude and time. Recent reconstructions expose long-term variability rather than a single fixed circulation pattern.
6. The important correction to the starting model is that the mechanisms are coupled and spatially opposed in places; no one process explains the whole atmosphere.

## Diagnostic next step

Use simultaneous wind and temperature observations across several altitudes and latitudes to estimate the angular-momentum flux carried by thermal tides, planetary-scale waves and mean circulation during contrasting superrotation regimes. The key test is whether the measured transport terms account for changes in the cloud-top equatorial wind, or whether a substantial residual remains.

This is a proposed observational/model-analysis programme, not an analysis conducted here.

## Limits

The principal mechanism paper uses Akatsuki observations focused on the cloud layer. The 2026 long-term reconstructions use data assimilation and intermittent observations; their three-dimensional fields are model-constrained rather than directly observed everywhere. The cited studies support a coupled mechanism but do not establish a final quantitative allocation of causal contributions. No new atmospheric measurements or numerical simulations were performed for this test.

## Sources

- Horinouchi, T. et al. (2020). “How waves and turbulence maintain the super-rotation of Venus' atmosphere.” *Science*, 368(6489), 405–409. https://doi.org/10.1126/science.aaz4439
- “Reconstructing a long-term atmospheric circulation of Venus from sparse observations.” *npj Space Exploration* (2026), published 23 October 2026. https://doi.org/10.1038/s44453-026-00061-w
- Chen, R. et al. (2026). “Decadal Variation of Venusian Middle Atmospheric Structure and Circulation.” *The Astrophysical Journal*, published 16 December 2026. https://doi.org/10.3847/1538-4357/aec25e

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains the atmosphere–surface rotation mismatch and what maintains it. |
| IQ2 Mechanism and evidence | 2 | Uses spacecraft-based analysis and recent reconstruction studies; scope is restricted to the observed cloud layer where appropriate. |
| IQ3 Evidence boundaries | 2 | Separates measured cloud-top winds, model-constrained reconstructions and unresolved causal allocation. |
| IQ4 Competing explanations | 2 | Mean circulation, wave/tide transport and their coupled balance are compared rather than forced into one cause. |
| IQ5 Next question or action | 2 | Specifies the altitude/latitude-resolved angular-momentum fluxes needed to test the balance. |
| IQ6 Clarity and economy | 1 | The distinction between angular-momentum transport terms requires technical vocabulary and some explanatory overhead. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete planetary, atmospheric and transport features precede interpretation. |
| MPF2 Proportionate selection | 2 | Only concepts that materially clarify the circulation problem are included. |
| MPF3 Concept fidelity | 2 | Angular-momentum transport (Flow), its resulting spatial concentration (Accumulation), inherited circulation structure (P-Memory) and the energy ledger are kept distinct; angular momentum is not mistaken for energy. |
| MPF4 No unsupported mechanism | 2 | No ungrounded editor, audit or translator is introduced. |
| MPF5 Source use | 2 | Checklist and concept distinctions are applied selectively; domain claims are sourced. |
| MPF6 Reasoning audit used | 1 | The audit led to a visible correction: the initial global model was narrowed to altitude- and latitude-dependent mechanisms; no independent audit was run. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No demonstrated difference; only one condition was run.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no

## Repository provenance and pre-research audit trail

- Repository: `memoryprismv1/memoryprism`
- Main commit inspected before work: `3dedd3b584a7e944fc2b1efa37e55787878e4e28` (2026-12-20T09:59:43Z).
- Protocol and history cache retrieved on 2026-12-21; exact retrieval time not independently exposed by the connector.
- Pre-research structural snapshot was fixed in the chat before external domain research began.
- External research began only after the snapshot. The post-research section records corrections rather than rewriting it.

| Cached file at main commit | Git blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | not independently verified |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | not independently verified |
| `tests/records/DEVELOPMENT_LOG.md` | `a3161b9d55b1eba5d9a7814f26dfa1aae590a909` | not independently verified |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | not independently verified |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | not independently verified |
| `skill/memory-prism/references/concepts.md` | `707a93e2c593ae29ccccd0102a60fa0752af2b37` | not independently verified |

Git blob SHAs identify the exact cached repository objects. SHA-256 values are marked unavailable rather than guessed. The full development index was reviewed for subject-family overlap before topic selection. No Venus model run or new atmospheric observation was performed.
