# R05 design delta: archived cleanup interruption labels

Request **D5B-P01-RECONCILIATION-READER-R05**, reader **1.0.3**. Incoming source is the exact reader carried by `04da2f9aec00e122dc4f59a638b6d9a05bbf929e`. The user-supplied R04 verdict is ReturnRequired: OUT-01 closed, INV-05 still open. R05 independent acceptance remains Pending.

## The bounded defect

R04 rejects a captured command when the strict Boolean `interrupted` is true. Its cleanup validator also recognizes `PipeCloseInterrupted` as a reason for `pipesClosed=false` and `LeaderWaitInterrupted` as a reason for `leaderReaped=false`. It did not reject these retained interruption error labels when the top-level flag was falsely set to false. A completely sealed archive with valid selected-record hashes, Git blobs and anchors could therefore pass byte integrity and still carry a producer-impossible semantic state.

The same one-way omission exists for the two retained signal-interruption error labels when the separate signal-state field is replaced by an ordinary state. R05 covers the fixed four labels in one predicate, avoiding a second spelling of the same bypass.

## Retained producer proof

The authenticated producer is `Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_process.py`, with the driver in `p01_capture_v1.py`. Their exact input pins are in SOURCE_INPUTS.json; neither file changes.

In the process helper, `_cleanup.interrupt()` sets `metadata["interrupted"] = True` before it tests the cleanup deadline. Only its false return emits any of these codes:

| Retained code | Additional branch fact |
| --- | --- |
| ProcessGroupSignalInterrupted | processGroupSignal is Interrupted |
| LeaderSignalInterrupted | leaderSignal is Interrupted |
| PipeCloseInterrupted | pipesClosed is false |
| LeaderWaitInterrupted | leaderReaped is false |

Each code also implies deadlineExceeded=true, cleanupCompleted=false and commandSucceeded=false. These are implications from the retained source, not values the reader should infer and repair. A retried interruption may leave no error code, so the existing top-level interruption guard remains necessary.

`run_command()` raises `CaptureInterrupted(result)` whenever interrupted is true. That exception inherits KeyboardInterrupt. `Inventory.query()` records its detached failure row and rethrows. The ordinary collection handlers do not absorb it; the run cannot reach `archive_files()`. This excludes interrupted captures from an admitted archive even when both streams reached EOF or cleanup.required remained false. Terminal interruption output and possible partial archive-write effects remain outside this selected-record contract.

## Implementation

Immediately after validating and deduplicating cleanup error entries, `inv_capture()` rejects the explicit tuple `ProcessGroupSignalInterrupted`, `LeaderSignalInterrupted`, `PipeCloseInterrupted`, `LeaderWaitInterrupted` with **InventoryArchivedCleanupInterrupted**. The preceding strict Boolean validation and **InventoryArchivedCaptureInterrupted** guard remain unchanged.

This check consumes the original validated error list, so a false interruption flag or an ordinary signal state cannot hide a known interruption marker. It is a fixed-code test; it does not reject arbitrary unknown codes merely because their text ends with Interrupted. Unknown-code redaction and gap reporting are preserved. Ordinary failure, timeout, capture-error, output-limit and optional-Git-exit semantics are unchanged. No contradictory record is normalized into an admitted record.

The only executable behavior change is this predicate. `parts/common.py`, `parts/entry.py`, `build_bundle.py` and ANCHOR_SCHEMA.json receive version/request metadata changes. The builder regenerates `p01_reconcile_v1.py` and LAUNCH_SPEC.json from those source files. Output schema and anchor schema remain version 1.

## Exact regressions and controls

`test_archived_cleanup_interruptions.py` contains four new methods. It aliases the existing composition helpers without subclassing their tests. Each setup loads the standalone artifact and constructs a disposable synthetic archive. After the failure row is changed, the fixture reseals all selected JSON bytes, original stream index entries, byte lengths, SHA-256 digests, Git blobs, prior index digest and total/count anchors. The test calls `reconcile_records`, exercising the real named/held filesystem reads, strict JSON reader, identity checks and inventory projection.

The two negative methods supply complete, untruncated streams with exitCode=0 and cleanup.required=false. The relevant completion field is false, cleanup deadline is exceeded, and the only concealed interruption fact is `interrupted=false`. They use normal stream originals and observed before/after executable identities. Their Xcode query remains a failed attempted command: the global ledger contains it, while HOST_METADATA has neither a successful command copy nor an assigned Xcode observation. The failure and finding are MetadataCommandFailed. Both tests require the exact new refusal code.

The paired controls substitute `PipeCloseFailed` or `LeaderWaitFailed`, keep interrupted=false and deadlineExceeded=false, and retain the matching failed completion field. A cleanup-only wait failure retains the previously observed exitCode=0; the final wait's leaderReaped=false does not erase that returncode. Both controls require **VerifiedSelectedRecords**, **Partial**, successful selected-record and stream-reference integrity checks, and the exact cleanup error in the projected command. Ordinary cleanup failures can reach the producer's partial archive path and must remain accepted.

`test_cleanup_code_semantics.py` adds two direct methods proving that the signal-interruption labels cannot evade the same code predicate by retaining NotRequired signal states. All six methods are RED/GREEN scoped in REGRESSION_MAP.json. On the incoming source plus only the new test overlays, the four rejection methods fail because no ReconcileError is raised; the two controls pass. On the corrected candidate, all six pass. Fresh verification after source publication is required before handoff readiness.

All 228 prior methods and every prior test-file byte remain unchanged; six additions bring the suite to 234 methods. The closed OUT-01 tests remain in the full suite. Its terminal fallback control flow, output-start latches, numeric exit admission, final dispatch and exception-context isolation are unchanged. The builder and entry part must equal the incoming files after only normalizing version 1.0.3 to 1.0.2 and request R05 to R04.

## Preserved boundaries and limits

The six fixed application reads, independent prior anchors, strict JSON, selected byte/SHA/Git-blob checks, named/held identity, chunk sizes, deadlines, privacy and output caps do not change. Raw streams remain un-read by the application. The retained capture release, continuation source and filesystem read policy are unchanged. WholeR04WrapperDigestNotRecorded remains an explicit limitation; VerifiedSelectedRecords can coexist with Partial.

Source-host tests use synthetic disposable files and source-host subprocesses. They do not establish actual Mac archive contents, installed-runtime provenance, the Mac/Python runtime matrix, repeated-fault terminal guarantees, continuous filesystem custody, a rerun of the retained selfcheck or any Unity/native/Player result. Existing syscall and terminal-guard limitations remain.

Preserve all prior evidence packets, LOCAL_VALIDATION.md, RETURN_TO_WEB.md, the existing release/admission/approval/verification directories and the actual P01 archive. D5BLocalExecution and D5LocalValidation stay NotAuthorized. No Local invocation, cleanup, synchronization or publication is assigned. Production remains **CLOSED_NO_LOCAL_EXECUTION**; R03Accepted, H2Passed and ReadyForHumanReviewGate remain false, and all 18 real Player cells remain NoCoverage.
