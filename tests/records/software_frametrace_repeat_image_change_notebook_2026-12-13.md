# FrameTrace: Designing a Repeat-Image Change Notebook

**Test ID:** MP-SOFTWARE-2026-12-13-01  
**Date:** 2026-12-13  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided software-design plan  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Problem and operating invariant

Design a new desktop application, **FrameTrace**, for people who repeatedly photograph the same physical place or subject and need to understand what has changed between visits. Example users include field researchers, restoration volunteers, building inspectors and people documenting a long-running garden or landscape.

The application must help users compare images taken from imperfectly repeated viewpoints without confusing camera movement, lighting changes or occlusion with changes in the scene.

**Operating invariant:** FrameTrace must never silently replace an original capture or present an automatically aligned/detected difference as a verified real-world change. Every derived image, alignment and annotation must remain traceable to its source captures and to the decisions that produced it.

This is a proposed software design, not a claim that a working product exists.

## Selective Memory Prism inventory

| MP concept | Concrete feature in this software |
|---|---|
| Board | A local desktop project, the user's image files, camera/viewpoint conditions, filesystem and available compute/storage. |
| Constraints | Image geometry, parallax, occlusion, lighting and weather changes, moving objects, missing metadata, file formats and finite local storage. |
| P-Memory | Original captures, capture chronology, alignment versions, annotations and review decisions persist as the project's history. |
| Flow | Import → inspect metadata → align → compare → annotate → review → export. |
| Ledger | High-resolution images and derived layers consume disk space and processing time; local-first operation trades cloud convenience for user-controlled storage and compute. |
| Architecture / Stability | The project separates immutable source captures from replaceable derived alignments, comparison outputs and human annotations. |

No editor is assumed merely because a person approves an alignment or a program computes a transform. Approval is an explicit user action in the product, not an inferred Memory Prism mechanism.

## Product boundary

### In scope for the first release

- Import image files into a named project and preserve the original bytes.
- Organise captures by site, viewpoint and visit/session.
- Display original captures side by side, as a flicker comparison, and as a blended overlay.
- Estimate image alignment and show whether the estimate is trustworthy enough to review.
- Let the user correct alignment manually.
- Mark regions and attach dated notes such as “new crack visible”, “waterline moved”, “plant growth”, “temporary shadow”, or “uncertain”.
- Export a self-contained project archive and a human-readable change report with source-image references.

### Explicitly out of scope for the first release

- Automatic species/object recognition or claims about what caused a change.
- Cloud accounts, shared editing, maps and remote synchronisation.
- Automatic measurement of real-world distance or area without calibration.
- A general-purpose GIS or photogrammetry workflow.
- Destructive editing of original images.

This boundary keeps the first product focused on reliable visual comparison rather than attempting to solve every problem associated with field imagery.

## System states and data ownership

| Object | State or lifecycle | Ownership and rule |
|---|---|---|
| Project | Created → active → archived | Contains the project manifest and all project-relative references. |
| Capture | Imported → metadata reviewed → assigned to site/session | Original image is immutable within the project. A SHA-256 digest identifies its bytes. |
| Alignment | Proposed → accepted, manually adjusted or rejected → superseded | A transform is a derived claim about correspondence, not a modification of the source image. |
| Comparison | Generated → reviewed → exported | Always records the two or more source captures and alignment versions used. |
| Annotation | Draft → confirmed or marked uncertain → superseded | Remains anchored to a source capture and region; it is not silently moved when an alignment changes. |
| Export | Generated → verified | Includes enough provenance to identify source files and derived operations. |

The crucial distinction is between **a candidate difference** and **a confirmed observation**. Image subtraction can show pixel differences; it cannot decide whether those differences represent ecological growth, structural damage, a shadow, a camera shift or an object temporarily passing through the frame.

## Architecture

### Recommended first implementation

A local-first desktop application is the simplest way to support large image files, offline field use and explicit control over the originals.

