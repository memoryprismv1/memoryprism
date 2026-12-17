<div align="center">

# MEMORY PRISM

### A structural framework for understanding persistence under constraint

**What can persist, what changes, what gets filtered out—and why?**

[Framework PDF](MemoryPrism-Framework.pdf) · [DOI](https://doi.org/10.5281/zenodo.19287268) · [About](ABOUT.md) · [Starter Kit](starter-kit/Memory-Prism-Starter-Kit-Checklist-v1.1.md) · [Docs](docs/Home.md) · [AI skill](skill/README.md) · [Tests](tests/README.md)

</div>

---

![Memory Prism entry map](assets/memory-prism-entry-map.svg)

Memory Prism is a structural framework for entering and investigating problems by examining the conditions under which things form, move, persist and fail.

It helps construct the inquiry required by a particular question: identifying relevant domains, developing questions within those domains, and discovering relationships between them.

Domains provide specialised knowledge, concepts, evidence and established methods. They do not supply a ready-made inquiry checklist for every question, either within their own boundaries or across disciplinary boundaries. Those questions and inquiry structures must be developed for the problem at hand.

Memory Prism helps construct that structure. It does not replace domain expertise or evidence-based investigation, prescribe every step, or turn curiosity into a checklist exercise.

The published **Framework** is the primary source. Everything else here is a companion tool for applying it.

## How it is meant to be used

Memory Prism supports **person-led, assistant-led and mixed inquiry**.

- **Person-led:** You bring the question and do the reasoning. The assistant acts as the research arm: checking evidence, supplying domain knowledge and reporting what exists, does not exist or remains unknown.
- **Assistant-led:** The assistant conducts the inquiry using Memory Prism to structure the investigation, pursue the next useful research step and keep evidence distinct from inference.
- **Mixed:** The person and assistant share the investigation. The person can redirect, challenge assumptions or contribute observations while the assistant supplies research and analysis.

In every mode, answers stay in plain language so effort goes into thinking, not decoding jargon. Guidance for person-led use: [person-led use](skill/memory-prism/references/person-led.md).

## Audit and verification

AI produces more analysis than anyone can check line by line. If a person can't check the reasoning, it isn't verified, only trusted.

Memory Prism's structural questions give AI reasoning a **paper trail**: the same short set of checks every time (what moves, what builds up, who decides, what it costs, what limits it, how fresh the data is). A person can audit that record in minutes, without reading everything the AI read. A JSON export format carries the record between people, agents and tools: [schema](schema/mp-response.schema.json).

In fully blind tests, AI using Memory Prism reached the same conclusions as AI using plain reasoning. **Same answers, plus an audit trail.** Details: [Audit and verification](docs/audit-and-verification.md).

## What the tests show so far

The repository holds 80+ test records across biology, materials, machines, software, infrastructure, ocean engineering and finance. Early tests suggest strengths in:

- **Deconstruction:** identifying what matters in a system, what it depends on and where vulnerabilities may lie.
- **Viability reviews:** checking whether a paper design can meet its own operating costs before it is built.
- **Numbers and procedures:** exact values and step order remain weaker and need domain sources.
- **AI finds the first-level cause with or without MP, and different models miss the same deeper links.** They circle the same narrow path. MP pushes them a step further, into who pays and what follows. Its clearest value with AI is the checkable record. (Tests across five AI models, Nov–Dec 2026.)
- **Structural diagnosis, not prediction.** Given a setup under stress, MP can help show where the load sits and how it might give way under stated conditions. It does not predict triggers, timing or people's choices. It is an X-ray, not a crystal ball.

These are emerging patterns in the test records, not established performance claims. Most records are single runs and self-scored; a few are isolated and blind-scored. Read them as evidence in progress, not proof. Index: [development log](tests/records/DEVELOPMENT_LOG.md).

## Start here

| I want to… | Go to |
|---|---|
| Understand the core concepts | [Framework PDF](MemoryPrism-Framework.pdf) (searchable text: [Markdown](skill/memory-prism/references/source-corpus/Memory-Prism-Framework.md)) |
| Get traction on an unfamiliar topic | [Starter Kit checklist v1.1](starter-kit/Memory-Prism-Starter-Kit-Checklist-v1.1.md) |
| See the seven optional lenses | [The seven lenses](docs/seven-lenses.md) |
| Use it without over-applying it | [How to use Memory Prism](docs/using-memory-prism.md) |
| Use it with an AI assistant | [Skill package](skill/README.md) · [Person-led use](skill/memory-prism/references/person-led.md) |
| Make AI reasoning checkable | [Audit and verification](docs/audit-and-verification.md) · [Export schema](schema/mp-response.schema.json) |
| See what it found in practice | [Test records](tests/records/DEVELOPMENT_LOG.md) · [Finance structure test](tests/records/finance-structure-blind-test-2026-11-29.md) · [Session findings](docs/session-findings-2026-11-26.md) |
| Run or score the tests | [Tests](tests/README.md) · [Daily protocol](tests/daily/README.md) · [Scoring](tests/daily/SCORING.md) |
| Check what was verified against the sources | [Checklist verification](docs/checklist-verification.md) |

## The entry point

Six questions, used selectively. They are prompts, not mandatory steps.

1. What am I actually trying to understand?
2. What is the board?
3. What moves, accumulates, and costs something? *(flow and accumulation; the ledger)*
4. What makes the arrangement persist? *(pile check; drift and maintenance; identity)*
5. Where does it change, get interpreted, corrected or fail?
6. What is the best next question?

Skip questions that add nothing. The checklist has done its job when it helps find a productive next move.

## Sources

The Starter Kit is derived from the Framework and exactly seven supporting essays:

- **Foundation:** Boards · Audits · Identity · Flow Under Constraint
- **Supplementary:** Working Lines · No Sacred States · Accumulation Patterns

They are optional lenses, not seven boxes every topic must fill. Ledger, Translator, viability and the other concepts in the Framework itself are core, not lenses. Full texts, canonical URLs, provenance and licence: [source corpus](skill/memory-prism/references/source-corpus/README.md) · [SOURCES.md](SOURCES.md).

## Repository map

```text
MemoryPrism-Framework.pdf   The published Framework (primary source)
starter-kit/                The canonical checklist (single source of truth)
skill/memory-prism/         Installable AI skill: SKILL.md + references + source corpus
tests/                      smoke/ (skill behaviour) · daily/ (protocol + scoring) · records/
docs/                       Human-readable reference and verification notes
wiki-seed/                  Pages prepared for the separate GitHub Wiki
case-studies/               Worked applications (not part of the source boundary)
assets/                     README visuals
tools/check_repo.py         Consistency checks (checklist sync, links, test index)
```

## Editorial commitments

- **Framework first; examples are not definitions.**
- **Domain mechanisms outrank analogies.** A structural resemblance is a lead, not proof of a shared mechanism.
- **Evidence and inference stay distinct.**
- **The assistant does the next obvious piece of work** instead of handing the investigation back.
- **No forced coverage.** A lens must earn its place.
- **Answer settled questions directly.** Use MP on the uncertain part.
- **Stop before furnishing every room.**

## Citation and licence

Concept DOI [10.5281/zenodo.19287268](https://doi.org/10.5281/zenodo.19287268) (all versions); version 1.0 DOI [10.5281/zenodo.19287269](https://doi.org/10.5281/zenodo.19287269) (March 2026 release). See [`CITATION.cff`](CITATION.cff) and [`CITATION.md`](CITATION.md).

The official site states **CC BY-NC 4.0** for Memory Prism v1.0; [`LICENSE.md`](LICENSE.md) documents its scope for original content here. Non-commercial sharing and adaptation are permitted under the licence; commercial use needs separate permission. Third-party material keeps its own rights. This is a content licence, not an OSI open-source software licence.

See [`CHANGELOG.md`](CHANGELOG.md) for the latest restructuring and old-to-new path map.
