# Independent rereview: eight R02 corrections

Request: **D5B-P01-RECONCILIATION-READER-R03**. Reader: **1.0.1**. Date: 2026-12-06, America/Los_Angeles.

## Requested verdict and exact subject

Return **PassPreservedRecordReaderSourceOnly** or **ReturnRequired** after reviewing the corrections for **INV-01, INV-02, INV-03, INV-04, INV-05, FS-01, FS-02 and OUT-01**. This is a source-only rereview. It does not authorize a Mac process, archive read, deployment, replay, policy change or Local publication.

Corrected source commit **d9dec73b1898f18bd7879fa579761b781f47b081**, tree **070c43fd4d213d1828bc0061204f423b8d8d0c2c**, has sole parent incoming handoff **65a57edc847358519007ee62f051ade016887f0a**. Its complete delta is **18 files: 12 reader implementation/schema/launch/test modifications and six new R03 packet documents**. No capture, R04, historical packet, canonical handoff or Local-owned file changes in that source commit.

The containing handoff is a documentation-only child with the corrected source as its sole parent. It adds 20 evidence/review files under this packet and prefixes README and WEB_TO_LOCAL. SOURCE_PUBLICATION_RECEIPT.json supplies the exact 22-path delta. The final external prompt supplies the actual containing commit SHA. Verify this relationship and complete delta before use.

Original R02 reader source **6951665cde0f614f7a0dc25a5adc127340f830d7** remains the baseline. The user's continuation named the eight return IDs. This packet publishes Primary reproductions and corrections; it does not replace or invent a prior independent report.

## Read order

1. Current Docs/AssemblyShadow/README.md and Handoff/WEB_TO_LOCAL.md prefixes.
2. This request, DESIGN_DELTA.md, CANDIDATE_SCOPE.json and REGRESSION_MAP.json.
3. Corrected parts/common.py, parts/filesystem.py, parts/inventory.py, parts/entry.py, generator, standalone and launch specification at the corrected source.
4. Direct regression tests and inventory fixtures; unchanged identity code/tests as needed for composition.
5. VERIFICATION.json, SOURCE_HOST_STATIC.json, complete raw source-host stdout/stderr, REGRESSION_EVIDENCE.json and its preserved RED/GREEN files.
6. INTERNAL_REVIEW.md, SOURCE_INPUTS.json, SOURCE_PUBLICATION_RECEIPT.json, CANONICAL_PRESERVATION.json and REMOTE_STATE.json.
7. Pinned retained capture/R04 source and historical documents only as needed for a concrete source question.

Local-owned LOCAL_VALIDATION.md and RETURN_TO_WEB.md retain their historical content. Do not interpret this packet as publication of new Local findings.

## Repository identities

All branches: `codex/assembly-shadow-r01b-h1`. These recorded Mac paths are source references and do not authorize inspection or synchronization of physical checkouts.

| Repository | Recorded Mac root | Reviewed source identity |
| --- | --- | --- |
| night-outlook/hybridclr_demo | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo | d9dec73b1898f18bd7879fa579761b781f47b081; containing handoff is its documentation-only child |
| night-outlook/hybridclr | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a |
| night-outlook/hybridclr_unity | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| night-outlook/il2cpp_plus | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 |

Retained Capture 1.0.1: `5d313a07b3713e9629b6bacc2f3f4de4e4eb93fb`. Retained R04: `91e580cdc0d2d7fa561c4f194f2e926980542026`. Historical P01 comparisons, including demo `d579a8893958b0031fc63ccd99579c1b2a8e4e08` and Original-S `fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b`, remain unchanged. No package, native or build pin is produced by this increment.

## Required adjudication

