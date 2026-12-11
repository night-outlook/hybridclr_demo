# Independent review request for attempt store accounting

**D5B-P01-ATTEMPT-STORE-R01 · Primary Implementation → Independently Review**

Assess the Web test implementation, derivations and evidence for the G1 six-file store portion of F07. This concerns Qualify and Call. The observation result uses a separate helper. The reviewed G1 and earlier packets are unchanged.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Continue with [private I/O acceptance](PRIVATE_IO_ACCEPTANCE.md), [consumption checks](CONSUMED_REVIEW_CHECKS.json), [accounting](ACCOUNTING.md), [replay](REPLAY.md), [source and evidence pins](SOURCE_HOST_EVIDENCE.json), [run record](RUN.json), [expected rows](STORE.tsv), [state](STATE.json), [preservation](PRESERVATION.json), [repository identities](REMOTE_STATE.json) and [publication contract](PUBLICATION_CONTRACT.json).

| Identity | Commit | Tree |
| --- | --- | --- |
| Independent private I/O return B | `409e4f76633c58cb5c861e2eafede6c8858c08a9` | `80f57339540e2d08fd0eb10c1cf8d720d9b54028` |
| Web test source P | `113d5bda94e447172476ebef5190585395cb4fed` | `0ded2daad198ed7699bafe160202f31db8020d5d` |
| Evidence H | Use externally verified handoff commit | Verify its supplied tree and sole parent P |

1. Verify the B → P → H single-parent chain, three source additions, twelve further additions, both entry-point prefixes, exact previous suffixes, modes, pins and retained state. Compare Primary's acceptance against the [independent findings](../D5B_P01_PRIVATE_IO_BUDGET_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json).
2. Derive operation and guard counts from `store.c` and `store.h` independently. Check shared counter and clock continuity, worker iteration limit, idle cancellation and exhaustion, file and directory effects, last-write and final-close boundaries. Track slot transfer, known and uncertain close, unattempted and unresolved descriptors, consumption and partial effects before a guard refusal. Check prepared versus cumulative final results.
3. Reconstruct record lengths and hashes independently. Check clean and fault branches, zero-length streams, event layout, maximum interface versus driver counts, Linux and Darwin differences, and the [original reservation](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md). Verify the conditional nature of a candidate receipt and the limits of a successful store result.
4. Inspect the three new sources and all operation substitutions before replay. Verify both configurations twice against all 484 rows and 24 fields. Add bounded independent synthetic cases, for example different transfer splits, other interrupted writes, clock boundaries or alternate valid snapshots. Check that equal bytes, a complete file sync mask or a retained record alone cannot grant a decision or retry.

Return **PassAttemptStoreSourceOnly** or **ReturnRequired** with specific findings, independently checked identities, calculations, bounded Web reproductions, limitations and preservation evidence. Publish a fresh sibling independent review packet, verify the remote return, hand back to Primary Implementation and stop.

Only Web Linux synthetic tests and source inspection are in scope. No real storage target, release build, supervisor or reader execution, provider outreach, private inspection, Local assignment or Mac activity. G2 stays blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. F01–F13 and all 25 actual RA/CQ rows remain open. PE-02 independently required.
