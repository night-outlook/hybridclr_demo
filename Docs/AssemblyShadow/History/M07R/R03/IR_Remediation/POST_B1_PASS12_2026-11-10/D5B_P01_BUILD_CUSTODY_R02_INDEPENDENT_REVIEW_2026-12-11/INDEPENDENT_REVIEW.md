# Independent adjudication of CUST-IR-01

**PassBuildCustodySourceOnly** · D5B-P01-BUILD-CUSTODY-R02 · 2026-12-11

**CUST-IR-01 is Closed_PublicationMetadataOnly.** The [corrected R01 copy](../D5B_P01_BUILD_CUSTODY_R02_2026-12-11/R01_REMOTE_STATE.corrected.json) at M identifies the original evidence H with sole parent P and P with sole parent B. The separate R02 record identifies M with sole parent R and R with sole parent H. Both statements agree with the raw Git objects. No material finding or required correction remains.

This pass covers the Web comparison of supplied synthetic custody claims from preflight through two builds, delivery and retrieval for part of F05. Read the [original comparison](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/CUSTODY.md) with the [R02 correction](../D5B_P01_BUILD_CUSTODY_R02_2026-12-11/CORRECTION.md). The [historical ReturnRequired](../D5B_P01_BUILD_CUSTODY_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) remains accurate for the original bytes at H.

[Request](../D5B_P01_BUILD_CUSTODY_R02_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings](FINDINGS.json) · [Evidence index](INDEPENDENT_EVIDENCE.json) · [Reproduction](REPRODUCTION.md)

## Verified history

I verified all four remote branch heads and rehashed the following five commit objects and their root trees. With Git replacements disabled, each header contained exactly one parent. The [identity record](IDENTITIES.json) includes every parent ID.

| Role | Commit | Tree | Parent |
| --- | --- | --- | --- |
| B · original base | `6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0` | `e0adf0f790a82289cf672159d435da0f2dece077` | `a02b5c45cef4e29458eb5cf75315ab2dcf6aaf4c` |
| P · tested source | `e12b8335fa3c83114f58f8c66b4680018bd301e3` | `17793f52b6266eb47acdaea70ce340886bba8370` | B |
| H · original evidence | `2839d9eddf2ca0c7001dc64e7ec07583fa67b23a` | `f0669351c3bd69a4927809d02e59e9bc0c57aae5` | P |
| R · original independent return | `661fca5e3bfa5a77b926d889ad37e62ae62e275e` | `1b8e1b7c9566e156cbe63ad1a0039005ddb4c582` | H |
| M · metadata correction | `cd482d627e98137892f26063b58f830c7f0e8f14` | `6674e7e960970c229d8442532e243046cf9228ad` | R |

P adds only `custody.py`, `check_custody.py` and `interval_cases.py`. H first adds the original remote record and its contract among twelve evidence files and updates the two entry points. R adds ten review files. Its nine indexed artifacts and the index matched. The checks tree `6c0e56b7ed6f2e32295f24e592b9950f5f31f8ad` is identical at P, H, R and M.

## Exact correction and preservation

Line 102 of the [original record](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/REMOTE_STATE.json) incorrectly describes a prior correction C. The corrected `publicationIdentity` matches the text required by R exactly.

> External readback identifies custody evidence H, its tree and the latest heads. H has sole parent P. P has sole parent B.

The 4,105 bytes before the value and four bytes after it are identical. The 94-byte value became 121 bytes. Forward substitution reproduced all 4,230 corrected bytes. Reversing that substitution restored all 4,203 original bytes. A separate comparison of decoded JSON confirmed that no other field changed.

| Record | Bytes | Git blob | SHA-256 |
| --- | ---: | --- | --- |
| H · original | 4,203 | `77497d73a64928c508676c07d368a24d9e1d5c29` | `2d1d0682deae2b962b4db88062b02c4f3486453d071448b387e2ff5a20b32760` |
| M · corrected copy | 4,230 | `4e9235a1e19673e0e2608b481dc136ee0504a8a7` | `fc4e034b59014b53be91e1f857453c18ea785bd959a842fb908b984f85ba472b` |

The [original contract](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/PUBLICATION_CONTRACT.json) binds the first record. The [new contract](../D5B_P01_BUILD_CUSTODY_R02_2026-12-11/PUBLICATION_CONTRACT.json) binds the second and agrees with [R02 remote state](../D5B_P01_BUILD_CUSTODY_R02_2026-12-11/REMOTE_STATE.json) on the separate correction history. The R01 header and repository snapshots remain intact in the copy. The independent verifier accepted the exact correction and rejected all nine reported classes of incorrect variant plus seven additional controls, including substituted parent text, changed final LF, an extra return parent and a wrong correction tree.

M added eight metadata and documentation files. README gained a 1,356-byte prefix and WEB_TO_LOCAL gained a 2,491-byte prefix. Both original byte streams remain exact suffixes. All ten paths are mode 100644. The nine contract pins and a separate recomputation for the contract itself matched the Git objects. All 40 protected objects and 69 inherited fields matched, including Local-owned records and the accepted comparison. BC-IR-01 remains Closed_DocumentationOnly under PassBuildComparisonSourceOnly.

## Fresh Web Linux replay

I executed R’s four commands with EOF stdin and separate output streams. All exited zero, produced empty stderr and matched the respective R blobs byte for byte. The identity output still reports the historical mismatch at H. The other outputs reproduced both Python configurations and the independent matrix. The [replay record](raw/replay.json) gives the exact commands, limits and stream pins.

| Scenarios counted once | Refused | Discrepancy | Unadjudicated | Total |
| --- | ---: | ---: | ---: | ---: |
| Original | 149 | 238 | 140 | 527 |
| Additional | 217 | 111 | 129 | 457 |

| Interval checks counted once | Covered | Gapped | Refused | Total |
| --- | ---: | ---: | ---: | ---: |
| Original | 9,641 | 657 | 0 | 10,298 |
| Additional | 885 | 651 | 7 | 1,543 |

I recomputed the earliest issue from the gaps and stops in each applicable row of both matrices. All agreed. Replay retained coverage of ten separate subjects, retrieval itself, timeline ties and inversions, expiry, revocation, simultaneous issues, malformed records, stale references and unsigned endpoints. The match establishes internal consistency under the supplied assumptions. A regenerated bundle or missing event can still require independent evidence. No actual custody, authenticated role, real clock, transfer, monitoring or enforcement has been established.

## Return to Primary Implementation and stop

All earlier accepted passes retain their scopes. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly. N-01 remains resolved in documentation. Witness records remain Unadjudicated and EvidenceOnly. A receipt still depends on timely live clean controller acknowledgement and independently witnessed normal exit 0 of the same supervisor. The selected partial result separately requires normal child exit 2 and WholeR04WrapperDigestNotRecorded.

Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13, including F05, remain open. PE-02 remains independently required. No Local assignment or synchronization, Mac work, private inspection, provider contact, Make invocation, target build, deployment, observation, supervisor or reader execution occurred.