| Layer | Initial choice | Responsibility |
|---|---|---|
| Desktop UI | Python + PySide6 | Project browser, image viewer, timeline, annotation tools and review states. |
| Image processing | OpenCV 4.x | Feature detection/matching, transform estimation, warping and comparison layers. |
| Image I/O | Pillow plus platform image codecs | Decode images, normalise orientation for display, inspect available metadata and preserve original bytes. |
| Project format | Directory package + versioned JSON manifest | Store project structure, source references, transforms, annotations and provenance without requiring a server. |
| Derived assets | Project-local files | Store thumbnails, aligned previews, masks and comparison renders separately from originals. |
| Export | JSON + CSV + HTML/PDF report, with project archive | Make results inspectable and portable outside the application. |

A database server is unnecessary for this product's first version. A versioned manifest and a directory package are adequate while projects remain single-user and local. If later usage demonstrates that the manifest becomes too large or concurrent editing is required, storage can be revisited rather than assumed up front.

### Image alignment strategy

1. Start with a conservative feature-matching workflow. OpenCV documents keypoint matching followed by findHomography with RANSAC to estimate a perspective transform from matched points. [Source 1]
2. Display the matched points, inlier count and a visual preview before accepting the transform.
3. Reject or flag estimates with too few spatially distributed inliers, excessive reprojection error, or obvious warped boundaries.
4. Allow manual anchor-point alignment when automatic matching is weak.
5. Keep the selected transform and its parameters as a versioned derived object. Never bake it into the original image.

A homography is not a universal solution. It models a projective mapping between planes; a scene with substantial depth, parallax, independently moving objects or changed camera position may not be correctly aligned by one transform. In those cases FrameTrace should expose the limitation, permit a restricted comparison region or leave the pair unaligned. It must not stretch an entire scene until it looks superficially similar.

### Annotation and interoperability

Represent each note as an annotation with a body and a target capture. The W3C Web Annotation Data Model provides a portable model for associating a body with a target and supports selectors for specific parts of resources. Its SVG Selector can describe a polygon or other region relative to the source image dimensions. [Source 2]

FrameTrace can keep richer local fields—review state, author label, confidence and links to comparison sessions—in its own project manifest, while exporting the interoperable annotation subset. The annotation must identify the original capture, not merely a transient aligned preview.

## Implementation plan

### Phase 1 — Project and source integrity

- Define a versioned project manifest.
- Implement project creation, import, site/session grouping and a capture list.
- Copy imported originals into the project, compute SHA-256 digests and make the source area read-only within the application's own workflows.
- Preserve available metadata as untrusted hints; allow the user to correct capture date, site and viewpoint.
- Add project reopen, backup and export before adding image analysis.

**Exit criterion:** a project can be moved to another computer, reopened, and its source captures can be verified against their recorded hashes.

### Phase 2 — Human comparison before automation

- Build side-by-side, flicker and opacity-blend views.
- Add zoom/pan synchronisation.
- Let users choose a pair or sequence of captures.
- Add a simple timeline with capture date, site and viewpoint.
- Provide a manual “not comparable” state.

**Exit criterion:** a user can inspect repeated captures and record a change without any automated image processing.

### Phase 3 — Alignment proposal

- Implement feature detection, descriptor matching and RANSAC homography estimation.
- Show matched points and a preview of the warped image.
- Add explicit accept, adjust and reject controls.
- Store the transform, algorithm version, parameters and source-capture hashes.
- Add manual anchor-point alignment as a fallback.

**Exit criterion:** no transform is applied to a comparison unless the user accepts it; rejected transforms remain inspectable but are not treated as valid.

### Phase 4 — Change layers and annotations

- Generate a difference image and opacity overlay only after alignment.
- Add brush, polygon and rectangle annotations.
- Give every annotation a state: candidate, confirmed, uncertain or dismissed.
- Add user-defined labels without forcing a fixed taxonomy.
- Keep annotations anchored to the original capture; show a warning if a new alignment makes their display position uncertain.

