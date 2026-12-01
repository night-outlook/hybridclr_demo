# Independent review request — D5-B successor S2

Date: 2026-12-01 (America/Los_Angeles)  
Requesting role: Primary Implementation  
Independent disposition: **Pending**  
Requested verdict: **PassSuccessorS2WriterSourceOnly** or **ReturnRequired**  
Requested method: **Inert source/AST/JSON/hash/log/Git review only**

## 1. Requested decision and prohibited expansion

Review the exact S2 source and its published evidence to decide whether the accepted plan's closed consumer/writer/entry and physical/command projection requirements are satisfied at the source-only boundary. Primary's tests and internal peer adjudications are evidence to assess; neither is an independent acceptance. The requested result must identify its precise subject and any material correction without transferring S1 or retained R5 acceptance to new code. [Accepted plan, section 4][PLAN] · [Frozen S2 design][DESIGN]

This request authorizes **inert inspection only**: source text and AST without subject execution; JSON/schema and original-byte/hash checks; complete Git commit/tree/delta reads; source-method inventory; and reconciliation of existing raw logs, fixture receipts and Actions metadata. Reviewer-owned inert utilities may process captured material as data. Do not import or execute submitted or predecessor modules, run repository tests/counterexamples, dispatch/retry CI, invoke Local preview/admission/writers or Unity/native/Player work, repin approval, implement a correction, or start S3. Leave Local-owned handoff records to their owner; the final handoff asks that owner to add a clearly labeled source-only review result while preserving every prior byte. No Primary edit to those records is part of this publication. A reasoned counterexample must be labeled unexecuted. A material issue returns to Primary rather than becoming a reviewer-authored source fix.

## 2. Exact source and evidence relationship

| Role | Identity |
|---|---|
| Repository / branch | `night-outlook/hybridclr_demo` / `codex/assembly-shadow-r01b-h1` |
| Tested and published S2 source T | `543668f3ec97c11b29268b7d590ccc98a86abcca` |
| T tree | `2161134bc27496a1986b0e761d64c1c9b3e974c0` |
| T's sole parent and accepted S1 review publication | `65b71bf557158a57f61ccd527f02e509d8166831` |
| Parent tree | `903c3f62339981d9fe778958853ded6f11d81596` |
| Accepted S1 tested source | `95bfc35af48637d305fe891824efcc2b23b201dd`, tree `52a13ec63b5268d292c36bce8bd875d0de151645` |
| S1 Primary evidence child | `65c85ed2e77f133627737ac5f62c76f496461530` |
| S2 Primary evidence publication M | The direct documentation-only child of T containing this request; determine its actual commit/tree from Git publication/readback metadata |

M is not T, a production runner, an approval envelope or a closure/Q record. No self SHA is invented in this request. Independently verify that M has exactly T as its parent and that its complete delta is documentation/evidence only, with T's source/test/workflow/configuration bytes and modes preserved. Obtain M's actual identity from the final handoff and remote readback rather than from a prospective placeholder. [T commit][TCOMMIT] · [Primary evidence](PRIMARY_EVIDENCE.json)

The complete source delta from the parent to T is exactly these five paths:

