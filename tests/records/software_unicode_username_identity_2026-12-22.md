# Unicode Usernames: When One Visible Name Becomes Multiple Database Identities

**Test ID:** MP-SOFTWARE-2026-12-22-01  
**Date:** 2026-12-22  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided design analysis  
**Context:** Same-context · **Scorer:** Self · **Blind:** No · **Execution:** Standards/docs

## Scenario and operating invariant

A service accepts Unicode usernames. Two people can submit strings that look identical, or that users regard as equivalent, while the strings contain different code-point sequences. The service must not accidentally create duplicate accounts under its own equivalence policy, and must not silently merge distinct people merely because their names look alike.

**Operating invariant:** Every accepted account identifier maps to exactly one stable account identity under a clearly specified comparison policy. The same policy applies at registration, login, rename, lookup and migration.

## Structural inventory

| MP concept | Concrete feature |
|---|---|
| Board | Identifier policy: permitted characters, Unicode version, normalization/case rules, database collation and account-namespace boundaries. |
| Flow | Submitted text moving through parsing, validation, canonicalization, uniqueness enforcement, storage, lookup and display. |
| Accumulation Patterns | Distinct submitted spellings that collapse to one canonical key, and confusable aliases that may gather around an account name. |
| Ledger | Storage/index cost, collision-handling work, migration obligations and operational debt from inconsistent historical keys. |
| Identity | Canonical account key that identifies the account, distinct from the display string and from a visually similar name. |
| Editors | Explicit validation and canonicalization rules that decide which forms are accepted and which inputs are treated as equivalent. |
| Audits (conditional) | A real audit trail of identifier changes or collision decisions, if the service records and evaluates those events. A unique index alone is enforcement, not an audit. |

**Process limitation:** The initial topic-discovery search preceded the preserved structural inventory. The inventory is recorded before the design analysis here, but this run cannot claim a clean pre-research freeze.

## Standards and mechanism

