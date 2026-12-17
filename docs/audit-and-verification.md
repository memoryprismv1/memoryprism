# Audit and Verification

**Memory Prism's clearest use with AI is not making the AI smarter. It is making the AI's reasoning checkable by a person.**

## The problem

AI can produce a week of analysis in minutes. No one can check that line by line.

- If a person can't check the reasoning, it isn't verified. It is only trusted.
- If a person approves something they can't understand, the approval is a signature, not a judgment.
- When the consequences land on a person, that person needs to know three things: what the AI did, why it did it, and why they approved it.
- Verification can't ask a person to read everything the AI read. The record has to be short enough to check in minutes.

Without this, delegating reasoning to AI turns into handing over judgment without checking.

## The idea: reasoning that leaves a paper trail

Every AI answer comes with a short, fixed-shape record a person can audit.

**One page on top**
- The decision or conclusion.
- The 3–5 claims it rests on, and the confidence in each.
- The source and age of each key input. ("Target data last updated 4 years ago" is one line, and it may be the line that matters.)
- What was not checked. Gaps are listed, not buried.
- What would change the answer.

**The same structural questions every time**
- What moves, and where is it blocked?
- What builds up or drains away?
- Who decides, and who can override?
- What does it cost, compared with the buffers?
- What are the hard limits?

**Depth only on demand.** Each claim links to its evidence, and the reader goes deeper only where something looks wrong.

**Rule: compress the reasoning, never the uncertainty.**

Why fixed questions help: if every record has the same slots, a reader learns where to look. An empty slot is visible. In a free-form answer, a missing piece is simply absent, and nothing flags it. Fixed records can also be compared side by side.

Those structural questions are Memory Prism's core concepts (flow, accumulation, editors, ledger, constraints), used here as an audit checklist.

## What the tests showed

On 30 November 2026, three fully blind tests compared AI using Memory Prism against AI using plain careful reasoning. All 8 events happened after the solvers' knowledge ended, so neither could know how they turned out. The events covered tariffs, ransomware, a bank failure, a market crash, a stablecoin wobble, a bankruptcy, a national air traffic stop, and a debt restructuring.

- Agents picked the events, wrote the answer keys and scored the answers. The labels were shuffled, so the scorers didn't know which answer used Memory Prism.
- In the final round, both solvers worked from raw source material. Memory Prism vocabulary was allowed, and both answer sets were translated into plain words before scoring.

| Round | Memory Prism | Plain reasoning |
|---|---|---|
| Outcome calls, condensed setups | 73/80 | 71/80 |
| Real causes found, same answers re-scored | 28 of 47 hidden | 27.5 of 47 hidden |
| Final: raw sources, outcomes | 65/80 | 65/80 |
| Final: real causes found | 27.5 of 47 hidden | 29 of 47 hidden |

**Result:** a tie. Memory Prism gave no measurable lift to a capable AI's own reasoning, probably because the AI already runs these checks on its own. It also cost nothing in accuracy, and its answers were shorter.

**So:** same conclusions, plus a paper trail. That is the case for using Memory Prism with AI.

What these tests did not measure: whether Memory Prism helps a *person* reason or check an AI. That needs human testers.

## Where things stand (research check, Nov 2026)

| Piece | Status |
|---|---|
| The verification gap | **Real.** In one 2026 study, 20–40% of subtly flawed AI reasoning passed when another AI checked it. Human checkers have their own biases. Researchers found no documented production use of large-scale oversight methods at frontier AI labs |
| Legal logging rules | **Exist, but delayed.** The EU AI Act requires automatic logging for high-risk AI, now from December 2027 and August 2028. Logs record what the AI did, not whether its reasoning was sound |
| Logging standards for AI agents | **Draft only.** One internet standards draft (2026) notes that no standard yet exists |
| Machine-checkable reasoning formats | **Exist in research.** They are built for machine checkers, not for people. One study found AI is right for the wrong reasons as often as it is simply wrong |
| A short, fixed-shape reasoning record a non-expert can audit | **Not found** |

A real case: in the Minab school strike (28 February 2026), outdated target data was used, a human approved every strike, and nothing flagged the stale data before approval. Sources disagree on how much AI was involved. Either way, the approval couldn't catch what it couldn't see.

## Status of this page

This is a proposal from the project owner, checked against research. It is not part of the published Framework.
