# Primary verification of I1-R06 and I1-R07

Primary reproduced all seven newly returned contradictions on the incoming verifier. Each now rejects during independent basis validation after all eight original pins and all eight parses, before any upstream structure or record completes. The eleven earlier negatives retain their independent dispositions. All four controls complete with execution authority closed. M03 and M04 await independent rereview. [Incoming independent review](../D5B_POST_S4_I1_R04_R05_CORRECTION_2026-12-02/INDEPENDENT_REVIEW.md) · [Tested source](https://github.com/night-outlook/hybridclr_demo/commit/841c70cc96d54d4b26ee5ec559550c15c9b4ea64) · [Two-file correction](https://github.com/night-outlook/hybridclr_demo/compare/4946931fd079d171a8b885887523ebcd99b6e138...841c70cc96d54d4b26ee5ec559550c15c9b4ea64)

| Finding | Corrected behavior | Positive control |
|---|---|---|
| I1-R06 · Per-checkout paths | At each of the four source roots and the runner, `.git/objects` and `.git/refs` must be directories. Files or descendants at required-absent `.git/shallow`, `.git/info/grafts` and `.git/objects/info/alternates` reject. Projected worktree paths now use the existing repository-path grammar, including mixed-case `.git` components. | `.git/private/tool` remains admissible. Private files stay specific to their checkout. Tests also admit component lookalikes and retain the earlier distinct-tree behavior. |
| I1-R07 · Writer contents | An authenticated original that parsed as a complete JSON object cannot supply the Python assignment for either side of the writer transformation. This includes strings that spell the assignment. The verifier also excludes known frozen files whose measured contents are incompatible with the required writer. | Replacing the single closed literal in the golden source yields writer blob `27a93b72a9e7c85ca461dac4b6be89cea163f171`. The resulting complete golden packet passes with authority closed. |

The returned runner-directory witness has basis `bd0470682290ac4b08762b6080221bcb223da239`. In the writer witness, the 3,719-byte golden envelope contains zero occurrences of the designated name or its own Git identity. Using those bytes as the runner writer gives tree `a6cfeb4b19449029656bb6e350c4cc5a78132f27`, sole-parent runner `8d18499adf06f91f88aa6f717264c6bd5d5646dd` and basis `3d49c76b7d199118436b462df5efb836c0868073`. The frozen-file audit measures 27 named originals, including the two previously excluded writers. Qualification of an opaque writer’s actual code, imports and execution remains a later increment. [Independent original bytes and hashes](../D5B_POST_S4_I1_R04_R05_CORRECTION_2026-12-02/INDEPENDENT_EVIDENCE.json) · [Frozen original identities and measurements](FIXED_WRITER_AUDIT.json)

| 22 exact packets | Return source | Corrected source |
|---|---:|---:|
| Rejected in independent basis | 8 | 15 |
| Rejected at Git object consistency | 3 | 3 |
| Structurally verified, authority closed | 11 | 4 |

Primary reconstructed the five administrative-path witnesses, the mixed-case projected spelling and the envelope-as-writer contradiction. The four valid controls use a fresh Q, a disjoint controller at a checkout of the shared tree, a private administrative path and the genuine writer transformation. All 176 role-specific Git blob/SHA-256 pairs, all 22 canonical review digests and all 22 destination keys matched the independent records on each revision. The three later rejections completed the basis, both descriptors and the envelope. [Packet identities, observations and progress](PACKET_REPLAY.json)

| Exact-source check | Passed methods | Transcript |
|---|---:|---|
| Primary host, isolated Python | 61 | [Host log](HOST_TESTS.log) |
| [I1 Actions job](https://github.com/night-outlook/hybridclr_demo/actions/runs/47067771084/job/144119089338) | 61 | [Issued log](CI_I1.log) |
| [S4 Actions job](https://github.com/night-outlook/hybridclr_demo/actions/runs/47067770904/job/144119089076) | 253 | [Issued log](CI_S4.log) |
| [RETAINED Actions job](https://github.com/night-outlook/hybridclr_demo/actions/runs/47067770976/job/144119091725) | 315 | [Issued log](CI_RETAINED.log) |

The three scoped CI jobs recorded 629 successful method executions across 590 distinct class/method pairs. S4 and retained CI share 39. The host repeated the same 61 focused methods. Its 1,145 null substitutions are subtests. The ancillary B1 workflow passed on Ubuntu and macOS. Four ancillary workflows were cancelled after their Ubuntu jobs each reported 25 errors in 463 tests. Their failed steps, missing-input signatures and visible error headings match the previous tested source. The paired macOS jobs were cancelled. [Source, CI and ancillary receipts](PRIMARY_EVIDENCE.json)

The documentation commit containing this report is the sole-parent child of `841c70cc96d54d4b26ee5ec559550c15c9b4ea64`, tree `4a8e307b27ac1a3465ae9bb57af8c942361e776b`. The incoming return, source, unchanged fixture, retained approval literals and Local-owned handoff records are pinned in the machine evidence. Physical Mac checkout paths are unverified. Local execution remains closed. Native, Unity and Player validation remain `NotRun` and all 18 real cells retain `NoCoverage`. Increment 2 awaits independent acceptance and separate continuation. [Rereview instructions](INDEPENDENT_REVIEW_REQUEST.md)