| Finding | Correction to inspect | Boundary that must remain valid |
| --- | --- | --- |
| INV-01 | Bind UnityChanged and HostIdentityChanged to final assignment, complete observation comparisons and their source order. | Final executable-read refusal before assignment; both UUIDs differing; Unity differences taking precedence; exact recorded UUID case. |
| INV-02 | Replay lexical, endpoint/ancestor and aliased-ancestor suffix separation for all six B1 pairs. | Shared ancestors with distinct suffixes, missing siblings, and separate regular-file endpoints. |
| INV-03 | Exactly attribute sampled ExpectedLocationMissing and ExpectedDirectoryUnavailable findings. | Earlier candidate/evidence-parent precheck findings remain distinct from later samples. |
| INV-04 | Reject initialized NotRun values in archived Git, repository and host rows. | Unavailable/Blocked/Partial collection can archive without attempted or launched commands. |
| INV-05 | Require a collection fault capable of explaining incomplete stream metadata. | Fault after EOF and complete optional Git exit 1; cleanup-only interruption cannot explain missing EOF. |
| FS-01 | Check the original shared deadline after closure before successful result release. | A timely closure succeeds; an earlier body failure is preserved. |
| FS-02 | Attempt every pending descriptor once, defer interruption, retain uncertain close outcomes without unsafe retry. | An exceptional attempt may have released its number; no release certainty is inferred and no subsequent successful reader use is allowed. |
| OUT-01 | Share monotonic output-start knowledge across reader and transport; guard fallback's post-flush exit boundary. | One sanitized preoutput failure remains possible; late failure emits no second record and does not expose pending exception context. |

Do not relax the fixed read set, independent-anchor requirements, file identity policy, bounds, selected Git blob checks, stream non-reading rule or projection privacy. Unknown recorded codes retain bounded gaps. WholeR04WrapperDigestNotRecorded remains mandatory under the retained schema; verified selected records may still produce Partial.

Review the source-transformed literal alongside the readable artifact. Its source is 155,110 bytes with SHA-256 `f0db3bcf442b133db50623db103a085c08fa634be0ae43d95917cf6e8614368b`. The literal is not an assigned Mac command.

## Evidence and source-host reproduction

Fresh tests ran against files fetched from **d9dec73b1898f18bd7879fa579761b781f47b081** after publication. All 18 changed files and 20 retained inputs matched their expected bytes and Git blobs before and after verification.

**215 tests passed, zero failures/errors/skips**, on Linux CPython 3.12.16: entry/bundle/composition 41, filesystem/JSON 65, identity 24, inventory 85. The 50 new methods map to all eight findings. All 165 original test method ASTs remain unchanged. Generated artifacts matched the deterministic build, and 14 Python files passed Python 3.9 grammar parsing.

REGRESSION_EVIDENCE.json preserves the original-source RED runs and focused implementation GREEN runs with their actual metadata. Baseline failure reports include subtests and are not distinct method counts. Filesystem RED includes two missing-diagnostic-attribute errors and one propagated ordinary close error; its behavioral assertions separately demonstrate late release and abandoned close attempts. The output RED includes the additional handler-origin fallback case found during internal review.

The authoritative GREEN evidence for the complete corrected source is VERIFICATION.json and SOURCE_HOST_UNITTEST.stderr.log. These tests do not establish Mac runtime behavior, actual archive facts, a Python runtime-version matrix, or original capture selfcheck/Unity/native/Player results.

For a needed source-host reproduction from an isolated copy of the corrected commit:

```sh
python3 -B -m unittest discover -s Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/tests -p 'test_*.py' -v
python3 -B Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/build_bundle.py --check
```

To reproduce a RED case, use an isolated copy of the original incoming commit and substitute only the test files named by that RED metadata. Keep the original reader parts, standalone and launch intact. The filesystem and inventory commands run their respective modules; output uses the out01 test selector. These are source-host synthetic operations and are not assigned against the preserved Mac installation.

## Return and stopping point

Return the verdict, corrected source/tree, containing handoff identity, an individual disposition for all eight IDs, scope, exact evidence consulted/reproduced, any counterexample and unresolved assumptions. Distinguish implementation defects from unrecorded historical facts.

Publish a source-review document under this packet only if reviewer publication is assigned; otherwise return through the review channel. Do not edit Local-owned records as a substitute for Local publication.

Stop after rereview. Any later Local proposal still requires the independently admitted installed runtime/stdlib, actual prior-session anchor basis, exact reviewed literal launch and complete caller output/exit capture, accounting for the existing deployment, admission, approval, verification and evidence objects. Missing anchors remain missing.

Production remains **CLOSED_NO_LOCAL_EXECUTION**. D5BLocalExecution/D5LocalValidation: NotAuthorized; approvedEnvelopeGitBlob: null; independentlyReviewedExecutableAdmission: Pending. R03Accepted, H2Passed and ReadyForHumanReviewGate: false. Native/Unity/Player: NotRun; 18 real Player cells: NoCoverage.
