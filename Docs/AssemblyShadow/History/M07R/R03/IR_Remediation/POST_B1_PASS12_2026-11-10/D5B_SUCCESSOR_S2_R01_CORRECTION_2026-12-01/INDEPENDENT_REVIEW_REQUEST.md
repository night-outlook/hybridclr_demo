# Independent rereview request — D5-B successor S2-R01 correction

Date: 2026-12-01 (America/Los_Angeles)  
Requesting role: Primary Implementation  
Original independent disposition: **ReturnRequired — S2-R01**, preserved  
Independent disposition for corrected source: **Pending**  
Requested verdict: **PassSuccessorS2WriterSourceOnly** or **ReturnRequired**  
Requested method: **Inert source/AST/JSON/hash/log/Git review only**

## 1. Requested decision and scope

Rereview the exact corrected S2 source and its separate evidence publication to determine whether S2-R01 is resolved without weakening truthful partial observations, physical verification, retained lifecycle behavior or closed authority. Focus on the original counterexample, adjacent incompatible writer states, the terminal-zero consistency case, genuine controls and complete preservation outside the narrow correction. The original review's favorable findings retain their original scope; verify the corrected delta and retained gates rather than transferring acceptance to changed source. Primary's implementation, host/CI results and internal checks are evidence to assess, not an independent S2 verdict. [Original independent finding][RETURN] · [Correction design][DESIGN] · [Original review request][OLDREQUEST]

This request authorizes **inert inspection only**: source text and AST without subject execution; exact JSON types and original-byte/hash checks; complete commit/tree/delta reads; method inventories; and reconciliation of existing logs, receipts and Actions metadata. Reviewer-owned inert utilities may process captured subjects as data. Do not import or execute submitted or predecessor modules, run repository tests or counterexamples, dispatch/retry CI, invoke Local preview/admission/writers, perform Unity/native/Player operations, repin approval, implement another source correction, or start S3. Label any newly reasoned counterexample unexecuted. Return a material issue to Primary with precise anchors.

Primary has not edited `LOCAL_VALIDATION.md` or `RETURN_TO_WEB.md` for this correction. Preserve both Local-owned records. The final handoff asks their owner to add the clearly labeled independent source-only result while preserving every prior byte; it requests no Local execution.

## 2. Immutable source and evidence subjects

| Role | Exact identity |
|---|---|
| Repository / branch | `night-outlook/hybridclr_demo` / `codex/assembly-shadow-r01b-h1` |
| Corrected tested source T | `03e43cd6c5f276332fa7a4208c001f8a012770ed` |
| T tree | `9f4ce506579753d00b9e4f2c4453e2d9ef17f384` |
| T sole parent P; original independent ReturnRequired publication | `459dd41049ddf94f317774cf7a40b0eb6eeda965` |
| Original tested S2 source | `543668f3ec97c11b29268b7d590ccc98a86abcca` |
| Original S2 Primary evidence child | `8bbc8a35433447f20078fec73a472b4125a3da8d` |
| Accepted S1 review publication | `65b71bf557158a57f61ccd527f02e509d8166831` |
| Immutable accepted-file preservation baseline | `2c83dc916c5ef68a9f791b1fe612330a068f400f` |
| Corrected Primary evidence publication M | The direct documentation-only child of T containing this request; determine its actual commit/tree from final publication and exact remote readback |

Do not equate M with the tested source T. No self SHA is invented in this request. Resolve the actual M from the final handoff and immutable remote metadata, verify its sole parent is T, and compare its complete eleven-path documentation/evidence delta: eight correction-packet additions and three additive canonical prefixes to README, CURRENT_STATUS and WEB_TO_LOCAL. Require preserved prior history and unchanged source/test/workflow/configuration bytes and modes. Preserve the original ReturnRequired record at P and original host/CI evidence at their own identities. [T commit][TCOMMIT] · [Final Primary evidence](PRIMARY_EVIDENCE.json)

The complete P-to-T delta is exactly these three paths, mode `100644`:

| Exact path | Change | T Git blob |
|---|---|---|
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py` | Modify `_validate_command_observation` only | `23735cb001113907a79b6a04804fd2c88fad2ee1` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py` | Add five methods, five mappings and the framed M71 evidence receipt | `9173cf3d3da4882d57b51103811339d22fb92254` |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/DESIGN.md` | Add frozen correction design | `cedc45d3cac844a9876942b329740e44428c13ca` |

Static gates record all other writer definitions AST-exact, the original 70 test methods source-exact, and original matrix/scenario mappings preserved. Verify whole-file and whole-tree comparisons, including both unchanged workflow files, accepted S1 compiler/adapter, retained R5 code, entry, historical packets and Local-owned records. A limited changed-file listing or an AST comparison alone does not establish complete preservation. The final evidence carries the byte identities and checks. [Primary evidence](PRIMARY_EVIDENCE.json)

The unchanged sibling feature heads recorded for publication are hybridclr `c3c232023724cbad565b85e9b2c3beea8ce2789a`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de`, and il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`, on `codex/assembly-shadow-r01b-h1`. Verify the final readback without turning readable Git identities into physical checkout, worktree, SDK or Mac qualification.

## 3. Original finding and the correction's logical boundary

Read the original independent review section 3 in full. Its literal pair contains an internally coherent `outputCreated=false` / `creationOutcome=NotAttempted` writer observation, `writerReturnedSuccessfully=null`, and command observations asserting writer invocation and normal writer return. Original source accepted it and projected no output, count zero and no physical reconciliation. The independent counterexample was unexecuted; the later full receipt under `baselineReproduction` in [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) records Primary's actual reproduction through the original public compiler/consumer/projection APIs. That reproduction invoked no writer, supplied no physical root and used no compiler/consumer/projection double. Keep these two evidence types distinct. [Original finding][RETURN]

The corrected sealer still has one normal return after owned creation, successful final marker unlink and recorded commit, final pathname identity validation and descriptor cleanup. Captured writer problems or cleanup errors raise. The new guard therefore checks compatibility when either of these independently supplied command conditions is observed:

1. `writerReturnObserved=true`, with the existing invocation-consistency requirements.
2. `writerInvocationObserved=true`, `commandReturnObserved=true`, and `exitCode=0`, even when `writerReturnObserved=null` and `writerReturnedSuccessfully=null`. In this `main`, failed writer or later response construction/delivery paths produce a nonzero exit.

The second condition closes the same logical contradiction through the existing terminal-zero branch. It does not synthesize a recorded return or complete writer observation. A normal writer return followed by a nonzero command exit or response-delivery failure remains possible. [Writer, `_validate_command_observation`, sealer and response paths][WRITER] · [Design, sections 2–4][DESIGN]

| Writer fact | Expected compatibility decision under either condition |
|---|---|
| `commitOutcome=NotCommitted` | Reject; existing validated writer implications also cover known no-output, `NotAttempted`, `PreexistingCandidate`, `NotAcquired`, publication false and unlink false |
| `creationOutcome=CollisionReported` | Reject the reported `FileExistsError` outcome |
| `outputPathIdentity=Uncertain` | Reject the writer protocol's caught `PathIdentityMismatch` state; absent path knowledge is `NotObserved` |
| `cleanupOutcome=Failed`, nonempty cleanup errors, or `cleanupOutcome=NotNeeded` | Reject; nonempty errors already require Failed, and normal return completes descriptor cleanup |
| `writerReturnedSuccessfully=false` | Existing rejection remains |
| Null scalar facts, missing candidate, `NotObserved` enums | Preserve as missing when internally valid |
| Compatible `UnknownAfterMkdirAttempt`, `UnknownAfterWriterInvocation`, `UnknownAfterFinalUnlink`, and ownership `Unproven` | Preserve as uncertainty without promotion; any additional known failed-return/precommit fact still rejects |

The guard runs after exact-type/internal writer validation and command validation, before JSON detachment or physical inspection. It changes no observation dictionary, writer operation, product schema, response constructor, authority literal or projection calculation. Inspect those claims against the actual delta rather than relying on this table. [Corrected writer][WRITER]

## 4. Evidence and real controls to reconcile

Read [README.md](README.md), [DESIGN.md](DESIGN.md), final [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) including the full `baselineReproduction` and `ciSuccessor.correctionReceipt` objects, [HOST_TESTS.log](HOST_TESTS.log), and the raw CI transcripts, receipts and preservation records referenced by the final evidence. Retain the accepted [S1 review][S1REVIEW], [plan][PLAN] and original [verification matrix][MATRIX] as scoped historical requirements. The matrix's historical row labels and later-stage obligations do not change because five tests were added.

The final Primary host collector records **259 named method executions = 75 corrected S2 + 51 accepted S1 V2 + 39 retained V1 + 94 retained R5**, all four exits zero. The interval is `2026-12-01T11:44:53.630362+00:00` through `2026-12-01T11:45:10.090822+00:00`, on Linux x86_64 with Python 3.12.14 and Connector-derived exact-blob snapshots. The recorded inputs match T and remain unchanged after testing. The combined host transcript is 65,850 bytes with SHA-256 `fd1048dc1236803779413d94945ec8298ffc5e01ae87680a58e8c620d3e28d0a`. Reconcile commands, final source identities, actual verbose method names, Ran/OK footers and hashes; do not count fault subcases or matrix aliases as additional methods. [Host transcript](HOST_TESTS.log) · [Primary evidence](PRIMARY_EVIDENCE.json)

The final test subject is blob `9173cf3d3da4882d57b51103811339d22fb92254`. M71 emits a newline-framed and flushed machine-readable receipt for the exact original pair and terminal-zero variant. Earlier development runs are not transferred to the final subject or added to final counts. Reconcile that receipt against its containing final host/CI records, including its corrected consumer-file binding; a receipt-declared identity remains an observation, not authentication of executed writer closure. [Tests][TESTS]

| Method | Required control and observation |
|---|---|
| M71 | Exact original Python-typed dictionaries pass through real `read_bound_plan` and `project_completion(None, ...)`; both original affirmative-return and missing-return terminal-zero variants reject, with no output root |
| M72 | Adjacent writer records are first accepted without conflicting command facts, then rejected when joined to normal-return or terminal-zero evidence; known collision/path/cleanup states are covered |
| M73 | Real writer/command/physical success remains complete; individually missing return observations or absent physical inspection prevent complete command success |
| M74 | Actual production denial, with no approval fixture, remains a coherent no-output result without normal-return evidence, including missing separate writer-success observation |
| M75 | Compatible unknown writer records remain unchanged and incomplete under both command variants, with and without genuine immutable-product inspection |

Positive controls retain genuine pinned compiler, consumer, writer, descriptor/file operations, product bytes, inspector and projection behavior. Synthetic approval/host/source facts remain restricted to explicit private test-owned copies and disposable roots. The negative observation dictionaries are API inputs, not fabricated successful compiler, writer or inspector outputs. Existing response-failure and lifecycle cases remain part of the retained 70 methods. Neither physical fixture files nor a successful command independently fill missing writer observations. [Tests][TESTS] · [Design, section 5][DESIGN]

**Primary has verified both required corrected-source CI runs.** Each identifies exact head T, `03e43cd6c5f276332fa7a4208c001f8a012770ed`; each is attempt 1, completed/success, and every returned step passed:

| Workflow | Run / job | Actual method executions | Suites | Returned successful steps |
|---|---|---:|---:|---:|
| Successor | [46639613341 / 142615018494][CIS] | 165 = 39 V1 + 51 S1 V2 + 75 S2 | 3 | 11 |
| Unchanged retained | [46639613362 / 142615017943][CIR] | 315 | 11 | 24 |

The two CI records contain **480 method executions / 441 distinct file-qualified methods**, with exactly **39 shared V1 methods**. The retained eleven suite counts are 94, 22, 25, 20, 18, 31, 23, 40, 39, 1 and 2. These CI totals are separate from the 259 host executions. Step counts are counts of returned objects, not maximum step numbers. Reconcile each actual named method and source-file identity against its recorded suite and footer. [Primary evidence](PRIMARY_EVIDENCE.json)

| Raw CI transcript | Bytes | SHA-256 |
|---|---:|---|
| [CI_SUCCESSOR.log](CI_SUCCESSOR.log) | 91,326 | `1de1c6f52d775f4561cbe15f38e2f974b04676b62515081a37ec5ed3484c556d` |
| [CI_RETAINED.log](CI_RETAINED.log) | 208,841 | `283c654d0b9d6a1773c6ccf57dba0baacc4b70a3608b34cf4dc9083099e9d399` |

All three successor receipts are reconciled between final host and CI. The M44 successful-writer and M60 after-unlink-uncertainty receipts retain matching invariant observations and corrected bindings; disposable paths and path-dependent physical-product hashes are expected to differ. The entire M71 S2-R01 receipt matches exactly, including the original pair and both observed rejections, with no fixture doubles and no created root. Receipt schemas, actual method inventories and source blobs match the final subjects. Verify those comparisons from the full original objects and raw records. [Successor log](CI_SUCCESSOR.log) · [Primary evidence](PRIMARY_EVIDENCE.json)

The unchanged M44 stdout receipt may be buffered after M71's unittest progress prefix, with unittest text adjacent to the object. The recorded extraction selects the exact JSON substring, retaining all original JSON contents without rewriting them; M71's own receipt is a separate flushed line. This framing is not a source mismatch and does not authorize normalizing an altered object. The decoded UTF-8 raw-log readback is exact, including both initial BOMs. Reconcile original bytes and framing with the extraction/transport observations in final [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json).

All three retained AP6/AP7 integration receipts are reconciled in the retained CI run. Those methods were NotRun on the final host. Their retained-consumer/private-fixture transport scope remains unchanged: sibling pins match, stable post-observation uses twenty file-ref calls and six comparisons, and the persistent-mutation negative retains ten earlier file-ref calls without promoting its false post-transport flag. They do not qualify successor composition or production HTTPS. Successor configuration/identity integration is NotRun at S2. [Retained log](CI_RETAINED.log) · [Primary evidence](PRIMARY_EVIDENCE.json)

Use final [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) to independently verify attempt-specific run/job metadata, exact T identities, returned steps, raw-log hashes, method inventories and all six successor/retained receipts. Do not infer acceptance from these Primary results or from historical passes. Independent corrected-source rereview remains **Pending**.

## 5. Questions requiring an explicit disposition

1. **Exact identities and complete preservation.** Do fresh reads bind corrected T/tree/parent, the exact three-path source delta, and actual documentation child M? Are source/test/workflow/configuration bytes and modes unchanged in M, original 70 test bodies and mappings retained, and all earlier findings/evidence and Local-owned records preserved?

2. **Exact S2-R01 rejection.** Does the real public projection reject the literal original pair despite `writerReturnedSuccessfully=null`, with no physical root and original exact Python types? Does the recorded baseline reproduction remain clearly separate from the original unexecuted independent deduction?

3. **Complete bounded compatibility rule.** Does the same rule reject known incompatible states under both affirmative writer return and observed terminal zero after writer invocation? Are `CollisionReported` and path `Uncertain` correctly interpreted as specific recorded fault outcomes, while `NotObserved` and compatible `Unknown...` states remain missing knowledge? Are existing invocation, explicit failed-return, delivery and scalar-type checks preserved?

4. **No synthesis or completion shortcut.** Do original writer/command dictionaries remain unchanged, missing values remain null/unknown, and missing physical or return evidence continue to prevent completion? Does a real product inspection retain its separate binding/byte checks? Can a normal writer return still precede nonzero command exit or reporting failure without losing earlier facts?

5. **Meaningful regression controls.** Do M71–M75 use the real subject APIs, original input types and genuine positive, denied and unknown controls? Are adjacent negative records independently admissible before incompatible command facts are joined? Do the controls cover null fields with and without real physical inspection without replacing a successful subject result?

6. **Evidence adequacy for exact T.** Do final host commands, 259 actual methods, source identities, raw logs and framed M71 receipt reconcile? Do the two attempt-1 CI records identify T and support 480 executions / 441 distinct methods with 39 shared methods, the 11/24 returned successful steps, and all three successor plus three retained receipts? Does exact JSON extraction account for the buffered M44 progress-prefix framing without changing its contents? Are superseded runs, historical evidence, aliases and subcases excluded from final execution totals?

7. **Closed authority and stage limits.** Are all three production approval literals null, execute/preview boundaries unchanged, no E/Q or approval bypass introduced, and all Local/runtime/project gates closed? Do the original sealer lifecycle and response paths remain unchanged? Are S3, S4, P-N01, physical custody and current Mac/toolchain qualification explicitly unresolved?

## 6. Required disposition and final handoff

Publish the bounded independent disposition with corrected T, tree, sole parent P and actual evidence child M identified separately. Answer the questions above and distinguish verified original-byte/source evidence, observed Primary executions, static deductions, any unexecuted counterexamples and remaining limitations. Use **PassSuccessorS2WriterSourceOnly** only if the corrected S2 source and its bounded evidence support that verdict; otherwise use **ReturnRequired** with an actionable finding and exact source/evidence anchors. Preserve the original ReturnRequired at P even if corrected T passes. A favorable Primary internal review or successful suite is not the independent verdict.

The final handoff requests that the Local record owner record only the independent source-only result, preserve all prior history, and keep both Local execution gates closed. Primary does not edit those records. Stop after the separately authorized independent documentation publication and exact remote readback; no S3 implementation or Local operation follows automatically from this request or its verdict.

S3 must still account for dynamic compiler/writer source recapture, private initialization and successor proposal/closure/import behavior. S4 still owns genuine configuration/identity composition, unchanged-AP5 compatibility and final descriptors. **P-N01 remains S4:** malformed or non-finite values anywhere in complete original C/I, including unshared closure subtrees, must reject before either observer with closed serializable output and truthful progress. S1 parsing, S2 products and retained integration receipts do not discharge that obligation. [Accepted S1 review][S1REVIEW] · [Accepted plan][PLAN]

WEB_TO_LOCAL remains **CLOSED_NO_LOCAL_EXECUTION**. D5BLocalExecution and D5LocalValidation remain **NotAuthorized**; production E/Q, revocation, qualified namespace/custody and current Mac/toolchain/live-ref qualification remain unestablished. Current D5 native/Unity/Player remain NotRun, all eighteen real D5 cells remain NoCoverage, and R03Accepted/H2Passed/ReadyForHumanReviewGate remain false. Trusted Python and standard-library behavior remain assumptions; inert review and isolated fixtures provide neither interpreter attestation nor a sandbox.

[TCOMMIT]: https://github.com/night-outlook/hybridclr_demo/commit/03e43cd6c5f276332fa7a4208c001f8a012770ed
[DESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/DESIGN.md
[WRITER]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py
[TESTS]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py
[RETURN]: https://github.com/night-outlook/hybridclr_demo/blob/459dd41049ddf94f317774cf7a40b0eb6eeda965/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/INDEPENDENT_REVIEW.md
[OLDREQUEST]: https://github.com/night-outlook/hybridclr_demo/blob/8bbc8a35433447f20078fec73a472b4125a3da8d/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/INDEPENDENT_REVIEW_REQUEST.md
[S1REVIEW]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S1_CONTRACT_2026-11-30/INDEPENDENT_REVIEW.md
[PLAN]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md
[MATRIX]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md
[CIS]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613341/job/142615018494
[CIR]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613362/job/142615017943
