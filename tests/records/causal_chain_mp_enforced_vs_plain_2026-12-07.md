# Causal Chains: MP With Enforced Lens Work vs Plain

**Test ID:** CHAIN-ENFORCED-2026-12-07
**Date:** 2026-12-07
**Question:** If an analyst applies Memory Prism fully, rather than as decoration, does it produce a better causal chain (A happens: what is the actual chain?) than careful plain analysis? Does it show more clearly how it got there?

## Design
- **Four known-answer questions:** phantom traffic jams, tsunami growth near shore, the spread of the 2003 Northeast blackout, and fever during infection.
- **Reference chains:** written and hashed before any analyst ran. 22 CORE links and 16 DEEP links.
- **MP analyst:** a full inventory of every concept, then all seven lens passes, then the chain. Every link had to cite the concept or lens behind it; a script checked 32 of 36 links cited one, 3 were marked "outside MP" and 1 had no citation. The plain analyst used the same output format without MP.
- **Blinding:** MP tags were stripped mechanically, labels were shuffled, and a blind scorer (same model family) marked coverage, errors, gaps and readability.
- **Two earlier runs were stopped by a safety filter** (`reasoning_extraction`). The trigger seems to have been a "How I got here" section asking the analyst to describe its own process. The section was replaced with "Least certain link".

## Results

| | CORE (of 22) | DEEP (of 16) | Errors | Extra valid links | Gaps | Readability (1–5) |
|---|---|---|---|---|---|---|
| MP (enforced) | 21.5 | 11.5 | 2 | 5 | 2 | 3.0 |
| Plain | 21.5 | 12.5 | 1 | 6 | 2 | 3.3 |

- The two were equal on the core chain. Plain was about one deep link ahead.
- **MP was stronger on:** the blackout's lost hour of warning and the Sammis–Star line, why fever exists at all, and an honest quantitative weak link (Green's law alone gives only about 4–5×).
- **Plain was stronger on:** the backward-moving jam wave, the asymmetry between accelerating and braking, energy spread through the whole water column, and plainer wording.
- **Lens passes:** across 28 passes, the lenses added 3 links. The rest confirmed links the analyst already had.
- **Provenance:** the MP answer records which concept or lens supports each link (32 of 36). The plain answer has no equivalent.

## What it shows
- With full lens work, a capable AI produced the same core chain as plain expert analysis, with slightly less depth on physics and slightly more on organisational and "why it exists" links.
- The lenses mostly confirmed rather than discovered. On well-known mechanisms, the AI already knows the chain.
- MP's distinctive output is per-link provenance: what each link rests on, in the same terms every time. The blind score cannot see that, by design.

## Limits
- Four cases and one run each. The analysts and the scorer were from the same model family.
- Known-answer questions favour recall. MP may matter more on unfamiliar or messy problems.
- The reference chains were written by the test designer and may miss valid alternative framings.

SCORES: IQ=na/12; scorer=sonnet blind; blind=yes
