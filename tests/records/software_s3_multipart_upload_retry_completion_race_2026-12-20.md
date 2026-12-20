# Amazon S3 Multipart Upload: The Part Retry That Races With Completion

**Test ID:** MP-SOFTWARE-2026-12-20-01  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided condition  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Current AWS documentation; no live storage service or fault injection

## Scenario and operating invariant

A client uploads one large object to Amazon S3 using multipart upload. Parts are transferred in parallel. A network timeout causes a part retry while the client is preparing to complete the upload.

**Operating invariant:** the completed object must contain exactly the intended part version for every part position, in the intended order, and the client must know whether completion succeeded even if the response is ambiguous.

## Pre-research structural snapshot — fixed before external research

**Timestamp:** 2026-12-20T09:54:00Z

- **Unit:** one multipart upload, from initiation through completion or abort.
- **Entities and relationships:** upload identity, part numbers, part payloads, part acknowledgements, retry attempts, completion manifest and final object.
- **Provisional model:** the final object is assembled from a selected set of acknowledged parts. A retry may refer to the same part number but a different attempt. Completion must therefore bind to a definite part set, not merely to the fact that all client tasks have returned.
- **Competing hypotheses:**
  1. **Server-authoritative manifest:** completion uses the server-accepted part identifiers and rejects mismatches.
  2. **Client-authoritative manifest:** the client supplies the final part list; stale or incomplete client state can produce failure or unintended assembly.
  3. **Race-sensitive completion:** an in-flight retry can arrive after the client has decided the part set is complete, with provider-specific consequences.
- **Discriminating observations:** inspect whether completion requires per-part entity tags or checksums; test a retry that finishes before versus after completion; inspect what happens when completion is repeated or its response is lost.
- **Unknowns:** ordering guarantees, idempotency, stale-attempt handling and whether behaviour differs across providers.

### Selective MP inventory

| MP concept | Concrete feature in this question |
|---|---|
| Board | Storage service's upload lifecycle and API contract |
| Constraints | Part-number rules, completion requirements and upload state transitions |
| Flow | Part payloads and acknowledgements moving through retries into final assembly |
| P-Memory | The service's retained upload and accepted-part state |
| Ledger | Transfer cost, stored incomplete parts and cleanup obligations |

## Post-research update — what changed

The initial model correctly predicted that completion binds to a specific part set and that retry ordering matters. The AWS contract makes the identity rule concrete: a part is addressed by **upload ID plus part number**, and uploading a new part with the same number overwrites the previous part for that upload. The completion manifest must contain each part number and its corresponding ETag.

This confirms the client-manifest hypothesis more strongly than the server-authoritative alternative: AWS explicitly tells clients to maintain their own list of part numbers and returned ETags, and not to use a parts listing as the completion manifest. The listing omits parts that have not finished uploading.

A second, separate race emerged beyond the initial model: two distinct multipart uploads can target the same object key. In a versioned bucket, the current version is determined by which multipart upload was initiated most recently, even if an older upload completes later. This is a key-level concurrency problem, not a same-upload part retry problem.

## Documented S3 behaviour

### 1. Part number is a position, not a permanent attempt identity

An upload is initiated and receives an upload ID. Each part request includes that upload ID and a part number. S3 allows part numbers from 1 to 10,000. Re-uploading a part number overwrites the previous part at that position. The response returns an ETag and checksum information that the client must record. <Cite refs={["turn581006view3","turn581006view5"]}/>

**Implication:** a client cannot safely store only `partNumber → completed=true`. It needs to bind the position to the accepted response metadata for the particular attempt. If two attempts for the same part number overlap, the client must not assume which payload is now authoritative without reconciling the returned ETag against the completion manifest. The documentation describes overwrite behaviour but does not specify a general winner rule for concurrent same-number uploads; that ordering must not be invented.

### 2. Completion is a manifest operation

The `CompleteMultipartUpload` request supplies the upload ID and an ordered list of part-number/ETag pairs. S3 concatenates the listed parts in ascending part-number order. A missing part or ETag mismatch produces `InvalidPart`; a list not in ascending order produces `InvalidPartOrder`. <Cite refs={["turn581006view4","turn581006view3"]}/>