**Exit criterion:** a reviewer can distinguish raw pixel differences from confirmed observations and can trace each note back to its source capture.

### Phase 5 — Reporting and portability

- Generate a report containing original thumbnails, comparison views, annotations, dates, alignment details and unresolved warnings.
- Export the project manifest and annotations as JSON, a tabular CSV summary and a self-contained project archive.
- Add a project integrity check that verifies original-image hashes and reports missing files.
- Test import/export round trips.

**Exit criterion:** a recipient can inspect the report and identify exactly which source images and alignment versions support each observation.

### Phase 6 — Hardening and field trial

- Test on deliberately difficult image pairs: changed viewpoint, different focal length, strong shadows, seasonal foliage, rain, snow, moving people/animals, occlusion and partial scene reconstruction.
- Measure alignment failures and false candidate differences, not just successful demonstrations.
- Run a small supervised field trial with users photographing the same sites on multiple visits.
- Revise the workflow around observed failure points before adding machine-learning classification.

**Exit criterion:** the product's limits are visible and predictable on a declared test set; no claim is made that it reliably detects semantic change unless a separate evaluation supports that claim.

## Failure and recovery behaviour

| Failure | Required behaviour |
|---|---|
| Image cannot be decoded | Keep the imported source and report the decoding failure; do not silently skip it. |
| Metadata is missing or contradictory | Mark it unknown or ask for explicit correction; do not infer chronology from file names alone. |
| Automatic alignment is weak | Reject or mark as uncertain; offer manual anchors or an unaligned comparison. |
| Scene contains parallax or moving objects | Warn that a single transform may not represent the whole scene; allow a restricted region or no alignment. |
| New alignment changes annotation placement | Preserve the original annotation coordinates and mark the projected display position for review. |
| Derived image generation fails | Retain originals and the last accepted transform; allow the derived output to be regenerated. |
| Project is copied or restored | Recompute hashes and report missing or changed originals before trusting comparisons. |
| User deletes a note | Record a reversible tombstone or project-history event rather than erasing the only trace of a confirmed observation. |

## Verification plan

No code was implemented or run for this test. The following are acceptance tests for a future implementation:

1. Import the same image twice: the application detects identical bytes while allowing two capture records if the user intentionally assigns different context.
2. Import an image with no EXIF data: the user can enter a date and site without the software inventing either.
3. Compare two images differing only by a small translation: alignment should recover the shift and the overlay should show little residual difference.
4. Compare images with strong parallax: the system should expose a poor global fit rather than silently claiming a valid whole-scene alignment.
5. Compare images with moving people or foliage: local differences should remain visible as candidate changes, not be automatically classified as permanent change.
6. Reject an alignment: the comparison must not use it as an accepted transform.
7. Change an alignment after adding an annotation: the original annotation remains attached to the original capture and is flagged if its projected position is uncertain.
8. Modify an imported original outside the application: the integrity check detects the changed hash.
9. Export and reopen a project: capture identity, annotations, transform history and source hashes survive the round trip.
10. Delete or corrupt a derived preview: it can be regenerated from the preserved originals and transform record.

## Findings

- **[Design decision]** The central product value is not automatic object recognition; it is reliable, reviewable comparison of repeated images.
- **[Documented capability]** OpenCV provides feature matching and homography estimation with RANSAC, which is a useful starting point for some image pairs. It does not establish that one homography is appropriate for every scene.
- **[Documented standard]** W3C Web Annotation provides a source/target annotation model and SVG selectors for image regions, giving FrameTrace a route to interoperable annotations.
- **[Inference]** Source immutability, versioned transforms and annotations anchored to original captures are necessary to prevent derived processing from rewriting the evidence trail.
- **[Inference]** A human-reviewed candidate-difference workflow is a safer MVP than automatic semantic change claims.
- **[Open question]** Whether users need a desktop-only tool, a tablet field interface or later multi-user review should be settled through a small workflow trial, not assumed at architecture time.

## Observable design corrections

