# Filesystem Rename: Atomic Visibility Is Not Crash Durability

**Test ID:** MP-SOFTWARE-2026-12-09-01  
**Date:** 2026-12-09  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided inquiry  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

An application updates a file by writing a temporary replacement and renaming it over the old pathname. Other processes must not observe a half-written replacement. The application also expects the new version to survive power loss after the update reports success.

**Invariant:** concurrent readers should see a valid namespace transition, while a successful durability boundary must ensure the required file data and directory-entry changes have reached persistent storage. These are separate guarantees.

## Selective Memory Prism inventory

| MP concept | Concrete feature |
|---|---|
| Board | Operating-system namespace, filesystem implementation, mount options, storage device/cache, concurrent readers and crash model |
| Constraints | Same-filesystem rename requirement; namespace atomicity; write ordering and persistence rules; hardware must honour flushes |
| Editors | Filesystem journal/recovery and explicit synchronization operations determine which pending changes are made durable and which state is reconstructed after a crash |
| P-Memory | Persistent inode, directory-entry and journal state encode the namespace and file version that survive reboot |
| Flow | Application writes data, requests fsync, renames a directory entry, then synchronizes the parent directory; kernel and device move dirty state toward storage |
| Accumulation | Dirty page-cache data, pending metadata changes and journal transactions accumulate before persistence |
| Ledger | Durability costs synchronous I/O and latency; applications spend extra writes and flushes to reduce the amount of acknowledged work that can be lost |

## Mechanism and evidence

### 1. Atomic visibility is about concurrent namespace observers

On Linux, rename() atomically replaces an existing destination pathname: another process looking up that destination does not observe an intermediate point at which it is missing. Open file descriptors referring to the old file remain valid. This is a namespace guarantee for a running system.

It does not mean that every byte of the new file has been committed to non-volatile storage, nor that the rename's directory-entry update has survived a sudden power cut. “Atomic” describes what concurrent observers can see during the operation; it is not a synonym for “durable”.

A rename between different mounted filesystems cannot provide this same operation; it normally fails with EXDEV, and a copy-then-unlink fallback is a different, non-atomic protocol.

### 2. File data and directory entries are different persistence objects

Linux fsync(fd) flushes modified file data and associated metadata. The fsync(2) manual explicitly warns that this does not necessarily persist the entry in the containing directory; the application must also fsync() a file descriptor for that directory.

A common robust replacement sequence on a local filesystem is:

1. Create a temporary file in the destination directory.
2. Write the complete new contents and check write errors.
3. fsync() the temporary file.
4. rename() the temporary file over the destination.
5. fsync() the parent directory.
6. Report the replacement as durably committed only after the required synchronization calls succeed.

The file sync makes the replacement's contents durable before the name is switched. The directory sync makes the namespace update durable. If a rename moves an entry between two directories, both the source and destination directory updates may need synchronization. Exact guarantees still depend on the filesystem and storage stack; the application must follow the target platform's documented semantics.

### 3. A crash between rename and directory sync exposes the gap

Suppose the temporary file was written and fsync() succeeded, then rename() returned successfully, but power failed before the parent directory was synchronized. Running processes saw the new name atomically. After reboot, however, the namespace change may not be durable. What is recovered depends on filesystem crash-consistency guarantees and implementation.

CrashMonkey/Ace found real Linux filesystem crash-consistency bugs. One reported btrfs workload created A/bar and synchronized it, created B/bar, renamed B/bar over A/bar, then created and synchronized sibling A/foo and synchronized directory A before a simulated power loss. On the tested kernel (4.16.0-041600-generic), recovery lost both the destination A/bar and source B/bar: the rename did not take effect, but the destination was deleted. The sibling-file sync is a useful warning that persistence dependencies can be non-local.

This is a specific historical btrfs bug/workload, not a claim that current btrfs versions or all filesystems routinely lose both files. The general lesson is that an API's intended guarantee and a filesystem's crash-recovery implementation must both be verified.

### 4. close() and process termination are not durability barriers

Closing a file descriptor is not a substitute for fsync(). Nor does killing the application with SIGKILL simulate power loss: the kernel and device remain running and may continue flushing cached data. A meaningful crash-consistency test must interrupt the storage system at controlled persistence points or use a crash-testing framework that reconstructs the on-disk state.

Hardware write caches, controller behaviour, filesystem mode and mount options also matter. If a device falsely reports that a flush has completed, the application cannot manufacture durability above it.

## Failure-state table

| State at interruption | What was established | What remains uncertain |
|---|---|---|
| Temp file written, no file fsync | Data was accepted by the kernel | Contents may be incomplete or absent after power loss |
| Temp file fsync returned, rename not run | New file data and its inode metadata were synchronized | Temp pathname durability still depends on its directory entry |
| Rename returned, parent directory not synced | Running processes observed the atomic namespace replacement | Whether the new pathname survives crash |
| Temp file synced, rename returned, parent directory synced | Application requested persistence of data and namespace update | Still depends on filesystem/device honoring documented sync semantics |
| Cross-directory rename, only one parent synced | One directory's metadata was synchronized | The other side of the move may not be durable |

