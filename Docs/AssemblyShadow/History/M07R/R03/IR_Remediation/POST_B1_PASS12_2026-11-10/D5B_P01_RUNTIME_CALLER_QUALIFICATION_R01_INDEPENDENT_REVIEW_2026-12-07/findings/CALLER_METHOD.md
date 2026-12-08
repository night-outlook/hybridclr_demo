# Independent outer-caller method review

## Disposition

**Supports PassRuntimeCallerQualificationDesignOnly. No material caller-method finding was identified.** This conclusion is about the published contract and staged proof obligations, not an existing caller's capability or Mac applicability. The actual provider/build/API remains unbound and the real caller remains unqualified. Nothing in this review authorizes an operation.

Review target: `night-outlook/hybridclr_demo@9ec18ac9503249047291d1e5248dc9d94769aaa7`, packet `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07`. The actual R04/R05 originals were supplied through the parent review's exact GitHub Connector acquisition. This subreview read those originals and performed only its own inert JSON, AST, byte-count and digest inspection. It did not import or evaluate fetched Python or the launch literal, run fixtures/tests/reader, inspect Mac objects, mutate repository copies or publish anything.

The existing R05 source-only pass, INV-05 closure, OUT-01 preservation, private same-session object evidence and all five mandatory prior anchors are carried forward. Only the separate index byte length is nullable under the later Local return; this review does not broaden that exception.

## Evidence and source cross-checks

In the table below `METHOD` means this packet's `CALLER_QUALIFICATION_METHOD.md`; `BINDING` means `FACILITY_BINDING.template.json`; `CASES` means `REVIEW_CASES.json`. These are source line references, not claims about actual observations.

| Boundary | Exact evidence | Assessment |
| --- | --- | --- |
| Actual outer caller | METHOD 7, 13–22; BINDING 59–73; STAGED_PLAN 17–23 | Requires an authenticated concrete provider/build/API and actual dispatch/input/capture/wait/cleanup path. Managed-provider evidence is allowed only within its reviewed coverage. Unknown or unsupported behavior blocks qualification; a tool name, session ID, yield option or generic command interface is insufficient. |
| R04 inner versus outer distinction | METHOD 43–55; `P01CaptureV1/resume/p01_resume_r04.py` 446–496, 531–595; `P01CaptureV1/source/p01_capture_process.py` 281–347 | The fixture adapter changes the internal fixture's final argument and delegates to the original helper. Its metadata projector and completion predicate cannot authenticate the external facility launching R04. This distinction matches actual source. |
| Historical transport limits | `P01CaptureV1/resume/COMMANDS_R04.json`, fields `verifyExisting.argv`, `runP01.argv`, `inlineSource`, `statusCapture`, `fullSelfcheckFixtures`, `childMetadataProbe` | Both outer vectors contain the exact 54,069-byte inline R04 source at index 10 behind `/usr/bin/env -i`; outer stdin is closed/EOF and cap is 1,048,576 per stream. Inner fixture caps are 256, probe cap 16,384, fixture times 5 or 0.25 seconds and cleanup 5. These differ from R05 and are not promoted to R05 qualification. |
| Exact R05 launch | METHOD 30–39; `P01ReconcileV1/LAUNCH_SPEC.json`; profile reviewedReader | Inert checks confirmed seven ordered arguments, direct `/usr/bin/python3 -I -S -B -c`, unchanged literal, final `--anchors-stdin`, cwd `/`, and exactly the three-entry replacement environment. Submitted-request hashing alone is expressly insufficient to prove actual transport. |
| Private input | METHOD 35, 49, 72, 98; CASES CQ-03; reader 2567–2588 | Bounded nonempty approved bytes, short writes, once-only complete delivery and EOF need provider evidence. Caller input is at most 4,096; reader's 4,097 detection ceiling supplies no extra allowance. The reader's actual loop confirms EOF and has a separate 120-second anchor deadline. |
| Complete streams | METHOD 65, 73, 99–100; CASES CQ-04–CQ-06 | Concurrent distinct raw channels, counts/digests with correct completeness scope and both EOFs are required. Stdout cap 32,768 plus one probe; private stderr cap 4,096 plus one probe; any stderr prevents result acceptance. Excerpts, PTY merging, newline conversion and retained-prefix digests cannot prove complete capture. |
| Actual termination | METHOD 74–75, 81, 101; CASES CQ-07–CQ-08 | Actual direct-child wait evidence must distinguish an ordinary numeric exit from signal termination. Numeric 130 and a signal are both unacceptable for reconciliation but remain different facts. Reader JSON, 128-plus-signal conventions and session tokens do not replace wait/reap evidence. |
| Full total deadline | METHOD 59–63, 102, 104; CASES CQ-09–CQ-10, CQ-13 | Admitted monotonic clock starts before creation and covers startup, input, both EOFs and direct-child reap. Pending creation must be considered even before a handle returns. An unresolved handle yields an invalid unresolved outcome, not a cleaned-up/no-child assertion or new target search. Hard kernel preemption is explicitly not claimed. |
| Permanent invalidity and cleanup | METHOD 61–65, 75, 103–104; CASES CQ-09–CQ-13 | First invalidating event starts at most 10 seconds cleanup: TERM up to 5, then KILL/reap/drain up to 5. An early failure does not retain the unused 300-second budget; repeated errors cannot reset either allowance. Only established owned targets may receive signals. Late success cannot clear invalidity, and reap/EOF/group signalling do not prove descendant extinction. |
| Attempt accounting | METHOD 63, 106; CASES CQ-15; PROPOSAL section 3 | Every attempted creation consumes the attempt including failed/uncertain creation. No automatic second launch, diagnostic R05 first trial or recovery from missing output is allowed. |
| Receipt and privacy | METHOD 77–81, 105; CASES CQ-14 | The at-most-8,192-byte ASCII private receipt is separate from both raw streams and references source/launch, caller/runtime/scope, input, capture, actual wait and cleanup evidence. It cannot replace raw/provider evidence, silently truncate mandatory facts, include private raw content or append to stdout. |
| Result semantics | METHOD 81; reader 2294, 2520–2524, 2617–2645; literal `_source_status` and final dispatch | The source unconditionally retains WholeR04WrapperDigestNotRecorded, making normal verified selected-record reconciliation Partial/2. An earlier complete JSON can coexist with a later exit 74 or 130; actual wait and invalidity govern. The method correctly treats Complete/0 as unexplained and preserves whitespace-bearing fallback packets instead of requiring compact serialization universally. |
| Evidence and stage separation | METHOD 85–112; CASES CQ-16; STAGED_PLAN 25–45; BINDING 74–90 | Source/contract, synthetic host, actual candidate API and current Mac applicability remain distinct. Candidate fixtures require exact bindings, bounded effects and a later decision; runtime admission precedes any diagnostic target-Python launch. The reader is not the first caller test. |

