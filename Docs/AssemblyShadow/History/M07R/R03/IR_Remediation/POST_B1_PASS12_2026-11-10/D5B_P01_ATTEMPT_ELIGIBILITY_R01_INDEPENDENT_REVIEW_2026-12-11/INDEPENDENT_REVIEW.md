# Independent review of one-use R05 Call claims

**PassAttemptEligibilitySourceOnly** · D5B-P01-ATTEMPT-ELIGIBILITY-R01 · 2026-12-11 · Web synthetic comparison for part of F06

**No material findings or required corrections.** The comparator keeps earlier stops visible across changes of key, parent and session. A consistent claim remains Unadjudicated. Every tested result left eligibility unknown, authorization false and retry false. No actual entitlement, handover or unused status was established.

[Request](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings and retained scope](FINDINGS.json) · [Evidence index](INDEPENDENT_EVIDENCE.json) · [Reproduction](REPRODUCTION.md)

## What the comparison establishes

I checked [the declared rules](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/ELIGIBILITY.md) against [eligibility.py](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/checks/eligibility.py), the T-05 proposal, F06 and F13, and the preserved G1 source.

- **Original entitlement and key.** Lines 144–196 compare each Call against the externally supplied origin and K. The starting commitment binds those two values. Changes to any of 18 origin fields, including switching the index length between absent and present, remain visible. An explicit Link can bind a different context. It cannot replace K or erase a stop. Both the expected and each historical key are compared with supplied Observe and Qualify keys. Duplicate keys and duplicate mode/case pairs are separate discrepancies.
- **Session continuity.** The first direct report can establish context in the original session. Each event must name the previous session. A Link establishes the full twelve-field context until another Link. The last context is checked separately. All twelve fields were varied with and without a Link, with stale expected values and with a stop before the change. A label carries no proof that a custodian authorized a transition.
- **History integrity.** Each extension covers both the recomputed prefix and the event with its asserted predecessor. The retained count and digest must match a prefix, the latest pair must match the final mark. I tested rearranged or missing evidence, truncation, wrong counts, wrong predecessor and a same-length replacement of Consumed with UnusedClaim. Keeping either affected reference detected the replacement. Keeping both yielded RetainedPrefix and LatestHead. Replacing both left the claim Unadjudicated. An empty or earlier unaffected prefix cannot establish the suffix. The separate other-purpose list is outside this commitment. A consistent supplied history cannot rule out an omitted fork, unseen purpose or competing custodian.
- **Irreversible stops.** Lines 198–234 preserve the earliest non-neutral report position, independently of integrity issues. Eight uncertainty reports stop the history without asserting an attempt. Four preparation reports count an attempt with consumption unconfirmed. Nine outcomes explicitly claim consumption. Each report describes a separate claimed attempt where applicable. Feeding multiple stages of one attempt as separate reports would overcount. A later attempt after uncertainty alone triggers AttemptAfterStop without MultipleAttempts. Each later UnusedClaim counts as a reset, even after a new Link. In `combined/drift` all 19 diagnostics survived together with first stop 0, two attempts, one consumption report and two resets.
- **Malformed claims.** Lines 103–138 and 155–158 require exact tuple types and arities. Positive labels extend through 2³²−1. Only the index length can be null. Counts accept exact integers 0–256. Histories require 1–256 events and the other-purpose list permits 0–256 rows. Digest and key strings require nonzero lowercase 64-hex values. Malformed tails after a reported consumption yielded Refused with RecordShape and zero diagnostic counts. Those zeros say nothing about actual usage.

## Independent replay and calculation

[All four submitted commands](raw/replay.json) exited 0 with empty stderr. Python 3.12.16 on Web Linux x86_64 produced identical output with and without optimization. I reconstructed the expected seven columns for 199 named controls and 484 store rows separately from the submitted driver, then reconstructed the summary. Both lengths and SHA-256 values agreed with H.

| Published output | Bytes | SHA-256 |
| --- | ---: | --- |
| [ELIGIBILITY.json](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/ELIGIBILITY.json) | 674 | `1d94cc1516b707ad3ef7c85913cc88952b14f4f08216346c8be21ab912aa8160` |
| [MATRIX.tsv](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/MATRIX.tsv) | 43,116 | `1593c8b538b79c1a3d06ce2c2fc88b508c26fb35cf3df0a9f803bd5b4adc1db2` |

| Distinct set | Cases | Discrepancy | Refused | Unadjudicated |
| --- | ---: | ---: | ---: | ---: |
| Submitted names | 683 | 608 | 57 | 18 |
| Independently enumerated short histories | 9,330 | 9,299 | 0 | 31 |
| [Supplemental names](raw/additional.tsv) | 1,079 | 794 | 266 | 19 |

The [independent probe](checks/challenge.py) imports the comparator alone from P. It encodes fixture commitments separately and derives attempt, consumption and reset counts from report frequencies and the first non-neutral position. It checks every result, including all three authority fields. The supplemental set includes all 441 ordered pairs of the 21 stop reports across linked contexts, Concurrent in each slot of a 256-event history, simultaneous 256-row limits, 257-row refusals, rollback and anchor substitutions. [Per-group counts, examples and hashes](raw/challenge.json) are identical in both configurations.

For length `n`, there are `6^n` words and `2^n` neutral words. To count words without a reset, add to the neutral words those with `j` neutral events, four choices of first stop and five choices for each remaining event because UnusedClaim is then excluded. Summing `2^j × 4 × 5^(n−j−1)` over `0 ≤ j < n` and adding `2^n` gives `(4 × 5^n − 2^n) / 3`. Subtract this from the total for histories with a reset. Only `2^(n−1)` neutral words end in UnusedClaim.

