# Independent review of the G1 attempt store

**PassAttemptStoreSourceOnly** · D5B-P01-ATTEMPT-STORE-R01 · 2026-12-11

**Return to Primary Implementation.** No material finding or required correction. The pass covers the six-file Qualify and Call accounting, Web synthetic tests and evidence for part of F07. Observe uses a separate helper. Operational G2 remains blocked.

The decisive distinction is between retained bytes and a live result. **103 failed cases produced the same six lengths and concatenation digest as the complete reference Call.** In two of those failures all eight descriptors were known closed and all six file sync bits were set. The final clock checks still refused completion. Neither retained data nor a successful store result can independently establish acceptance.

[Request](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings](FINDINGS.json) · [Evidence index](INDEPENDENT_EVIDENCE.json) · [Reproduction](REPRODUCTION.md)

## Identity and preservation

The requested branch is `codex/assembly-shadow-r01b-h1` in `night-outlook/hybridclr_demo`. I read the two project entry points at H first. All four incoming remote heads matched the handoff. [Identities](IDENTITIES.json) records the checked pins, parent edges, scope and previous acceptance. I rechecked the retained connector write proof. Only the demo review directory is in this return.

| Object | Commit | Git tree |
| --- | --- | --- |
| B · accepted private I/O review | `409e4f76633c58cb5c861e2eafede6c8858c08a9` | `80f57339540e2d08fd0eb10c1cf8d720d9b54028` |
| P · tests | `113d5bda94e447172476ebef5190585395cb4fed` | `0ded2daad198ed7699bafe160202f31db8020d5d` |
| H · evidence | `d71ddb86a026193d86f71704a5dd8763b84c6cd6` | `0be8e284e9a7c3f8f9328db146b9e7ee7f0e71f7` |

P has sole parent B and adds three files. H has sole parent P and adds twelve files. Its only modifications prepend 1,424 bytes to README and 2,459 to WEB_TO_LOCAL. Both earlier files survive as exact suffixes. All 17 paths have mode 100644. The [contract](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/PUBLICATION_CONTRACT.json) matches the changes and 16 pins. I pinned the contract separately. All seven source inputs and five context inputs match P and H. The checks subtree is `5fdd70caa4018398f8c6081fae430c9969a63475` at both commits. H's packet tree is `9999ab59b73a8dfbbde03c2aaa4c520250db2be1`. All 28 retained Git objects and 47 inherited fields match, including the accepted work and Local-owned records within the preserved trees.

