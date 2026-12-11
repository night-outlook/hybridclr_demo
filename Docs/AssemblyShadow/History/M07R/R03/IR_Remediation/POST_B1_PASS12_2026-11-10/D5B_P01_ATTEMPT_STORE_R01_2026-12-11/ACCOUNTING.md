# Attempt store effects and completion

**D5B-P01-ATTEMPT-STORE-R01 · Web source analysis for part of F07**

A completed six-file write and a failed finalization can leave identical file bytes, identical operation totals and identical clock sample counts. The caller needs the live result, including descriptor disposition. Even a successful store result cannot adjudicate the attempt.

The [test table](STORE.tsv) and [reproduction](REPLAY.md) use a synchronous in-memory model of the unchanged G1 store. Source locations refer to `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1`, Git tree `81b902e7f0b19690be5b9bcb0369de157712286f`. [Pinned inputs](SOURCE_HOST_EVIDENCE.json) distinguish compiled files and inspection context. The [effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) and [private I/O analysis](../D5B_P01_PRIVATE_IO_BUDGET_R01_2026-12-11/BUDGET.md) retain their own scopes.

## Concrete boundary cases

The reference Call has four parent components after root. The six lengths in file order are 1,221, 4,097, 0, 64, 2,521 and 1,788 bytes. All rows below have those same 9,691 bytes and the same SHA-256 of their concatenation. Every row also has the complete six-bit file sync mask.

| Case | Operations | Clock samples | Closed mask | Unknown mask | Unresolved mask | Store result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `depth_4` | 138 | 281 | 255 | 0 | 0 | Complete |
| `exact_budget` | 131,072 | 262,149 | 255 | 0 | 0 | Complete |
| `short_budget` | 131,072 | 262,149 | 254 | 0 | 1 | Parent close refused by operation cap |
| `operation_138` | 138 | 280 | 254 | 1 | 1 | Parent close attempted, outcome unknown |
| `overlap` | 138 | 280 | 254 | 1 | 1 | Same close uncertainty, deadline wins |
| `guard_281` | 138 | 281 | 255 | 0 | 0 | Final guard refused at equality |

The exact-budget run adds 130,934 interrupted manifest writes. One further interruption in the short-budget run uses the operation needed for the last close. The sampled clock stays constant within each stage except at directed failures. No wall-time feasibility follows from the comparison.

## Counted operations

Use C = 1–32 parent components **after** root, A = 0 on Linux or 1 for Darwin's additional ordinary-file full sync, and Wᵢ = write attempts for file i including EINTR. These variables describe a complete store path. Operation counts exclude identity queries via `getuid`, formatting, hashing, atomics, worker sleeps, driver calls and all other subsystems. The [runner](checks/replay.py) never selects the Darwin branch.

| Stage | Opens | mkdir | Stats | Closes | fsync | Full sync | Writes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prepare | C + 8 | 1 | 3C + 32 | C | 3 | A | W₀ |
| Finalize | 0 | 0 | 53 | 8 | 7 | 5A | W₁ through W₅ |

- **Prepare costs 44 + 5C + W₀ + A.** In `store.c` lines 271–324 and 438–480, root open and stat, five operations per component and the held parent check cost 3 + 5C. Attempt directory creation and checks cost 5. Six exclusive file opens with checks cost 24. File zero costs W₀ + 5 + A. Two directory syncs and five last metadata checks cost 7.
- **Finalize adds 68 + ΣW₁…₅ + 5A.** Lines 623–651 perform three initial checks and two checks for file zero. Five files each require two initial checks plus their write attempts, four more checks and syncs. The tail adds twelve file checks, three directory checks, six file closes, two directory syncs, three directory checks and two closes. After the final manifest write there are still 33 + A operations.
- **Combined cost is 112 + 5C + ΣW + 6A.** Lines 362–410 include checks and sync even for empty files. A full-progress transfer uses ceil(length / 4096) writes per file, zero for an empty file. A short positive write contributes its actual bytes before the after guard. Zero progress without EINTR fails. EINTR consumes one operation and can exhaust the shared 131,072 limit during either stage. Do not add the prepare count to the published final count, which already includes prepare.
- With full chunks the six individual ceilings derived below allow 1 + 9 + 2 + 4 + 1 + 1 = 18 writes, giving at most 290 Linux or 296 Darwin operations at C = 32. With one-byte progress and no interruptions the valid-submission upper counts are 58,885 + 272 = 59,157 Linux and 58,890 + 278 = 59,168 Darwin. Actual sizes can differ by platform. These are conservative bounds, independent of the unchanged shared limit.

## Clock samples, worker iterations and partial effects

`store.c` lines 152–219, 438–480, 620–651 and 690–732 preserve clock history and the operation counter across the two submissions. A complete prepare with P operations samples 2P + 2 times. A complete finalize with F additional operations samples 2F + 3 times. The five extra guards cover entry and completion in each stage and the end of final formatting. For an incomplete path count the extra guards actually reached plus two samples per attempted operation and any refused before sample. Cap denial still samples once before refusing. That path misses at least the trailing guard, keeping the total at most **262,149**.

A zero, maximum or regressing clock fails before updating history. The effective cutoff includes the job deadline, tighter cutoff and applicable fault and kill limits. Equality fails. Cancellation and shared-fault consistency follow. After an attempted operation the store checks its guard before recording a syscall error. A simultaneous deadline and close error preserves the uncertain slot with deadline code and zero native errno. The separate private I/O helper follows its own error rules.

