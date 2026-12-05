# C01-R04 implementation and evidence review

**Result: source correction reviewed, focused source-host verification passed, awaiting exact publication readback and actual Local Mac verification.** This is Primary implementation review. It does not grant executable admission, publish a Local result, or open a production gate.

## Exact reviewed and tested inputs

| Input | Bytes | SHA-256 |
|---|---:|---|
| New R04 inline continuation | 54069 | de1ff0932dbc70cdad7f6f1b0ff9ffd15f41bec86aae57d072bf8b0d7baa8cda |
| New focused R04 tests | 111857 | 744b6c85edc23501372d8edcedcd6e8881855928fa7dce2dcc728375d4555750 |
| Shared child bootstrap | 5232 | 4ce20381bbbf1b63c7c3e1d4e4946933208705176372b2fefd8b3efd742c37eb |
| Complete metadata probe | 5290 | 72bf72efdca789d322c4f3962ba935c6845974dddf7dc23d200584583ff1bf64 |

All fifteen retained capture/R02/R03 tool inputs remain byte-identical, including the five deployed release originals and unchanged original fixture bodies. The release still identifies Capture 1.0.1 at 5d313a07b3713e9629b6bacc2f3f4de4e4eb93fb. No manifest or deployed-file pin changed.

## Chosen implementation

The child bootstrap checks required entries before mutation, validates only optional CF, requires snapshot stability, deletes only CF and asserts exact CHILD_ENV before the original body. It does not clear/refill or repair the child's required entries. The parent-only four tool-key allowance stays separate. A known fixture-startup refusal exits silently with 86; the separately pinned probe reports bounded names/counts and fixed failure metadata with exit 17. A fixed probe-source prefix selects that diagnostic path; no operator switch or second interpreter is introduced.

The adapter accepts only exact pinned original fixture requests, in order and at most once, with unchanged environment, interpreter flags, timeouts, stream caps and private UUID setting. It consumes an admitted invocation before delegation and forwards the original result/exception. It changes the original shared argv list so the original fixture report and archive describe the actual bootstrap-plus-body command. Fixture files remain original bodies. A bounded fixed-source hash ledger and report pairing check precede inventory.

The read-only verifier path retains original verifier execution and at most two child launches. The admitted run explicitly loads the pinned original driver definitions, calls original release/runtime/admission checks, and supplies the adapter only to original full selfcheck. It runs exactly eight fixtures without repeating the metadata probe. Inventory receives the original process module. Original functions are not rebound. The full original selfcheck report is archived before additional continuation fields are attached to its returned object for the existing CAPTURE_IDENTITY record. The source says which record contains those extra fields and which does not.

This preserves the five installed files while changing synthetic child argv and top-level run orchestration. Describing it as the unchanged standalone driver run would be inaccurate; the procedure instead names the R04 composition and pins its executable source.

## Review findings resolved before publication

Independent source review identified a deadline/refusal coincidence: the original timeout fixture can report Passed with timedOut=true, empty streams, completed cleanup and integer exit 86. The final continuation explicitly refuses reserved exit 86 before constructing Inventory, even when the original row is Passed. It preserves the original captured metadata and already archived report. The focused regression reproduces the original row acceptance and verifies R04 reports FixtureBootstrapRefused, never constructs Inventory, and adds no successful continuation metadata.

The review also resolved two smaller consistency points: the admitted run launches only the original eight fixtures, without an extra repeated probe; and the outer KeyboardInterrupt status explicitly reports Interrupted_NoAutomaticRetry. The independent reviewer inspected final source SHA-256 de1ff0932dbc70cdad7f6f1b0ff9ffd15f41bec86aae57d072bf8b0d7baa8cda and found no remaining blocker. The reviewer performed read-only source/static pin inspection and did not run the runtime suite or observe the Mac.

The source/continuation templates were separately reviewed for consistency with the preserved existing deployment, absent admission/verification/sink prerequisites, original limits, actual argv evidence, and the procedural same-session gate. Review establishes no installed binary provenance or approval verdict.

## Fresh source-host verification

[VERIFICATION.json](VERIFICATION.json) and original [TEST_STDOUT.txt](TEST_STDOUT.txt)/[TEST_STDERR.txt](TEST_STDERR.txt) record the final exact-input run on **Linux x86_64 / CPython 3.12.16**: **78 distinct passing test methods, no skips**. There are 23 directly adapted parent/deployment cases and 55 new R04 cases; subcases are not counted as separate methods. The exact command, cwd, executable, elapsed time, stream pins, source pins and method names are recorded. Two new Python files pass Python 3.9 grammar parsing; the focused tests also parse the embedded child sources. This is not a CPython runtime-version matrix.

Coverage includes:

- Exact R03-source reproduction of the CF-only mismatch using synthetic values, followed by R04 acceptance after CF-only removal.
- Every required key missing/changed, unknown extras, all four parent-only tool keys, malformed/ambiguous/oversized/wrong-UID/out-of-range CF, and no repair or reassignment of required entries.
- Strict probe schema/canonical JSON, value and value-hash exclusion, digest mismatch, stdout/stderr bounds, timeout, truncation, cleanup failure and interruption handling.
- All eight original fixtures through the unchanged capture helper, including fixed nonzero exit, output limits, timeout and private UUID selection/refusal.
- Full original selfcheck in temporary Linux directories, unchanged archived body hashes, truthful actual argv, original reservation/report limits, and preserved partial effects on failure.
- Original release/admission loaders and full selfcheck in a synthetic composition harness. The Mac runtime observation is controlled in the test; Inventory is a recording stub, receives the original process, and performs no P01 inspection.
- Release/runtime/admission/approval failures, incomplete or mismatched fixture roster/report, environment drift, interruption, no retry, and the reserved-exit-86 deadline race blocking Inventory.
- Byte preservation of retained originals, no original process/selfcheck global overrides, two verify children and eight admitted-run children.

The evidence script compares unchanged parent-policy, reader and capture-metadata guard ASTs against exact R03 source. It verifies retained bytes before and after the final run. Prior 92-method Capture 1.0.1 evidence remains reused exact-source history, not rerun or added to the 78-method total. Earlier R03 test executions and development runs are not included in the final captured total.

## Remaining Local requirements and limits

The current Mac's CF value/shape and actual R04 execution remain unobserved by Primary. Source-host tests use synthetic environments, controlled dependencies and temporary Linux paths. They do not prove Apple startup behavior, installation signatures, runtime provenance or future Mac success. Timeout evidence establishes observed deadline/cleanup behavior; it does not prove the timeout body began before termination.

The exact child environment claim applies after disclosed CF removal before original fixture code. It does not undo startup effects, prove continuous native environment equality or erase memory snapshots. Hashes and bounded syntax checks do not authenticate an environment producer. The verify/admission/run sequence remains a procedural prerequisite requiring genuine same-session evidence references.

Local must verify the authoritative publication and current five-file deployment, pass the complete read-only R04 verification, complete original admission from real facts, and pass the full composed selfcheck before any bounded P01 inventory. Any blocker preserves existing files and partial effects without retry, replacement or cleanup. Local result publication remains separate. Production remains CLOSED_NO_LOCAL_EXECUTION; no Native/Unity/Player execution or real Player coverage is claimed.