The [private I/O acceptance](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/PRIVATE_IO_ACCEPTANCE.md) agrees with [B's findings](../D5B_P01_PRIVATE_IO_BUDGET_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) and index. I checked that earlier chain, its 19 original changes, 15 review additions, 14 indexed artifacts, input identities, recorded 48 commands and 96 stream pins, retained tables and 16 bounds. Primary recorded the earlier rerun. This review checked that evidence without rerunning prior suites. PassPrivateIOBudgetSourceOnly stands. The 2,097,155-attempt private pipe bound leaves 125 in its own context. The 403,907 tighter validated Observe bound, 409,331 conservative bound and 422,770 internal walk retain separate meanings. FD3 still permits 524,288 bytes plus its probe.

## Web Linux results

Before replay I inspected the runner, oracle and model. Only the store object substitutes getuid, open, openat, mkdirat, fstat, fstatat, write, fsync, close and nanosleep. Its clock is an injected callback. The model supplies memory files, synthetic identities and sequential publication. The runners check the substitute symbols, absence of the original operations and fcntl among undefined symbols, and public project symbols before execution. No driver or operational entry point was linked.

| Per native execution | Rows × fields | Complete | Prepare failures | Final-result failures | Runs at -O2 | Runs at -O1 with ASan and UBSan |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Submitted schedules | 484 × 24 | 39 | 214 | 231 | 2 | 2 |
| Independent schedules | 47 × 32 | 15 | 6 | 26 | 2 | 2 |

Final-result failures include idle exhaustion and cancellation without a finalize job. Expected refusals counted as matches. Every submitted run matched all 11,616 fields, including the changes across 32 depths, 138 operation positions, 281 guard positions, 20 named controls and 13 roster cases. [The full run](raw/run.json) matched H byte for byte, including all 18 commands and 36 stream pins. Separate oracle table and bounds runs matched. The 65,070-byte [table](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/STORE.tsv) has SHA-256 `fa3febcf4c0b55e64220cf0e6b2e1f9844fc1ebe37eb10f455b4c49ff66bbf72`.

The [independent schedules](checks/edges.c) reuse the simulated filesystem to isolate the variables under test. All 14 [supplemental commands](raw/supplement.json) succeeded with empty stderr. All four executions matched the same 8,717 bytes. A [separate checker](checks/compare.py) uses the frozen C format literals, independent field values, byte packing and operation accounting. It imports neither submitted Python module. It reconstructed all 531 rows, including each surviving byte prefix, and all 18 [bounds](CALCULATIONS.json). Both checked builds disable leak detection.

## What the counter includes

Source references below are relative to `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1`, tree `81b902e7f0b19690be5b9bcb0369de157712286f`. Let C count 1–32 components beyond root. Let A be zero on Linux and one for the additional Darwin ordinary-file sync. Each W counts write attempts for that file, including EINTR.

| Completed stage | Opens | mkdir | Stat calls | Closes | fsync | Full sync | Writes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Prepare | C + 8 | 1 | 3C + 32 | C | 3 | A | W₀ |
| Finalize increment | 0 | 0 | 53 | 8 | 7 | 5A | ΣW₁…₅ |

- **Prepare = 44 + 5C + W₀ + A.** In store.c lines 271–359 and 438–480, opening and checking root plus the held parent costs three. Each component adds a name check, open, two more checks and old-parent close. The new directory costs five and six exclusive file opens with checks cost 24. The consumption file adds W₀, four checks and its syncs. Two directory syncs and five final checks finish prepare.
- **Finalize adds 68 + ΣW₁…₅ + 5A.** Lines 362–410 and 623–651 give five initial checks, then six checks and one ordinary fsync per remaining file plus writes and any full syncs. The tail adds fifteen checks, six file closes, two directory syncs, three checks and two closes. From the last manifest write, even a full transfer leaves 5 + A for that file and 28 more operations.
- **The published final total is cumulative, 112 + 5C + ΣW + 6A.** At depth four the reference uses 65 prepare operations and 73 more, totaling 138. Empty files skip writes but retain checks and syncs. With full 4,096-byte chunks the six ceilings allow 1 + 9 + 2 + 4 + 1 + 1 attempts, giving at most 290 Linux or 296 Darwin operations at depth 32. With one-byte progress and no EINTR the conservative totals are 59,157 and 59,168. The Linux unit fixture actually used 58,670 writes and 58,942 operations.

The single 131,072-operation budget excludes getuid, copying, hashing, formatting, atomics, clock calls, sleeps and other subsystems. No wall-time or whole-process limit follows. In the independent split test 257-byte progress took 39 writes. With 509-byte progress and 14 mid-transfer interruptions, 36 attempts delivered the same bytes. An interrupted write consumes its slot and both samples. A zero return fails with EIO. In the two-stage limit pair 50,000 prepare interruptions plus 80,934 receipt interruptions fit exactly. One more receipt interruption removes the last parent close. Both results report 131,072 operations and 262,149 samples. The prepared count in each remains 50,065.

## Clocks, consumption and descriptor disposition

Store.c lines 152–219, 438–480, 620–670 and 690–786 preserve the operation counter and last good sample across jobs. A complete prepare with p operations takes 2p + 2 samples. Finalize with f additional operations adds 2f + 3, including the guard after formatting. A cap refusal still takes its before sample and skips at least the trailing guard. **262,149 samples** bounds the combined path. Using all slots in prepare can still publish consumed with 131,072 operations. Finalize then fails on its first attempted admission. Adding one more interruption during prepare leaves consumed clear at the same cumulative count.

Each guard rejects zero, UINT64_MAX and regression before replacing history. The job deadline, any tighter cutoff and applicable fault and kill bounds use the earliest limit. Equality fails. Cancellation and fault consistency follow. The prepare, active, fault and kill maxima of 120, 300, 10 and 5 seconds respectively allowed the exact upper values in the model. One extra nanosecond was refused. These are bounds relative to their respective origins. A final deadline equal to snapshot time is invalid. Regression across jobs fails against the previous prepare sample. Invalid final samples preserve the last good value 210.

The worker shares 1,048,576 iterations. Each nonbreaking iteration requests one 1 ms sleep, including successful prepare and the last idle iteration. The simulated sleep always returns EINTR without delaying or retrying. A completed pair can request 1 through 1,048,575 sleeps. Idle cancellation after sleep three produced cancellation with zero operations. Cancellation or first submission on the final sleep instead produced exhaustion with zero operations. Preparing on the last iteration consumed the attempt and left eight unresolved slots even with finalization queued. A prepare failure publishes its own result only.

**Creation and consumption.** The directory uses creation bit 0. Files use bits 1–6. Of 136 submitted rows with creation but consumed clear, 22 already had file zero's sync bit. Guards 132 and 133 leave exactly the same 1,221 attempt bytes, durable mask 1 and unresolved mask 255. Consumption changes from zero to one only after prepare's last successful guard. The record can already say ConsumedNoRetry before that acknowledgement. In the partial attempt and partial manifest cases the one-byte write survives deadline refusal. At guard 214 even all 9,691 reference bytes survive with sync mask 31. No outcome confers retry, reset, cleanup or reuse.

**Descriptor slots.** Slots 0 and 1 hold parent and attempt directory. Files use 2–7. The transient next parent uses slot 8. Guards 14, 15 and 16 leave unresolved 257, 256 and 1. A successful old-parent close sets bit 0 before the after guard. Transfer subsequently maps slot 8 to 0 and clears that closed bit. A failed close discards the numeric handle once and preserves uncertainty. Unresolved combines held and uncertain slots. All six files exist before the first write. A prepared store exposes the eight live slots to the owner until final submission. The supplement checks sync and close order, refusal of duplicate submissions and withdrawal of the descriptor roster.

| Reference or equivalent schedule | Operations | Samples | Closed | Unknown | Unresolved | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| depth_4 | 138 | 281 | 255 | 0 | 0 | Complete |
| guard_279 | 137 | 279 | 254 | 0 | 1 | Before parent close |
| operation_138 | 138 | 280 | 254 | 1 | 1 | Uncertain close, errno 4 |
| overlap | 138 | 280 | 254 | 1 | 1 | Deadline wins, errno 0 |
| guard_280 | 138 | 280 | 255 | 0 | 0 | After close at cutoff |
| guard_281 | 138 | 281 | 255 | 0 | 0 | Trailing guard at cutoff |
| both_stages_short | 131,072 | 262,149 | 254 | 0 | 1 | No slot for parent close |

All these rows have identical lengths, concatenation digest and file mask 63. Of 126 original rows with mask 63, 87 failed. The supplemental trailing guard succeeded at 999 and failed at 1,001 against cutoff 1,000. Tightening to 211 and then requesting 900 retained 211. Observation at 215 reported origin 211 even though the stored receipt encodes job deadline 1,000. A new fault at 205 observed at 220 and cancellation after closure also failed with all slots closed. Only successful finalization publishes the manifest digest in the result.

The 64th forbidden entry can stop root or component traversal before creation. A directory or file conflict after exclusive creation leaves effects. The unrelated 64-entry control completes. This establishes neither actual roster coverage nor continuing ancestry. The final checks use held identities. Exclusive ownership, disjointness, relocation, custody and retention remain external obligations.

## Byte reconstruction and authority

Text includes the final LF and excludes the buffer terminator. I counted literal bytes in store.c lines 412–436 and 482–620 after C unescaping, then substituted each field width. Events use eight unsigned 64-bit little-endian words in sequence, time, code, phase and value 0–3 order. Zero-length streams contribute the SHA-256 of empty input when complete.

| Bound in bytes | Linux | Darwin by inspection |
| --- | ---: | ---: |
| Attempt, Call or Qualify | 1,221 or 1,224 | 1,221 or 1,224 |
| Receipt, independent fields | 2,710 | 2,710 |
| Manifest | 1,831 | 1,836 |
| Sum of independent widths | 59,015 | 59,020 |
| Fault-free store submission | 54,830 | 54,835 |
| Fault store submission | 58,885 | 58,890 |
| Driver with at most 23 events | 43,971 | 43,976 |
| Unchanged payload reservation | 73,730 | 73,730 |

- The attempt has 577 literal bytes, ten 64-character digests and a four- or seven-character mode. Receipt literals occupy 974 + 125 + 331. Add twelve digests, 22 + 7 + 32 + 35 label characters, eight 20-digit values, two ten-digit values, eleven five-character booleans, 17 length digits, two 14-character coverage values, two 66-character quoted digests, one wait-kind digit and three event-count digits.
- The manifest has 332 + 5 × 96 + 322 literal bytes. Add four separators, 61 filename bytes, eight digests, forty timestamp digits, 44 length and capacity digits and a backend label of 36 or 41 bytes. For each of the first five objects the manifest binds a name, length, digest, capacity, mode and single-link declaration. The manifest's own hash is external to its bytes.
- A fault replaces both complete stream digests with null and narrows the candidate label, saving 124 + 6 bytes. Clean submission removes 4,097 stderr bytes and the stdout probe, 47 receipt digits for fault and kill fields, eight boolean characters, three stderr digits, seven wait digits and 22 manifest digits. Store.c lines 102–146 and 703–731 constrain these branches.
- The two supplemental Qualify fixtures **attained both Linux interface bounds**. Clean lengths were 1,224 / 32,768 / 0 / 16,384 / 2,645 / 1,809. Fault lengths were 1,224 / 32,769 / 4,097 / 16,384 / 2,580 / 1,831. These deliberately artificial field combinations use a selected-reader label in Qualify, wide timestamps and counters, and 256 events. The fault fixture keeps overflow flags clear even at probe lengths. The interface can encode those declarations. The fixtures supply no evidence that the driver could generate them.
- In driver.c lines 523–542, 570–684, 924–953 and 1017–1035 the event count is bounded by one binding, three events per private status for at most two statuses, three phase events, twelve backend events and one snapshot. Missing times can lower the count. Removing 233 × 64 bytes and two count digits from the larger branch gives the driver ceiling. Simultaneous driver saturation remains unproved.

The [G2 proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) and store.h lines 9–28 reserve 4,096 / 32,769 / 4,097 / 16,384 / 8,192 / 8,192 bytes. Keep that entire reservation plus separate metadata and capacity needs. Darwin adds F_FULLFSYNC for each ordinary file after fsync and five label bytes by source inspection alone. No Darwin path was executed.

**Record identity.** Changing the actual invocation digest changed the attempt, receipt and manifest. Changing one event word changed the event data, receipt and manifest. Mutating caller input after submission in the frozen-copy case retained the original bytes. A fault with both EOF flags set still encoded acquired prefixes, null complete digests and RefuseAcceptance. A clean empty-output Call with declared decision fields could be stored. That last test demonstrates reliance on the submitter for the supplied decision. The store never adjudicates a reader transcript.

**Conditional receipt only.** Wrong exit, decision, wrapper gap, nonempty stderr, missing EOF, sequence gap and mismatched shared fault were refused before queuing. The fixture then cancelled the waiting worker. A changed shared fault after queuing failed at the first final guard. Clean Call requires the selected partial decision, normal child exit 2, wrapper gap and complete clean capture. Qualify remains fixture-only. Every reconstructed text record remains Unadjudicated / EvidenceOnly with RefuseAcceptanceAndLaunch on reload. Driver.c lines 703–745 and 1133–1169 require separate clean retention, timing, process and controller conditions. Only timely live clean controller acknowledgement and independently witnessed normal exit 0 of that same supervisor can satisfy the separate decision condition. No file, hash, sync mask or store return supplies those facts.

## Limits and handback

All accepted passes retain their scopes. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly. N-01 remains resolved for documentation. All four outer witness questions stay open and every decode remains Unadjudicated / EvidenceOnly. The [inherited state](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/STATE.json) and [open inputs](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) remain controlling. No eligibility or operational limit changed.

This sequential Linux evidence gives no physical durability, race coverage, actual resource enforcement, deployment, live identity, custody, availability or complete F07 ledger. No target, private inspection, provider contact, Mac action, Local assignment, release build, live observation, controller, supervisor or reader execution occurred.

**Operational G2 blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION.** No root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 remains independently required. Return to Primary Implementation and stop.
