# Hummingbird Hovering: Aerodynamic Support Across the Wingbeat — 2026-11-30

**Test ID:** MP-2026-11-30-01  
**Run type:** Assistant-generated synthesis  
**Conditions:** single MP-guided condition; no baseline comparison  
**Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** literature review; no new flight or wind-tunnel experiment  
**Question:** How can a hummingbird remain almost stationary in mid-air? Its wings move backwards and forwards rather than simply flapping up and down. How does that produce enough lift to hold its body up?

## Selective pre-interpretation inventory

| MP concept | What I identify in this query |
|---|---|
| Architecture | Wing shape, joints, muscle arrangement and geometry of the wingbeat. |
| Constraints | Gravity, body mass, air density, wing area and limits of muscle power. |
| Board | Surrounding air and aerodynamic conditions during hovering. |
| Ledger | Continuous metabolic energy and mechanical work required to accelerate and reverse the wings. |
| Flow Under Constraint | Air movement around the wings and downward momentum imparted to the wake. |
| Stability | Maintaining position and controlling body orientation while aerodynamic forces fluctuate through each stroke. |

## Mechanism and evidence

To hover, the time-averaged aerodynamic force must balance the bird's weight. The bird need not travel forward to generate that force: it can generate lift through repeated wing motion that accelerates air and creates a wake.

A key direct measurement comes from Warrick, Tobalske and Powers (2005), who used digital particle image velocimetry to measure the wake of hovering rufous hummingbirds (*Selasphorus rufus*). They found an asymmetric contribution across the wingbeat:
- Approximately 75% of weight support was produced during the downstroke.
- Approximately 25% was produced during the upstroke.

The authors suggested that inversion of the cambered wings during the upstroke probably contributes to this asymmetry. The upstroke is therefore not aerodynamically useless, even though it contributes less than the downstroke in the measured birds. [1]

This is not a universal fixed ratio for every hummingbird species, manoeuvre or flight condition. The study measured rufous hummingbirds under its experimental conditions. Its result corrects the intuitive assumption that visually similar upstroke and downstroke motion must contribute equally to weight support.

## Findings

Hummingbird hovering is not simply ordinary forward-flight flapping performed faster. The wing's changing orientation and aerodynamic interaction with the air allow both halves of the wingbeat to contribute to support. In the measured rufous hummingbirds, the downstroke supplied roughly three times the weight support of the upstroke.

The basic force balance explains how hovering is possible; the measured wake explains how the two halves of the wingbeat contribute differently.

## Limits and unresolved questions

- This is a literature synthesis, not a new biological or aerodynamic experiment.
- The 75:25 split is specific to the measured rufous hummingbirds and study conditions; it should not be generalised to every hummingbird.
- The answer does not quantify metabolic power or compare energy cost across hovering, forward flight and different species.
- The exact contribution of wing geometry, stroke kinematics and muscle mechanics across species remains outside this short investigation.

A diagnostic follow-up would compare wake-derived force contributions and metabolic cost across species and flight conditions, rather than assume one wingbeat ratio applies universally.

## Source

1. Douglas R. Warrick, Bret W. Tobalske and Donald R. Powers, “Aerodynamics of the hovering hummingbird,” *Nature* 435, 1094–1097 (2005). https://doi.org/10.1038/nature03647

## Score sheet

**Run type:** assistant-generated synthesis **Conditions:** single MP-guided condition **Context:** same-context **Scorer:** self **Blind:** no **Execution:** literature

| Dim | MP-guided | Note (failure mode for any 0/1) |
|---|---:|---|
| IQ1 Engages the question | 2 | Directly explains how the bird can support its weight while hovering. |
| IQ2 Mechanism and evidence | 2 | Uses direct wake measurements and reports the species-specific 75:25 result with scope. |
| IQ3 Evidence boundaries | 2 | Separates measured result from the proposed wing-inversion explanation and states limits. |
| IQ4 Competing explanations | 1 | Corrects equal-stroke assumption but does not compare multiple detailed aerodynamic models or their predictions. |
| IQ5 Next question or action | 1 | Proposes a diagnostic cross-species/condition comparison but does not perform it. |
| IQ6 Clarity and economy | 2 | Explains the key asymmetry without requiring specialist vocabulary. |
| **IQ total** | **10/12** | |

| MPF dimension | Score | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Inventory precedes interpretation and identifies concrete wing, air and energy features. |
| MPF2 Proportionate selection | 2 | Uses only concepts that clarify hovering. |
| MPF3 Concept fidelity | 2 | Ledger is distinct from aerodynamic Flow and is tied to ongoing energy/work. |
| MPF4 No unsupported mechanism | 2 | Does not invent a controller, editor or audit; wing orientation is tied to aerodynamic evidence. |
| MPF5 Source use | 2 | Framework checklist consulted; central force split tied to the primary study. |
| MPF6 Reasoning audit actually used | 1 | Corrects the equal-stroke shortcut and limits the 75:25 claim, but no further material correction is recorded. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No.  
**Difference claimed?** No comparison condition was run.

**SCORES:** IQ_mp=10/12; MPF=11/12; scorer=self; blind=no

## Repository provenance

**Protocol retrieval (UTC):** 2026-11-30T09:15:00Z  
**Current main commit:** `529a9aec140591a10b1a908fa4781eb43123760e`

| File | Git blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79` |
| `tests/records/DEVELOPMENT_LOG.md` | `238553fafa960eb156f3ad3d067e0060d7c1bfb2` | `13aa744b98529e79fd5d258f106f6ec48d8720bec58968e8849fbd71483fc643` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095` |
