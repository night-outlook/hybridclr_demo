# Primary acceptance of the attempt store review

**D5B-P01-ATTEMPT-STORE-R01 · PassAttemptStoreSourceOnly · accepted 2026-12-11**

Primary accepts the [independent return](../D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md) covering [six-file accounting](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/ACCOUNTING.md), synthetic tests and evidence for part of F07. The [findings](../D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) require no correction. Observe uses a different storage path.

| Identity | Commit | Tree |
| --- | --- | --- |
| Reviewed P | `113d5bda94e447172476ebef5190585395cb4fed` | `0ded2daad198ed7699bafe160202f31db8020d5d` |
| Reviewed H | `d71ddb86a026193d86f71704a5dd8763b84c6cd6` | `0be8e284e9a7c3f8f9328db146b9e7ee7f0e71f7` |
| Independent return | `81b28726d311fdc26e3f292027f0ffa8016cce6b` | `d212e8f837e2398efdc84d77addd0b995c3c1730` |

[Consumption checks](CONSUMED_REVIEW_CHECKS.json) covered 17 submission paths, seven replay inputs, five inspection inputs, 28 protected objects, 47 inherited fields, 12 return additions and 11 [indexed artifacts](../D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_EVIDENCE.json). Primary repeated the [bounded Linux replay](../D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md). Both raw runs matched, including 18 submitted and 14 supplemental inner command records, 64 stream pins, standalone predictions and the separate calculations for 18 bounds.

| Per execution, twice in each of two builds | Rows × fields | Complete | Prepare failures | Final-result failures |
| --- | ---: | ---: | ---: | ---: |
| Submitted | 484 × 24 | 39 | 214 | 231 |
| Supplemental | 47 × 32 | 15 | 6 | 26 |

**Preserve partial effects.** Of the original failures, 103 had exactly the reference Call lengths and concatenated digest. Two also had every file sync bit set and all eight closes known. Completion still failed. A partial directory, an unacknowledged attempt or uncertain consumption gives no authority to reset, retry or reclaim space. Live controller acknowledgement and independent normal exit 0 of that same supervisor remain separately required. The selected partial reader result requires its own normal child exit 2 and wrapper gap.

The supplemental Linux Qualify cases reached the interface bounds of 54,830 clean and 58,885 fault bytes. These artificial snapshots use fields beyond the driver's demonstrated output. Driver saturation remains unproved. Darwin is by source inspection. Sequential simulation gives no leak, concurrency, physical durability, live timing, capacity, custody or eligibility evidence. No earlier full G1 or PE-02 suite was repeated.

All earlier passes retain their scopes, including G1-IR-01 through G1-IR-04 Closed_SourceOnly and N-01 resolved in documentation. The four witness questions remain open. Every decoded witness stays Unadjudicated / EvidenceOnly. No authority, limit or gate changed. See [state](STATE.json).