1. The initial product temptation was to make the software “detect what changed”. That overstates what pixel differences and image registration can establish. The invariant was tightened to preserve the distinction between candidate differences and confirmed observations.
2. A global homography was initially attractive as a universal alignment step. The design audit limited it to cases where its geometric assumptions are plausible and added manual alignment, restricted regions and explicit rejection.
3. It would be easy to store annotations only on the currently displayed aligned image. That would make their meaning dependent on a derived transform. The design instead anchors annotations to original captures and records projection uncertainty.
4. A server/database architecture would add deployment and sync costs without serving the single-user offline MVP. A project directory and versioned manifest are sufficient for the first implementation.
5. Automatic semantic labelling was removed from the first release. It would introduce a second, unvalidated claim layer before the basic comparison workflow is trustworthy.

## Sources

1. OpenCV 4.13.0 documentation, “Features2D + Homography to find a known object.” The tutorial demonstrates feature matching, findHomography with RANSAC and perspective transformation. https://docs.opencv.org/4.13.0/d7/dff/tutorial_feature_homography.html
2. W3C Recommendation, “Web Annotation Data Model.” The model describes annotations as bodies associated with targets and defines SVG selectors for image regions relative to source-image dimensions. https://www.w3.org/TR/annotation-model/

## Score sheet

**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided software-design plan  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Produces an implementation plan for a new software product rather than another infrastructure analysis. |
| IQ2 Mechanism and evidence | 2 | Grounds image alignment and annotation interoperability in current technical documentation. |
| IQ3 Evidence boundaries | 2 | Clearly separates documented library capability, design inference and unimplemented plan. |
| IQ4 Competing explanations | 2 | Camera movement, parallax, lighting and actual scene changes are treated as distinct causes of image differences. |
| IQ5 Next question or action | 2 | Provides phased implementation and acceptance tests that could be executed by a development team. |
| IQ6 Clarity and economy | 1 | A complete plan needs substantial detail; some implementation choices remain provisional. |
| **IQ total** | **11/12** | |

| Dim | MP-guided | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Concrete product and environment inventory precedes architecture. |
| MPF2 Proportionate selection | 2 | Only relevant concepts are used; optional lenses are not forced. |
| MPF3 Concept fidelity | 2 | Constraints, P-Memory, Flow, Ledger and Architecture remain distinct. |
| MPF4 No unsupported mechanism | 2 | No automatic editor, audit or semantic understanding is attributed to image processing. |
| MPF5 Source use | 2 | Framework/checklist consulted; OpenCV and W3C specifications checked. |
| MPF6 Reasoning audit used | 2 | Audit materially changed the product invariant, alignment scope, annotation anchoring and MVP boundary. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** This is an assistant-generated design synthesis, self-scored, same-context and unblinded. No prototype, usability study, benchmark or live image-registration test was run. Product requirements are a constructed scenario, not validated user research.

## Repository provenance

- Repository: `memoryprismv1/memoryprism`
- Branch base (current `main` when the branch was created): `17f92fbe6891d2b3e31de8e8fa8af1cd7f17518d` (commit timestamp `2026-12-12T09:35:15Z`).
- Framework/protocol cache: current `main` commit `17f92fbe6891d2b3e31de8e8fa8af1cd7f17518d`; retrieved `2026-12-13T09:23:00Z`.
- `tests/daily/README.md`: blob `04d295a20c67ff0774d89711c07a475616bf503e`; SHA-256 `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74`.
- `tests/daily/SCORING.md`: blob `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3`; SHA-256 `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79`.
- `skill/memory-prism/SKILL.md`: blob `23ce6795cee602ec2037cdd431ddf81fc8ae5480`; SHA-256 `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4`.
- `skill/memory-prism/references/checklist.md`: blob `1be28163166ea70104122ab2f3b6ebc73a92f98e`; SHA-256 `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095`.
- Records and index were created on branch `daily-tests/2026-12-13-assistant-only`; no files on `main` were edited directly.
