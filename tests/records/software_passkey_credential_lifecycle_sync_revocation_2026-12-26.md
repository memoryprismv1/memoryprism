# Passkey Credential Lifecycle: What Changes When a Credential Syncs?

**Test ID:** MP-SOFTWARE-2026-12-26-01  
**Run type:** Standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

**Repository:** `memoryprismv1/memoryprism`  
**Main commit:** `590150c157119d1872a4dca4f6d043ff06c18fca` (2026-12-25T13:04:17Z)  
**Retrieved:** 2026-12-26T14:08:00Z  
**Fetched-file Git blob provenance:**

| File | Blob SHA |
|---|---|
| `tests/daily/README.md` | `04d295a20c67ff0774d89711c07a475616bf503e` |
| `tests/daily/SCORING.md` | `0b4f359fdeefdcdc55d55b94a94e8c8d801280a3` |
| `skill/memory-prism/SKILL.md` | `23ce6795cee602ec2037cdd431ddf81fc8ae5480` |
| `skill/memory-prism/references/checklist.md` | `1be28163166ea70104122ab2f3b6ebc73a92f98e` |
| `tests/records/DEVELOPMENT_LOG.md` | `7f79be02557618674a74fe8749ce2c8363b95c09` |

## Scenario

A service supports passkey sign-in on phones, laptops and security keys. A user creates a passkey on one device, later sees it available on another through a sync provider, then removes a device or reports it lost. The service must decide what credential state it trusts and how account recovery and revocation work.

## Operating invariant

A successful authentication must be verified against a credential registered to the correct account and relying party. A credential's ability to sync, its current backup state, its presence on a device, and its server-side registration/revocation are distinct facts. A change in one must not silently be treated as proof that the others changed.

## Selective MP inventory

| MP concept | What I identify in this query |
|---|---|
| Board | Relying-party service, user account, authenticator(s), browser/client, credential-sync provider and recovery channel. |
| Constraints | WebAuthn challenge/origin/RP-ID checks, signature verification, credential backup properties and account recovery requirements. |
| Flow | Registration challenge/response and later authentication assertion; credential metadata and revocation events flow to the service. |
| P-Memory | Stored credential ID, public key and account association persist between sign-ins; a synced credential may become available on another authenticator. |
| Identity | Credential-to-account association is a security boundary. Device labels are metadata, not account identity. |
| Ledger | Recovery options, additional authenticators, support burden and security exposure are ongoing costs; losing the only usable credential can strand an account. |

## Credential states

WebAuthn distinguishes two flags:

- **Backup eligibility (BE):** set when the credential is created and must not change. BE=1 means backup-eligible (multi-device); BE=0 means single-device.
- **Backup state (BS):** whether a backup-eligible credential is currently backed up; it can change. BE=1/BS=0 means eligible but not currently backed up; BE=1/BS=1 means currently backed up. BE=0/BS=1 is invalid.

These flags do not identify the sync provider, prove that a particular second device is available, or establish server-side revocation. Backup eligibility is a property; backup state is a changing status.

The relying party stores the credential public key and credential identifier with the account. Authentication is verified against the registered public key and relying-party context; it is not based on trusting a device name or a user's claim that a passkey has synced.

## Failure and recovery behaviour

| Event | What changes | What must not be assumed |
|---|---|---|
| Passkey created | Service registers credential ID and public key after valid registration. | That it is backup-eligible unless authenticator data says so. |
| Eligible passkey syncs | BS may change; another authenticator may gain access to the credential. | That the relying party receives a separate notification or every device is synchronised. |
| Device lost | User may lose access to a device-bound credential; a synced credential may remain usable elsewhere. | That loss automatically revokes the server-side credential. |
| User removes a passkey | Local authenticator or sync-provider state may change. | That local deletion necessarily reaches the relying party or revokes its registration. |
| User reports compromise | Service should revoke the credential registration and record the event. | That deleting a local copy alone is sufficient incident response. |
| Last usable credential removed | User may lose ability to authenticate. | That recovery can safely be improvised afterwards. |

