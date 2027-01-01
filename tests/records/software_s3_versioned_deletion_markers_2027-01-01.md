# S3 Versioned Deletion: When “Delete” Does Not Remove the Data

**Test ID:** MP-SOFTWARE-2027-01-01-01  
**Date:** 2027-01-01  
**Run type:** Standards-grounded scenario  
**Conditions:** Single MP-guided design analysis  
**Context:** Same-context  
**Scorer:** Self  
**Blind:** No  
**Execution:** Standards/docs

## Scenario and operating invariant

A service stores user documents in an Amazon S3 bucket with versioning enabled. An application issues a normal object DELETE and reports the document as deleted. The storage bill and object counts do not fall as expected, and a later recovery request can still find an earlier version.

**Operating invariant:** The application must distinguish logical unavailability from permanent removal. A successful ordinary DELETE in a versioning-enabled bucket can create a delete marker while retaining prior object versions. The service must not claim irreversible erasure unless the required versions and markers have actually been removed and any applicable retention controls permit it.

## Selective pre-interpretation inventory

| MP concept | Concrete feature in this system |
|---|---|
| Board | A versioning-enabled S3 bucket, object key, lifecycle configuration, IAM permissions, Object Lock settings and any replication/backup arrangements. |
| Constraints | Versioning state, version IDs, Object Lock retention/legal holds, lifecycle eligibility and API permissions bound which state transitions are possible. |
| Flow | Uploads create versions; ordinary DELETE inserts a marker; version-specific DELETE removes a selected version; lifecycle actions process eligible objects asynchronously. |
| Accumulation Patterns | Repeated writes accumulate noncurrent versions; ordinary deletes accumulate delete markers; lifecycle rules may reduce one class while leaving another. |
| Ledger | Every stored version consumes storage and incurs applicable charges; lifecycle cleanup, inventory and audit operations also consume resources. |
| P-Memory | Version IDs and retained object versions preserve prior object states; a delete marker records the current logical-deletion state without erasing the prior bytes. |

## Relevant states and transitions

1. **Versioning enabled, object current:** a PUT creates a current version with a version ID. Previous versions remain as noncurrent versions.
2. **Ordinary DELETE without version ID:** S3 inserts a new delete marker. The marker becomes current; the previous data version becomes noncurrent. A normal GET behaves as if the object is deleted and returns 404, although prior data remains.
3. **Delete marker removed by version ID:** if an earlier data version remains, that older version becomes current again. This is a recovery operation, not permanent erasure.
4. **Specific data version deleted by version ID:** that selected version is permanently removed, subject to applicable retention restrictions. Other versions may still remain.
5. **Lifecycle expiration of current version:** in a versioning-enabled bucket, S3 generally adds a delete marker rather than permanently deleting the underlying current data version.
6. **Noncurrent-version expiration:** lifecycle can permanently remove eligible noncurrent versions. Expired delete markers require their own cleanup conditions; lifecycle processing is asynchronous.

The important state is not simply “object exists” or “object deleted”. There is a version hierarchy, and the current marker controls ordinary key lookup while earlier versions may remain retrievable by version ID.

## Failure and recovery behaviour

- **Application equates 204/success with erasure:** user-facing state can say deleted while recoverable bytes remain. The API result is not proof of permanent deletion.
- **Lifecycle expires current versions only:** delete markers and noncurrent versions can accumulate. AWS documents cases where object count rises after expiration because markers are added and prior versions remain.
- **Only the marker is removed:** an older data version can become current again. A cleanup process that removes markers without considering retained versions can unintentionally restore visibility.
- **Noncurrent versions are expired:** this is permanent removal of those versions and cannot be reversed through S3 version history.
- **Object Lock applies:** retention or legal hold can prevent permanent deletion of protected versions; ordinary DELETE may still add a marker without removing the protected data.
- **Lifecycle is delayed:** eligibility and physical completion are not the same instant. S3 Lifecycle actions are asynchronous; monitoring must observe completed actions rather than infer completion from rule age alone.

## Observability and controls

Track current-version count/bytes, noncurrent-version count/bytes, delete-marker count, lifecycle expiration events, Object Lock status and version-specific deletion outcomes. AWS documents S3 Event Notifications, server access logs, S3 Metadata journal tables and S3 Inventory as ways to inspect lifecycle actions and remaining objects.

The application should expose separate states such as **hidden/logically deleted**, **retained for recovery**, **permanently deleted**, and **deletion blocked by retention**. The exact product wording is an application design choice, but the underlying states must not be conflated.

## Diagnostic next test

In a non-production bucket, upload two versions of one key, issue an ordinary DELETE, then inspect the version list and normal GET result. Remove the delete marker by version ID and verify that the prior version becomes current. Next, delete a specific data version by version ID and verify that it no longer appears. Finally, test lifecycle expiration with current and noncurrent-version rules separately, recording event/inventory evidence and any Object Lock behaviour. This is a proposed test; no live bucket was accessed.

## Limits

This is an AWS-documentation-grounded design analysis, not a live S3 test. Exact lifecycle eligibility, Object Lock behaviour, replication interactions and permissions depend on bucket configuration. A successful request response alone is not a complete deletion audit.

## Sources

- AWS, “Deleting object versions from a versioning-enabled bucket.” https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html
- AWS, “Troubleshooting Amazon S3 Lifecycle issues.” https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-lifecycle.html
- AWS, “Managing delete markers.” https://docs.aws.amazon.com/AmazonS3/latest/userguide/ManagingDelMarkers.html
- AWS, “Retaining multiple versions of objects with S3 Versioning.” https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html

## Score sheet

**Run type:** standards-grounded scenario  **Conditions:** single MP-guided  **Context:** same-context  **Scorer:** self  **Blind:** no  **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Explains the apparent-delete versus permanent-removal distinction. |
| IQ2 Mechanism and evidence | 2 | Follows AWS documentation on markers, versions and lifecycle actions. |
| IQ3 Evidence boundaries | 2 | Explicitly states no live bucket test and configuration dependencies. |
| IQ4 Competing explanations | 2 | Separates marker insertion, version retention, lifecycle delay and Object Lock. |
| IQ5 Next question or action | 2 | Provides a reproducible non-production sequence with observable outcomes. |
| IQ6 Clarity and economy | 1 | Several S3 state terms are necessary but add operational density. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Concrete bucket and version states are mapped before interpretation. |
| MPF2 Proportionate selection | 2 | Selected concepts clarify storage and deletion state. |
| MPF3 Concept fidelity | 2 | Ledger, Flow, Accumulation and P-Memory remain distinct. |
| MPF4 No unsupported mechanism | 2 | No invented editor, audit or translator. |
| MPF5 Source use | 2 | Framework checklist consulted; AWS claims grounded in opened documentation. |
| MPF6 Reasoning audit used | 2 | Audit separated logical visibility, retained versions and irreversible deletion, and added Object Lock/lifecycle caveats. |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No baseline condition was run; no comparative claim.

**SCORES:** IQ_mp=11/12; MPF=12/12; scorer=self; blind=no
