# MP Finance Test: Structure → Outcome — Claude self-test, 29 Nov 2026

TEST_TYPE: finance-structure-blind
FINANCE_SCORES: 40/45; scorer=Claude self-test; blind=partial

**Mode:** AI-led, context-isolated solver. Owner's task: "find a mixed bag of financial events, give it to MP to recognise structural information, then map with actual events."
**Method as reported:** Anonymised pre-outcome packets; hidden key and scoring rules said to be frozen by SHA-256 before solver output; a fresh solver received MP skill files and packets, without web access. Claude authored the packets and performed the self-test.

## Round 1: famous events (contaminated)

Nine classic cases: SVB, Wirecard, Archegos, SNB 2015 unpeg, HKMA 1998, LME nickel 2022, UK LDI 2022, London Whale and Terra/Luna. Reported score: 52/54. The solver recognised all nine. This round is contaminated by recognition and is not evidence of blind structural reasoning.

## Round 2: events after the solver's stated knowledge cutoff (June 2026)

| # | Event | Solver call and observed outcome | Score /9 |
|---|---|---|---:|
| 1 | Situational Awareness LP margin calls (July 2026) | Called "fails, spreads, no rescue." The fund sold its public-equity book to Citadel and continued as a private-only fund with roughly $10bn. The supplied evidence does not establish the claimed sale discount. The call overcalled terminal failure. | 5 |
| 2 | Bathla Group collapse, Australia (August 2026) | Called failure with spillover to private-credit funds through redemption gates, but not systemic. Administration and related fund liquidity restrictions were reported. Broadly correct. | 9 |
| 3 | Binance hot-wallet incident (October 2026) | Called survival with damage containment and partner freezes. The incident and asset freezes were reported. Withdrawals resumed in phases; full restoration was later than "back in days" suggests. Core containment call was correct. | 9 |
| 4 | United Fidelity Bank failure (November 2026) | Called failure with containment through FDIC resolution and an acquiring bank. The bank was closed and deposits/assets were transferred to an acquirer. Correct. | 9 |
| 5 | October 2026 AI-capex selloff | Called pressure spreading to AI-linked names, while distinguishing the wider market as a different board. The period showed sector rotation rather than a uniform market decline; equal-weight equities outperformed. Broadly correct. | 8 |
| 6 | Stablecoin "~$15bn redemptions" (August 2026) | **Excluded from scoring.** The cited material describes a change in aggregate stablecoin supply, including a subsequent August increase; it does not establish a discrete ~$15bn redemption event or demonstrate that the claimed redemption requests were all paid. | — |

**Auditable subset: 40/45 across five cases.** The original 49/54 total is not retained because case 6 is not substantiated as described. This revised subtotal is a review adjustment, not an independently reproduced score: the full rubric and raw solver responses are not included here.

## What it may show

- On four of the five retained cases, the reported structural classification was broadly consistent with the observed outcome.
- Situational Awareness is the clearest miss: the solver treated the illiquid private holdings only as a weakness. The post-test interpretation is that infrequently marked private assets may also reduce exposure to daily mark-to-market margin calls. That is a plausible mechanism to investigate, not a verified explanation of this fund's lenders' behaviour.
- A constraint can have opposing effects. Its consequence depends on the mechanism and the surrounding arrangement.

## Limits and audit status

- Claude wrote the packets knowing the outcomes. Detail selection could leak clues, including explicit references to growing deposit-insurance resources.
- The test reports that the answer key and scoring rules were frozen by SHA-256, but the hashes, frozen key, scoring rubric, anonymised packets and unedited solver outputs are not attached to this record. The freeze and solver blindness therefore cannot be independently audited from the repository.
- The solver's stated June 2026 cutoff is reported, not independently established here.
- Several outcomes may be reachable through ordinary base-rate reasoning. No plain-method baseline was run, so MP's added value over ordinary reasoning is not measured.
- Single run; Claude self-tested and self-scored. This is exploratory evidence, not a controlled demonstration of predictive accuracy.
- The stablecoin case is excluded pending a correctly specified event and supporting evidence.

## Sources

Original source list supplied with the test: CNBC/Yahoo Finance and 24/7 Wall St (Situational Awareness); Alternative Credit Investor, Insurance Journal, Macrobusiness and ASIC coverage (Bathla); CNBC, Bitquery and SOCRadar (Binance); Newsweek, Fox Business and Nacionale (United Fidelity); Yahoo Finance and Finloom (October selloff); Bitsgap and Stablecoin Beat (stablecoin supply). The sources and exact packet-level evidence should be attached before treating the scores as independently verified.
