# Ice Spikes: Why a Freezing Ice Cube Sometimes Grows a Hollow Needle

**Test ID:** MP-2026-12-10-01  
**Date:** 2026-12-10  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Literature

## Question

Why does an ordinary ice cube sometimes grow a narrow spike out of its surface while freezing?

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| Board | A partly frozen volume of water, its container, freezer-air temperature and movement, and the water–ice–air interfaces |
| Constraints | Water expands by roughly 9% on freezing; the ice shell and remaining opening constrain where liquid can move |
| Editors | Crystal orientation, surface wetting and the freezing rate affect whether an opening remains available for extrusion or gets flooded/closed |
| P-Memory | The developing ice shell and tube preserve the geometry of the earlier freezing front |
| Flow | Expanding ice displaces still-liquid water through a small surface opening; water moves up the tube and freezes at its rim |
| Accumulation | Ice builds around the rim, extending the hollow tube; dissolved impurities can concentrate near the growing tip |
| Ledger | Latent heat must be removed continuously for the rim to freeze; air movement can increase evaporative cooling and change the local heat balance |

## Mechanism and evidence

An ice spike is not a crystal simply growing upward from the bottom. It is a **hollow ice tube** produced by water being pushed through a small opening in the partly frozen surface.

Freezing commonly begins around the sides of the water volume. Ice advances inward and expands. Eventually, much of the top surface is covered but a small opening remains. Water beneath the ice is displaced by the expansion and is forced up through that opening. If the water freezes around the opening's rim, a short tube begins to form. Continued displacement pushes water up through the tube; freezing at its exposed rim lengthens it. Growth stops when the tube freezes shut, the opening floods or closes, or the remaining liquid is exhausted.

The process needs a fairly delicate balance. The opening must stay open enough for water to escape, while the rim must freeze at a rate that extends the tube rather than sealing it immediately. Knight's study describes spike formation as a near steady-state freezing-and-extrusion process. Partial wetting of water on ice helps prevent the emerging water from simply flooding across the surface.

### Conditions that change the probability

Libbrecht and Lui experimentally varied air temperature, air movement, dissolved solids and container properties. In their setup, spikes were most likely near an air temperature of about −7 °C, with pure water and moving air. Even small amounts of dissolved solids substantially reduced the probability. Under their favourable conditions, roughly half the cubes in an ordinary tray formed spikes.

Those are results for the studied setup, not universal freezer settings. Container geometry and material also matter. Air movement promotes evaporative cooling, changing the heat removed from the exposed surface. Impurities can be carried toward the growing tip and inhibit continued growth.

Knight's follow-up work adds an important detail: crystal orientation and the surface contact angle affect whether the growing opening remains a tube or becomes flooded. The initial crystal arrangement is partly chance-dependent, helping explain why adjacent cubes in the same tray can behave differently.

### Keep two freezing outcomes separate

The 2025 study by Demmenie and colleagues examined damage in partially filled glass vials. It found that when a concave meniscus freezes and closes off an escape route, a pocket of liquid can become trapped inside the ice. When that pocket subsequently freezes, expansion can generate pressure sufficient to fracture the ice and the glass. This is related to the same interface and extrusion problem, but it is not the same outcome as a stable, growing ice spike.

In their experiments at −30 °C, ice spikes were unlikely; they observed one in more than 120 experiments. Hydrophobic treatment changed the meniscus shape and reduced liquid-pocket formation. These results should not be turned into a claim that hydrophobic surfaces always promote or always prevent spikes: the study concerned a different geometry and a different freezing regime.

## Competing outcomes

| Outcome | What must happen |
|---|---|
| A hollow spike grows | A small opening remains; water is extruded; the rim freezes at a rate that extends the tube |
| Water floods over the surface | The opening/rim geometry or wetting conditions allow the expelled water to spread rather than remain confined to a tube |
| A short lump or protuberance forms | Extrusion begins but the conditions do not sustain a narrow, steady tube |
| A trapped liquid pocket fractures ice or container | The escape route closes before the remaining liquid freezes; expansion is then confined |

## Finding