Lines 748–786 bound the whole worker loop to 1,048,576 iterations shared across both jobs. Each nonbreaking iteration requests one 1 ms sleep, including a successful prepare and the final idle iteration. A sleep interruption is ignored. A complete job pair uses 1–1,048,575 sleep requests. Idle exhaustion can publish a final operation-limit failure without any prepare, or immediately after the last possible prepare without processing the queued final job. A prepare failure publishes just its own result. A waiting cancelled worker can publish a final cancellation with all eight slots outstanding. The driver has separate polling limits. None of these counts bounds physical termination.

**Descriptor interpretation.** Lines 256–269, 285–324 and 654–670 use slot 0 for the current parent, 1 for the attempt directory, 2–7 for files and 8 transiently for the next directory. A traversal normally closes slot 0 then transfers slot 8 into it, clearing bit 0 in the closed mask. An after-guard refusal on that close leaves the transient unresolved. A failed close discards the numeric descriptor and sets uncertainty without retry. Unresolved includes open slots and unknown closes. A successful prepare has eight held slots, mask 255, durable mask 1 and consumed set. A completed finalization has closed mask 255 and durable mask 63. A live acknowledgement is required even after those masks are reached.

**Creation and disjointness.** `roster_0` through `roster_4` model conflicts with root and the four components before creation. `roster_5` through `roster_11` conflict with the new directory or a file after exclusive creation. These synthetic identity collisions illustrate partial effects. `roster_12` is the unrelated 64-entry control. A failed prepare can leave created objects even with consumed clear. This never grants reuse or cleanup. The tests establish no roster completeness, alias policy, actual conflict, ancestry continuity or custody. Final checks rely on a held parent. F04 remains open.

## Stored byte bounds

All text lengths include LF and exclude the terminating NUL. Count literal characters after C escaping, excluding format substitutions. `store.h` lines 9–28 continue to reserve 4,096 / 32,769 / 4,097 / 16,384 / 8,192 / 8,192 bytes for the six files, totaling **73,730**. The bounds below describe content only.

| Record | Derivation | Upper bytes |
| --- | --- | ---: |
| `attempt.json` | 577 literal + 10 × 64 digest characters + mode length 4 or 7 | 1,221 Call or 1,224 Qualify |
| `stdout.bin` | Includes one overflow byte | 32,769 |
| `stderr.bin` | Includes one overflow byte | 4,097 |
| `events.bin` | Up to 256 records of eight little-endian 64-bit fields | 16,384 |
| `caller_receipt.json` | Field widths below | 2,710 |
| `manifest.json` | Five bindings plus fixed fields and platform label | 1,831 Linux or 1,836 Darwin |

1. In `store.c` lines 412–436 and 482–585, the receipt has 974 + 125 + 331 literal bytes. Add up to 12 × 64 digest characters, 22 + 7 + 32 for candidate, mode and exit meaning, 5 × 20 timestamp digits, 10 fault code digits, 35 reader decision characters and 11 × 5 Boolean characters. Add 8 input length digits, 9 acquired length digits, two 14-character coverage labels, two 66-byte quoted digest tokens, 1 + 10 wait digits, 3 event count digits and 3 × 20 call count digits. This gives 2,710.
2. Lines 589–620 give 332 + 5 × 96 + 322 literal bytes, 4 commas, 61 filename bytes, 8 × 64 digest characters, 40 timestamp digits, 22 expected-length digits, 22 capacity digits and 36 or 41 platform characters. The two platform labels differ by five bytes. The remaining Darwin behavior is unmeasured.
3. Adding independent widths gives 59,015 Linux or 59,020 Darwin. For a submitted fault snapshot both stream tokens are null, even with EOF. The refusal label takes 16 characters. Deduct 124 + 6 for **58,885 / 58,890**. For a fault-free submission `snapshot_valid`, `clean_observation` and the submit checks (lines 102–146 and 703–731) force zero stderr, no stdout probe byte and smaller fields. Deduct 4,097 + 1 data bytes, 47 receipt digits for zero fault, code and kill fields, 8 for required true values, 3 for stderr length, 7 for a wait value ≤ 255 and 19 + 3 manifest digits. This gives **54,830 / 54,835**. Simultaneous saturation is unproved.
4. The driver builds at most 23 events for Qualify or Call (`driver.c` lines 523–542, 570–684, 924–953 and 1017–1035). Count one binding, three events each for at most two private statuses, three phase events, twelve backend events and one snapshot. Missing timestamps can reduce this further. Deduct (256 − 23) × 64 plus one digit each for receipt count and manifest event bytes from the larger bound. The resulting **43,971 / 43,976** applies only to this driver's event construction. The 256-event fixtures exercise the wider store interface.

## Remaining authority

The conditional Call candidate requires the recorded selected partial outcome, normal child exit 2 and the wrapper gap, plus clean capture. Qualify remains fixture-only. The synthetic inputs here exercise predicates and encoding only. A retained fault can complete the store while the driver rejects a clean outcome (`driver.c` lines 703–745). Missing, late or uncertain acknowledgement cannot be reconstructed from the files. Only timely clean live controller acknowledgement together with independently witnessed normal exit 0 of that same supervisor can satisfy the separate decision condition. No record is a launch permit, accepted result or retry token.

The [open inputs](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) still require actual build, controller, filesystem, capacity, temporary effects, transit, resource enforcement, custody and retention evidence. These tests cover one store, excluding observer, separate private I/O, process backend, outer witness and build effects. No change to the fixed reservations, rejection rules, conditional receipt authority or operational G2 status.
