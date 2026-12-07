# Complete caller evidence and bounded reconciliation return

Proposal **D5B-P01-PRESERVED-RECORD-RECONCILIATION-PROPOSAL-R01**. This is the contract for a later separately authorized attempt using unchanged reader **1.0.3**. It assigns no current Local invocation or publication.

## 1. Preserve three distinct layers

1. **Private readiness/decision evidence** establishes session/object bindings, runtime/stdlib admission, prior-anchor provenance, exact launch and the admitted caller. It is outside the reader's stdin and output schemas.
2. **Caller evidence** contains the exact separate raw stdout/stderr streams, the actual wait result, and capture/cleanup facts. It must be complete before a reader result is admitted. The private metadata receipt is capped at 8,192 ASCII bytes and is never appended to reader stdout. Raw streams remain separate; they are not silently re-encoded, merged, normalized or substituted by excerpts.
3. **Reader output** is at most 32,768 ASCII bytes, one complete JSON object with its final LF. The reader's internal request ID remains D5B-P01-RECONCILIATION-READER-R05, schemaVersion remains integer 1 and toolVersion remains 1.0.3. The normal compact serializer and the source-transport fallback's spaced JSON are both source-defined forms.

Private stderr, anchor values, exact private stdin digest, runtime/host identities and private provenance references are not public projection fields. The caller may preserve them only through the already admitted private capture/session facility. This proposal creates no Mac capture file or directory, and authorizes no Git or other Local result publication. A bounded status summary references private evidence without exposing it.

## 2. Conditions for complete protocol capture

For an admitted result, the caller must establish every applicable fact below:

- The independently admitted source, runtime and caller match the completed decision, with the exact seven-element argv, cwd and replacement environment. No extra process, wrapper or test-only entry point was substituted.
- The exact private stdin object was delivered within its 4,096-byte ceiling, and stdin was closed. Its prior-anchor provenance was established outside the reader. Delivery or EOF failure is an invocation failure, not permission to synthesize another input.
- Separate stdout and stderr capture began at process creation and continued concurrently to EOF. The direct child was reaped and its actual termination kind was observed; signal termination is recorded separately from a normal numeric exit.
- Stdout is complete and no more than 32,768 bytes. Stderr is complete and empty. The caller detects stdout overflow at byte 32,769, and bounds unexpected private stderr to 4,096 bytes plus one overflow probe. Any stderr byte refuses projection admission; an overflow is explicitly incomplete capture.
- No total timeout, forced termination, interruption, truncation, capture failure, lost ownership or uncertain cleanup occurred. An attempt invalidated by any of these events stays invalid even if a complete-looking record is later drained.
- The full stdout decodes as ASCII and strict JSON, has exactly one object and its final LF, with no second record or trailing material. Reject duplicate keys, nonfinite values, unsupported schema/version/request identity, or a source-inconsistent result shape.
- The object and actual process exit have the source-defined relationship below. An exit code alone, or a JSON object alone, does not satisfy the contract.

The caller's proposed 300-second total deadline and additional 10-second cleanup allowance are external requirements. They do not turn the reader's between-operation deadline checks into syscall preemption or guarantee extinction of unobserved descendants. Failure to establish bounded caller behavior before launch is a readiness blocker.

## 3. Exact release decision table

All rows assume complete raw capture and the actual normal numeric exit unless the row states otherwise. An outer timeout, signal, capture fault or uncertain cleanup overrides apparent reader success.

| Actual exit | Required complete reader relationship | Later return treatment |
| --- | --- | --- |
| 2 | readerResult=VerifiedSelectedRecords, result=Partial; WholeR04WrapperDigestNotRecorded remains present | Admitted bounded selected-record reconciliation, with every gap retained; subject to all external admission/capture prerequisites |
| 0 | Generic dispatch would pair VerifiedSelectedRecords with Complete | Unexplained mismatch for exact R05: its identity projection always adds the mandatory gap. Do not accept or promote it |
| 3 | NotEstablished / StoppedRecordDiscrepancy, fixed source-defined refusal code | Record discrepancy or controlled reader failure; preserve stage/record/code. ReaderSourceTransportInvalid is the source-transport variant. No automatic retry |
| 4 | NotEstablished / Unavailable with AnchorInputRequired or ReaderRequiresAdmittedMacRuntime | Unavailable invocation; the latter code checks platform and does not authenticate admission |
| 130 | NotEstablished / Unavailable / ReaderInterrupted, or NotEstablished / StoppedRecordDiscrepancy / ReaderSourceTransportInterrupted | Controlled interruption only when the complete tuple matches; no verified projection. Other interruption timings may leave partial or earlier output |
| 74 | No object is guaranteed; an earlier object may remain after an output/terminal fault | Invocation/output failure; never accept the earlier object as successful reconciliation |
| Any other exit, signal termination, or unknown termination | No accepted tuple in this contract | Invocation failure or incomplete evidence; retain precise observed state and stop |