The spike is a temporary outlet created by the geometry and timing of partial freezing. Expansion supplies the displacement; the remaining opening supplies the route; and freezing at the rim builds the tube. Whether the spike appears depends on the competition between extrusion, rim freezing, wetting, crystal orientation and heat removal. Small differences between neighbouring cubes can therefore produce different outcomes.

## Diagnostic next step

A simple controlled comparison would freeze equal-volume samples using distilled and tap water, with freezer-air movement either present or absent. Keep tray material and position fixed, repeat the trials, and record spike frequency, length and whether the surface instead floods or forms a lump. This would test the impurity and airflow effects without assuming that a single cube is representative.

No new freezing experiment was run for this record.

## Observable decision trail

1. Rejected the idea that the spike is merely an upward-growing solid crystal.
2. Identified the hollow tube and the displaced liquid moving through it.
3. Separated the source of movement (freezing expansion) from the condition that sustains the tube (rim freezing and non-flooding wetting geometry).
4. Added measured effects of temperature, air movement, dissolved solids and container properties.
5. Kept spike formation distinct from pressure damage caused by a trapped liquid pocket.

This is an ordered summary of research decisions, not a verbatim internal-reasoning transcript.

## Sources

1. Libbrecht, K.G. and Lui, K. (2004), “An investigation of laboratory-grown ice spikes,” *Journal of Glaciology* 50(170), 371–374. [Cambridge University Press](https://doi.org/10.3189/172756504781830015).
2. Knight, C.A. (2005), “An exploratory study of ice-cube spikes,” *Journal of Glaciology* 51(173), 191–197. [Cambridge University Press](https://www.cambridge.org/core/journals/journal-of-glaciology/article/an-exploratory-study-of-icecube-spikes/6957EF076AEE1C37F74F864F8287343F).
3. Demmenie, M. et al. (2025), “Damage due to ice crystallization,” *Scientific Reports* 15, 2179. [Nature / Scientific Reports](https://www.nature.com/articles/s41598-025-86117-5).

## Repository provenance

- Source repository: `memoryprismv1/memoryprism`.
- Current `main` commit checked: `7631e7cf26b06ff8c339e67be7990bdf8b7453cf`.
- Retrieval timestamp: 2026-12-10T08:46:00Z (UTC; recorded during this preparation).
- Cached protocol/framework Git blob SHAs:
  - `tests/daily/README.md`: `04d295a20c67ff0774d89711c07a475616bf503e`
  - `tests/daily/SCORING.md`: `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`
  - `skill/memory-prism/SKILL.md`: `23ce6795cee602ec2037cdd431ddf81fc8ae5480`
  - `skill/memory-prism/references/checklist.md`: `1be28163166ea70104122ab2f3b6ebc73a92f98e`
- SHA-256 of those cached source files was not computed in this run; their Git blob SHAs above identify the exact retrieved contents.

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains the specific ice-cube spike |
| IQ2 Mechanism and evidence | 2 | Uses two ice-spike studies and separates a related fracture study |
| IQ3 Evidence boundaries | 2 | Experimental conditions and transfer limits are stated |
| IQ4 Competing explanations | 2 | Spike, flooding, lump and trapped-pocket fracture outcomes distinguished |
| IQ5 Next question or action | 2 | Controlled comparison tests impurity and airflow effects |
| IQ6 Clarity and economy | 2 | Mechanism is explained without requiring crystallography knowledge |
| **IQ total** | **12/12** | |

| Dim | MP-guided | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Concrete inventory precedes interpretation |
| MPF2 Proportionate selection | 2 | Concepts map onto the actual freezing process |
| MPF3 Concept fidelity | 2 | Constraints, Editors, P-Memory, Flow, Accumulation and Ledger are distinct |
| MPF4 No unsupported mechanism | 2 | No unsupported audit or translator asserted |
| MPF5 Source use | 2 | Checklist consulted; cited studies opened and checked |
| MPF6 Reasoning audit used | 2 | Corrected the solid-crystal shortcut and separated fracture from spike formation |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Assistant-generated literature synthesis; self-scored, same-context and unblinded. No new freezing experiment; reported probabilities are specific to the cited experimental arrangements.