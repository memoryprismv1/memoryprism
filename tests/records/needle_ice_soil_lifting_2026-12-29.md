# Needle Ice: When the Ground Grows Its Own Ice Spikes

**Test ID:** MP-2026-12-29-01  
**Run type:** Assistant-generated synthesis · **Conditions:** single MP-guided inquiry · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

**Repository:** memoryprismv1/memoryprism  
**Main commit:** fb7d0dfd90b0093b0da0a933eebe630c0feb9b56 (2026-12-28T16:42:34Z)  
**Retrieved:** 2026-12-29T16:47:00Z  
**Fetched-file provenance (Git blob SHA · SHA-256):**

| File | Blob SHA | SHA-256 |
|---|---|---|
| tests/daily/README.md | 04d295a20c67ff0774d89711c07a475616bf503e | bb46b8d9b72f7851bc60e8b3ad366bb66b570728e5f97779a3e806d9d465f40d |
| tests/daily/SCORING.md | 0b4f359fdeefdcdc55d55b94a94e8c8d801280a3 | ce6c8637889c94cccd9947cc39b11e6cfe318475a37f078e610e3ab11d0c3e46 |
| skill/memory-prism/SKILL.md | 23ce6795cee602ec2037cdd431ddf81fc8ae5480 | 393f68d8c45cf1f4296e2922225d505ee4ca6ca10c837610c1dc79d813160ff3 |
| skill/memory-prism/references/checklist.md | 1be28163166ea70104122ab2f3b6ebc73a92f98e | 7b2b5dd4c760c32f773a8636fbe43208e2970618e96edd8d8b5fd605692345d5 |
| tests/records/DEVELOPMENT_LOG.md | 18f16b8dcdde6f558707de8bfaf465cb09d43510 | 34cdcbe0bc26a213dd3e580f0969676d6b803809c5919a2f908b264b762675ea |

## Question

How do thin columns of ice grow upward out of soil, sometimes lifting grains and small stones with them—and how can that process move soil downhill?

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | A shallow soil layer exposed to night-sky cooling, with still-unfrozen water beneath the surface. |
| Constraints | Temperature gradient, pore-size distribution, soil moisture, hydraulic connectivity and the rate of surface heat loss. |
| Flow | Liquid water migrates toward the freezing interface; heat moves outward; sediment is lifted and later falls or slides as ice melts. |
| P-Memory | Repeated freeze–thaw cycles can leave a changed surface arrangement, including redistributed grains and small sorted patterns. |
| Ledger | Ice growth requires a continuing water supply and suitable heat-loss rate; drying or rapid freezing can interrupt it. |

## Findings

**[Fact]** Needle ice is a form of near-surface ice segregation. It is not simply water expanding in place as it freezes. Water from still-unfrozen soil moves toward a freezing interface at or just below the surface, freezes there, and adds to growing ice columns. The upward growth can lift soil particles, pebbles and surface debris.

The process needs a particular combination of conditions. The surface must cool enough to freeze while water remains mobile below it. Soil texture matters: coarse grains can interrupt water supply to the freezing interface, while very fine soils can restrict upward movement. Moist, silty and organic-rich soils are often favourable, but no single texture or temperature threshold explains every field occurrence.

The important balance is between water supply and heat loss. Branson, Lawler and Glen's laboratory experiments found that needle-ice growth and sediment incorporation depend on coupled moisture and temperature conditions. When water supply is restricted or surface heat loss is too rapid, the freezing front can descend into the soil and sediment becomes incorporated differently rather than being lifted in clear, continuous needles.

**[Fact]** When the ice melts, the lifted material is no longer supported. Grains can topple, slide or settle into a new position. On sloping ground, repeated lifting and thawing can produce net downslope movement: needle-ice creep. This is a repeated-cycle effect, not a claim that each individual ice column pushes soil downhill by itself.

A field experiment by Ballantyne found that repeated shallow-freezing cycles could create miniature sorted patterns: ice lifted coarse debris, and thawing shifted clasts toward the margins. A separate field study at Stelvio Pass used photogrammetry to examine needle-ice growth, frost heave and creep, and reported that the relation between heave and creep depended on clast movement during thaw rather than being automatic.

## What separates the mechanisms?

- **Water-supply limitation:** as the surface layer dries or pore connectivity becomes inadequate, needle growth should weaken even if freezing conditions remain suitable.
- **Heat-loss limitation:** if cooling is too rapid relative to water migration, pore water may freeze in place or the freezing front may move downward instead of sustaining upward ice segregation.
- **Slope-driven transport:** on a slope, repeated lift-and-thaw cycles should produce directional clast displacement; on level ground, lifting can occur without the same net downslope movement.

These mechanisms can be separated by independently varying soil moisture, texture, cooling rate and surface slope, then measuring needle growth, particle lift and final particle displacement.

## Limits

- Needle ice is one expression of frost action, not a universal explanation for all frost heave or ice-lens growth.
- Laboratory conditions isolate mechanisms but do not reproduce every field combination of radiation, wind, vegetation, snow cover and soil structure.
- The cited field and laboratory studies were reviewed; no new experiment or independent replication was performed here.

## Sources

- Branson, J., Lawler, D. M. & Glen, J. W. (1996). “Sediment Inclusion Events During Needle Ice Growth: A Laboratory Investigation of the Role of Soil Moisture and Temperature Fluctuations.” *Water Resources Research*, 32(2), 459–466. https://doi.org/10.1029/95WR03400
- Ponti, S., Cannone, N. & Guglielmin, M. (2018). “Needle ice formation, induced frost heave, and frost creep: A case study through photogrammetry at Stelvio Pass (Italian Central Alps).” *Catena*, 164, 62–70. https://doi.org/10.1016/j.catena.2018.01.009
- Ballantyne, C. K. (1996). “Formation of miniature sorted patterns by shallow ground freezing: A field experiment.” *Permafrost and Periglacial Processes*, 7(4), 409–424. https://doi.org/10.1002/(SICI)1099-1530(199610)7:4%3C409::AID-PPP230%3E3.3.CO;2-V

## Score sheet

**Run type:** assistant-generated synthesis · **Conditions:** single MP-guided inquiry · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains ice-column growth and the route to soil movement. |
| IQ2 Mechanism and evidence | 2 | Ice segregation, coupled heat/water flux and thaw transport are tied to laboratory and field sources. |
| IQ3 Evidence boundaries | 2 | Needle ice is distinguished from other frost-heave mechanisms; no new experiment claimed. |
| IQ4 Competing explanations | 2 | Water limitation, excessive cooling and slope-dependent transport have distinct predictions. |
| IQ5 Next question or action | 2 | A controlled moisture/texture/cooling/slope comparison would distinguish them. |
| IQ6 Clarity and economy | 1 | Several related frost processes require careful separation. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Query-specific inventory precedes interpretation. |
| MPF2 Proportionate selection | 2 | Only concepts that clarify growth, movement and persistence are included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No sensing, editor, audit or intention is inferred. |
| MPF5 Source use | 2 | Current skill/checklist consulted; claims tied to domain sources. |
| MPF6 Reasoning audit used | 1 | Audit sharpened the boundary between needle ice, general frost heave and slope-dependent creep; no independent mechanism test was available. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no
