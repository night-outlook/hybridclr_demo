# Independent review of G1 storage roster coverage

**PassRosterCoverageSourceOnly** · D5B-P01-ROSTER-COVERAGE-R01 · 2026-12-11

**No material finding or required correction.** The model preserves three separate questions. Which identities must be covered? Can G1 encode the supplied rows? At what point would a supplied pair stop output storage? The answers agree with the frozen source and the bounded Web Linux tests. The pass covers part of F04 only. Actual population, exclusions, disjointness, custody and fit remain unknown.

[Request](../D5B_P01_ROSTER_COVERAGE_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings](FINDINGS.json) · [Index](INDEPENDENT_EVIDENCE.json) · [Reproduction](REPRODUCTION.md)

## Immutable basis

| Role | Commit | Tree |
| --- | --- | --- |
| B · prior ledger return | `ef7e9ae548616a1d61511ca70153bf101ce73076` | `a46f7a48d0f3265ade17abfd65a6d7336d23cc3c` |
| P · tested source | `094c4165055c2173d8ebc896ef9085e92449acbb` | `606b4277bd7e410cf931015c2558500245d5eca6` |
| H · evidence | `7ccbbd324515fc7572aae1720d1265af5464ca55` | `a3e8ba85ea498608b70b7fdf00c2c4ce1622ff3e` |

I verified the handoff heads for all four repositories on `codex/assembly-shadow-r01b-h1`. The published [identities](IDENTITIES.json) give the exact paths, hashes and counts. P has sole parent B and six additions. H has sole parent P and adds fourteen files. Its only two edits prepend 1,410 bytes to README and 2,408 bytes to WEB_TO_LOCAL. Both old byte streams remain exact suffixes. All 22 paths match the contract and mode 100644. The containing tree binds the contract itself. All 20 source inputs, eight inspection inputs and four saved outputs matched their lengths, SHA-256 values and Git blobs. All 32 protected objects and 53 inherited state fields matched.

The H packet tree is `5e1644e8e6ffa1921005f7387a916a865d3b05a0`. The P and H checks tree is `6a8fd02c5b962103101f030fc8b48a627e75ba00`. G1 remains `81b902e7f0b19690be5b9bcb0369de157712286f` at B, P and H. G1 source locations below are relative to `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1`.

### Prior ledger

Primary’s acceptance agrees with the [prior findings](../D5B_P01_EFFECTS_LEDGER_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) and PassEffectsLedgerSourceOnly for part of F07. I checked the ledger’s 17-path contract, 10 source and eight context inputs, 30 protected objects, 48 inherited fields, B’s ten additions, the index and its nine artifact pins. I compared the recorded three Primary results and eight prior command records with their 16 stream pins, including the 170 × 33 data matrix and the recorded 76 original and 149 supplemental refusals per configuration. Those are retrospective checks of immutable evidence. This review replayed only the roster fixtures.

Keep the full logical reservations for uncertain and partial scopes. The proposal has 33 fixed files, 11 directories and 5,768,738 fixed logical bytes. Each Observe adds 81,920 bytes, and each Qualify or original Call adds 90,114 bytes. No real space, permission, change in limits or reset follows.

## Independent results

The [submitted replay](raw/replay.json) matched all four H outputs byte for byte, including RUN.json with 46 commands and 92 stream records. Commands exited zero with empty stderr. Normal and optimized Python agreed. Each native program ran twice at GCC 14.2.0 -O2 and twice at -O1 with ASan and UBSan, leak detection disabled. All 2,610 storage fields and 189 wire fields matched per execution of the suite. The [independent calculation](raw/comparison.json) reproduced the two entire tables and COVERAGE.json by byte count and SHA-256 without reading the published answers in the calculation process.

| Mode | Controls | Walk hits | Hits after creation | Rows | Control payload |
| --- | ---: | ---: | ---: | ---: | ---: |
| Observe | 15 | 27 | 9 | 51 | 1 byte |
| Qualify | 15 | 27 | 63 | 105 | 1,224 bytes |
| Call | 15 | 27 | 63 | 105 | 1,221 bytes |
| Total | 45 | 81 | 135 | 261 | |

