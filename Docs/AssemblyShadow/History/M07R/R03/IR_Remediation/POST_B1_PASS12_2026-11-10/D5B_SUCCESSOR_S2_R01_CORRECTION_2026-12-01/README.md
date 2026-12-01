# D5-B successor S2-R01 — correction and independent rereview packet

Date: 2026-12-01 (America/Los_Angeles)  
Owner: Primary Implementation  
Scope: returned S2 observation-compatibility defect and focused regressions  
Original independent disposition: **ReturnRequired — S2-R01**, preserved  
Independent disposition for corrected source: **Pending**  
Requested verdict: **PassSuccessorS2WriterSourceOnly** or **ReturnRequired**  
Execution gate: **CLOSED_NO_LOCAL_EXECUTION**

## 1. Correction and retained finding

The corrected source rejects known writer facts that contradict an observed normal sealer return, including the exact S2-R01 no-output counterexample with `writerReturnedSuccessfully=null`. The same compatibility rule covers an observed writer invocation followed by an observed command return of zero when the separate writer-return flag is missing. Missing writer facts remain missing; the correction supplies no positive creation, publication, pathname, cleanup or completion observation. [Frozen correction design][DESIGN] · [Corrected writer][WRITER]

The original independent review at `459dd41049ddf94f317774cf7a40b0eb6eeda965` remains **ReturnRequired** against original tested S2 source `543668f3ec97c11b29268b7d590ccc98a86abcca` and its evidence child `8bbc8a35433447f20078fec73a472b4125a3da8d`. Its counterexample was unexecuted source reasoning. Primary later reproduced that exact input through the original `read_bound_plan` and `project_completion(None, ...)` APIs, with no writer invocation, physical root, or compiler/consumer/projection double. The reproduction observed the erroneous no-output/count-zero/no-reconciliation classification, while full completion and authority remained false. That later Primary execution is recorded separately under `baselineReproduction` in [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json); it does not rewrite the review's method or the scope of the original successful tests. [Original independent finding, section 3][RETURN]

The new correction, internal source checks and passing Primary host and exact-T CI suites do not constitute independent S2 acceptance. This packet requests the bounded rereview in [INDEPENDENT_REVIEW_REQUEST.md](INDEPENDENT_REVIEW_REQUEST.md).

## 2. Exact source and documentation identities

| Role | Exact identity |
|---|---|
| Repository / branch | `night-outlook/hybridclr_demo` / `codex/assembly-shadow-r01b-h1` |
| Corrected tested source T | `03e43cd6c5f276332fa7a4208c001f8a012770ed` |
| T tree | `9f4ce506579753d00b9e4f2c4453e2d9ef17f384` |
| T sole parent; preserved ReturnRequired publication P | `459dd41049ddf94f317774cf7a40b0eb6eeda965` |
| Original tested S2 source | `543668f3ec97c11b29268b7d590ccc98a86abcca` |
| Original S2 Primary evidence child | `8bbc8a35433447f20078fec73a472b4125a3da8d` |
| Accepted S1 independent review publication | `65b71bf557158a57f61ccd527f02e509d8166831` |
| Correction evidence publication M | The direct documentation-only child of T containing this packet's evidence and review request; resolve its actual commit/tree from publication and exact remote readback |

T is the tested source; M carries its evidence. M must have T as its sole parent and preserve T's source, test, workflow and configuration bytes and modes. Verify its eleven-path documentation/evidence delta: eight correction-packet additions and three additive canonical prefixes to README, CURRENT_STATUS and WEB_TO_LOCAL, with prior history retained. No self SHA is invented in this packet, and no result is transferred from T to an unrelated later source identity. The final handoff and immutable publication/readback metadata identify the actual M. [T commit][TCOMMIT] · [Primary evidence](PRIMARY_EVIDENCE.json)

The complete P-to-T source publication consists of these three paths, all mode `100644`:

| Path | Change | T Git blob |
|---|---|---|
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py` | Modify only `_validate_command_observation` | `23735cb001113907a79b6a04804fd2c88fad2ee1` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py` | Add M71–M75, mappings and the framed M71 evidence receipt | `9173cf3d3da4882d57b51103811339d22fb92254` |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/DESIGN.md` | Add the correction design | `cedc45d3cac844a9876942b329740e44428c13ca` |

Static preservation checks record the other writer definitions as AST-identical, the original 70 S2 test methods as source-exact, and the original matrix/scenario mappings as preserved. There are now 75 named S2 methods; the 44 previously mapped applicable S2 portions are not a new execution count. The accepted compiler/adapter, retained R5 implementation, entry, both workflows, previous review/design/evidence and both Local-owned records remain outside the correction delta. Verify full tree and byte preservation through the final evidence. [Design, sections 3 and 5][DESIGN] · [Final evidence](PRIMARY_EVIDENCE.json)

## 3. Known contradictions and missing observations

The sealer's sole normal return follows owned creation, successful final marker unlink and recorded commit, the final pathname check, and descriptor cleanup. Captured writer problems and cleanup errors raise. In this `main`, a failed writer or subsequent response construction/delivery returns a nonzero command result. These facts justify checking compatibility for either recorded normal writer return or terminal zero after recorded writer invocation. They do not fill missing fields in either observation dictionary. [Corrected writer][WRITER]

| Recorded state | Treatment under either normal-return condition |
|---|---|
| `NotCommitted`, including internally linked no-output, nonownership, publication-false and unlink-false facts | Reject |
| `CollisionReported` | Reject the recorded mkdir error |
| Path identity `Uncertain` | Reject the writer's recorded `PathIdentityMismatch` state |
| Cleanup `Failed`, nonempty cleanup errors, or `NotNeeded` | Reject |
| `writerReturnedSuccessfully=false` | Existing rejection remains |
| Null facts, absent candidate, `NotObserved`, and compatible `UnknownAfterMkdirAttempt`, `UnknownAfterWriterInvocation`, `UnknownAfterFinalUnlink` and `Unproven` ownership | Admit without promotion |

Absent pathname knowledge is `NotObserved`; it is distinct from the writer's fault-specific `Uncertain`. A full failure record with an `Unknown...` enum may still reject because it also records a known failed return or precommit fact. A normal writer return can coexist with a later nonzero command exit or failed response delivery. Physical inspection remains an independent requirement for completion. [Design, sections 2–4][DESIGN]

## 4. Evidence and focused controls

The final host record contains **259 actual named method executions**, with all four suite exits zero:

| Host suite | Methods | Recorded result |
|---|---:|---|
| Corrected S2 V2 writer | 75 | Passed |
| Accepted S1 V2 semantics | 51 | Passed |
| Retained V1 semantics | 39 | Passed |
| Retained R5 writer | 94 | Passed |

The final host interval is `2026-12-01T11:44:53.630362+00:00` through `2026-12-01T11:45:10.090822+00:00`, using Python 3.12.14 on Linux x86_64 and Connector-derived exact-blob snapshots. It is not a physical Mac checkout or host qualification. The recorded source bytes were unchanged after testing, and the final S2 test blob is the T blob above. The combined host transcript is 65,850 bytes, SHA-256 `fd1048dc1236803779413d94945ec8298ffc5e01ae87680a58e8c620d3e28d0a`. [Host transcript](HOST_TESTS.log) · [Primary evidence](PRIMARY_EVIDENCE.json)

| Added method | Correction evidence |
|---|---|
| M71 | Literal independent-review observations reject through the real API with no physical root; the terminal-zero variant also rejects; the emitted receipt identifies both observations and the corrected binding |
| M72 | Independently admissible no-effect/error records reject when joined to normal-return or terminal-zero evidence |
| M73 | Genuine writer, command and physical success remains complete; omitted physical inspection or return observations keep completion unknown |
| M74 | The actual closed production denial remains a valid no-output result without normal-return evidence |
| M75 | Compatible missing and uncertain observations stay unchanged and incomplete, with and without genuine physical inspection |

Positive fixtures use the genuine pinned compiler, consumer, writer and inspector, with explicitly synthetic approval/host/source boundaries in private test-owned copies and disposable roots. Negative dictionaries are inputs to the real projection. Matrix rows and subcases are not additional named methods. Host retained AP6/AP7 integrations and successor configuration/identity integration remain NotRun. [Corrected tests][TESTS] · [Primary evidence](PRIMARY_EVIDENCE.json)

Primary has verified both required CI workflows at exact head T, `03e43cd6c5f276332fa7a4208c001f8a012770ed`. Both are attempt 1, completed/success, with every returned step successful:

| Workflow | Run / job | Actual method executions | Suites | Returned successful steps |
|---|---|---:|---:|---:|
| Successor | [46639613341 / 142615018494][CIS] | 165 = 39 V1 + 51 S1 V2 + 75 S2 | 3 | 11 |
| Unchanged retained | [46639613362 / 142615017943][CIR] | 315 | 11 | 24 |

Together these CI records contain **480 method executions / 441 distinct file-qualified methods**, with exactly **39 shared V1 methods**. The 259 host executions are a separate record. Step counts refer to returned objects, not the largest step number. [Primary evidence](PRIMARY_EVIDENCE.json)

| Raw CI transcript | Bytes | SHA-256 |
|---|---:|---|
| [CI_SUCCESSOR.log](CI_SUCCESSOR.log) | 91,326 | `1de1c6f52d775f4561cbe15f38e2f974b04676b62515081a37ec5ed3484c556d` |
| [CI_RETAINED.log](CI_RETAINED.log) | 208,841 | `283c654d0b9d6a1773c6ccf57dba0baacc4b70a3608b34cf4dc9083099e9d399` |

All three successor receipts are reconciled between final host and CI: M44 success and M60 uncertainty retain matching invariant observations, and the M71 S2-R01 receipt matches exactly, including both original-pair and terminal-zero rejections. The full M71 receipt is stored under `ciSuccessor.correctionReceipt` in [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) and in the raw logs. Disposable paths and path-dependent physical-product hashes can differ. The unchanged M44 stdout receipt may be buffered after M71's unittest progress prefix; extraction preserves its complete original JSON substring without rewriting the contents. M71 emits a separate flushed line. That log framing is not a source mismatch. The decoded UTF-8 CI log readback is exact, including the initial BOMs. [Successor log](CI_SUCCESSOR.log)

All three retained AP6/AP7 receipts are also reconciled in CI. They retain old-consumer/private-fixture scope and provide no successor-consumption or production HTTPS qualification. Use final [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) to independently verify run/job metadata, exact source/method identities, logs and receipts. Independent rereview remains **Pending** despite the verified Primary results.

## 5. Rereview and stopping point

Read the [frozen correction design][DESIGN], final [Primary evidence](PRIMARY_EVIDENCE.json) including `baselineReproduction` and `ciSuccessor.correctionReceipt`, [host transcript](HOST_TESTS.log), referenced CI logs/receipts, and the [independent rereview request](INDEPENDENT_REVIEW_REQUEST.md). Preserve the original [ReturnRequired record][RETURN] and every earlier source/evidence identity.

The reviewer is asked for inert source/AST/JSON/hash/log/Git inspection only, without importing or executing repository subjects, running tests or counterexamples, dispatching/retrying CI, using Local preview/admission/writers, or starting S3. The requested verdict is `PassSuccessorS2WriterSourceOnly` or `ReturnRequired` for the exact corrected T, with actionable anchors for any remaining material issue. Primary leaves `LOCAL_VALIDATION.md` and `RETURN_TO_WEB.md` unchanged; the final handoff asks their owner to record the independent source-only result while preserving prior history.

WEB_TO_LOCAL remains **CLOSED_NO_LOCAL_EXECUTION**; D5BLocalExecution and D5LocalValidation remain **NotAuthorized**. All three production approval literals remain null. S3 remains NotStarted; S4 composition/AP5 compatibility/final descriptors and P-N01 remain later obligations. Production E/Q, revocation, qualified namespace/custody and current Mac/toolchain qualification remain unestablished. Current D5 native/Unity/Player remain NotRun, all eighteen real cells remain NoCoverage, and R03Accepted/H2Passed/ReadyForHumanReviewGate remain false. A source-only verdict grants none of those capabilities or results. [Design, section 6][DESIGN]

[TCOMMIT]: https://github.com/night-outlook/hybridclr_demo/commit/03e43cd6c5f276332fa7a4208c001f8a012770ed
[DESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/DESIGN.md
[WRITER]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py
[TESTS]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py
[RETURN]: https://github.com/night-outlook/hybridclr_demo/blob/459dd41049ddf94f317774cf7a40b0eb6eeda965/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/INDEPENDENT_REVIEW.md
[CIS]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613341/job/142615018494
[CIR]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613362/job/142615017943