A sound account-management flow should require recent reauthentication before adding/removing authenticators or changing recovery methods; allow more than one authenticator or a protected recovery path; notify the user through an existing trusted channel when credentials are added or removed; and revoke the server-side registration when the user removes it through the service or reports compromise. Before removing the final usable method, verify that another authentication or recovery route remains.

Credential counters and backup flags are not universal device identifiers or definitive compromise signals. Synced credentials break the assumption that one credential maps to one physical device. Use WebAuthn verification requirements and the service's threat model rather than inventing device-level guarantees from these flags.

## Diagnostic integration test plan

1. Device-bound credential registration (BE=0, BS=0).
2. Backup-eligible registration before backup (BE=1, BS=0).
3. Same credential after backup-state change (BE=1, BS=1).
4. Invalid BE=0/BS=1 input handling.
5. Authentication from a second authenticator where the synced credential is available.
6. Server-side revocation followed by an attempted assertion using the formerly registered credential.
7. Removal of the last usable credential with and without an alternative recovery route.
8. Notification and audit-event delivery after credential addition, removal and compromise report.

Expected invariant: an assertion from a credential the service has revoked must not authenticate the account. Also verify that losing one device does not revoke unrelated credentials or silently remap a credential to another account.

## Limits

- WebAuthn specifies credential/authenticator semantics, not a sync provider's complete replication, recovery or notification behaviour.
- The relying party cannot infer that all synced copies have been deleted merely because it revoked its own credential record.
- There is no universal acceptance policy for syncable credentials; assurance requirements and recovery risk differ.
- Standards-grounded design analysis only. No browser, authenticator, sync provider or service was implemented or tested.

## Sources

- W3C, *Web Authentication: An API for accessing Public Key Credentials, Level 3*, credential backup eligibility and backup state. https://www.w3.org/TR/webauthn-3/
- NIST SP 800-63B-4, *Digital Identity Guidelines: Authentication and Authenticator Management*. https://pages.nist.gov/800-63-4/sp800-63b.html
- OWASP, *Passkey Security Cheat Sheet*, credential lifecycle, revocation and recovery. https://cheatsheetseries.owasp.org/cheatsheets/Passkey_Security_Cheat_Sheet.html

## Score sheet

**Run type:** standards-grounded scenario · **Conditions:** single MP-guided design analysis · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** standards/docs

| Dim | MP-guided | Note |
|---|---:|---|
| IQ1 Engages the question | 2 | Models creation, sync, loss and revocation. |
| IQ2 Mechanism and evidence | 2 | Uses WebAuthn/NIST distinctions; scope explicit. |
| IQ3 Evidence boundaries | 2 | Protocol guarantees separated from sync-provider behaviour. |
| IQ4 Competing explanations | 1 | Separates loss, local deletion and server revocation; no provider-specific architecture comparison. |
| IQ5 Next question or action | 2 | Concrete integration matrix with expected invariant. |
| IQ6 Clarity and economy | 2 | Distinct states explained without requiring MP vocabulary. |
| **IQ total** | **11/12** | |
| MPF1 Inventory first and concrete | 2 | Inventory precedes analysis. |
| MPF2 Proportionate selection | 2 | Identity and Ledger included because they change the design. |
| MPF3 Concept fidelity | 2 | Constraints, Flow, P-Memory, Identity and Ledger distinct. |
| MPF4 No unsupported mechanism | 2 | No autonomous audit or sync behaviour inferred from flags. |
| MPF5 Source use | 2 | Consulted the current Memory Prism skill and checklist; interpretation follows the source. |
| MPF6 Reasoning audit used | 1 | Sharpened device/credential/server-state separation; no alternative architecture tested. |
| **MPF total** | **11/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No comparison condition; no performance difference claimed.

SCORES: IQ_mp=11/12; MPF=11/12; scorer=self; blind=no
