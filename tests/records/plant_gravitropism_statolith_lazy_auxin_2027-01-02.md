# Plant Gravitropism: How a Root Knows Which Way Is Down

**Test ID:** MP-2027-01-02-01  
**Date:** 2027-01-02  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Literature

## Starting question

When a seedling is turned on its side, how does it detect the new direction of gravity, and why do its roots and shoots then bend in opposite directions?

## Selective pre-interpretation inventory

| MP concept | Concrete feature in this inquiry |
|---|---|
| Board | A growing seedling with distinct root-cap, shoot-endodermal and elongation tissues; the relevant scale shifts from a gravity-sensing cell to the whole organ. |
| Constraints | Gravity supplies a persistent directional vector; cell identity, organ type, developmental stage and tissue architecture constrain the response. |
| Flow | Auxin is redistributed across the organ after reorientation; PIN and AUX transport proteins help establish and maintain the gradient. |
| Accumulation Patterns | Auxin becomes asymmetrically concentrated on the lower side of a tilted root or shoot, rather than remaining evenly distributed. |
| Ledger | Signal transport and differential growth require cellular resources; the reviewed literature describes the mechanisms but does not provide a whole-organ energy budget. |

## Mechanism and evidence

In seed plants, gravity is not sensed equally by every cell. Specialised cells called **statocytes** perform the sensing step. In roots these include columella cells in the root cap; in shoots, endodermal cells are important gravity-sensing cells. Both contain starch-filled plastids called **amyloplasts**.

When the organ changes orientation, amyloplasts settle toward the new lower side of the statocyte. The starch-statolith hypothesis has been known for more than a century, but its molecular bridge from a moving plastid to a growth response was unclear.

A major advance reported in 2023 and synthesised in 2026 is that sedimenting amyloplasts help reposition **LAZY-family proteins** toward the lower plasma membrane. The 2026 review describes evidence from mutants, protein localisation, photoconversion and fluorescence-recovery experiments. LAZY proteins then participate in recruiting or positioning downstream regulators, including RLD proteins and D6PK kinases, which influence PIN-mediated auxin transport. Some details of the molecular hand-offs remain unresolved.

The response can be separated into three stages:

1. **Perception:** amyloplasts settle in statocytes after reorientation.
2. **Signal conversion and transport:** LAZY proteins repolarise; downstream transport machinery establishes an auxin asymmetry.
3. **Differential growth:** cells on the two sides of the organ elongate at different rates, causing curvature.

The counterintuitive part is that auxin accumulates on the lower side in both roots and shoots, yet the organs bend in opposite directions. The difference is in the growth response of the tissue. In roots, higher auxin on the lower side inhibits elongation there, so the upper side grows farther and the root curves downward. In shoots, auxin generally promotes elongation on the lower side, so that side grows farther and the shoot curves upward. The same directional signal is interpreted through different organ-specific growth machinery.

## Findings

- Gravity perception is localised to specialised statocytes, not distributed as a uniform response across the plant.
- In the canonical seed-plant pathway, amyloplast sedimentation is coupled to LAZY-protein repolarisation, providing a molecular bridge between physical movement and biochemical signalling.
- Auxin transport creates a lower-side gradient after reorientation; roots and shoots convert that shared asymmetry into opposite curvature.
- The sensing cells differ by organ: root-cap columella cells and shoot endodermal cells are prominent examples.
- The mechanism is not necessarily universal across all plants or all organs. Evidence for additional, partly statolith-independent gravity-sensing pathways exists, but their mechanisms remain incompletely understood.

## Competing explanations and discriminating evidence

1. **Amyloplast–LAZY pathway:** sedimenting amyloplasts reposition LAZY proteins, which help organise downstream auxin transport. It predicts that disrupting amyloplast sedimentation or LAZY function should delay or impair the normal polarity change and gravitropic response.
2. **Additional statolith-independent sensing:** some cells or lineages may detect gravity through mechanisms not dependent on starch-filled amyloplasts. It predicts residual or distinct responses in conditions where amyloplast sedimentation is absent or impaired. Such a response would not by itself identify the alternative sensor.
3. **Organ-specific growth response:** the same lower-side auxin asymmetry produces opposite bending because roots and shoots differ in their downstream growth response. It predicts that changing auxin sensitivity or transport in a particular tissue can alter curvature without changing the initial direction of the gravity vector.

