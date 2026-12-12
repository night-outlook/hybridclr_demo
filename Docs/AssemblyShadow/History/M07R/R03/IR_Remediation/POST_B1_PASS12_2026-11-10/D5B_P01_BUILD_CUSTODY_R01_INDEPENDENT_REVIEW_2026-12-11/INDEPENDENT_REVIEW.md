# Independent review of build custody R01

**ReturnRequired** · D5B-P01-BUILD-CUSTODY-R01 · 2026-12-11 · Web source only

One correction is required in the publication evidence. **CUST-IR-01** concerns the parent named by [REMOTE_STATE.json](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/REMOTE_STATE.json) at H. The supplied Python model and the reproduced results agree with the stated scope for part of F05. No change to the three Python sources or test outcomes is requested.

[Review request](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings](FINDINGS.json) · [Evidence index](INDEPENDENT_EVIDENCE.json) · [Reproduction](REPRODUCTION.md)

## CUST-IR-01 · The custody publication names the previous correction

Line 102 of `REMOTE_STATE.json` says “External readback identifies correction C, its tree and the latest heads. C has sole parent B.” That sentence is identical to the [build comparison R02 record](../D5B_P01_BUILD_COMPARISON_R02_2026-12-11/REMOTE_STATE.json). In that earlier request C was `a02b5c45cef4e29458eb5cf75315ab2dcf6aaf4c` and its sole parent was `4cafefd1d11d19eb3030d0961d055928fce1b3c4`. The custody request has no C. Its B is the independent return **after** that correction.

| Custody role | Commit | Tree | Sole parent |
| --- | --- | --- | --- |
| B · accepted comparison return | `6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0` | `e0adf0f790a82289cf672159d435da0f2dece077` | Previous R02 correction |
| P · tested source | `e12b8335fa3c83114f58f8c66b4680018bd301e3` | `17793f52b6266eb47acdaea70ce340886bba8370` | B |
| H · evidence | `2839d9eddf2ca0c7001dc64e7ec07583fa67b23a` | `f0669351c3bd69a4927809d02e59e9bc0c57aae5` | P |

The [publication contract](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/PUBLICATION_CONTRACT.json) requires P at line 21 and identifies H at line 127. Its pin at lines 86–90 matches the exact file containing the conflicting text. Treating the evidence as a direct child of B picks the source commit, which lacks the evidence packet. This affects the requested publication check even though Git and the contract independently establish the correct chain. [IDENTITIES.json](IDENTITIES.json) records the raw parent comparison and full file pins.

**Required correction for Primary Implementation.** Publish a metadata-only correction identifying the original custody evidence H and its tree by external readback, with H’s sole parent P and P’s sole parent B. Distinguish the correction’s own publication from those original identities. Bind the corrected record with updated evidence pins and preserve the immutable original packets and outcomes. Recheck the corrected statement against Git. The custody source and prior BC-IR-01 closure stand.

## Identity and preservation

The four remote branch heads agreed with the handoff on `codex/assembly-shadow-r01b-h1`. B to P added only the three Python files. P to H added 12 packet files and prepended 1,369 bytes to README and 2,752 bytes to WEB_TO_LOCAL. Both earlier files remain exact suffixes. All 17 paths have mode 100644. I recomputed all 16 listed pins and separately pinned the contract. P and H share checks tree `6c0e56b7ed6f2e32295f24e592b9950f5f31f8ad`. The H packet tree is `7fe220296298016e0cc60d6da2307c5c1e30302d`.

I verified the seven B additions including the index and all six indexed artifacts. [Primary acceptance](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/BUILD_COMPARISON_ACCEPTANCE.md) agrees with the [R02 findings](../D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json). PassBuildComparisonSourceOnly covers the original source `ecd37c18281b2e680f98bf95a6aedcd146a49823` for parts of F02 and F07. BC-IR-01 remains Closed_DocumentationOnly. Each vector contains 30 tokens including the compiler, with output at index 29. The separate file count is 33. The historical R01 ReturnRequired remains intact.

