# Internal review of R03 corrections

Source: **d9dec73b1898f18bd7879fa579761b781f47b081**, tree **070c43fd4d213d1828bc0061204f423b8d8d0c2c**. This record describes Primary's bounded implementation reviews and the evidence supporting resubmission. It is not the formal independent verdict.

## Review work and outcome

The inventory author derived INV-01 through INV-05 from the retained capture driver, filesystem relation and process collector. A separate source reader independently derived those predicates before implementation. After correction, the filesystem author reviewed the inventory changes and direct tests against the same retained sources. No contradiction or over-rejection was found within that scope.

Primary inspected the filesystem corrections, deadline placement, uncertain-close semantics and captured counterexamples. Pending descriptors remain available until their close attempts; attempted numbers with exceptional outcomes are diagnostic uncertainty and are not retried. No successful result follows a cleanup failure. The no-retry reasoning follows the descriptor reuse concern described in [PEP 475](https://peps.python.org/pep-0475/); it is not evidence that a particular close attempt released its descriptor.

A separate source reader reviewed OUT-01. The first latch correction prevented duplicate records but left a fallback invoked from an exception handler exposed after its own completed flush. That path could propagate a late exception with the original exception context. Primary added a handler-origin after-flush regression, reproduced both KeyboardInterrupt and RuntimeError on original source, and moved the fallback's final exit transition inside its guarded block with context suppression. The same reviewer inspected that correction and regression and closed the bounded finding.

These are internal reviews. **Independent rereview remains Pending.**

## Reproduction and correction evidence

| Area | Original-source RED | Corrected evidence |
| --- | --- | --- |
| INV-01 through INV-05 | 85 methods; 43 failing cases/subtests across 20 methods; zero errors. | 85 methods passed in focused validation, then all corresponding methods passed in the fresh exact-source suite. |
| FS-01 and FS-02 | 65 methods; 13 failed assertions and three errors. Principal cases showed one close attempt versus seven required and result release after the deadline. | 65 methods passed, including uncertain outcomes before/after release, reused-number protection, deferred interruption and deadline controls. |
| OUT-01 | Five new methods; five failure reports across four methods, including handler-origin subtests. The preoutput control passed. | All five new methods passed within the fresh exact-source suite, alongside prior packaging/output checks. |

Two filesystem RED errors reflect the new uncertainty diagnostic absent from the old class; one records an ordinary close exception escaping the old handler. They are retained honestly and are not counted as additional independent defects. The behavioral failures separately establish the reported findings.

Raw records and their hashes are in REGRESSION_EVIDENCE.json and its referenced files. Test bytes used for RED match the corrected source test files. All 165 original method ASTs were preserved; 50 methods were added. No historical test result was promoted to a fresh result.

## Exact published source verification

Fresh source-host verification fetched all 18 changed files and 20 retained inputs from the immutable source commit, checked their bytes/SHA/Git blobs, ran the complete suite and deterministic builder check, and checked the same bytes afterward.

**215/215 methods passed**, with zero failures, errors or skips, on Linux CPython 3.12.16. Module counts: entry/bundle/composition 41, filesystem/JSON 65, identity 24, inventory 85. Fourteen Python files passed Python 3.9 grammar parsing; every declared new regression ID resolved to an actual method.

The standalone and literal launch matched the deterministic generator. The reader is version 1.0.1 under request R03; the anchor data shape and output schema remain version 1.

## Remaining boundaries

The implementation reads archived metadata only; Primary has not read the actual Mac archive or validated the installed runtime. Python 3.9 grammar checks do not provide runtime-version coverage. Deadline checks cannot preempt blocked syscalls. An exceptional close has an uncertain individual outcome; arbitrary interruption inside Python bookkeeping, process termination and concurrent/reentrant use are outside the stated cleanup guarantee.

WholeR04WrapperDigestNotRecorded and the resulting Partial distinction remain. Current configuration details, installation provenance and missing historical values are not inferred. Capture/R04 policy and source, historical evidence and Local-owned records remain preserved. No Local invocation or result publication is assigned. Production remains **CLOSED_NO_LOCAL_EXECUTION**.
