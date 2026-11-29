# Shape Memory in Nitinol: Reversible Crystal Transformation — 2026-11-29

**Test ID:** MP-2026-11-29-01  
**Run type:** Assistant-generated synthesis  
**Conditions:** single MP-guided condition; no baseline comparison  
**Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature and regulatory-document review; no material experiment  
**Question:** How can a metal wire be bent out of shape and then return to its original form when heated, even though nothing is pushing or pulling it back?

## Selective pre-interpretation inventory

| MP concept | What I identify in this query |
|---|---|
| Architecture | The alloy's crystal structure and the arrangement of microscopic martensite variants. |
| Constraints | Alloy composition, temperature, applied stress and transformation temperatures. |
| Board | Thermal and mechanical conditions under which the material is deformed and heated. |
| Ledger | Heat input and mechanical work; the transformation has an energy cost and depends on the thermal path. |
| Flow Under Constraint | Heat and mechanical stress move through the material and influence phase transformation. |
| Stability | Shape recovery depends on which crystal phase and deformation regime the material occupies. |

## Mechanism and evidence

The best-studied example is Nitinol, a nickel–titanium shape-memory alloy. Its shape recovery is not ordinary elastic spring-back and does not require an external object to pull the wire straight. It is driven by a reversible crystallographic phase transformation. [1]

In the one-way shape-memory effect, the high-temperature austenite shape is established by processing and heat treatment. Cooling transforms the alloy into martensite. Martensite can form as multiple twinned variants. Under a suitable mechanical load, twin boundaries move and the variants reorient (detwinning), allowing substantial shape change without the ordinary permanent-slip mechanism that would leave a conventional metal bent. Heating through the transformation range reverses the transformation toward austenite and recovers the trained shape. [1][2]

The mechanism is often simplified as two phases:
- **Martensite:** low-temperature phase; variant reorientation accommodates deformation.
- **Austenite:** high-temperature parent phase; transformation back to this phase restores the trained geometry.

The simplified two-phase description is useful but not universal. Nitinol can exhibit an intermediate R-phase depending on composition and processing. The phase path and transformation temperatures vary with the alloy and its manufacturing history. [1]

Three behaviours should not be conflated:

| Behaviour | Driving mechanism |
|---|---|
| One-way shape memory | Heating restores the trained high-temperature shape after low-temperature deformation. |
| Two-way shape memory | Special training allows different shapes on heating and cooling. |
| Superelasticity | At a suitable temperature, applied stress induces martensite; unloading reverses the transformation without requiring heating. |

Two-way behaviour requires additional training and is generally less widely used; the 2026 review reports lower recovery strain than one-way behaviour for comparable alloy conditions. Superelasticity is a distinct stress-driven operating regime, not simply another name for heat-driven shape recovery. [1]

## Manufacturing and component-level evidence

The trained shape and transformation range are not automatic properties of any nickel–titanium wire. Composition, thermomechanical processing and heat-treatment history influence transformation temperatures and mechanical response.

The FDA's 2021 guidance for medical devices containing Nitinol emphasises its thermomechanical behaviour and sensitivity to processing. It recommends reporting transformation temperatures for the final finished device form, including relevant manufacturing and sterilisation steps, because small process variations can affect transformation temperatures. Where pseudoelasticity is used, the guidance discusses austenite-finish or R-phase-finish temperature or body-temperature mechanical testing; where shape-memory properties are used, it identifies the relevant austenite- and martensite-transformation temperatures. [2]

The 2026 review likewise describes the martensite, austenite and possible R-phase, and distinguishes the thermally driven shape-memory effect from stress-induced superelasticity. It also notes that repeated thermal cycling can accumulate dislocations and shift transformation behaviour. [1]

## Findings

The apparent memory is encoded in the alloy's trained microstructure and its reversible phase transformation. Heating supplies energy that drives the transformation; it is not an external hand pulling the wire straight. The recovered geometry depends on processing history, composition, temperature range and mechanical loading.