Reader-side anchor/archive deadline errors normally map to **exit 3**, not exit 4. The caller's external timeout is a separate fact and invalidates the attempt regardless of the record drained afterward. OUT-01's output latch prevents a replacement record after output may have begun; it does not make a mismatched earlier record admissible.

Source basis: unchanged `parts/entry.py`, `main`, `rc_public_failure`, `rc_reconcile_records`; standalone `id_project_identity`; the literal bootstrap in LAUNCH_SPEC.json. See LAUNCH_BINDING.json for exact source and literal pins.

## 4. Reconciliation questions for an admitted Partial/2 result

Keep **selected-record integrity**, **capture attribution/provenance**, and **recorded inventory findings** as separate conclusions. The specific gaps to recover from the existing archive are:

| Area | Required bounded projection and interpretation |
| --- | --- |
| Index/selected bytes | Exact selected lengths/SHA-256/Git-blob match results; supplied prior-index comparison; roster/count/total reconciliation; absent separate length-anchor status. No independent index Git-blob comparison is invented |
| Capture identity | Capture release and R04 source/bootstrap pin comparison; independent admission/approval anchor comparison; recorded runtime/fixture ledger consistency; embedded selfcheck comparison. Keep declared provenance, external independent provenance and the unrecorded whole-wrapper digest distinct |
| Locations | Complete fixed-role before/after location comparison, candidate disposition, receipt-parent availability, candidate lookup presence and capacity-threshold result. Parent unavailable does not establish candidate absence or adequate capacity |
| Git | Exact validated recorded HEAD, tree and source-ref values for each readable fixed role; separate comparisons with P01 expectations; expected/detached/different/unavailable branch state; origin-equivalence and sparse-query outcomes. Demo/Original-S refusals remain unresolved when the archive lacks their identity or offending config category |
| Host | Recorded failure stage/code, attempted versus returned commands, capture presence, launched/exit/timeout/completeness/cleanup facts, observation presence and paired identity equality. A missing capture alone does not prove no launch. Earlier xcodebuild link-count reporting does not establish a stable fingerprint or installation provenance |
| Findings and gaps | Preserve source-validated stage/code pairs and every explicit remaining gap. Unknown codes remain redacted UnrecognizedRecordedCode. Do not invent an offending config file/section or recover raw values from summary wording |

Recorded Git comparison expectations remain distinct from both current remote documentation heads and current Mac checkouts. The old comparison pins are demo d579a8893958b0031fc63ccd99579c1b2a8e4e08, HybridCLR c3c232023724cbad565b85e9b2c3beea8ce2789a, hybridclr_unity 948c0e3b4f8891481301770115e8ba4945eea6de, IL2CPP 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 and Original-S fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b. An archive read cannot synchronize or qualify any checkout.

Keep `streamPayloadsRead=false`, `freshAllOriginalVerification=false`, `anchorOriginAuthenticatedByReader=false` and `historicalObservationsPromotedToCurrent=false`. An accepted selected-record return does not reclassify the earlier full-original check as fresh, authenticate installed runtime by itself, or change any production gate.

## 5. Blocked readiness and end state

Before any attempt, a missing independent fact produces a **BlockedReadiness** return with a fixed category: SessionOrExistingObjectEvidenceUnavailable, RuntimeStdlibAdmissionUnavailable, IndependentPriorAnchorUnavailable, CallerAdmissionUnavailable, ExactLaunchUnavailable or ConcreteScopeDecisionAbsent. These are proposal-level categories outside the unchanged reader wire format; do not insert them into anchor JSON or represent them as emitted reader codes.

After a separately authorized attempt, retain complete caller evidence and one exact reader tuple or a precise InvocationUnestablished state. These outer categories likewise do not rewrite the reader's record. Preserve the original raw result. Stop after the one attempt and bounded return. There is no automatic retry, alternate runtime, larger limit, optional extra read, file repair or policy change.

Production remains **CLOSED_NO_LOCAL_EXECUTION**. A later decision may authorize only this read-only reconciliation leaf; D5B production qualification, native/Unity/Player execution, Local result publication and the wider acceptance/readiness gates remain outside it.
