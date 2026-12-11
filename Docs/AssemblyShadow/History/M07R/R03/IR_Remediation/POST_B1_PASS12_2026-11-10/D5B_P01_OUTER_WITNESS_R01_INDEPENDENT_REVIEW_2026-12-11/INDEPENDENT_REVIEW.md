# Independent review of the outer supervisor witness

**D5B-P01-OUTER-WITNESS-R01 · PassOuterWitnessSourceOnly · 2026-12-11**

**Return to Primary Implementation.** No material finding or required correction. The reference codec implements the [proposed format](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/FORMAT.md) within the reserved byte count. Both submitted configurations and the independent synthetic checks passed. Every successful decode returns **Unadjudicated** and **EvidenceOnly**. Even an empty discrepancy list leaves four questions open. F03, F07 and operational G2 remain blocked.

[Evidence index](INDEPENDENT_EVIDENCE.json) · [Findings](FINDINGS.json) · [Reproduction](REPRODUCTION.md) · [Original request](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md)

## What was reviewed

The review used the two handoff entry points, the complete submission, the previous PE-02 return and the frozen G1 and G2 contracts. The repository is `night-outlook/hybridclr_demo` on `codex/assembly-shadow-r01b-h1`. Each row after B has the preceding row as its sole parent.

| Input | Commit | Tree |
| --- | --- | --- |
| B · PE-02 independent return | `f4f1da3ca3334f80d6d19ee4d5b9ff616b00a19d` | `7c7de073b3da2a8802e341c8c41fbda55838a83a` |
| P · source | `baf256cb84de0afc8206cc67eedbbc0a678a05c8` | `34a676b9dff5a156455053787fbd18c91baf2c0a` |
| H · evidence and handoff | `da77707cd5dec107a1f6e97b07c2f0dd6affcfda` | `0f5474db84319051c36bf3c124584fece36e0f69` |

[Identity checks](IDENTITIES.json) cover all four incoming branch heads. P adds exactly three 100644 files. H preserves the reference tree `2c2868da840383087cb1d127d1939526614610d6`, adds ten files and prefixes README and WEB_TO_LOCAL by 1,354 and 2,404 bytes respectively. Both original suffixes match exactly. The 15 paths, modes, 14 pins outside the publication contract and the contract's own bytes were checked against Git. The H packet tree is `bb3347bfc2638ec5cb27f2ba0582b15f6ea05a17`. All 24 specified prior object identities and 39 retained state fields matched. This return adds a sibling packet only.

**Previous acceptance verified.** Primary's [PE-02 acceptance](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/PE02_ACCEPTANCE.md) agrees with the [independent return](../D5B_P01_PE02_COMPATIBILITY_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md). I checked its original 14-path change, 36 review additions, 35 indexed artifacts, 30 command records and their stream pins. All six case streams matched the original bytes. Only one of the original 34 command streams needed an in-memory comparison of the elapsed-time field. No earlier suite was rerun. The five limits stand.

1. The common projection excludes ordering and selection policy, dispatch, evidence and limits.
2. The original alternate startup path and index shared a label digest. The separate synthetic case also worked with a changed digest.
3. Two raw-only successes fall outside the ten wire round trips. The ABI measurements apply to the Linux test build.
4. The preliminary LeakSanitizer failure remains recorded. The retained sanitizer results provide no leak coverage.
5. Current installation fit remains Unknown. Actual authenticated PE-02 is missing and independently required before G3. The historical 78-link exception does not transfer.

## Wire accounting

I independently concatenated named fields as little-endian bytes using [wire and make](checks/independent.py), without importing either submitted test module or using the codec's unpackers. In the [codec](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/reference/outer_witness.py), lines 113–175 define the representable fields and lines 247–277 enforce exact consumption, external context, digest and byte-for-byte re-encoding.

