# Independent source review request

Request: **D5B-P01-RECONCILIATION-READER-R02**. Date: 2026-12-06, America/Los_Angeles.

## Requested decision

Review the fixed preserved-record reader and return **PassPreservedRecordReaderSourceOnly** or **ReturnRequired**. This is a source review checkpoint. It does not authorize a Mac process, archive read, deployment, capture replay, checkout synchronization, cleanup, policy change, Local result publication or production admission.

The source candidate is demo commit **6951665cde0f614f7a0dc25a5adc127340f830d7**, tree **120c7c8c8a5035348af1f5e8d8e3e170e06290d7**, sole parent **3a6ca1c6eb133d19350a215b72dda637e04acaca**. Its complete delta is 22 additions: 16 implementation/schema/launch/test files under `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1` and six design/scope/input documents in this packet. No existing file changed. All 22 remote files matched their expected bytes and Git blobs. All ten pinned prior inputs were also fetched at the source commit and matched.

The containing handoff commit is a documentation-only sole child of that source commit. Its exact ten-path delta is in SOURCE_PUBLICATION_RECEIPT.json; the final external handoff supplies its latest pushed SHA. Verify the parent and complete delta through the Connector. Review executable source at the source commit and verification/handoff records at the containing commit.

## Repository identities

All branches are `codex/assembly-shadow-r01b-h1`. The following Mac paths are recorded source-reference roots, not an assertion of current physical checkout identity or an instruction to synchronize them.

| Repository | Recorded Mac root | Source identity |
| --- | --- | --- |
| night-outlook/hybridclr_demo | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo | 6951665cde0f614f7a0dc25a5adc127340f830d7; latest handoff is its containing documentation-only child |
| night-outlook/hybridclr | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a |
| night-outlook/hybridclr_unity | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| night-outlook/il2cpp_plus | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 |

Retained Capture 1.0.1: `5d313a07b3713e9629b6bacc2f3f4de4e4eb93fb`. Retained R04: `91e580cdc0d2d7fa561c4f194f2e926980542026`. The reader's comparison tuple remains the capture tuple, including demo `d579a8893958b0031fc63ccd99579c1b2a8e4e08` and Original-S `fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b`. The reader creates no package, native or build pin.

## Read order and finite review scope

1. Current Docs/AssemblyShadow/README.md and Handoff/WEB_TO_LOCAL.md prefixes.
2. This request, DESIGN.md, CANDIDATE_SCOPE.json, OUTPUT_FORMAT.md and SOURCE_INPUTS.json.
3. Reader parts, standalone artifact, ANCHOR_SCHEMA.json, LAUNCH_SPEC.json, generator and direct tests at the source commit.
4. VERIFICATION.json, raw source-host logs, SOURCE_HOST_STATIC.json and INTERNAL_REVIEW.md.
5. SOURCE_PUBLICATION_RECEIPT.json, CANONICAL_PRESERVATION.json and REMOTE_STATE.json.
6. Only the pinned capture, R04 and R01 source inputs needed to resolve a concrete review question. Preserve the historical scope of Local-owned records; no new Local result is published in them.

Review these relationships:

| Area | Required conclusion |
| --- | --- |
| Filesystem and JSON | Exactly the six fixed application records; no-follow full held ancestry; named/held identity through final validation; regular single-link private files; no extra EOF read; shared byte/chunk/deadline limits; strict parser; descriptor cleanup on every exit. |
| Prior anchors and index | Required independent prior digests/count/total; nullable separately retained lengths remain explicit; five selected originals match indexed bytes/SHA/Git blob; index matches independent SHA; no index self-blob or fresh all-original claim. |
| Source semantics | Recorded command copies/order/capture/cleanup, location equality, Git head/tree/ref comparisons, sparse optional exit 1 and host assignment/refusal boundaries agree with the retained source. Unknown fields/codes and contradictions have bounded, fixed outcomes. |
| Capture identity | Manifest/runtime/admission relationships, approval digest, eight process fixtures, three filesystem checks, recorded driver/selfcheck/bootstrap pins and invocation ledger are cross-bound. No whole-wrapper digest is invented. |
| Projection | Only permitted fixed fields and validated source IDs are released; lossless FieldTableV1 commands retain all presence/value distinctions; no raw paths/config/argv/environment/host identifiers or streams; one complete ASCII result within 32 KiB. |
| Launch | Generated literal decodes only pinned source with byte/SHA/complete-stream checks; the readable source is authoritative; application data never supplies code; import failures and output interruptions cannot yield a false successful record. |
| Scope and evidence | Source-host fixtures remain synthetic; current Mac runtime/stdlib provenance, prior-anchor origin and caller stdout/exit handling remain external; no Local invocation is currently authorized. |

A successful selected-record read may establish `readerResult=VerifiedSelectedRecords` while the top-level `result` remains `Partial`. The historical schema never recorded the whole R04 wrapper digest. `WholeR04WrapperDigestNotRecorded` is a required gap, not permission to reread or rerun the wrapper. Likewise the reader cannot reveal an unrecorded Git config section or establish new installation provenance.

## Existing source-host evidence and reproduction

Fresh exact-source verification: **165 tests passed, zero failures/errors/skips**, on Linux CPython 3.12.16. Counts: entry/bundle/composition 36; filesystem/JSON 54; identity 24; inventory 51. The deterministic generator check passed; 14 Python files parsed with Python 3.9 grammar, and five new JSON files parsed. All 22 new files and ten inputs retained identical bytes before and after verification.

The actual command argv, working directory, runtime, UTC timestamps and raw-stream hashes are in VERIFICATION.json. SOURCE_HOST_UNITTEST.stderr.log preserves the complete verbose output. Its stdout companion is intentionally empty. This is not a Mac runtime result, a Python version matrix, an original selfcheck rerun, or product validation.

If a source-host reproduction is needed, use an isolated source copy of the pinned commit, retain the unchanged capture fixture inputs, and run:

```sh
python3 -B -m unittest discover -s Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/tests -p 'test_*.py' -v
python3 -B Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/build_bundle.py --check
```

These commands are source-host synthetic verification. They are not assigned on the preserved Mac installation. Do not invoke the proposed reader against the real archive as part of this review.

## Review return and stopping point

Return the verdict, exact source/tree and containing handoff identity, the review scope, any reproduced counterexample and its affected symbol/test, unresolved assumptions, and whether the evidence supports this source-only checkpoint. A ReturnRequired must distinguish an implementation defect from a fact the retained schema never recorded. Do not repair, infer or normalize a Local observation.

Record a source review only in a new document under this packet if reviewer publication is within that agent's assigned scope; otherwise return through the review channel. Do not edit LOCAL_VALIDATION.md or RETURN_TO_WEB.md as a substitute for Local publication. Primary owns any non-trivial implementation follow-up.

Stop after the source review. Even a passing verdict requires a later concrete scope decision before one Local reader invocation. That proposal must account for the existing deployment, LOCAL_ADMISSION, APPROVED_SCOPE, verification tree and P01 archive, independently admitted installed runtime/stdlib, actual prior-session anchor basis, the literal launch, complete stdout/stderr/exit capture and all published limits. Missing anchors must remain missing.

Production: **CLOSED_NO_LOCAL_EXECUTION**. D5BLocalExecution and D5LocalValidation: NotAuthorized. Independently reviewed executable admission: Pending. approvedEnvelopeGitBlob: null. R03Accepted, H2Passed and ReadyForHumanReviewGate: false. Native/Unity/Player: NotRun; 18 real Player cells: NoCoverage.
