# Independent rereview: remaining R03 INV-05 and OUT-01

Request: **D5B-P01-RECONCILIATION-READER-R04**. Reader version: **1.0.2**. Date: 2026-12-06, America/Los_Angeles.

## Exact subject and requested verdict

Return **PassPreservedRecordReaderSourceOnly** or **ReturnRequired**, with separate dispositions for the remaining R03 **INV-05 archived-interruption reachability** and **OUT-01 terminal fallback exception-context leak**.

Corrected source **00a2cb20e3f481871557309af99688fac97aaf35**, tree **82d7001d09174863d99848c614457ab4ed7186ae**, has sole parent incoming handoff **4626cc51b5208340486f2ad06e8c60e3da09238e**. Its complete delta is **16 paths: nine reader/schema/generated/test modifications, one added standalone-composition test file, and six R04 source documents**. The incoming R03 implementation was d9dec73b1898f18bd7879fa579761b781f47b081.

The containing handoff is a documentation-only child with corrected source P as sole parent. SOURCE_PUBLICATION_RECEIPT.json lists its exact path/status scope; the final external handoff supplies its actual SHA. Verify that relationship and the complete delta. Historical evidence packets, capture/R04 source and Local-owned records are inherited unchanged.

The user supplied the two residual findings as the authorized correction scope. This packet provides Primary reproductions and internal review, not a substitute prior independent report.

## Read order

1. Current Docs/AssemblyShadow/README.md and Handoff/WEB_TO_LOCAL.md prefixes.
2. This request, DESIGN_DELTA.md, CANDIDATE_SCOPE.json and REGRESSION_MAP.json.
3. At corrected P: parts/inventory.py, build_bundle.py, generated standalone and LAUNCH_SPEC.json; entry/common and anchor schema metadata.
4. tests/test_inventory.py, tests/test_archived_interruption.py and tests/test_entry.py, including the three changed existing methods.
5. VERIFICATION.json, SOURCE_HOST_STATIC.json, complete raw full-suite streams, and REGRESSION_EVIDENCE.json with its exact raw records.
6. INTERNAL_REVIEW.md, SOURCE_INPUTS.json, SOURCE_PUBLICATION_RECEIPT.json, CANONICAL_PRESERVATION.json and REMOTE_STATE.json.
7. Retained capture process/driver source when checking the archived reachability predicate. Read older documents only for a concrete retained-contract question.

## Required adjudication

**INV-05:** Trace run_command's unconditional CaptureInterrupted raise, Inventory.query's rethrow and the collection handlers through the archive boundary. Confirm that the reader rejects interrupted=true for every archived captured command, including complete streams, required/non-required cleanup, unlaunched ownership-unavailable capture, Git, host and private UUID rows. Confirm the fixed InventoryArchivedCaptureInterrupted refusal.

The two standalone regressions reseal synthetic archives with consistent independent anchors and selected-file pins. The predecessor accepted both the captured-prefix and complete-stream cases. Confirm that the correction rejects them semantically and preserves legitimate timeout, output-limit, capture-error, cleanup-failure-after-EOF and optional Git exit-1 records. Interruption evidence in the capture terminal failure channel and possible partial archive-write effects remain outside this archived-command predicate.

**OUT-01:** Inspect the literal as well as its generator. The exact predecessor counterexample interrupts the bare SystemExit rethrow in _source_failure, after fallback entered from a private PermissionError and finished its public record. Inspect _source_main, _source_status, the separate outer terminal guard and final fresh numeric dispatch. The normalization handler itself must remain inside that guard.

Confirm the exact terminal-rethrow tests reach the bare raise with SystemExit active and PermissionError in its context. Check full child stdout/stderr/exit for KeyboardInterrupt, RuntimeError and private string SystemExit; inspect the interrupted-import path, reader/bootstrap relay, and status-admission neighbor. Verify one public record, no private sentinel, empty stderr, controlled numeric exit, and the Python-level final __context__/__cause__ checks. Preserve the existing output-start latches.

