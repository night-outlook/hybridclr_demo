# S2-R02 correction · packet index

**S2-R02 corrected by Primary. Independent S2 rereview pending. WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION.**

Primary reproduced S2-R02 on `03e43cd6c5f276332fa7a4208c001f8a012770ed` and corrected the writer/command validator. An observed successful exit must now agree with independently recorded writer activity even when the separate invocation flag is null. The exact returned pair now rejects before physical inspection. Coherent nonzero and standalone writer records remain admissible.

CI-tested source `75d19e0496fed2b29e6d320f2354f49ee2909869`, tree `3fcba1712064c532c57a214b3536986dcfdf2c9a`, is the direct child of the independent return `eecc7d52cf3facd6615c4a59d8fce36661c1ab4c`. Its three changes are the V2 writer, the V2 test module and the correction design. The commit containing the final evidence is its documentation-only child. The independent record for S2-R01 and its follow-on finding S2-R02 is preserved at the source parent. [Independent return](../D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/INDEPENDENT_REVIEW.md)

1. [Primary report](PRIMARY_REPORT.md) gives the observed before/after behavior and verification results.
2. [Design](DESIGN.md) identifies which writer events prove participation and when the check applies.
3. [Verification status](VERIFICATION_STATUS.md) maps M76–M80 and the retained controls.
4. [Primary evidence](PRIMARY_EVIDENCE.json) contains the literal reproduction, actual receipts, source identities, suite inventories, run metadata and limits. Raw transcripts are [host](HOST_TESTS.log), [successor](CI_SUCCESSOR.log) and [retained](CI_RETAINED.log).
5. [Independent review request](INDEPENDENT_REVIEW_REQUEST.md) identifies the decision and where to publish it.
