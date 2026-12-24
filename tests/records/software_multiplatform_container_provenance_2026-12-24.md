# Multi-platform Container Images: What Exactly Is Being Deployed?

**Test ID:** MP-SOFTWARE-2026-12-24-01  
**Date:** 2026-12-24  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided design analysis  
**Context:** Same-context · **Scorer:** Self · **Blind:** No · **Execution:** Standards/docs

## Scenario and operating invariant

A team builds a container image for multiple CPU architectures. The deployed image must be traceable to the exact source, build process and platform-specific artifact.

**Operating invariant:** Identify the exact artifact selected for the target platform and verify provenance that names that artifact. A mutable tag, multi-platform index digest, platform-specific manifest digest and source revision are related but not interchangeable identifiers.

## Pre-research snapshot

| MP concept | Initial identification |
|---|---|
| Board | Build system, registry, deployment platform, architecture and trust policy |
| Constraints | Image format, platform compatibility, registry behaviour and verification requirements |
| Identity | Source revision, image index, platform manifest and deployed artifact may be distinct identities |
| Flow | Source → build → registry → deployment → runtime |
| Ledger | Build compute, storage, signing and verification costs |
| P-Memory (candidate) | Immutable digests and provenance records preserve artifact references |
| Accumulation Patterns (candidate) | Multiple platform manifests may be grouped under a multi-platform index |

**Competing explanations:** (1) one digest identifies everything needed; (2) the index identifies a set of platform manifests and runtime selection matters; (3) provenance establishes production details but not whether the source or builder should be trusted.

## Standards and mechanism

The OCI Image Index is a higher-level manifest that points to image manifests for one or more platforms. Each descriptor can identify OS, CPU architecture and variant. A child image manifest describes configuration and layers for one platform.

- The **index digest** identifies the multi-platform index and its descriptor set.
- The **child manifest digest** identifies a particular platform image manifest.
- A runtime selects a matching platform descriptor.
- A tag is a movable human-readable reference, not stable artifact identity.

Pinning the index digest is useful for portable deployment across supported architectures. A platform-specific deployment record should also capture the resolved child manifest digest and selected platform. Do not assume an attestation naming the index automatically names every child manifest as its subject.

SLSA provenance describes how an artifact was produced: builder identity, build definition, inputs and output artifact(s) in the subject. A source URL alone is insufficient if the build used a particular commit or resolved dependency versions.

Verification should check the signature against configured trust roots, the subject digest against the artifact, expected predicate type, trusted builder identity, build type and permitted external parameters. A valid signature means a recognised identity signed the statement; it does not by itself establish that the builder should be trusted or that the source is safe. Stronger build guarantees do not protect against compromise of the build platform itself.

## Updated inventory

| MP concept | Evidence-grounded reading |
|---|---|
| Board | CI builder, registry, OCI consumers, deployment policy and runtime architecture |
| Constraints | OCI descriptor compatibility, supported platform tuple, digest verification and trust roots |
| Identity | Source commit, build invocation, index digest, child manifest digest, provenance statement and runtime deployment are distinct |
| Flow | Source materials and parameters enter a build; manifests and attestations are published; deployment resolves an index to a platform manifest |
| Ledger | Build resources, artifact storage, attestation retention and verification overhead |
| P-Memory | Content-addressed digests and retained provenance preserve verifiable references to past outputs |
| Accumulation Patterns | The index groups platform-specific manifests; it does not collapse them into one platform-neutral image |

## Design recommendation

Treat the deployment record as linked identities, not one image string.

1. Build and publish platform manifests and the multi-platform index. Record source commit, build invocation, builder identity, parameters and resolved dependencies.
2. Deploy by digest, not mutable tag. Preserve index digest and each child manifest digest.
3. Generate provenance whose subject matches the index and, where policy requires platform-level verification, the selected child manifest too. Do not infer child coverage from an index-only subject.
4. Verify signature, trusted builder, predicate type, subject digest, build type and permitted parameters against an explicit trust policy.
5. Record runtime resolution: requested index digest, selected OS/architecture/variant, resolved child digest, runtime/node identity and verification result.
6. Reject or quarantine deployment if descriptor selection is ambiguous, digest mismatches, or builder is not trusted.

