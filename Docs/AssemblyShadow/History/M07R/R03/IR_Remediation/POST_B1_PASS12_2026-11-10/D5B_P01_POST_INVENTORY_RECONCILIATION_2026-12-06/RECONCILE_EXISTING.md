# Reconcile the preserved P01 records

Request **D5B-P01-RECONCILIATION-R01**. Read [ASSESSMENT.md](ASSESSMENT.md), then [EVIDENCE_REQUEST.json](EVIDENCE_REQUEST.json). This is the next action for the preserved state. Earlier verification/run procedures retain their historical scope.

## Entry and stopping conditions

Use the same approved Local Mac session. Reconcile existing independent session references for the deployed Capture 1.0.1, admission, approval, R04 verification/full selfcheck and P01 archive. The fixed deployment is `/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0`; the fixed evidence root is `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01`. These are request preconditions, not new Primary physical observations.

Prefer already available verified records. A summary that omits required fields cannot substitute for the underlying records. If additional file reads are necessary, use an already trusted capability that privately enforces this request's bounds, named/held no-follow checks, integrity comparisons and output projection. Identify that existing capability and its verification basis in the private return. There is no new command to execute in this packet. The deployed capture and R04 wrapper do not expose this operation.

If the capability or a required record is unavailable, stop with the exact missing guarantee or record. Do not improvise an inline program, launch an interpreter, edit the wrapper roster, redeploy, change a source checkout, or rerun verification/selfcheck/P01 to obtain it. No new process launch, persistent write or cleanup is assigned. A separately specified diagnostic can be prepared after the actual gap is known.

## Read order

1. Reconcile the existing index and independent earlier archive check/reference. Read only `ORIGINALS_INDEX.json`, then `READ_OUTCOMES.json` and `CAPTURE_IDENTITY.json`, or use their adequately verified existing representations.
2. For location findings, inspect `LOCATION_OBSERVATIONS.json`; for Git findings, `GIT_METADATA.json`; for host findings, `HOST_METADATA.json`. Read only the records relevant to the returned findings.
3. Inspect the exact existing `verification/results/selfcheck_report.json` only if needed to resolve a discrepancy with the selfcheck embedded in capture identity. An already available independent stat record may be privately reviewed as an existing record; this assigns no fresh stat or executable inspection.
4. Return one bounded projection through the authorized Local channel and stop. Keep record integrity, capture attribution and the inventory findings as three distinct conclusions. Do not publish a Local report or embed raw records in the return.

The primary six archive files are fixed names. Never open a path from record content, a stream payload, `SUMMARY.md`, raw administrative config, admission/approval bytes or a different evidence directory as part of this request. Existing admission and approval provenance anchors may be used without rereading those files. If an anchor is missing, report it.

## Bounds and checks

The index is capped at 65,536 bytes. A selected archive JSON is capped at its validated indexed length and 524,288 bytes. Aggregate selected archive bytes, including the index, are capped at 1,048,576 bytes and the independently recorded complete-archive total, whichever is smaller. The optional existing selfcheck report has a separate 524,288-byte ceiling. These conservative request ceilings do not publish an observed Local size. A limit or roster discrepancy ends the affected review; no automatic increase follows.

For fresh reads, require fixed no-follow ancestry and regular single-link endpoints, correct Local-session ownership, archive/verification directory 0700 and retained file 0600 modes, and unchanged named/held identities before and after reads. Do not require system ancestors to have private-directory modes, and do not correct modes. Read in at most 64 KiB chunks with an elapsed 120-second operation deadline checked between reads; this does not promise to preempt a blocked kernel read. Use an existing facility only if its actual bounds are adequate and record any stricter limits.

Parse strict JSON: reject duplicate keys, nonfinite values, wrong types, unsupported schemas, duplicate/unsafe index names and out-of-bound collections. Index paths must be the source-defined flat metadata/stream names; at most 151 originals, derived conservatively from seven metadata originals plus two streams for each of at most 72 commands. Do not read the stream bytes. Compare the roster, count and total with the independently retained prior archive record; a mismatch is a discrepancy, not permission to scan more broadly.