| Length | Total | With stop | With later unused claim | Unadjudicated |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 6 | 4 | 0 | 1 |
| 2 | 36 | 32 | 4 | 2 |
| 3 | 216 | 208 | 52 | 4 |
| 4 | 1,296 | 1,280 | 468 | 8 |
| 5 | 7,776 | 7,744 | 3,620 | 16 |
| **Total** | **9,330** | **9,268** | **4,144** | **31** |

This exhaustive count covers only the six specified symbols through length five. Each history contributes at most once per column. Longer examples and other symbols are sampled separately.

## Storage and consumption

The [frozen Web store table](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/STORE.tsv) contains 484 independent fixtures of 24 fields. [The generator](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/checks/store_model.c) lines 219–232 and 281–289 establish the placeholder key, modes and columns. The two Qualify controls would conflict if combined with Call under that key. Idle yields uncertainty only. For the remaining 481, the test adds a synthetic attempt report followed by an unused claim. The table itself makes no new claim.

| Evidence in the 481 Call rows | Count | Derivation |
| --- | ---: | --- |
| CompleteStore | 37 | 39 complete minus two Qualify |
| Consumed | 230 | Consumed with incomplete final storage |
| Collision | 2 | Code 5, created masks 0 and 15 |
| PrepareFailed | 77 | 78 with no creation minus the directory collision |
| Partial | 113 | 136 with creation minus 22 marked and the file collision |
| SyncedOnly | 22 | File-zero durability bit set without consumption |

**Nonblocking interpretation of “synced.”** The 22 count is correct for `durable_files & 1`. In the unconsumed depth-four fault series, source inspection implies 29 successful simulated sync returns. The first full write is operation 53, followed by checks 54–55, file sync 56 and checks 57–58. The guard samples straddling operation 56 are 112 and 113. In `operation_57`, `operation_58` and `guard_113` through `guard_117`, the sync returns success but a guard or postcheck stops progress before the bit is recorded. These seven remain Partial. This distinction follows from generator lines 41–48, 142–145 and 299–306 and G1 `store.c` lines 362–409. No Darwin durability is measured here.

G1 `store.h` 41–66 leaves key assignment and durable custody external. `request.c` 33–40 and 84–86 carry and validate supplied references and the fresh-scope flag. The store's own hex check at `store.c` 90–99 is weaker. Exclusive creation under the selected parent cannot establish global one-use history. The file can contain ConsumedNoRetry before live preparation finishes. Lines 412–478 require further syncs, identity checks and a final guard before setting consumption. Thus 214 preparation rows have no confirmed consumption and 267 Call rows report consumption. Neither group establishes launch. In `driver.c` 341–366 and 983–995, the result and descriptor checks precede backend setup, which can still fail.

## Provenance and preservation

| Role | Commit | Tree |
| --- | --- | --- |
| B · custody R02 acceptance | `c2f63200b000363ae52c4d4dae75c5ba014f3c00` | `33b738c714a5b910fd6f6174fc5b7cfb62255fd9` |
| P · tested source | `82d9f51723461628d1595d58745e8358675ba2fe` | `55d49782f9cc424f410b15ed9e7f7f4a1402ca15` |
| H · published evidence | `f44a631e0a78819c5077ca37ab39dc93114292e8` | `aeae134dcb4e84a889967abf00d5ce8b60eb2501` |

[Raw identities and pins](IDENTITIES.json) verify sole parents H → P → B → `cd482d627e98137892f26063b58f830c7f0e8f14`. The four remote heads matched the supplied branch snapshot before publication. P adds three sources. H adds twelve artifacts and prefixes README and WEB_TO_LOCAL by 1,452 and 2,797 bytes, preserving their original bytes as exact suffixes. The [contract](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/PUBLICATION_CONTRACT.json) matches all 17 paths, modes and 16 other pins. The independent record also pins the contract. All four replay files, 19 context pins, 42 protected Git objects, 66 retained state fields and the previous source and scope matched. The G1 tree `81b902e7f0b19690be5b9bcb0369de157712286f` and its 48 files, including 27 proposed build inputs, remain unchanged.

I verified the [custody R02 acceptance](../D5B_P01_BUILD_CUSTODY_R02_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md), all six indexed artifacts plus the index, both metadata pins and exact byte reversal of the line 102 correction. PassBuildCustodySourceOnly stands. CUST-IR-01 remains closed for publication metadata only, with the historical ReturnRequired intact. BC-IR-01 remains closed for documentation only. G1-IR-01 through G1-IR-04 retain Closed_SourceOnly, N-01 retains its documentation resolution. All previous passes and Local-owned records are preserved.

## Return to Primary Implementation

The comparison cannot assign K, authenticate references, establish complete current history, reserve an attempt or grant permission. F06 and F13 still require authoritative evidence. Receipts remain Unadjudicated and EvidenceOnly. Timely live clean controller acknowledgement and independently witnessed actual normal exit 0 of that same supervisor remain necessary. The separate reader condition remains normal child exit 2, VerifiedSelectedRecords / Partial and WholeR04WrapperDigestNotRecorded.

Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 remains independently required. No Local assignment or synchronization, Mac work, private inspection, provider contact, Make or native build, deployment, live observation, supervisor or reader execution. Stop after this Web review.