## Independent inert byte results

[caller_static_evidence.json](../static/CALLER_METHOD_AUDIT.json) records the inert assertions. They matched:

| Object | Bytes | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| R05 reader | 156028 | `921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8` | `fd28e4eacd3aa8548786c9594b7b34e2bb729265` |
| R05 literal argument | 51953 | `bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc` | `514be1301e5dcd8bee5401401ff78fcdf795e466` |
| Canonical argv JSON plus LF | 52168 | `7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2` | `f57572723bdf0dfbb53f1432cd3f2e1c01ee3790` |

The canonical vector was independently serialized with `ensure_ascii=true`, sorted keys and comma/colon separators plus LF. No literal or project module was executed.

## Inert counterexample adjudications

These are logical scenarios applied to the specification, not fixture runs or observed facility behavior.

1. **A tool returns a timeout token at 300 seconds while creation remains pending; the handle arrives later.** METHOD 61 and CQ-09 require the candidate to expose the pending-create state and mark the result invalid/unresolved. There is no proof of cancellation, no inferred signal target, no restart of the clock and no new attempt. The actual provider must supply evidence that it can report this boundary; the method does not assert one already does.
2. **Complete-looking Partial JSON arrives before 300 seconds, but stderr later gains one byte, final EOF is delayed, or final exit is 74.** METHOD 65, 79 and 81 and CQ-06/CQ-08/CQ-10 refuse acceptance. JSON completion does not terminate the total timer or replace final wait/capture evidence.
3. **The caller kills an owned process and reports numeric 137, with no actual wait-kind or reap evidence.** METHOD 74–75 and CQ-07 reject the report. A conventional translated status cannot stand in for a signal result, and a signal action does not establish reap.
4. **An interruption occurs at second 20; caller waits until second 300 before beginning cleanup, or resets a grace period after another interruption.** METHOD 63 and CQ-13 disallow both. Cleanup is bounded from the first invalidating event, not the original deadline or each subsequent error.
5. **R04's passing inner timeout fixture and successful 54,069-byte outer argument are offered as complete R05 caller qualification.** METHOD 43–55 rejects this inference because the actual outer API, nonempty stdin, exact direct launch, asymmetric capture, total supervision and current applicability are separate requirements.
6. **The template's public null references and empty unsupported-requirements array are treated as missing anchors or a caller pass.** BINDING 12–19 identifies public redactions and the carried evidence; 59–72 explicitly keeps caller Unbound and says an empty gap list does not mean qualified. Assessment flags at 85–90 remain false.

None of these scenarios is accepted by the documented method. No new material counterexample was found within this caller-design scope.

## Required later inputs, not current defects

The method cannot be used to qualify an anonymous facility. Actual provider identity/build/API/review, exact transport and wait paths, stream ownership/retention, current-session applicability, in-flight creation and late-handle evidence, admitted clock behavior, and candidate-specific synthetic cases remain required. Evidence must demonstrate the actual installed/provider path; model traces or a completed checklist do not meet it. If a real facility cannot meet a requirement, qualification returns blocked rather than adopting a wrapper, helper, spool or weaker scope.

For a later candidate, explicitly check that all 300+10 clock events are bound to the same request and owned child, that late handles remain within the already-started invalid state, that capture APIs account for every raw byte and EOF independently, and that real exit 2 remains a result-level fact rather than an automatic overall command-success flag. These are existing method obligations to discharge during candidate binding, not additions required to pass this design review.

No actual caller, runtime, Mac archive, Local invocation or Player coverage is established. CLOSED_NO_LOCAL_EXECUTION remains in force. The subreview stops here for parent integration/publication.