## Finding

Atomic rename and crash durability solve different problems. Rename protects concurrent namespace observers from seeing a half-transition. File fsync() protects the replacement's contents. Directory fsync() protects the pathname change. A correct update protocol must establish all required persistence boundaries, and its guarantees must be tested on the actual filesystem and storage stack.

## Diagnostic test plan

Use a disposable virtual machine or crash-consistency test harness with a known filesystem and mount configuration. For each trial, write a versioned temporary file, synchronize it, rename it over an existing file, and inject a simulated power loss at each persistence boundary. After recovery, verify file contents, inode identity where relevant, and the presence/absence of both old and new pathnames against the intended invariant.

Include variants with no sync, file sync only, directory sync after rename, and a rename between two directories with both parent directories synchronized. Record filesystem type, kernel version, mount options, device/cache configuration and every returned error. A process-only SIGKILL test is insufficient because it does not discard kernel page cache or simulate a storage power cut.

No live filesystem or crash-injection test was run for this record.

## Observable decision trail
1. Initial shortcut: treat atomic rename as meaning the replacement is safely saved.
2. API check: Linux rename(2) defines atomic replacement for concurrent pathname lookup; it does not promise stable-storage durability.
3. Persistence correction: fsync(file) and fsync(parent directory) cover different state; syncing file contents alone does not necessarily persist the name.
4. Crash-evidence check: the reproduced btrfs workload lost both the destination and source pathname after rename; a sibling-file sync preceded the crash.
5. Test-boundary correction: SIGKILL tests process failure, not power-loss persistence; use a storage crash harness and record the actual filesystem/device configuration.

This is an ordered summary of observable research decisions, not a verbatim internal-reasoning transcript.

## Sources
1. Linux man-pages, rename(2), Linux man-pages 6.18 (2026-02-08). https://man7.org/linux/man-pages/man2/rename.2.html
2. Linux man-pages, fsync(2), Linux man-pages 6.18 (2026-02-08). https://man7.org/linux/man-pages/man2/fsync.2.html
3. Mohan, J. et al. (2018), “Finding Crash-Consistency Bugs with Bounded Black-Box Crash Testing,” OSDI 2018, pp. 33–50. https://www.usenix.org/conference/osdi18/presentation/mohan
4. CrashMonkey/Ace, “New bugs reported by CrashMonkey and Ace,” Bug 1: File lost during rename (btrfs, kernel 4.16.0-041600-generic). https://github.com/utsaslab/crashmonkey/blob/master/newBugs.md

## Repository provenance
- Repository source retrieval: 2026-12-09T08:25:00Z was a manually entered timestamp in the earlier draft, not a tool-recorded retrieval time. It is withdrawn and must not be treated as verified.
- Main commit used for the cached framework/protocol files: a4433ab30d0f641e3a4b54e097468148ad394145.
- Cached Git blob SHA / SHA-256 values for protocol and framework files are retained from the initial cache; SHA-256 values were not recomputed in this rerun.
- Record revised on branch `daily-tests/2026-12-09-assistant-only`; see PR #47 history.

## Score sheet
**Run type:** assistant-generated synthesis  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Separates atomic namespace visibility from crash durability |
| IQ2 Mechanism and evidence | 1 | Uses Linux manuals and crash-consistency research |
| IQ3 Evidence boundaries | 2 | API guarantee, implementation bugs and untested platform details separated |
| IQ4 Competing explanations | 2 | Distinguishes lost data, lost namespace update and filesystem-specific recovery |
| IQ5 Next question or action | 2 | Crash-injection plan tests each persistence boundary |
| IQ6 Clarity and economy | 1 | Several persistence layers make this dense |
| **IQ total** | **10/12** | |

| Dim | MP-guided | Note |
|---|---:|---|
| MPF1 Inventory first and concrete | 2 | Concrete inventory precedes interpretation |
| MPF2 Proportionate selection | 2 | Concepts selected for actual persistence path |
| MPF3 Concept fidelity | 2 | Flow, Accumulation and Ledger distinguished |
| MPF4 No unsupported mechanism | 2 | No invented audit or translator |
| MPF5 Source use | 2 | Checklist/skill consulted; official manuals and crash study checked |
| MPF6 Reasoning audit used | 2 | Corrected atomicity-as-durability and SIGKILL-as-power-loss shortcuts |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 Yes · F2 No · F3 No · F4 No · F5 No · F6 No  
F1 applies: the Linux manual pages and cited research were not independently opened and checked during this rerun. IQ2 is capped at 1; the earlier IQ2=2 and IQ total 11/12 are invalid under the rubric.  
**Difference claimed?** No comparison condition; no performance difference claimed.

**Limitations:** Single assistant-generated documentation/literature synthesis; self-scored, same-context and unblinded. Source verification is incomplete (F1). No live filesystem, power-loss simulation or crash-injection harness was run.