Unicode permits canonically equivalent text to be represented by different code-point sequences. An accented character, for example, can be represented as a precomposed character or as a base character followed by a combining mark. NFC maps canonically equivalent sequences to a common composed form (UAX #15).

Compatibility normalization is broader. NFKC also folds distinctions that Unicode classifies as compatibility-equivalent, such as width variants, superscripts and certain presentation forms. Unicode cautions against applying NFKC/NFKD indiscriminately to arbitrary text because meaningful distinctions can be erased.

For identifiers, UAX #31 says implementations must specify the normalization form and, for case-insensitive identifiers, the case-folding policy. It describes the toNFKC_Casefold operation for compatibility- and case-insensitive identifier matching. That is a policy choice, not a universal rule for every product.

Normalization does not solve visual spoofing. Latin “a” and Cyrillic “а” are different characters and are not made equal merely by NFC. UTS #39 defines mechanisms for detecting single-script, mixed-script and whole-script confusables. Confusable detection can flag legitimate text, so it is a risk signal, not a complete identity policy.

## Design analysis

Separate three things:

1. **Display form:** the spelling the user chose, retained for display and confirmation.
2. **Canonical account key:** the server-generated representation used for uniqueness and lookup under the published policy.
3. **Confusable-risk signal:** a separate assessment for names that resemble existing names across scripts or through other visual similarities.

At registration, the server validates the input against a documented identifier profile, applies the chosen normalization and case-folding operation, and inserts the canonical key into a database column with a unique constraint. The database constraint is essential: an application-level “does this name exist?” check followed by a separate insert has a race window in which two simultaneous requests can both pass.

At login, use exactly the same canonicalization function and policy version. If registration uses NFC plus full case folding but login uses a locale-sensitive database collation, the system can disagree with itself. Do not let the database silently define a different equivalence relation from the application.

For confusables, use a separate policy: warn, reserve, require review or reject in narrowly defined high-risk cases. Do not transliterate every script into Latin or treat every confusable as the same identity. Legitimate multilingual names and writing systems must remain usable.

For migrations, compute candidate canonical keys without changing live identity first. Report collisions, inspect which accounts would collapse, decide a resolution policy, then migrate under a controlled transaction or staged cutover. Keep the original display value and a durable account ID; the username string should not be the only permanent identity reference.

## Failure and recovery

- **Registration race:** two requests derive the same canonical key. The unique constraint accepts one and rejects the other; the loser receives a deterministic “name unavailable” response.
- **Policy mismatch:** registration and login canonicalize differently. Centralise the implementation and test it against a versioned conformance corpus.
- **Confusable spoof:** a visually similar but code-point-distinct name is accepted. Apply UTS #39 signals and a product-specific policy; do not claim normalization prevents this.
- **Unicode version or policy change:** run a shadow collision report before activation; do not silently rewrite account identities.
- **Legacy collisions:** retain immutable internal account IDs, map legacy names to proposed canonical keys, resolve collisions explicitly, and only then enforce the new unique index.
- **Database collation drift:** verify that database uniqueness semantics match canonical-key semantics. Prefer a deterministic canonical-key column with an appropriate deterministic uniqueness rule over relying on an unspecified locale collation.

## Findings

- Normalization addresses canonical or compatibility equivalence, depending on the selected form; it does not make visually similar characters identical.
- A username policy is part of account identity governance, not merely input cleanup.
- Canonicalization must be specified once and used consistently across all identity operations.
- The database must enforce uniqueness atomically; pre-checks alone do not protect concurrent registration.
- Confusable detection is a separate security layer and requires a policy balancing spoofing risk with legitimate multilingual use.
- Stable internal account IDs prevent a later username-policy change from rewriting account identity.

## Diagnostic next test

Build a corpus containing precomposed/decomposed accents, width variants, case-folding pairs, mixed-script confusables, legitimate multilingual names and strings affected by default-ignorable characters. Run registration, concurrent insert, login and rename paths against the same corpus. Assert that canonical-equivalent strings collide exactly as the declared policy requires, visually confusable strings trigger the intended risk policy, and no account is merged or reassigned without an explicit migration decision.

## Sources

- Unicode Standard Annex #15, “Unicode Normalization Forms,” Version 18.0.0 (2026-08-12). https://www.unicode.org/reports/tr15/
- Unicode Standard Annex #31, “Unicode Identifiers and Syntax,” Version 18.0.0 (2026-09-01). https://www.unicode.org/reports/tr31/
- Unicode Technical Standard #39, “Unicode Security Mechanisms,” Version 17.0.0 (2025-09-04). https://www.unicode.org/reports/tr39/tr39-32.html

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dimension | Score | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Preserves uniqueness and non-merging requirements. |
| IQ2 Mechanism and evidence | 2 | Separates normalization, confusables, uniqueness and concurrency. |
| IQ3 Evidence boundaries | 2 | Standards distinguished from product-policy recommendations. |
| IQ4 Competing explanations | 2 | Canonical equivalence separated from visual confusability. |
| IQ5 Next question or action | 2 | Concrete corpus and assertions across critical paths. |
| IQ6 Clarity and economy | 1 | Multiple policy layers add length. |
| **IQ total** | **11/12** | Self-scored, not independent. |
| MPF1 Inventory first and concrete | 1 | Inventory precedes interpretation but was not frozen before initial source discovery. |
| MPF2 Proportionate selection | 2 | Concepts map to actual identity and resource mechanisms. |
| MPF3 Concept fidelity | 2 | Board, Flow, Accumulation, Ledger and Identity remain distinct. |
| MPF4 No unsupported mechanism | 2 | Does not call uniqueness enforcement an audit. |
| MPF5 Source use | 2 | Uses current Unicode standards. |
| MPF6 Reasoning audit used | 1 | Source-order limitation identified; no pre-search inventory preserved. |
| **MPF total** | **10/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**What was not done:** No production database, application or concurrent-registration test was run. This is a standards-grounded design analysis.


## Retrieval provenance

- Current main commit: `040bcb00dd2bd0df63690e3cd3371b88ad93a3d6`
- Main commit timestamp: 2026-12-21T08:53:06Z
- Source retrieval timestamp: 2026-12-22T08:11:42.272Z
- Current-main source blobs:
  - `tests/records/DEVELOPMENT_LOG.md`: `cedcf91b77a249c8b01f8799f238c336e54e0c2c`
  - `tests/daily/README.md`: `04d295a20c67ff0774d89711c07a475616bf503e`
  - `tests/daily/SCORING.md`: `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`
  - `skill/memory-prism/SKILL.md`: `23ce6795cee602ec2037cdd431ddf81fc8ae5480`
  - `skill/memory-prism/references/checklist.md`: `1be28163166ea70104122ab2f3b6ebc73a92f98e`
- SHA-256: not computed. These files were fetched through the GitHub connector but were not downloaded into a local chat file cache in this run; no SHA-256 values are claimed.