All 38 protected Git objects and 62 retained state fields matched. The prior source commit, tree and scope are preserved under `acceptedBuildComparison`. The 35 replay and ten inspection inputs matched, including the accepted comparison checks tree `14dd70f47c5b1438cd6dc62e13e7a793ce43ccb8`. The unchanged G1 tree `81b902e7f0b19690be5b9bcb0369de157712286f` has 48 files and 663,568 bytes. Exactly 27 files totaling 460,322 bytes enter the fixture. The other 21 stay outside the test directory.

## Independent results

All four [published checks](raw/replay.json) exited zero with empty stderr. The normal and optimized runs matched both H outputs byte for byte and left every scratch input unchanged. The [independent probe](checks/challenge.py) also reconstructed the full 527-row table and JSON summary from separate expectations. Their lengths and SHA-256 values agreed with the 23,431-byte table and 2,450-byte summary at H.

| Scenarios per configuration | Refused | Discrepancy | Unadjudicated | Total |
| --- | ---: | ---: | ---: | ---: |
| [Submitted](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/MATRIX.tsv) | 149 | 238 | 140 | 527 |
| [Additional](raw/additional.tsv) | 217 | 111 | 129 | 457 |

For the interval checks I enumerated an independent set of input triples and removed each triple as the submitted driver called it. For the small windows I used a four-bit coverage mask and selected the lowest missing bit. A second calculation checked only the window start and interval ends, the only possible starts of uncovered regions. Every earliest tick and return type matched. The [challenge record](raw/challenge.json) includes the distribution.

| Interval set | Covered | Gapped | Refused |
| --- | ---: | ---: | ---: |
| Ten windows × 1,024 subsets | 9,613 | 627 | 0 |
| Reordered spans with duplicates | 24 | 24 | 0 |
| High endpoints | 4 | 6 | 0 |
| **Original 10,298** | **9,641** | **657** | **0** |
| Additional windows and malformed controls | 885 | 651 | 7 |

## What the comparison establishes

- [custody.py](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/checks/custody.py) lines 118–174 validate record shapes, run the accepted comparison and order nine supplied ticks with four build ticks. All 12 adjacent inversions were refused. All 12 adjacent ties were allowed. Ties cannot establish physical order. The extra cases include 96 malformed nested records and eight inherited refusals, including delivery from B instead of A.
- An iterative encoder reproduced reference `ee4fd4766b8fd5d5d22f7adc41f9457882e891e5e74826acee8e07b3289e64c6`. Each of 32 changed contexts produced a distinct key. The last stale span and last stale fault were separately refused for each, including after full coverage. The key binds ordered inputs, times and scope. It excludes the claims themselves, so a regenerated bundle or omitted event still requires independent evidence.
- Lines 65–84 and 177–218 check [T-04](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md) selection, mounts, ancestry, toolchain, configuration, image, writer and wait separately, plus clock and revocation. All 130 one-tick omissions and 130 repairs matched. The snapshot-only example first misses tick 13. Ending coverage at retrieval misses tick 22. A window spanning the unsigned range revealed a deliberately omitted tick at 2⁶³. Retrieval at 2⁶⁴−2 can be covered, while retrieval at 2⁶⁴−1 is refused.
- A combined case retained all ten gaps, late validity, expiry, tied events of all eleven kinds and repeated revocations. A prior stop at tick 2 remained earliest. Expiry before preflight, expiry exactly at retrieval, maximum lists of 256 spans and 64 faults, malformed tails and future events also behaved as specified. These are fixture bounds only.
- The [build proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md) and [effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) still require independent evidence for the actual objects, responsible parties, transfers, clock, uninterrupted controls, storage and enforcement. A clean comparison remains Unadjudicated with actual custody null and authority None. Distinct witness strings cannot establish independence. Nothing here authenticates roles, proves completeness, grants authorization or establishes continuity for execution or an earlier session.

## Return to Primary Implementation and stop

All accepted passes retain their original scopes. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly and N-01 remains resolved in documentation. Decoded witnesses remain Unadjudicated and EvidenceOnly. Conditional receipt still requires a timely live clean controller acknowledgement and independently witnessed normal exit 0 by that same supervisor. The selected partial child result separately requires actual normal exit 2 and WholeR04WrapperDigestNotRecorded.

Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open, including F05. PE-02 remains independently required. No Local assignment, synchronization, Mac work, private inspection, provider contact, Make invocation, target build, deployment, live observation, supervisor or reader execution occurred.
