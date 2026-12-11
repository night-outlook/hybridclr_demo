# Independent review of private I/O budgets

**D5B-P01-PRIVATE-IO-BUDGET-R01 · PassPrivateIOBudgetSourceOnly · 2026-12-11**

**Return to Primary Implementation.** No material finding or required correction. The submitted arithmetic bounds the three G1 private helpers and the request representation. The maximum of 2,097,155 attempts leaves 125 below the unchanged per-context cap. The same count can end with a known close, an uncertain close or an open descriptor. It conveys no independent evidence of completion.

[Review request](../D5B_P01_PRIVATE_IO_BUDGET_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings](FINDINGS.json) · [Evidence index](INDEPENDENT_EVIDENCE.json) · [Calculations](CALCULATIONS.json) · [Reproduction](REPRODUCTION.md)

## Reviewed identities and acceptance

The two entry points and the complete submitted packet were reviewed on `night-outlook/hybridclr_demo` at `codex/assembly-shadow-r01b-h1`. Each commit below has one parent. B follows the outer witness evidence at `da77707cd5dec107a1f6e97b07c2f0dd6affcfda`.

| Input | Commit | Tree |
| --- | --- | --- |
| B · previous independent return | `404b46a2dbb5fd66725531991f1b8c6b2a45ef1b` | `55ae5bc493ada23870d421cd59647433576e6ea3` |
| P · test source | `e6d1dd4c9ce11ee770f0ee876f8cb22dddb091fe` | `248628624750c128f11e7f0af5089c07102e1459` |
| H · submitted evidence | `a8e373db5dd8674815e1c76858bd533635ea81f8` | `8acc0e5743d1e15083875a1754c545628c75a25f` |

[Identities](IDENTITIES.json) records the four incoming heads, deltas, byte lengths, SHA-256 and Git pins. B to P adds just four test files. P to H adds 13 files and prefixes README and WEB_TO_LOCAL by 1,402 and 2,449 bytes respectively. Both prior suffixes are exact. All 19 paths and 100644 modes agree with the contract. I checked the 18 pins outside the contract and recorded its own pin. The H packet tree is `4c1286d20443dd1826158472e16c41abefa173ad`. The checks tree `9842893ca9fec70f1438d94cc65e8f0096920d46` is identical at P and H.

I verified all 15 replay inputs, six inspection inputs, 26 preserved Git objects and 43 retained state fields. The accepted G1 subtree remains `81b902e7f0b19690be5b9bcb0369de157712286f`. All source line numbers below refer to that tree under `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1`.