### Coverage and uncertainty

I traced roster.py lines 15–128 and check_roster.py lines 26–247. A reference is a label and an ordered pair. A repeated reference retains its position but adds no object or pair. Different object labels sharing one pair and a single label changing pairs are separate conflicts. Object and pair shortages can therefore differ. Every supplied row consumes a slot. Duplicating a pair can displace a required identity. An extra row is reported even when it displaces nothing. Extras, duplicate slots and repeated walk positions alone cannot establish whether an actual candidate is acceptable.

A known common population S gives A + B − S. Unknown overlap permits every size from max(A,B) through A + B. Clamp each endpoint’s excess over 64 at zero. A positive lower excess proves a capacity conflict within the stated assumptions. One Observe and four Qualify scopes before an illustrative Call give 33 + 2 + 4 × 7 = 63 files. Two more files of unknown overlap give 63–65 and shortage 0–1. Two distinct additional directories give 65 and shortage 1. The separate 88-file example gives shortage 24 if all are required individually. These alternatives cannot be combined without evidence.

The [independent comparator](checks/challenge.py) packed both uint64 components and scanned lists. It checked all fields of 13 examples and 4,080 small cases, including all 16 requirement subsets and 85 ordered supplies per mode. Bit counts over unions checked 3,033 explicit overlaps and 100 unknown ranges. The high-overlap case at 2⁵³ − 1 succeeded. The submitted tests refused 121 invalid cases.

Additional checks in each Python configuration covered 13 named comparisons, 6,174 ordered trials, ten population boundaries and 136 invalid inputs. They included both high bits, zero, 2⁶⁴ − 1 and overflow on either component, exact scalar limits, bool and subclass refusal, shape and order, 1,024 versus 1,025 rows, and maximum 33-position walks. The 1,024 bound applies only to the synthetic workspace. Observe permits a root-only walk under the assumed policy. Attempt preparation requires at least one component after root.

- In `sharedOmitted`, a missing required ancestor had two references. The model reported both missing positions and a required walk conflict while predicting no supplied hit. An extra supplied ancestor can independently stop the walk.
- In `joint`, both labels aliased and both changed pairs. Walk and creation intersections, missing references and both kinds of reuse survived together. Walk won before any creation. In `overflow`, all twelve conflict flags survived, with count refusal and null valid width and creation count.
- In `reverse`, the pair in slot 63 stopped the second creation before a later pair in slot zero would be reached. The storage check follows traversal and creation order.

All comparisons retained null actual fit and authority None. The only dispositions were Unresolved and ConflictUnderAssumptions.

### Wire representation

In store.h lines 22–23 and 36–68 and request.c lines 13–41 and 73–115, a little-endian u32 count precedes device then inode as two little-endian u64 values per entry. The valid field is 4 + 16n bytes, reaching 1,028 at 64. The outer prefix before string contents is 8 + 5 × 4 + 9 × 2 = 46. The fixture’s pre-count scope adds 2 + 18 + 3 × 8 + 9 × 66 + 2 × 4 = 646. Adding the mode-specific string contents gives the offsets below.

| Mode | Count offset | Tail | Zero rows | 64 rows | 65 attempted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Observe | 884 | 3,531 | 4,419 | 5,443 | 5,459 |
| Qualify | 1,092 | 0 | 1,096 | 2,120 | 2,136 |
| Call | 1,140 | 0 | 1,144 | 2,168 | 2,184 |

I counted the Observe profile and plan from request.c lines 42–72 and request_observation_test.c lines 25–99. Header and pins, object, components, ancestors, selections and plan contribute 748 + 120 + 1,194 + 103 + 1,140 + 226. The component subtotal includes 15 fixed portions, 26 initial name bytes, two sets of 51 seed bytes, 12 membership digests and 14 dependencies.

