# R03 correction and resubmission plan

Request: **D5B-P01-RECONCILIATION-READER-R03**. Date: 2026-12-06, America/Los_Angeles.

## Objective and boundary

Correct INV-01 through INV-05, FS-01 through FS-02 and OUT-01 from the user's R02 review return, starting at demo `65a57edc847358519007ee62f051ade016887f0a`. Reader version becomes 1.0.1; the schema remains version 1 and the implementation directory remains P01ReconcileV1.

Preserve the R02 source/evidence in history, all existing evidence packets, the capture/R04 implementation and policy, and Local-owned records. Keep Local invocation and Local result publication unassigned. Production remains **CLOSED_NO_LOCAL_EXECUTION**.

## Completed preparation and required publication sequence

1. Confirm the four repository identities, branch heads and pull/push permissions through the Connector. Verify its tree/commit/ref write path on unique disposable branches and read back every created head.
2. Fetch the incoming reader, retained capture sources and referenced source documents at the exact starting commit. Verify byte counts, SHA-256 and Git blob IDs in a separate baseline copy.
3. Independently derive the eight predicates from retained source. Add focused counterexamples and valid controls, preserve RED output against isolated baseline copies with only the new tests, implement the corrections, and retain GREEN output.
4. Regenerate the readable standalone and literal launch specification. Review the corrections and run the composed synthetic suite. Resolve concrete review findings before publication.
5. Publish the corrective source commit. Fetch its exact changed files and required retained inputs, verify their bytes and Git blobs, and run fresh source-host verification against that immutable commit.
6. Publish a documentation-only child containing raw exact-source evidence, regression evidence, review resolutions, publication/preservation receipts, the rereview request and canonical prefixes. Verify all four final remote heads.
7. Stop at **Independent Review**. Requested verdict: PassPreservedRecordReaderSourceOnly or ReturnRequired. A passing source verdict still leaves the concrete Local invocation scope pending.

The independent rereview must use the new exact source and evidence. The prior 165-test result remains historical; it is not promoted to verification of these corrections.

## Later Local requirements

Any later proposal must account for the already existing deployment, admission, approval, verification and archive objects, independently admitted installed runtime/stdlib, actual prior-session anchors, exact reviewed literal launch, complete output/exit capture and all published bounds. No capture replay, policy revision, checkout synchronization, receipt creation, cleanup or publication follows automatically.
