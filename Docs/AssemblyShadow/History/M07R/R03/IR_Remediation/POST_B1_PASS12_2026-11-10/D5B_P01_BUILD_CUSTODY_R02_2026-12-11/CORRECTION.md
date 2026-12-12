# CUST-IR-01 · Custody publication identity

**D5B-P01-BUILD-CUSTODY-R02 · 2026-12-11 · Metadata only · Independent closure pending**

The [R01 remote record](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/REMOTE_STATE.json) copied a publication description from an earlier correction. In the custody history, the direct child of B contains only the three Python files. The evidence first appears at H. Primary reproduced the [finding](../D5B_P01_BUILD_CUSTODY_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) and corrected the `publicationIdentity` field at line 102.

## Corrected R01 record

Use [R01_REMOTE_STATE.corrected.json](R01_REMOTE_STATE.corrected.json) when reading the original [custody submission](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md). Its R01 header and original repository snapshots are intentional. The replacement reads as follows.

> External readback identifies custody evidence H, its tree and the latest heads. H has sole parent P. P has sole parent B.

| Role | Commit | Tree | Sole parent |
| --- | --- | --- | --- |
| B · R01 base | `6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0` | `e0adf0f790a82289cf672159d435da0f2dece077` | `a02b5c45cef4e29458eb5cf75315ab2dcf6aaf4c` |
| P · Tested source | `e12b8335fa3c83114f58f8c66b4680018bd301e3` | `17793f52b6266eb47acdaea70ce340886bba8370` | `6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0` |
| H · R01 evidence | `2839d9eddf2ca0c7001dc64e7ec07583fa67b23a` | `f0669351c3bd69a4927809d02e59e9bc0c57aae5` | `e12b8335fa3c83114f58f8c66b4680018bd301e3` |
| R · Independent return | `661fca5e3bfa5a77b926d889ad37e62ae62e275e` | `1b8e1b7c9566e156cbe63ad1a0039005ddb4c582` | `2839d9eddf2ca0c7001dc64e7ec07583fa67b23a` |

The original [contract](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/PUBLICATION_CONTRACT.json) still binds the original record at H. Replacing the text in the corrected copy with the original text recovers the original bytes exactly. Only line 102 differs.

| Record | Bytes | Git blob | SHA-256 |
| --- | ---: | --- | --- |
| Original at H | 4203 | `77497d73a64928c508676c07d368a24d9e1d5c29` | `2d1d0682deae2b962b4db88062b02c4f3486453d071448b387e2ff5a20b32760` |
| Corrected R01 copy | 4230 | `4e9235a1e19673e0e2608b481dc136ee0504a8a7` | `fc4e034b59014b53be91e1f857453c18ea785bd959a842fb908b984f85ba472b` |

## Separate R02 publication

M is the metadata correction containing this document. Its sole parent is R, the independent return. Resolve M and its tree externally from the verified handoff. The [R02 remote record](REMOTE_STATE.json) separates the historical `originalCustody` object from `metadataCorrection`. In the R02 header, `baseCommit` is R and `originalBaseCommit` is B. The R02 [publication contract](PUBLICATION_CONTRACT.json) binds the new records including the corrected copy. The containing tree binds the contract itself.

Primary read the four listed commits from GitHub, checked the fetched Git commit objects against their IDs and compared the raw tree and parent fields. The original remote record and contract returned by GitHub matched the Git bytes. [Checks](CHECKS.json) include the one-field reversal and nine rejected variants covering the stale statement, wrong parents, a second parent, a swapped identity, a wrong tree, a stale pin and an unrelated edit.

## Retained results

Primary reran the four [independent review commands](../D5B_P01_BUILD_CUSTODY_R01_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md) with lazy fetching disabled. Each exited zero with empty stderr. All outputs matched the committed bytes. The historical verifier still reproduces the original mismatch at H. Assess the corrected copy separately.

| Web checks | Original | Additional |
| --- | ---: | ---: |
| Scenarios | 527 | 457 |
| Refused | 149 | 217 |
| Discrepancies | 238 | 111 |
| Unadjudicated | 140 | 129 |
| Interval checks | 10,298 | 1,543 |

Repeated interpreter configurations and the separate matrix emission are counted once. All original code, outcomes, earlier passes and BC-IR-01 closure stand. The [original verdict](../D5B_P01_BUILD_CUSTODY_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md) remains ReturnRequired in history. No real build, delivery, custody, clock or enforcement evidence follows. F05 and all other operational inputs remain open.