A key qualification is that the material does not necessarily return to its original shape after arbitrary bending. The recoverable deformation range is finite; ordinary plastic deformation or damage can prevent full recovery. The transformation diagram is a starting model, not a guarantee of identical behaviour across all Nitinol components.

## Limits and unresolved questions

- This is a literature and regulatory-document synthesis, not a laboratory test.
- The simplified martensite–austenite cycle does not capture every intermediate-phase or processing-dependent path.
- No particular commercial wire or medical-device component was measured.
- The effect of cyclic fatigue and permanent plastic deformation was not experimentally assessed in this run.

A useful next experiment would compare finished components from different heat-treatment batches: measure transformation temperatures, apply a controlled deformation within and beyond the recoverable range, then quantify recovered strain over repeated cycles. This would distinguish transformation-temperature shifts from loss of recoverable mechanical capacity.

## Sources

1. Gholizadeh and Sivarasu, “Nitinol shape memory alloy (NiTi SMA): Materials and applications in medical devices,” *Journal of Applied Biomaterials & Functional Materials* (first published online 8 June 2026): https://doi.org/10.1177/22808000261453192
2. U.S. Food and Drug Administration, “Technical Considerations for Non-Clinical Assessment of Medical Devices Containing Nitinol,” final guidance, July 2021: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/technical-considerations-non-clinical-assessment-medical-devices-containing-nitinol

## Score sheet

**Run type:** assistant-generated synthesis **Conditions:** single MP-guided condition **Context:** same-context **Scorer:** self **Blind:** no **Execution:** literature

| Dim | MP-guided | Note (failure mode for any 0/1) |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains how shape recovery occurs without an external pulling force. |
| IQ2 Mechanism and evidence | 2 | Distinguishes variant reorientation, phase transformation, two-way memory and superelasticity; uses review and FDA guidance. |
| IQ3 Evidence boundaries | 2 | Distinguishes established mechanism from processing-dependent behaviour; no experiment claimed. |
| IQ4 Competing explanations | 1 | Distinguishes elastic spring-back and phase transformation, but does not develop separate diagnostic predictions for all possible deformation regimes. |
| IQ5 Next question or action | 1 | Proposes a specific component-level experiment but does not conduct it. |
| IQ6 Clarity and economy | 2 | Uses a concrete material example and separates three behaviours. |
| **IQ total** | **10/12** | |

| MPF dimension | Score | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation and maps actual material features. |
| MPF2 Proportionate selection | 2 | Selective concepts only; no forced essay lenses. |
| MPF3 Concept fidelity | 2 | Ledger is distinct from Flow and is tied to heat input and mechanical work. |
| MPF4 No unsupported mechanism | 2 | Does not invent an editor, audit or translator. |
| MPF5 Source use | 2 | Framework checklist consulted; mechanism and component-level claims tied to review and FDA guidance. |
| MPF6 Reasoning audit actually used | 1 | The answer qualifies the simplified phase model and separates behaviours, but the audit produced no recorded material correction. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No.  
**Difference claimed?** No comparison condition was run.

**SCORES:** IQ_mp=10/12; MPF=11/12; scorer=self; blind=no

## Repository provenance

**Protocol retrieval (UTC):** 2026-11-29T10:55:00Z  
**Current main commit:** `1ee42c6816f01b2665a134ee712fc7571290b42f`

| File | Git blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | `5b6b30ec89da91b710779cd54e5122f57ff5945c2bb93e8e8e031baf3cb7cda4` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | `17c150e5e3ca304c2ac413d7c47429abe44c9aef2688e93dc5c4b12713b579e2` |
| `tests/records/DEVELOPMENT_LOG.md` | `f0e49663e32b36fdd83ef6c935285d094549de0a` | `7f5cad7f4e63c4cf3629e99d66bb3e3daaa54a1b95b9acff7b5214a274d28fcb` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | `06d1ee2e4cc834c702da500beb9d97dc39ad089dd6a877756717f4b38d7093d7` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | `a7d245798006529253b5da68b1e5161eb73cb2143a58a828792699e9ec6d700e` |