wire_roster.c tests zero and maximal components, asymmetric values, an encoded parent, duplicates, reordering and the limit in all three modes. A repeated slot still costs 16 bytes. The reordered request restores all 64 distinct pairs while swapping endpoints. The original digest fails and the fresh one round-trips. A complete 65th pair is inserted before the intact tail with a fresh digest. Both directions refuse the count before pair iteration. The 1,044-byte field exists only as an attempted representation. A matching digest establishes byte binding alone.

### Output storage and partial effects

I checked the six source additions, the reused io_cases.c and store_model.c and the symbol lists. All eleven private I/O operations and ten store operations have the intended model substitutions. The linked programs import none of those operations directly. The wire binary retains validation and codec functions without the live observer. The store worker runs synchronously on synthetic state and a simulated clock.

- **Observe** checks root through parent, retains the chain, checks the exclusive result after creation and rechecks the chain on completion. See private_io.c lines 48–58, 110–125, 196–263 and 317–392. On a result hit the entry already exists. The consumption column is a constant zero placeholder.
- **Qualify and Call** advance a held directory anchor during traversal. Checks on the new directory and six files follow creation and precede payload. See store.c lines 71–99, 221–232, 271–358 and 438–478. In each mode nine cases stopped at each prefix of the directory, attempt.json, stdout.bin, stderr.bin, events.bin, caller_receipt.json and manifest.json. The fixture checks the exact creation mask. All 126 post-creation attempt refusals left consumption clear. All 216 storage refusals wrote zero payload.
- **Controls** used 577 literal bytes including LF, ten 64-byte digests and a 7- or 4-byte mode name in store.c lines 413–435. Successful prepare set consumption. The simulated cancellation preserved it, with no finalization submission. Finalization in store.c lines 623–649 uses retained descriptors. It was inspected only. See also lines 654–668 and 748–778 for descriptor reporting and cancellation.

The [supplemental native tests](raw/native.json) matched 72 × 9 fields per run in the same two builds, twice each. These comprised 10 controls, 10 direct count refusals before modeled operations and 52 hits. When the directory or file 2 in slot 63 competed with file 5 in slot zero, the attempt creation masks were 1 and 15, with unresolved descriptor masks 3 and 31. A last-file hit left masks 127 and 255. Observe result hits retained directory bits and bit 33. Differences confined to bit 63 of either component did not cause a false match. No empty payload, clear consumption bit, cancellation or apparent disk state proves absence, durability, retry rights, cleanup or custody.

## Boundary and handoff

In driver.c lines 817–847 the input observation precedes Observe output. Lines 924–989 separate Call input on descriptor 4 and Qualify’s self comparison from prepare. The self check takes no storage roster (private_io.c lines 395–476). The output fixture cannot certify those inputs, independent witness coverage, the person responsible for the inventory or any live identities. Linux results cover only these synthetic calls. Darwin behavior is source inference. No live timing, concurrency, leak, mount or relocation claim is made.

[Open inputs](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) and the [effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) still control.

- **F04** needs an accountable storage owner, bound UID and existing ancestors, parent plan, policy and ACLs, name equivalence, mounts, aliases, disjoint identities, protected roots, historical capture and inventory scopes, prior attempts, complete inclusion and exclusion evidence, quota, physical allocation, flush semantics and retention. Any separately authorized provisioning would require rechecking applicability.
- **F05** needs a named change authority, interval and clock basis, exclusions, stop and revocation authority, drift and witness procedures, intervention, relocation, replacement, concurrency, rollback and continuity through retrieval. An unknown remains unresolved. A known conflict stops the affected candidate.

All prior passes keep their original scopes. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly and N-01 remains resolved in documentation. All four outer witness questions remain open. Decoded records remain Unadjudicated and EvidenceOnly. Receipt consideration still requires a timely live clean controller acknowledgement and independent evidence of actual normal exit 0 by that same supervisor. The selected partial reader outcome separately requires actual normal child exit 2 and the wrapper gap. Stored records grant no authority.

**Return to Primary Implementation and stop.** Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. F01–F13 and all 25 actual RA/CQ rows remain open. PE-02 remains independently required. Zero authorized mode counts. No Local assignment, synchronization, Mac work, private inspection, provider contact, operational build, observation, supervisor or reader execution.