A minimal deployment receipt retains source commit, index digest, child manifest digest, platform tuple, provenance digest, verified builder identity and policy version, deployment time and runtime target.

## Failure and recovery cases

| Failure | Why a simplistic record misses it | Response |
|---|---|---|
| Tag moved after approval | Tag is not immutable identity | Resolve and record digest; deploy by digest |
| ARM node selects a different child than x86 | Index and child are distinct | Record platform tuple and selected child digest |
| Provenance subject names only the index | Child-specific verification is not automatic | Verify exact deployed subject or validated index-to-child relationship |
| Signed provenance from untrusted builder | Signature is not a trust decision | Check builder against configured roots |
| Unexpected external build parameter | Provenance exposes inputs disallowed by policy | Reject unrecognised or disallowed parameters |
| Builder is compromised | Provenance can faithfully report compromised process | Harden and trust the builder; provenance is not proof of benign source |

## Findings

1. A multi-platform image is a structured set of platform-specific artifacts.
2. Index and child-manifest digests answer different identity questions.
3. Provenance is useful only when bound to the exact artifact and checked against builder trust policy.
4. A signed attestation is not a blanket guarantee that source code is safe or the build platform uncompromised.
5. A durable deployment record preserves both intended index and exact platform image selected.

## Limits and next diagnostic step

This is standards-grounded design analysis, not validation of a particular registry, builder, signing system or orchestrator.

Next test: build and deploy an OCI index with at least two platform manifests, produce provenance, then verify on each architecture. Test index-only and child-only subjects, a mismatched digest, an untrusted builder and an unexpected parameter. Confirm the receipt records the actual child selected on each runtime.

## Sources

- OCI Image Index Specification v1.1.1. https://specs.opencontainers.org/image-spec/image-index/?v=v1.1.1
- OCI Image Manifest Specification. https://github.com/opencontainers/image-spec/blob/main/manifest.md
- SLSA Build Provenance Specification. https://slsa.dev/spec/v1.2/build-provenance
- SLSA Verifying Artifacts. https://slsa.dev/spec/v1.2/verifying-artifacts

## Score sheet

| Dimension | Score | Note |
|---|---:|---|
| IQ1 Engages the scenario | 2 | Keeps target on artifact traceability through deployment. |
| IQ2 Mechanism and evidence | 2 | Follows OCI index/manifest and SLSA verification requirements. |
| IQ3 Evidence boundaries | 2 | Standards analysis distinguished from live implementation. |
| IQ4 Competing explanations | 2 | Separates index identity, child identity and provenance trust. |
| IQ5 Next question or action | 1 | Diagnostic test matrix specified, not run. |
| IQ6 Clarity and economy | 2 | Identity chain is explicit and operational. |
| **IQ total** | **11/12** | Self-scored, not independent. |
| MPF1 Inventory first and concrete | 2 | Pre-research snapshot precedes standards interpretation. |
| MPF2 Proportionate selection | 2 | Identity, Flow, Ledger and P-Memory bear directly on scenario. |
| MPF3 Concept fidelity | 2 | Distinct identities and flows not collapsed; Ledger remains concrete. |
| MPF4 No unsupported mechanism | 2 | No invented policy Editor or automatic trust. |
| MPF5 Source use | 2 | OCI and SLSA specifications consulted. |
| MPF6 Reasoning audit used | 1 | Corrects “one digest” simplification, but no independent validation condition. |
| **MPF total** | **11/12** | Self-scored, not independent. |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Comparison:** Single MP-guided condition; no plain baseline. No performance difference claimed.

**What was not done:** No image was built, pushed, signed, verified or deployed. No registry, CI platform, runtime or admission controller was exercised. Not an independent security audit.