| Exact path | Change | T Git blob |
|---|---|---|
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py` | Added | `bac577a870b46c10ba6f2186836f14c3fc860b2f` |
| `Tools/AssemblyShadow/R03IR/D5Local/run_d5_local_v2.py` | Added | `a84d459bd183fdd3b4100ed34103c23d5628cd13` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py` | Added | `1ceae84d7399d616f77b6f8dc26ca42bea10e23c` |
| `.github/workflows/r03-b2-d5b-successor-source-host.yml` | Modified | `85bf71fae9c31f3556e58ecf4fdc3e1683a7d2cd` |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/DESIGN.md` | Added | `59ba0dfee792f132b42808794d62549271f90387` |

The readback records report all five contents exact, all 704 preexisting Tools blobs preserved, the successor workflow as the only changed `.github` blob with the other 120 preserved, and the other seven root entries unchanged. Verify those complete deltas and modes from immutable metadata. Retain the baseline `2c83dc916c5ef68a9f791b1fe612330a068f400f`, accepted AP8/R5/S1 files, prior decisions and historical evidence without rewriting their claims.

The unchanged sibling heads are hybridclr `c3c232023724cbad565b85e9b2c3beea8ce2789a`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de`, and il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`, on the same branch. These source identities do not establish physical Mac checkout, worktree, SDK or host qualification.

## 3. Evidence to reconcile

Read [DESIGN.md](DESIGN.md), [README.md](README.md), the final [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json), and the raw transcripts and case/method inventories referenced there. Read the accepted [S1 independent review][S1REVIEW], the original [plan][PLAN], [design][ORIGINALDESIGN], [source audit][AUDIT] and [verification matrix][MATRIX]. The original matrix's 63 historical rows retain their original labels; stage-specific evidence must identify actual executed portions and unperformed later-stage portions separately.

The submitted host collector records **254 actual named method executions**: 70 S2 writer methods, 51 accepted S1 V2 semantic methods, 39 retained V1 semantic methods, and 94 retained R5 writer methods. All four suites exited 0. Host execution used Python 3.12.14 on Linux x86_64 and Connector-derived exact-blob snapshots; the source identities matched T and were unchanged afterward. The combined host log has 62,798 bytes, SHA-256 `ba96ac2d80892476aa9f75d938bf91ac025ed3fb1e722cf9e937e9d5aa5e4e05`. Verify the actual method names, command records, Ran/OK footers and hashes rather than counting matrix rows or fault subcases. The three retained AP6/AP7 integration methods and successor configuration/identity integration were not run on this host.

**Primary has now verified both required exact-T CI runs.** Both are attempt 1, completed/success, with all returned steps successful:

| Workflow | Run / job | Actual method executions | Suites | Returned successful steps |
|---|---|---:|---:|---:|
| Successor | [46623742682 / 142559925914][CIS] | 160 = 39 V1 + 51 S1 V2 + 70 S2 | 3 | 11 |
| Unchanged retained | [46623742905 / 142559926739][CIR] | 315 | 11 | 24 |

The two workflows contain **475 executions / 436 distinct methods**, with exactly **39 shared V1 methods**. These are fresh counts from the actual records, separate from the 254 host executions. The successor raw log is 87,567 bytes with SHA-256 `d0f2471ed247136665bd2ca98b490cdcd0fd616eda0b67df8c731de7e6b8950c`; the retained raw log is 208,844 bytes with SHA-256 `6e26d0e2eaa9b4fd91cf38f315122b12c27fdf986fc03ff6fee41c7e9837b20c`.

Use final PRIMARY_EVIDENCE.json to independently reconcile those exact-head results, attempt-specific run/job metadata, returned steps, raw-log identities, source/method inventories and all three retained AP6/AP7 receipts. Step counts refer to returned objects, not maximum step numbers. Retained integration uses the old consumers and private fixture transport; it supplies no successor-consumption or production HTTPS qualification. Do not infer a pass from workflow presence, queueing, host results, historical totals or an older accepted run. Independent S2 acceptance remains Pending despite the verified Primary evidence.

Positive S2 fixtures retain genuine compiler, consumer, writer, descriptor/file operations, byte ledger, staging/rename/unlink, physical inspector and response handling. Host/source/approval facts are explicitly doubled only in private test-owned module copies and disposable roots. Boundary faults and forwarding instrumentation must preserve their declared before/after-effect scope. Replaced or altered handoff observations are negative tests, not evidence of a successful fabricated compiler or inspector. A genuine product fixture proves disposable visible behavior; it does not qualify the Mac, production HTTPS, namespace exclusivity, user approval or power-loss behavior.

## 4. Questions requiring an explicit disposition

1. **Exact identities and preservation.** Do fresh commit/tree/readback records bind T, its sole parent, the five exact changed paths and the documentation-only child M? Are all retained source/configuration/tests/workflows/history preserved outside the stated delta? Are code, data, host snapshots, temporary fixture subjects and evidence-publication identities kept separate?

2. **Genuine pinned consumption and complete handoff.** Does `read_bound_plan` authenticate captured S1 compiler bytes before executing those same bytes and invoke its actual owned callable? Does it require original immutable legacy/adapter bytes and the external adapter identity, validate the complete returned S1 observation—including exact types, progress, original identities and closed facts—and derive the operation/digest from that accepted normalized output? Do genuine-call-then-substitution negatives exclude a success-shaped report or independent lookalike operation?

3. **Revalidation and truthful provenance.** Does the writer reconsume retained original bytes before output preparation, ignoring forged cached reports/specifications? Are original representation identities distinct from normalized/operation digests? Are code recaptures and consumer current-file identity labeled accurately, with no claim that a current-file hash authenticates executed writer code or a once-captured executable closure? Does the physical child/outer projection join reject different contract bindings after recapture?

4. **Complete V2 products and genuine inspection.** Are the eight lifecycle names, five final files, four ordered ledger members and eighteen NoCoverage/NotRun cells independently enforced? Does the inspector authenticate actual bytes, sizes, unique membership, complete exact schemas/types, admission/postflight/contract joins and final semantics? Do marker/staging/extra/nonregular/linked/malformed materials veto success? Does the unchanged V1 physical inspector reject actual V2 writer bytes?

5. **Creation and ownership frontier.** Does the material R5 ordering remain intact across preexisting candidates, arming before mkdir, interruption before/after the actual effect but before recording, raced collision/replacement, recorded creation followed by root-open failure, and initial-marker faults? Are empty/partial created roots consumed, unknown creation kept unknown, and unowned paths never adopted, overwritten, repaired or retried?

6. **Publication and last-mutation boundary.** Do exclusive staged writes, actual readback and the anticipated final ledger entry preserve identical staging/final bytes without treating the expected hash as observed publication? Are ordinary rename, post-rename directory fsync while the veto remains, final-unlink-attempt uncertainty and subsequent read-only checks accurately represented? Is every later receipt mutation, marker, repair, post-unlink fsync and automatic retry excluded after the attempt, including after-effect faults?

7. **Diagnostics, cleanup and pathname facts.** Are FAILURE availability, validation and possibly stale/nonexhaustive inventory separate observations? Can root-open/initial-marker/disk/diagnostic faults leave truthfully represented empty or partial roots without a guaranteed marker? Do parent/root close faults preserve earlier creation/publication facts and avoid double close? Is receipt-declared-path comparison distinct from independent approval and from the writer's separately observed path identity, including moved-root/replacement cases?

8. **Physical/command projection and response failures.** Are original observation types validated before JSON detachment; false/true/null states preserved; known contradictory invocation/return/build-launch facts rejected; and missing facts left unknown? Can sealed files coexist with unknown final-unlink, writer-return or response outcome without granting completion? Are count, cells, runtime-evidence scope, native/Unity NotRun and closed authority each tied to the stated evidence source? Do stdout write/flush, both-stream and partial/denial response failures preserve prior facts with bounded reporting and no filesystem repair?

9. **Closed production entry and authority.** Do execute and preview both stop before protected request reads/admission, with direct writer entry closed by the null production approval? Is there no public setter/environment switch, accepted caller report, executable E/Q schema or proposal-kind bypass? Are original and successor production pins null, all current authority/project gates closed, and synthetic approval facts visibly limited to test-owned fixtures?

10. **Evidence adequacy and stage limits.** Do actual named methods and raw records support all WL-01–WL-20 and the applicable S2 SC/AC/RA portions, with meaningful positive controls and precise fault seams? Do the 254 host executions reconcile, and do final exact-T CI records—including the retained integrations—match their immutable source and actual receipts? Are intentional R5 differences documented without broad refactoring? Are S3/S4, P-N01, independent physical qualification and production permission explicitly left unfinished rather than inferred from these source fixtures?

## 5. Required limits and review exit

S2 recaptures/authenticates the physical compiler file on each consumer call and initializes it privately; its consumer-file hash remains a separately labeled observation with executed-code authentication false. S3/S4 must account for that dynamic behavior and recapture in the reviewed import/closure/configuration chain. S2 does not establish a bundle-only runtime that can survive missing/drifted physical compiler code. Complete source-only reports and fixture agreement supply no current execution capability. [Frozen design, sections 3 and 7][DESIGN]

The accepted **P-N01 obligation remains assigned to S4**: reject malformed or non-finite values anywhere in complete original C/I, including unshared closure subtrees, before either observer; retain closed serializable output and truthful progress. Accepted S1 parsing, S2 products and retained AP6/AP7 evidence do not implement that new composer invariant. S3 still owns successor proposal publication, closure and imports; S4 still owns genuine configuration/identity composition, unchanged-AP5 compatibility, final descriptors and affected-stage reruns. No step starts automatically upon this review request or a passing verdict. [Accepted S1 review, Q10][S1REVIEW] · [Accepted plan][PLAN]

Publish an independent disposition identifying T, tree, parent and actual M, answering the questions above, and separating verified evidence, source deductions, unexecuted counterexamples, limitations and material corrections. Use **PassSuccessorS2WriterSourceOnly** only if the complete bounded evidence supports it; otherwise use **ReturnRequired** with actionable source/evidence anchors. A passing verdict is limited to S2 source behavior and its evidence. It is not Local authorization, production closure/approval, runtime coverage, R03 acceptance, H2 pass or ReadyForHumanReviewGate.

Stop after the bounded independent review and authorized documentation/readback handoff. Preserve Local-owned records. WEB_TO_LOCAL remains CLOSED_NO_LOCAL_EXECUTION; D5BLocalExecution and D5LocalValidation remain NotAuthorized; production E/Q, revocation and namespace/custody qualification remain unestablished; native/Unity/Player remain NotRun; all eighteen real D5 cells remain NoCoverage; R03Accepted, H2Passed and ReadyForHumanReviewGate remain false. Trusted Python/standard-library assumptions remain explicit; source/AST checks and isolated fixtures provide neither interpreter attestation nor a sandbox.

[TCOMMIT]: https://github.com/night-outlook/hybridclr_demo/commit/543668f3ec97c11b29268b7d590ccc98a86abcca
[DESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/DESIGN.md
[S1REVIEW]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S1_CONTRACT_2026-11-30/INDEPENDENT_REVIEW.md
[PLAN]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md
[ORIGINALDESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/DESIGN.md
[AUDIT]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/SOURCE_AUDIT.md
[MATRIX]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md
[CIS]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742682/job/142559925914
[CIR]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742905/job/142559926739