The `ListParts` result is not a safe substitute for the client's manifest: unfinished in-flight parts are absent, and AWS explicitly instructs clients to maintain their own list of part numbers and returned ETags. <Cite refs={["turn581006view3"]}/>

### 3. Completion responses have an ambiguity boundary

S3 can begin processing completion, send an HTTP `200 OK` header, and subsequently return an error embedded in the response body. A direct REST client must parse the response body; AWS SDKs handle this condition and apply configured error handling/retries. <Cite refs={["turn581006view4"]}/>

**Implication:** receiving response headers is not equivalent to observing a completed object. The client state machine needs a distinct “completion outcome unresolved” state until the response body or SDK result establishes success or failure.

### 4. A different upload can supersede the key

If two multipart uploads use the same object key in a versioned bucket, each successful completion creates a version, but the current version is selected by the upload's initiation time. An upload initiated later can become current even if it completes before an earlier-started upload. For unversioned buckets, other operations during the upload interval can also affect which object is observed. <Cite refs={["turn581006view5"]}/>

This is not solved by a correct per-upload part manifest. Object-key concurrency requires a separate overwrite/versioning policy.

### 5. Abort is not an instantaneous cleanup barrier

S3 documents that parts already in flight when an upload is aborted may still succeed or fail. AWS advises waiting for part uploads to finish before aborting if the goal is to free all part storage. Incomplete parts continue to incur storage charges until the upload is completed or stopped. <Cite refs={["turn581006view3","turn581006view5"]}/>

## State model and failure analysis

| State or event | What it establishes | What it does not establish |
|---|---|---|
| Part request sent | An attempt is in flight | That S3 accepted the intended bytes |
| Part response received | Client has the ETag/checksum for that response | That a later same-number retry will not overwrite the part |
| All worker tasks returned | Client workers have stopped | That the manifest contains the currently accepted ETag for every position |
| Completion request sent | Client submitted a manifest | That the object was successfully assembled |
| HTTP 200 headers received | S3 began or continued response processing | That the response body reports success |
| Completion result parsed | Client knows the operation result | That a concurrent upload to the same key did not affect the current visible version |

| Failure | Structural cause | Control or verification |
|---|---|---|
| Stale part included in manifest | Client records completion by part number only | Record each accepted ETag/checksum; freeze manifest only after all attempts settle |
| Retry overwrites intended part | Same upload ID and part number reused by overlapping attempts | Serialize attempts per part or reconcile the final accepted response before completion |
| Completion fails with InvalidPart | Manifest ETag does not match the accepted part, or part is absent | Reconcile the part response and manifest; do not infer success from task completion |
| Client reports success incorrectly | Embedded completion error is not parsed | Parse the full REST response or use an SDK that handles it |
| Older upload becomes current unexpectedly | Multiple upload IDs target the same key | Use versioning and explicit promotion/conditional-write policy; keep key-level concurrency separate |
| Incomplete part storage persists | Upload abandoned without completion or abort | Abort after all in-flight part requests have settled; configure lifecycle cleanup for abandoned uploads |

## Findings

1. S3's completion contract is manifest-based: the client supplies the part-number/ETag pairs that define the assembled object.
2. A part number identifies a position within an upload, not an immutable attempt. Reusing it overwrites the previous part.
3. A completed client task is not sufficient evidence that the manifest is current; in-flight and retry attempts must be accounted for.
4. A `200 OK` response header is not proof of successful completion; the response body must be interpreted.
5. Concurrent uploads to the same key introduce a separate version-selection problem. In versioned buckets, initiation time—not completion order—determines which upload's version is current.
6. Abort and cleanup must account for still-running part requests.

## Diagnostic test plan

In a disposable AWS test bucket, use a deterministic two-part object and instrument each attempt with its upload ID, part number, payload hash, ETag, request start/end and client manifest entry.

1. Upload part 1, retry part 1 with different bytes, then complete using the first ETag. Verify the documented mismatch failure.
2. Repeat with the second ETag and verify the final object checksum and bytes.
3. Delay a retry while the client prepares completion. Exercise both orders: retry settles before completion; completion is submitted while retry remains in flight. Record the service result rather than assuming a race winner.
4. Simulate a lost or ambiguous completion response; verify that the client parses the full result and reconciles object state.
5. Initiate two uploads to the same key in a versioned bucket and vary completion order. Verify which version is current against the documented initiation-time rule.
6. Abort with a part still in flight and verify cleanup only after that request settles.