| Segment | Zero-based start | Size and field order |
| --- | ---: | --- |
| Header | 0 | 8 magic bytes including LF, six u8 values for zero flags, mode, creation, wait, status and event count, two u32 input lengths, one u64 limit. Total 30. |
| Expected references | 30 | 13 × 32 bytes in the order controller, platform, channel plan, interval, session, stable scope, approval, bootstrap, release, invocation, image, request, input. |
| Observed identities | 446 | 3 × 32 bytes for created instance, waited instance and observed image. |
| Channels | 542 | 72 each. Four u8 states, u32 count, 32-byte prefix digest, 32-byte pipe identity. |
| Events | 830 or 902 | 10 each. Tag, sample presence and u64 nanoseconds. |
| Tail | After the last event | Two u16 lengths, then exactly the counted stdout and stderr bytes in that order. |

The fixed cost is 546 bytes including the two lengths. Add 72 per pipe and 10 per distinct event. The two output probes together reserve 8,194 bytes, leaving a framing allowance of 8,190. I constructed both ordinary empty-output records and maxima with all five fault tags, maximum approved input lengths and two distinct binary outputs of 4,097 bytes each.

| Mode | Channels | Ordinary bytes | Maximum events | Maximum framing | Maximum total | Unallocated of 16,384 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Observe | 4 | 934 | 15 | 984 | 9,178 | 7,206 |
| Qualify | 4 | 934 | 15 | 984 | 9,178 | 7,206 |
| Call | 5 | 1,026 | 17 | 1,076 | 9,270 | 7,114 |

The [G2 reservation](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) stays at 16,384 per proposed witness. The largest encodable record includes refusal evidence. The difference gives no allowance for new storage or processes and establishes no physical allocation, persistence, timing or total effects budget.

## Results and challenges

[Replay](REPLAY.json) used fresh Linux x86_64 directories populated from P with CPython 3.12.16, under a 20-second bound per process. Normal and optimized runs each passed 14/14 methods. Both vector outputs matched H byte for byte. Only the two unit durations changed, from 0.054 to 0.066 seconds and 0.050 to 0.054 seconds. Both additional [independent runs](INDEPENDENT_CHECKS.json) exited 0 and returned identical output. Counts below are **per configuration**.

- **Layout and binding.** All three ordered 96-record digests matched H across six wait outcomes and both stream lengths drawn from 0, 1, 4,096 and 4,097. The 1,026-byte Call SHA-256 was `0ea5d4376c17507b4a81e138a4acb84362c2f0a9df87aa1f8e4d4a7c9da8f0b6`. All 2,894 proper prefixes of the three ordinary records were refused with recomputed digests. So were 45 valid alternate contexts, six cross-mode comparisons and 37 changed reference fields with the expected binding held fixed. Tests also covered invalid flags, enums, sizes, sample encodings, duplicate tags, extra bytes, wrong typed inputs and mismatched stream content.
- **Record integrity.** Every single-bit change of the ordinary Call failed under its original digest, 8,208/8,208. With a fresh digest and fixed context I predicted each result by byte offset and field constraints. The codec refused 4,793 and round-tripped 3,415 as changed evidence. The latter comprised 11 header changes, 768 observations, 1,858 channel changes and 778 events. An independently retained whole-record digest and approved binding are separate inputs. Recomputing the digest from the candidate bytes cannot establish origin.
- **Transport.** The parent's empty stdin writer ends before submission. FD3 carries the 1–524,288-byte request. Only Call adds the last slot, FD4, with 1–4,096 bytes, its pin and tags 7/8. Qualify uses its own internal ten-byte input. FD3 completion including the writer close attempt precedes FD4 delivery. A short or divergent transfer survives as a mismatch. Counts one byte over the maxima add overflow, and the next byte is unrepresentable. Counts and digests alone cannot prove receipt, EOF at the peer or validation of the request and input.
- **Ordering.** With start, stdin end, submit, creation and final snapshot fixed, I enumerated all permutations of deliveries, output terminals and wait. Exactly 20 of 120 orders in each four-pipe mode and 42 of 5,040 in Call preserved the delivery chain through wait. The other 5,198 across the three modes reported `MilestoneOrder`, including early FD4. Either output may terminate before or after wait, following creation. Separate checks swapped boundary events and removed each required milestone. A missing intermediate event always reports a gap, even if a comparison across that gap is omitted.
- **Partial evidence.** Each slot retained partial and I/O-error states, unestablished closure on either parent copy and unknown backpressure. Observed backpressure can be recorded without a discrepancy. Reused and unknown pipe identities were flagged. Unequal binary prefixes with NUL and non-text bytes survived incomplete capture and uncertain close. Swapping the two distinct full outputs without changing their slot digests failed. Even one outer byte is a discrepancy. Byte 4,097 also reports overflow. These are independent of the larger inner reader stdout budget.
- **Process and wait.** Creation failure or uncertainty, absent or unknown wait, changed or missing image, and zero or unequal instances remain distinguishable. Signal and nonzero exit are separate. A claimed outer exit 2 yields `SupervisorNonzero`. Changing both instance fields together or supplying a new distinct pipe identity can leave no listed issue. Independent live identity, writer ownership, actual wait and custody remain essential.
- **Timing.** I tested 1 ns, 31 ns and each 810 s Observe or 490 s Qualify/Call maximum. One nanosecond below the bound passed the elapsed check. Equality and later samples reported expiry. Expiry followed by regression, including across an unavailable sample, retained both discrepancies. Known zero differs from unavailable. A deadline exactly at the u64 maximum fits and the next one reports `DeadlineOutOfRange`. All five fault tags survived separately. Missing start or clock evidence leaves a gap. The sparse samples check only the observed prefix through snapshot.

