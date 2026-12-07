# P01 reader R04 correction plan

Request: **D5B-P01-RECONCILIATION-READER-R04**. Reader version: **1.0.2**. Date: 2026-12-06, America/Los_Angeles.

## Objective

Correct the remaining R03 INV-05 archived-interruption reachability defect and OUT-01 terminal fallback exception-context leak from incoming handoff `4626cc51b5208340486f2ad06e8c60e3da09238e`. Preserve the other corrections, fixed reader contract, historical evidence, and Local-owned records. Stop at independent source rereview with production **CLOSED_NO_LOCAL_EXECUTION**.

## Implementation and evidence sequence

1. Authenticate the four repository identities, feature heads, current canonical documents, and the required source files through GitHub Connector. Complete disposable Connector write smokes and retain explicit cleanup status.
2. Trace the retained capture producer's interruption path through command collection, Inventory.query, Inventory.run, and archive construction. Reject every interrupted archived command capture, while preserving interruption evidence in its original terminal failure channel.
3. Reproduce the exact terminal fallback rethrow after a private import failure. Protect terminal normalization and leave private exception handlers before the final numeric exit dispatch. Preserve the output-start latches and the single-record rule.
4. Add direct and standalone archived-interruption regressions and subprocess terminal-rethrow regressions with complete stdout/stderr/exit checks. Correct the two prior positive-control variants that incorrectly treated interruption as archivable. Keep valid timeout, capture-error, cleanup-failure-after-EOF and optional Git exit-1 controls.
5. Record original-source RED results with exact test overlays and focused corrected results. Review the predicates and terminal boundaries independently within Primary.
6. Regenerate the standalone and launch specification. Publish a source commit with the incoming handoff as sole parent, fetch all changed and retained inputs from that immutable commit, then run the complete suite and deterministic builder check.
7. Publish a documentation-only child containing fresh exact-source evidence, regressions, preservation records and the independent request. Prefix README and WEB_TO_LOCAL while preserving their entire previous bytes. Verify the complete publication delta, Local-owned file contents, and all four remote heads.

## Acceptance for resubmission

The exact reported counterexamples fail on incoming source and pass on corrected source. Archived interruption is rejected even when both streams are complete. Terminal failures yield at most one bounded record, a controlled numeric exit, and no private original exception in stderr within the documented caught boundaries. All unaffected tests and source contracts remain supported. Each corrected positive-control test change is disclosed.

Source-host evidence does not establish real Mac archive/runtime behavior or a Python runtime-version matrix. No capture retry, receipt creation, deployment, source synchronization, read-policy revision, cleanup, Unity/native/Player run, or Local publication is assigned.

## Next checkpoint

Independent Review returns **PassPreservedRecordReaderSourceOnly** or **ReturnRequired**, with separate dispositions for INV-05 and OUT-01. Neither Primary review nor passing tests supplies independent acceptance or Local execution authority.