This is a proposed test plan. No AWS bucket, client, upload or fault-injection test was run for this record.

## Limits

The findings are specific to Amazon S3's documented contract. Other object-storage providers may differ. The documentation establishes overwrite and completion-manifest rules but does not define a deterministic winner for two concurrent UploadPart attempts using the same upload ID and part number. The diagnostic test must observe that case rather than assume ordering.

## Sources

- AWS, “Uploading and copying objects using multipart upload in Amazon S3.” https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html
- AWS, “CompleteMultipartUpload API.” https://docs.aws.amazon.com/AmazonS3/latest/API/API_CompleteMultipartUpload.html
- AWS, “Uploading an object using multipart upload.” https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-upload-object.html

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Addresses retry/completion overlap and the intended-object invariant. |
| IQ2 Mechanism and evidence | 2 | S3 state, manifest, ETag and response semantics follow official documentation. |
| IQ3 Evidence boundaries | 2 | Documented rules are separated from the unspecified concurrent same-part winner. |
| IQ4 Competing explanations | 2 | Client manifest, server state, part retry and key-level upload races are separated. |
| IQ5 Next question or action | 1 | Test plan is diagnostic, but no live implementation or fault injection was run. |
| IQ6 Clarity and economy | 2 | State distinctions are explicit and operationally useful. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Pre-research model and inventory precede the documentation-derived analysis. |
| MPF2 Proportionate selection | 2 | Board, Constraints, Flow, P-Memory and Ledger each clarify a real feature. |
| MPF3 Concept fidelity | 2 | Persistent service state is not confused with a client manifest; constraints and flows remain distinct. |
| MPF4 No unsupported mechanism | 2 | No editor, translator or audit is invented. |
| MPF5 Source use | 2 | Checklist consulted; AWS API and user-guide claims checked against official documentation. |
| MPF6 Reasoning audit used | 1 | The post-research pass added the distinct same-key upload/version race and the response-body ambiguity; no live run tested them. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No demonstrated difference; only one condition was run.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no

## Repository provenance and pre-research audit trail

- Repository: `memoryprismv1/memoryprism`
- Main commit inspected before work: `5ac49dfb8279e4155eed9e337ef1abf3140a153c` (2026-12-19T09:26:13Z).
- Protocol/cache retrieval: 2026-12-20T09:54:00Z (UTC; 15:24 IST).
- Pre-research snapshot presented and fixed in the chat before any external domain search: 2026-12-20T09:54:00Z.
- External domain research began only after that snapshot. The snapshot above is retained verbatim in substance; the post-research section records changes rather than rewriting it.

| Cached file at main commit | Git blob SHA | SHA-256 |
|---|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` | `d69d5220b45d68920d3cc9e1778dc1e0ff17d022dddcadac7ebb3770b09a8e74` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` | `7f5045b4a3912ed1e951a79e6ac0b8b977fb70804074787d6454ab79d9bc9c79` |
| `tests/records/DEVELOPMENT_LOG.md` | `6b5d2169e4f7c6400e08083af94cba5a2008442d` | `not independently verified` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` | `74e60dd2eaa718bbb01d8fbe8d60b2a7a119c3efd32b0f52c356e5c6283158e4` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` | `2aee3a467798aa9e421947b0771968b745627aff938af59be51d26e3c624e095` |
| `tests/records/mast_seeding_tree_synchrony_2026-12-19.md` | `3b632cc4939445140c871480071ef4a0b1ccf635` | `not independently verified` |
| `tests/records/software_github_actions_concurrency_queue_semantics_2026-12-19.md` | `9115fbd619e714b9c104cbd26ea84e4303557d52` | `not independently verified` |

SHA-256 is reused only for four unchanged files whose Git blob SHAs match the previously verified cache. For the updated development log and the two latest records, the Git blob SHA is recorded but SHA-256 is marked unavailable rather than guessed. The topic index was checked through 19 December 2026. These are assistant-generated single-condition inquiries. No live river measurements, storage service, upload, or fault-injection test was run.
