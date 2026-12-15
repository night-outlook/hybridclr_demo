# LV07-R03 · Unity license stop

**ReturnRequired · release 07117866c spent · no retry.** The objective was to generate a current-source macOS arm64 Development build with Release C++ and Assembly Shadow enabled. Neither installation nor native compilation began. No Player ran. IR-R03-01 and IR-R03-02 remain open. H2 is pending.

## Evidence

- IR 943df8f5 verified source e180127b4 and rejected 27 invalid verify-copy inputs per mode. LV 8f17d1ce passed 15 focused and 566 checkout cases in each mode, four policy tests and fourteen observer tests without skips. Suites overlap. PI rehashed the six command logs.
- LV 9637d27b-9cdf-435e-b711-9d2c50ce59ec passed preflight and verify-copy. Both written copies matched SHA-256 `93269c58bc3b97990ef48ce21e9501ef257467f051d84393008cbfffe7169043`. Unity exited 1 before beforeInstall. Editor.log reported no valid Editor license. PI separately observed an entitlement warning and failed ULF update in the local licensing client log at 03:39:36 UTC. This observation is outside the sealed LV packet. The collector stopped with no checkpoint. LV reported a passing storage session in its handoff. IR did not independently verify that session state. Trial SHA-256 `bb9b44d90180961d88d2c678c6cc542156a6721ccd36b9750492c05581f3ff61`.
- IR ca360d04 reconciled the partial trial and raw roster. The supervisor constructed a new Context without setting predecessor_sha at settlement. Its failure did not establish a changed copy. PI verified the 91 logged hashes. Preserve both failures.
- LV c5305285-cfab-4271-845f-0fb8ca09ee40 performed a distinct read-only check. A preliminary trial shape/count read preceded locking. The authoritative check under a new lock verified both copies, trial, Editor log and both retained hashes. Inventory SHA-256 `2fb33368085cea91ae4ac7b8d0a7a21680b9d064262b20521ba8ed6ab8e836bf` covers 76 entries with 255,654 total bytes read including 5,008 bytes of original preflight stdout. PI rehashed the inventory, script and streams. This later observation cannot establish uninterrupted historical custody.

## Follow-up checks

IR f4822922 passed the settlement source delta at 71738dbe6 and the later inventory within the assigned scope. LV 52921c07 ran 15 focused cases and 566 checkout tests per mode, four policy tests and fourteen observer tests with no skips. PI rechecked the six command receipts and stream hashes. No new generation was authorized.

## Disposition

Keep all 77 roots. Measured pool 16,993,841,152 bytes plus the existing 897,024-byte charge equals 16,994,738,176 bytes. Ordinary cap 17,179,869,184 bytes. Audit 8,192 and partial trial 339,968 bytes are included. External 8,192 bytes are separate. No cleanup credit. The audit, trial and external paths are occupied.

The new read-only settle phase takes the same arguments and preflight digest as generate. It validates the original lease and predecessor before sampling, handles both audit-only and trial-present states and never starts a build. It is source-only and cannot reactivate this release.

Before a successor, verify Editor entitlement, bind the 77-root inventory and occupied paths, use new reservations and review the storage plan and source independently. Require a new release and locked admission. Keep the separate supervised native and runtime evidence requirements.