[Primary's acceptance](../D5B_P01_PRIVATE_IO_BUDGET_R01_2026-12-11/OUTER_WITNESS_ACCEPTANCE.md) matches the [outer witness findings](../D5B_P01_OUTER_WITNESS_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json). I checked its ancestry, original 15-path delta, 14 review additions, 13 indexed artifacts, six commands, 12 stream pins and prior summary. The only variations against the earlier submission were the two recorded test durations. This check used the archived results. No earlier suite was rerun.

## Independent operation derivation

In `private_io.c` lines 31–81, a fresh thread-local status begins each helper. A before guard precedes the limit test. Only an allowed attempt increments the counter. Failed and interrupted attempts still count and still sample the after guard. For a supplied guard, callbacks equal twice the counted operations plus an unpaired before sample if refused, plus zero, one or two samples at the self hash. A refused before-hash sample belongs to that last term only. The numeric per-context cap is unreachable within these loops. Individual loops can still report operation-limit failures. A refused final attempt forgoes a pair of samples, so it cannot increase the maximum callback count. Only result storage requests cleanup mode inside the helpers.

| Helper | Complete path or upper bound | Maximum operations | Maximum helper guard callbacks |
| --- | --- | ---: | ---: |
| FD3 or FD4 | 3 + R + Q + C | 2,097,155 | 4,194,310 |
| Self comparison | 7D + 5 + R | 1,048,812 | 2,097,626 |
| Result, Linux | 7D + 7 + W | 65,774 | 131,548 |
| Result, Darwin by source inspection | 7D + 8 + W | 65,775 | 131,550 |

**Pipes.** Lines 266–315 allow N = 1,048,576 read attempts R, each up to 4,096 bytes. Setup is one stat and two flag operations. Only retryable reads can poll, once each, including on the last iteration. An interrupted poll consumes its attempt. Q is the poll count. C is 1 for an attempted close and 0 otherwise. Without close, Q ≤ R. Reaching close requires EOF, so Q ≤ R − 1. Either path costs at most 3 + 2N. A successful payload of L positive bytes consumes at least ceil(L / 4,096) further non-polling reads, reducing that ceiling to at most 2,097,154.

- N retry pairs exhaust the loop with slot 33 open. N − 1 pairs followed by empty EOF and a close consume the same 2,097,155 operations. An empty request fails decoding and empty Call input fails the driver's length condition.
- A positive last read can leave acquired bytes with zero returned length. EOF and a completed close are both needed. Full-chunk FD3 and FD4 payloads with EOF and close take 133 and 6 operations. Their one-byte-over cases take 132 and 5. Filling the refusal buffer prevents another read or close.
- An error on the final poll and a refusal before that poll have different counts. The added checks distinguish EINTR, terminal EIO, guard refusal and concurrent failure of the after guard.

**Directories and objects.** Lines 127–263 open root in three operations and each further directory in four. D includes root and is at most 33. Opening costs 4D − 1, rechecking costs 2D, closing the object and directories costs D + 1. Together they cost 7D. A component over 255 bytes or the 34th directory cannot extend the chain.

**Self.** Lines 395–476 add three initial object operations, two final metadata checks and R reads, including EOF. For L bytes, ceil(L / 65,536) + 1 ≤ R ≤ N on success. N − 1 unit reads plus EOF attain the maximum. N unit reads of N bytes omit EOF and fail after 4D + 2 + N attempts with every slot still open. A negative self read, including EINTR, terminates immediately. Hashing itself is uncounted.

**Result.** Lines 317–393 add three initial object operations, two final metadata checks and two fsync attempts around the remaining work. W includes interrupted writes, up to 65,536 attempts of at most 4,096 bytes. Exhaustion short of the payload stops at 4D + 2 + 65,536 with no sync or close. A zero write fails immediately with EIO. The last allowed write can complete the payload. Lines 182–193 add one Darwin-only `F_FULLFSYNC` on the ordinary file. The parent has only its fsync. The [37,124-byte encoded envelope ceiling](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/PE02_FEASIBILITY.md) leaves the 65,536-byte helper limit, 1,024-byte working reserve and actual ABI requirements intact.

### Descriptor disposition and first error

An open installs its descriptor before the after guard. Close order is object or pipe in slot 33, then directories deepest first. At a directory close failure in slot i, lower slots 0 through i − 1 remain open. A refused close also leaves slot i open. An attempted close clears the numeric descriptor from the slot. A failed close marks that slot uncertain and stops without retry. A successful close remains known if its after guard refuses. Each of these outcomes was checked in the original or supplemental data.

The following additional FD4 outcomes start with seven acquired bytes and a nonzero sentinel for the returned length. All four returned length zero. The [supplement](raw/supplement.json) includes the first positive native error, which the submitted TSV omits.

| Case | Attempts | Guard calls | Slot 33 | First reason | Native error |
| --- | ---: | ---: | --- | --- | --- |
| pipe_guard_11 | 5 | 11 | Open | Guard | 0 |
| pipe_guard_12 | 6 | 12 | Known closed | Guard | 0 |
| pipe_joint_close | 6 | 12 | Uncertain | Guard | EINTR |
| pipe_guard_8 | 4 | 8 | Open after positive read | Guard | 0 |

For simultaneous failures, the after guard records its reason first. The subsequent error still supplies the native error. Recovered retry events do not populate that field. Status also distinguishes bytes written before refusal from a completed, durable result.

### Per-mode paths

`driver.c` lines 89–96, 247–270, 817–856, 924–950 and 1017–1035 show one FD3 call and at most one further helper. Progress requires a successful nonempty FD3 read, decoded request and applicable checks. The conservative sums include possible failure of the second helper.

| Mode | Private helper calculation | Upper bound |
| --- | --- | ---: |
| Observe on Linux, arithmetic only | 2,097,154 + 65,774 | 2,162,928 |
| Observe on Darwin, source inference | 2,097,154 + 65,775 | 2,162,929 |
| Qualify | 2,097,154 + 1,048,812 | 3,145,966 |
| Call | 2,097,154 + 2,097,155 | 4,194,309 |
| Call with two successful positive transfers | 2 × 2,097,154 | 4,194,308 |

The driver copies thread-local status before reset, takes a separate worker guard with cleanup enabled and checks return, reason and descriptor disposition. Refused helper guards propagate through the return and reason. The driver does not separately test the two guard flags. Byte counts, mode, input verification and other driver checks remain independent. Qualify uses the internal fixture input. These sums neither prove simultaneous attainability nor bound UID queries, formatting, hashing, guard internals, driver, store, observer, backend, child, external witness, elapsed time or kernel work. No disjoint descriptor lifetime is assumed.

## Request representation

`request.c` lines 13–124, `request.h` lines 5–18 and `store.h` lines 20–23 and 49–69 specify explicit little-endian widths. The outer fields have eight digest strings and the self path. Store contributes nine digest strings and the parent path. All 19 length prefixes cost two bytes each, including empty strings. Magic, five initial u32 values, the prefixes, three u64 values for parent identity and owner, and three more u32 fields cost **102 bytes**. Add each path's payload up to 4,095, each digest payload up to 64 and 16 per forbidden identity up to 64 identities. No terminator, structure padding or runtime-only reviewed request pin enters the wire.

| Mode | Maximum common fields | Validated suffix bound | Conservative total |
| --- | ---: | ---: | ---: |
| Qualify | 102 + 2 × 4,095 + 17 × 64 + 1,024 | 0 | 10,404 |
| Call | 102 + 4,095 + 16 × 64 + 1,024 | 0 | 6,245 |
| Observe | 102 + 4,095 + 15 × 64 + 1,024 | 403,150 | 409,331 |

Call omits the self path and digest payloads. Observe also requires the input digest empty. The pin restored on decode is the verified whole-request digest. A separate test changed just the runtime field, matched the encoded bytes and checked the decoded field against the independently computed digest.

The profile and plan contribute 974 fixed bytes. The profile uses 12 + 11 × 66 + 10 and the plan uses 3 × 66 + 24 + 4. Policy uses 28 bytes. The remaining fields follow from `request.c` lines 42–72 and `observer.h` lines 7–25 and 61–113.

| Rows | Per-row derivation | Maximum before edges and candidates |
| --- | --- | ---: |
| 64 objects | 1,026 + 66 + 8 + 28 | 1,128 |
| 128 components | 66 + 258 + 66 + 10 + 2 | 402 |
| 128 ancestors | 1,026 + 28 | 1,054 |
| 128 absences | 1,026 | 1,026 |
| 128 selections | 66 + 6 | 72 |

Each dependency adds two bytes and each candidate four. The field walker allows 16 per row of each type. With 2,048 each and unrestricted common widths the total is **422,770**. The independent test constructed exactly that many bytes with matching body pins. The internal write and read walks consumed them all. A one-byte-short buffer failed. The public decoder refused the full, semantically invalid request. No unparsed suffix is included in this calculation.

Validation separately limits both aggregates to 512 (`observer.c` lines 226 and 292). This yields 974 + 64 × 1,128 + 128 × (402 + 1,054 + 1,026 + 72) + 512 × 6 = **403,150** for the suffix. Synthetic 33-component graphs round-tripped at 511 and 512 in each aggregate. Raising either alone to 513 returned the budget reason. The per-row checks also refused 17.

**Precision of the bound.** The 409,331-byte figure is a valid conservative ceiling. Mandatory paths `/`, `/usr`, `/usr/bin` and `/usr/bin/python3` leave 4,067 bytes of the independent maxima unused. Two native launcher and interpreter rows have empty member and membership fields, removing 640. The twelve required seed names total 51 bytes instead of 768, removing 717. These constraints alone give a further upper bound of **403,907** (`observer.c` lines 14–17, 109–123, 184–201 and 257–306). No exact maximum is claimed or proposed for enforcement. The 524,288-byte FD3 ceiling and separate refusal byte remain necessary for arbitrary transport input.

**Six submitted controls.** The synthetic common payload and framing total 888. The built-in suffix is 974 fixed + 120 object + 103 ancestors + 1,194 components + 1,140 selections = 3,531. The component rows include 270 fixed, 77 name bytes, 819 member and evidence bytes and 28 dependency bytes. Thus the first length is 4,419. Removing 819 gives 3,600, then adding one identity gives 3,616. Wide common Observe gives 6,181 + 3,531 = 9,712. Wide Call and Qualify give 6,245 and 10,404. The 4,094-byte component exercises representation only. A validated request cannot establish a usable path, authenticated evidence, roster completeness, current installation fit, approval or an admitted subject.

## Replays, coverage and remaining work

The [submitted replay](REPLAY.json) used a fresh Linux x86_64 directory populated from P. The outer runner and its 14 copied inputs account for all 15 pins. I inspected the translation units and the eleven substitutions, then verified the runner's symbol checks before accepting the output. Only the substituted private helper, hashing, request and pure validation paths were exercised. No production entry point ran.

| Per build | Optimized GCC 14.2 | ASan and UBSan |
| --- | ---: | ---: |
| Original executions per binary | 2 | 2 |
| Operations per execution | 136/136 | 136/136 |
| Helper successes / expected failures | 82 / 54 | 82 / 54 |
| Wire controls per execution | 6/6 | 6/6 |
| Additional operation cases, one run | 120/120 | 120/120 |
| Additional representation controls, one run | 17/17 | 17/17 |

The 23,512-byte [replay output](raw/run.json) matched H exactly, including 28 commands and all 56 stream pins. The [independent calculation](checks/compare.py) reproduced every original column, the six lengths and all 16 reported bounds without importing the submitted expectations. The [guard tests](checks/cuts.c) reuse the synthetic operation models, add a terminal poll error and independently select every guard position along three short successful paths. Three controls, 102 individual refusals and 15 additional cases produced four successes and 116 expected failures. The [wire tests](checks/widths.c) use the frozen synthetic G1 fixture and include the unedited codec once to inspect the internal walk. Both supplemental builds produced identical tables.

Coverage is bounded. The tests use simulated calls and in-memory declarations. They do not enumerate every interleaving, every filesystem or metadata error, or all possible profiles. The original 18 columns exclude native errno and initialize returned length to zero. The supplement covers both gaps on selected cases. Symbol checks supplement source inspection. Leak detection was disabled. No Darwin operation, full sync, timing, capacity, physical shutdown or durability was measured.

## Authority and return

The [effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) and all accepted scopes remain unchanged. This includes the reader, qualification design, validators, project proposal, G1 source, G2 preparation, PE-02 compatibility and outer witness passes. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly within their recorded scopes. N-01 stays resolved in documentation. Descriptor disposition, exclusive ownership and separate clock histories stand.

Every decoded outer witness stays **Unadjudicated / EvidenceOnly**. Origin and custody, actual live wait, internal decision and timing, and final retention and close remain unresolved. Conditional receipt authority still requires timely clean live acknowledgement and independent actual normal exit 0 of that same supervisor. The selected conditional reader outcome remains VerifiedSelectedRecords / Partial / actual normal child exit 2 with WholeR04WrapperDigestNotRecorded. Neither a private counter nor a persisted record grants eligibility or retry.

**Operational G2 blocked · BindingBlocked · adapter Unavailable · CLOSED_NO_LOCAL_EXECUTION.** No trust root adopted. F01–F13 and all 25 actual RA/CQ rows remain open. Twenty remain Unknown and five remain Unsupported only for the unchanged historical recipe. Actual PE-02 remains independently required. F07 still needs the complete effects and resource ledger. No Local assignment, Mac operation, private inspection, provider contact, observation or actual supervisor or reader execution. Return to Primary Implementation and stop.