Validate every selected record's byte count, SHA-256 and Git blob against the index. The index excludes itself: its matching entries prove internal consistency, not origin. Compare its own digest/length with an independent prior anchor when available; otherwise report `IndependentIndexAnchorUnavailable`. An earlier complete-original check remains earlier evidence; selected-record verification does not become a fresh all-original verification.

Capture identity must match the pinned manifest, R04 source/bootstrap and fixture ledger. Compare the recorded local admission digest against the independent existing admission anchor and distinguish genuine independently checked provenance references from declarations. The tool explicitly records `originAuthenticatedByTool: false`.

The on-disk selfcheck report was serialized before its own report-archive outcome was known and before R04 added continuation information to the returned selfcheck. Expect its `reportArchive` to be null and its continuation absent. Compare appropriate fields and the existing report-file digest when available; do not demand byte equality with `CAPTURE_IDENTITY.selfcheck` or rewrite either record.

## Exact return projection

Maximum: **32,768 ASCII bytes**, complete or an explicit limit failure. Use fixed role/stage/code enums known from the pinned source; arbitrary stored strings do not become safe merely by matching a character regex. Return unknown codes as `UnrecognizedRecordedCode` with the affected fixed record/role. Do not return unvalidated exception text.

| Input | Permitted return fields |
|---|---|
| Index and existing anchors | Input availability; already-verified versus newly-read basis; selected-record digest-match booleans; index/roster/total consistency; independent-anchor status; prior complete-check provenance status. No raw index or identifying record digests are required in the return. |
| READ_OUTCOMES | Validated scope/result; complete source-validated finding stage/code pairs; fixed gate/publication flags; relevant command group/stage, attempted-record presence, capture presence, recorded launched/exit/timeout/output-limit/interruption/completion/cleanup facts; stream byte counts and completeness only. |
| CAPTURE_IDENTITY | Release/admission/R04 pin comparison outcomes; selfcheck result, process/filesystem check counts and failed fixture names; archive statuses; ledger consistency and independent provenance status. |
| LOCATION_OBSERVATIONS | Fixed role states/kinds; recorded candidate disposition and lookup presence; before/after equality; capacity-threshold outcome; recorded custody and filename-equivalence limitations. |
| GIT_METADATA | Each of five fixed roles, result/failure code, admission-projection presence, command count/stages; actual validated 40-hex head/tree/sourceRef and their expected-pin comparisons; branch as Expected/Detached/Different/Unavailable, origin-equivalence and sparse-state comparisons, Original-S comparison, clean-worktree qualification flag. |
| HOST_METADATA | Recorded failure stage/code; relevant command outcomes; presence of the expected observations and before/after equality as True/False/NotEstablished. No machine/boot UUID, executable digest, raw SDK path or Unity path-bearing object. |
| Existing independent xcodebuild observation, if already available | Fixed-path applicability, existing-record availability, fingerprint-completeness/stability and installation-provenance status, observed link count if independently recorded, and which needed facts are absent. No fresh file observation is assigned. |

Never return whole records, full argv, environment values, administrative paths, raw origins, config subsections/values, machine/boot UUIDs, host-identifying digests or raw/encoded ioreg bytes. A null capture is `NotRecorded` unless the existing evidence and source boundary establish no launch. Record findings remain point observations and must not be promoted to current facts by an archival read.

## Required answer and end state

Return: request ID; Complete/Partial/Unavailable/StoppedRecordDiscrepancy; input basis and reader capability; selected-record integrity; independent provenance; exact finding projection; missing facts/capabilities. Preserve the existing deployment, admission, approval, verification, evidence sink and every original. No Local source fix is permitted in this step. The next Primary decision is input alignment or one specifically defined diagnostic/policy proposal. Production remains CLOSED_NO_LOCAL_EXECUTION.