## Why the pass stops here

The [discrepancy checks](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/reference/outer_witness.py) at lines 178–244 are selective. The sole decode return constructs the evidence type at lines 91–97. All 9,252 successful independent decode calls, including 1,441 with no listed discrepancy, retained the same disposition, authority and four unresolved questions. The counts include repeated records across overlapping checks. No approval or retry result exists.

| Unresolved question | Evidence still required |
| --- | --- |
| IndependentOriginAndCustody | Independent authority for the references, scope and digest, actual parent and platform, private channels, exclusive ownership, origin and continuous custody. |
| ActualLiveWait | Independently witnessed creation and normal exit 0 of the same live supervisor, with actual stream completion and no substitution of child status. |
| InternalDecisionAndTiming | Timely clean live controller acknowledgement and evidence of internal decisions, clock applicability, handover, shutdown and deadlines. Sparse outer timestamps cannot supply them. |
| FinalRetentionAndClose | Confirmed final write, flush, close, durability and private retention within the same original external bound. A pre-retention snapshot cannot witness its own later completion. |

The [G1 protocol](../D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/PROTOCOL.md) and [bootstrap requirements](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md) stand. The G1 backend keeps exclusive child ownership, descriptor disposition and exact reap. Only `VerifiedSelectedRecords / Partial / actual normal child exit 2` with `WholeR04WrapperDigestNotRecorded` can be the conditional Call result. A persisted receipt cannot supply the required timely acknowledgement or same-supervisor actual normal exit 0. The external interval runs once from before submission through real wait, final close and retention. It cannot extend an internal deadline or authorize fallback signalling.

F03 lacks a verified parent, APIs, clocks and channels. F07 still requires complete effects and resource accounting, including transient work, operations, capture, enforcement, shutdown, persistence and custody. A summary of first events cannot prove continuous drainage, every operation, clock history or completeness. No extra helper, storage, disclosure of partial data, eligibility change, reload, cleanup or retry follows. Preserve invalid and unresolved attempts privately.

All prior accepted scopes remain unchanged, including the reader, methods, validators, project proposal, G1 source, G2 preparation and PE-02 compatibility. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly for orchestration and setup abort, worker rollback and terminal cleanup, earliest original fault bounds and polling, and controller history across both arms, dispatch and terminal STOP/cancel. N-01 remains resolved in documentation only. The separate worker and controller clock histories stand.

**BindingBlocked · adapter Unavailable · CLOSED_NO_LOCAL_EXECUTION.** No trust root adopted. F01–F13 and all 25 actual RA/CQ rows remain open. Twenty remain Unknown. Only CQ-03/05/06/09/10 are Unsupported for the unchanged historical recipe. No Local assignment, Mac activity, private inspection, provider contact, native build, actual controller, supervisor, observation or reader execution occurred. Return to Primary Implementation and stop.