These explanations are not all mutually exclusive. The first describes a well-supported pathway in seed plants; the second marks an open area; the third explains why the output differs between organs.

## Diagnostic next test

A useful experiment would compare wild-type seedlings with lines in which amyloplast sedimentation or selected LAZY proteins are impaired. After rotating the seedlings, measure (a) amyloplast position, (b) LAZY localisation, (c) the auxin gradient and (d) curvature over time. Include root and shoot tissues separately. If curvature persists despite loss of the canonical statolith-to-LAZY sequence, investigate whether another sensing pathway is operating rather than assuming the canonical pathway is complete.

This is a proposed experiment, not one performed here.

## Limits

This is a literature synthesis, not a new plant experiment. The 2026 review focuses mainly on vascular plants and notes that several molecular steps remain unresolved, including the precise regulation between LAZY proteins and PIN transporters. The existence of alternative sensing pathways should not be mistaken for a fully identified alternative mechanism. Auxin responses are concentration-, tissue- and developmental-context-dependent; the simple root/shoot contrast is a useful explanation of the typical response, not a universal rule for every organ.

## Sources

- Wang, X. et al. (2026). “Gravity sensing in plants.” *New Phytologist*, 251(3), 996–1012. https://doi.org/10.1111/nph.71324
- Morita, M. T., Nishimura, T. & Shikata, H. (2026). “Gravity Sensing for Gravitropism.” *Annual Review of Plant Biology*, 77, 425–448. https://doi.org/10.1146/annurev-arplant-070225-032745
- Chen et al. (2023), and Nishimura et al. (2023), primary studies discussed in Wang et al. (2026) on amyloplast-dependent LAZY repolarisation. The review's reference list provides the primary-paper details.

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** literature

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Directly explains sensing and opposite root/shoot bending. |
| IQ2 Mechanism and evidence | 2 | Uses a current review and distinguishes the established pathway from unresolved steps. |
| IQ3 Evidence boundaries | 2 | Separates review evidence, mechanistic interpretation and proposed experiment. |
| IQ4 Competing explanations | 2 | Keeps canonical statolith sensing, alternative pathways and organ-specific output distinct. |
| IQ5 Next question or action | 2 | Proposes a discriminating, measurable experiment. |
| IQ6 Clarity and economy | 1 | Molecular intermediates add necessary but fairly dense terminology. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes the mechanism and names actual tissues and processes. |
| MPF2 Proportionate selection | 2 | Only the concepts that clarify sensing, transport, growth and resource cost are included. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, Accumulation and Ledger remain distinct. |
| MPF4 No unsupported mechanism | 2 | No editor, audit or translator is invented. |
| MPF5 Source use | 2 | Framework checklist and current domain reviews consulted. |
| MPF6 Reasoning audit used | 2 | The explanation was corrected to separate shared auxin asymmetry from different tissue growth responses. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No baseline condition was run; no comparative claim.

**SCORES:** IQ_mp=11/12; MPF=12/12; scorer=self; blind=no

## Repository provenance

**Repository provenance:** fetched from `main` at 2027-01-02 12:10 UTC; base commit `1988fb006dd3de5cbb29287caff4ddae16889ab0`. Cached protocol files (Git blob SHA / SHA-256): `tests/daily/README.md` `04d295a20c67ff0774d89711c07a475616bf503e` / `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`; `tests/daily/SCORING.md` `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` / `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`; `skill/memory-prism/SKILL.md` `23ce6795cee602ec2037cdd431ddf81fc8ae5480` / `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`; `skill/memory-prism/references/checklist.md` `1be28163166ea70104122ab2f3b6ebc73a92f98e` / `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`; `tests/records/DEVELOPMENT_LOG.md` `8b1480ea265b26794a1bff224d77948ddd848cea` / `75ac0dfedcb1439b957aa4b9997ae0364381829b377f121e89bf85c099b7ce8e`; latest normal record `6bf4318d0a6bf9dd59dbe5eeb3686c79eeff943e` / `5c4300edcb9dce9bc3574fe0e01faebd967a34c2721aeaf2938d6551a72bcb0a`; latest software record `765c29e931824993ffa0bd4d27a9ae538642d4ff` / `e7c1dadc06f0745f519d3b3230da619d13ae1651e879509c97bf1c4402b9fc0d`.
