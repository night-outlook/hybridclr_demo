# Primary verification of I1-R08

Primary reproduced all three impossible writer declarations on the incoming source. On corrected source `a4a689b8841e54df9abbe15a45eae8a76a385339`, `None`, `if` and `__debug__` each reject during independent basis validation after eight pin checks and eight parses. Neither completion list has an entry. The rebuilt `match` writer and the original writer pass with all authority closed. M04 awaits independent rereview. [Source diff](https://github.com/night-outlook/hybridclr_demo/compare/657049d99bab15c0d5897fb25e84910b823e8407...a4a689b8841e54df9abbe15a45eae8a76a385339) · [Incoming independent verdict](../D5B_POST_S4_I1_R06_R07_CORRECTION_2026-12-03/INDEPENDENT_REVIEW.md#i1-r08-assignment-target)

The verifier keeps the existing one-to-96-character ASCII identifier rule, then checks Python’s hard keywords and the reserved target `__debug__` for the writer literal. Python permits the contextual name `match` at this position. Other inventory labels keep their existing grammar. The change touches the verifier and its regression suite. The original fixture and approved semantic inputs retain their pins.

| Exact immutable packets | Before correction | After correction |
|---|---|---|
| Three new reserved assignment targets | Structural success with authority closed | Independent basis rejection |
| Rebuilt `match` control | Structural success | Structural success with authority closed |
| 22 earlier packets | 15 basis rejections, 3 Git consistency rejections, 4 closed controls | Each retained its outcome, progress and rejection message where applicable |

The `None` case changes the declaration while keeping the golden H and A publications. The basis blob is `9f6e6d4902c48f8e5ec470ae45b9e3e03fb07719`. Its eight-role pin-map fingerprint is `a648d3eddfd1d9280495351141479a7dafbb3c631e158615d3b22cc32f3c59b8`. For the `match` control, rebuilding the actual fixture writers, envelope and publications gives H `fda9c0b026521cbdccbb6a68ba00906ac2c13211` and runner A `c94e50f6965d0381b3eb406bf1a990454d8a2abc`. Both tested revisions matched all 208 original Git blob/SHA-256 pairs, 26 canonical review digests and 26 destination keys. [Original independent inputs](../D5B_POST_S4_I1_R06_R07_CORRECTION_2026-12-03/INDEPENDENT_EVIDENCE.json) · [Observed before and after](PACKET_REPLAY.json)

The focused suite covers all 35 hard keywords and `__debug__`, invalid spellings, the 96-character boundary, contextual names and an inventory-only data label named `if`. A separate host syntax check compiled the closed and replacement assignment forms for 41 names. Python rejected both forms for all 36 prohibited names and accepted both for the five legal names checked. [Syntax observations and method inventory](PRIMARY_EVIDENCE.json)

| Exact-source check | Passed methods | Transcript |
|---|---:|---|
| Primary host, isolated Python | 65 | [Host transcript](HOST_TESTS.log) |
| [I1 CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072981069/job/144136860011) | 65 | [Issued job log](CI_I1.log) |
| [S4 CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072980847/job/144136859725) | 253 | [Issued job log](CI_S4.log) |
| [RETAINED CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072980947/job/144136860275) | 315 | [Issued job log](CI_RETAINED.log) |

The three scoped CI jobs recorded 633 successful method executions across 594 distinct class/method pairs. S4 and retained CI share 39 methods. The host repeated the focused CI method set. The 1,145 null substitutions are subtests. Ancillary B1 passed on Ubuntu. At 2026-12-03 09:19:28 UTC, [its macOS job](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072980916/job/144136859892) was queued. The other four ancillary workflows were cancelled after their Ubuntu jobs each reported 25 errors in 463 tests with exit code 1. Their failed steps, missing-input signatures and visible error headings matched the previous source. The paired macOS jobs were cancelled. [CI and ancillary receipts](PRIMARY_EVIDENCE.json)

The demo handoff commit contains documentation and evidence. Its sole parent is the tested source, tree `8fd47c6f472af38ed4ca8a23e58972a387fe49cd`. Mac paths remain unverified, Local execution remains closed, and native, Unity and Player validation remain `NotRun`. All 18 real Player cells retain `NoCoverage`. Increment 2 requires independent acceptance and separate continuation. [Rereview request](INDEPENDENT_REVIEW_REQUEST.md)