Do not extend these guarantees to unlimited repeated interruptions, fatal termination or a new fault at the irreducible final dispatch. The design states that boundary explicitly.

## Evidence and test changes

The complete fresh suite ran against the immutable published source after all **16 changed files plus 29 retained inputs** were fetched and matched. It passed **228 tests**, zero failures/errors/skips, on Linux CPython 3.12.16: entry/bundle/composition 48, filesystem/JSON 65, identity 24, inventory 89, and new standalone interruption composition 2.

There are **13 added methods**, **212 unchanged incoming method ASTs**, and **three modified existing methods**, with no removals. Two INV-05 methods lose the invalid interrupted acceptance variant while retaining valid fault controls. One OUT-01 method gains stronger context/cause assertions. REGRESSION_MAP.json identifies all of them.

All 15 Python files passed Python 3.9 grammar parsing. Deterministic regeneration matched. All 45 authenticated file identities matched again after verification. A separate seven-method subset rerun captured **11 exact-source terminal subprocess cases**, all with empty stderr; those seven methods are already included in the 228 total.

Original-source RED evidence is scoped precisely:

- Inventory: 89 methods, 16 failing interruption subtests, zero errors.
- Standalone composition: two methods, two missing-refusal failures, zero errors.
- Output: six applicable methods, eight subprocess cases, six behavioral failures, zero errors; the two normal controls pass. The new status-helper locator is excluded from RED because that helper did not exist in the predecessor.

The reproduced original private-import interruption writes one 335-byte public record, exits -2, and writes 750 stderr bytes containing the synthetic private sentinel. The review's 804-byte traceback used a different harness; the fault site and disclosure match. Corrected source exits 130 for that case with one public record and empty stderr.

REGRESSION_EVIDENCE.json preserves exact raw bytes, test-overlay identity, preliminary fixture-setup errors, focused scopes and fresh source results. Do not promote the early fixture-setup failures or R03-version focused run into final R04 evidence.

For a needed source-host reproduction from an isolated copy of corrected P:

```sh
python3 -B -m unittest discover -s Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/tests -p 'test_*.py' -v
python3 -B Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/build_bundle.py --check
```

The terminal capture helper and exact invocation are retained with the evidence. These source-host commands are not assigned against the preserved Mac installation.

## Preserved boundaries and return

The fixed six application reads, independent prior anchors, named/held identity policy, byte/chunk/deadline limits, selected SHA/Git-blob checks and stream non-reading/privacy rules remain unchanged. WholeR04WrapperDigestNotRecorded remains an explicit historical gap, so otherwise verified selected records may still produce Partial.

All branches remain codex/assembly-shadow-r01b-h1. Sibling heads remain hybridclr c3c232023724cbad565b85e9b2c3beea8ce2789a, hybridclr_unity 948c0e3b4f8891481301770115e8ba4945eea6de, and il2cpp_plus 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3. Full reference Mac paths and existing-object scope are in WEB_TO_LOCAL. No package/native/build pin is created.

Return the verdict, exact P/tree/containing-H identities, separate finding dispositions, evidence consulted/reproduced, any concrete counterexample and remaining assumptions. Publish a source-review document only if that reviewer publication is assigned. Leave Local-owned records intact.

Stop after independent source rereview. Required Local validation now: **none assigned**. Any later invocation proposal must account for existing deployment/admission/approval/verification/archive objects and independently establish runtime/stdlib admission, actual prior-anchor provenance, the exact reviewed launch and complete caller stream/exit capture.

Production remains **CLOSED_NO_LOCAL_EXECUTION**. D5BLocalExecution/D5LocalValidation NotAuthorized; approvedEnvelopeGitBlob null; independentlyReviewedExecutableAdmission Pending; R03Accepted/H2Passed/ReadyForHumanReviewGate false; native/Unity/Player NotRun; all 18 real Player cells NoCoverage.
