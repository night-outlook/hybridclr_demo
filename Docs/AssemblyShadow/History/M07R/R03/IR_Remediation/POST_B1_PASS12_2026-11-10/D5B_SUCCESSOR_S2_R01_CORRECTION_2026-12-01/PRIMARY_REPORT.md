# Primary correction report — S2-R01

Date: 2026-12-01 (America/Los_Angeles). Owner: Primary Implementation.

**The returned S2-R01 consistency defect is corrected and verified on a new source identity. Independent S2 rereview remains Pending.** The last independent result remains ReturnRequired against the original S2 source; this Primary cycle preserves it and does not start S3.

## 1. Source, publication and repository state

| Role | Exact identity |
|---|---|
| Entry independent ReturnRequired publication | `459dd41049ddf94f317774cf7a40b0eb6eeda965` |
| Entry tree | `ef4da0b949755ec12ff126b995d3200256500229` |
| Corrected CI-tested source T | `03e43cd6c5f276332fa7a4208c001f8a012770ed` |
| Corrected source tree | `9f4ce506579753d00b9e4f2c4453e2d9ef17f384` |
| T sole parent | `459dd41049ddf94f317774cf7a40b0eb6eeda965` |
| Evidence publication | This containing documentation-only sole child of corrected T; resolve its actual SHA externally |
| Evidence delta | Eight packet additions plus three canonical prefixes, eleven documentation paths |
| Branch | `codex/assembly-shadow-r01b-h1` |

All four repository identities, branch heads and Connector permissions were checked. The prior same-conversation write-smoke proof was refreshed through eight exact ref/commit reads. Disposable branch `codex/assembly-shadow-smoke-20261130-plan-mx35lfl8` remains because deletion is unavailable. It proves transport only. Source publication used a non-force expected-head lease and was read back with its exact parent/tree, three changed paths and complete contents. The containing documentation child is distinct from tested source.

| Repository | Recorded absolute Mac path | Tested/source pin |
|---|---|---|
| night-outlook/hybridclr_demo | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo | 03e43cd6c5f276332fa7a4208c001f8a012770ed |
| night-outlook/hybridclr | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a |
| night-outlook/hybridclr_unity | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| night-outlook/il2cpp_plus | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 |

Recorded Mac paths/checkouts, SDKs and host custody remain physically Unverified. Primary used exact Connector-derived Linux snapshots and GitHub CI. Package/native/build requirements remain the unchanged baseline requirements; no current Mac or Unity installation is qualified.

## 2. Original finding and fresh baseline reproduction

Read the original [S2 independent report](../D5B_SUCCESSOR_S2_WRITER_2026-12-01/INDEPENDENT_REVIEW.md), section 3, and the preserved Local return. That review established its counterexample by source reasoning and explicitly did not execute it. It concerns original writer blob `bac577a870b46c10ba6f2186836f14c3fc860b2f` at tested source `543668f3ec97c11b29268b7d590ccc98a86abcca`.

Primary separately loaded that exact frozen writer, called the real pinned `read_bound_plan`, and passed the review's original exact-type dictionaries to real `project_completion(None, ...)`. No writer or physical inspector root was invoked, and no successful result double was used. The observed result was `NoOutputCreatedByThisInvocationV2_NoExecutionAuthority`, outputCreated=false, output count 0, and requiresPhysicalReconciliation=false despite the recorded normal writer return. Command completion stayed null, completionEstablished stayed false and authority stayed closed. This reproduces the reported consistency defect without claiming an authorization opening.

The complete input and actual old projection are embedded as `baselineReproduction` in [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json). The original review remains unexecuted historical evidence; the new Primary reproduction is labeled separately and retains its subject blob/commit.

## 3. Correction and unchanged behavior

| Changed path | Corrected Git blob | Bytes |
|---|---|---:|
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py` | `23735cb001113907a79b6a04804fd2c88fad2ee1` | 92,598 |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py` | `9173cf3d3da4882d57b51103811339d22fb92254` | 149,186 |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/DESIGN.md` | `cedc45d3cac844a9876942b329740e44428c13ca` | 9,033 |

The only production definition changed is `_validate_command_observation`: fourteen lines add one compatibility predicate. It runs after exact-type and internal writer validation, before JSON detachment or physical inspection. All other writer definitions—including filesystem lifecycle, product generation, response construction and projection calculations—remain AST-exact. All original seventy test bodies remain source-exact; five methods and five mapping entries are appended.

The guard applies when normal writer return is affirmatively observed, or when writer invocation and terminal return are observed with exit 0. In the actual command flow, the latter also requires a normal sealer return; writer and subsequent reporting failures produce nonzero exit. Checking both conditions closes the adjacent missing-return-flag case while leaving that missing flag unchanged.

Known no-output/no-unlink/no-publication facts already imply NotCommitted through existing writer validation. The guard rejects NotCommitted, CollisionReported, path Uncertain and cleanup Failed/NotNeeded. In this writer protocol, path Uncertain records caught PathIdentityMismatch; NotObserved is the missing-path-knowledge state. Cleanup errors already imply Failed. The existing explicitly failed writer-return check remains intact.

Null and compatible NotObserved/UnknownAfterMkdirAttempt/UnknownAfterWriterInvocation/UnknownAfterFinalUnlink/Unproven values remain admissible and unchanged. The guard never creates positive facts. Real sealed files plus an observed normal return cannot establish complete command success while writer or command evidence is missing. A normal writer return can still coexist with nonzero terminal exit or failed response delivery afterward. [DESIGN.md](DESIGN.md) states the complete compatibility rule and its source-derived reasoning.

## 4. Focused regression evidence

| New method | Actual verification scope |
|---|---|
| M71 | Exact review pair and terminal-zero/missing-return variant reject with the new guard's exact message; real compiler/consumer/projection, no physical root or result double |
| M72 | Nine internally admissible negative records reject against two return-observation variants; writer-only controls remain valid |
| M73 | Genuine completed writer and physical product; physical presence, writer-success evidence and command-return evidence vary independently; only full evidence completes |
| M74 | Actual production denial remains valid no-output evidence with no asserted normal writer return |
| M75 | Five compatible unknown/partial states across both command variants and physical inspection present/absent remain incomplete and unchanged |

Existing M61 retains the genuine normal-return/nonzero delivery-failure control. All five new methods map to SC-07 and RA-03. There are 75 named S2 methods, 44 mapped S2 portions and 63 preserved original matrix rows. Parameter combinations are not extra named methods or new matrix rows. Independent acceptance of SC-07/RA-03 remains pending rereview, despite the current passing Primary evidence.

M71 emits `R03D5BS2R01CompatibilityRegressionEvidenceV1` after the genuine assertions. It contains the exact original pair, corrected contract bindings, two observed Rejected exceptions with reason `Observed normal writer return contradicts recorded writer state`, missing writer-success flags retained as null, and rootNotCreated=true. The host and CI receipts match exactly. The real success and final-unlink uncertainty receipts also reconcile; their disposable paths and path-dependent physical hashes retain their expected differences.

Positive controls use the existing private test copies and explicit approval/host-source doubles while retaining the genuine compiler, consumer, writer, file operations, inspector and projection. M71's negative-input case uses no approval or successful-result double; M74 uses the actual closed production boundary. Production approval remains None.

## 5. Final host and exact-source CI

Final host execution ran 2026-12-01T11:44:53.630362+00:00 to 2026-12-01T11:45:10.090822+00:00 on Linux/Python 3.12.14. It passed 259 methods: 75 S2 + 51 S1 V2 + 39 V1 semantics + 94 retained R5. S2/S1/V1 use `-I -S -B`; R5 uses its unchanged `-B` convention. All source bytes before/after agree, and actual verbose method names, four Ran/OK pairs and exits reconcile.

An earlier 259-method run also passed, but M71's buffered receipt joined a unittest marker. Only that new receipt's newline/flush framing changed, and the four suites reran on the final bytes. The earlier run is not transferred to the final source identity.

| Required CI | Run / job | Exact head | Methods / suites | Successful returned steps |
|---|---|---|---|---:|
| Successor | [46639613341](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613341) / 142615018494 | T |165 /3|11|
| Retained | [46639613362](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613362) / 142615017943 | T |315 /11|24|

Both are push-triggered attempt 1, completed/success at corrected T with one successful job and every returned step successful. The unchanged successor workflow prints T/tree, thirteen source/input identities and complete source-derived method inventories. The workflows overlap on 39 V1 methods, yielding 480 executions and 441 distinct methods. Host results are separate and are not added as unique coverage. Full inventories and actual receipts are in PRIMARY_EVIDENCE.

| Raw transcript | Bytes | SHA-256 |
|---|---:|---|
|[HOST_TESTS.log](HOST_TESTS.log)|65850|`fd1048dc1236803779413d94945ec8298ffc5e01ae87680a58e8c620d3e28d0a`|
|[CI_SUCCESSOR.log](CI_SUCCESSOR.log)|91326|`1de1c6f52d775f4561cbe15f38e2f974b04676b62515081a37ec5ed3484c556d`|
|[CI_RETAINED.log](CI_RETAINED.log)|208841|`283c654d0b9d6a1773c6ccf57dba0baacc4b70a3608b34cf4dc9083099e9d399`|

Full Connector-returned decoded UTF-8 log text matches the stored logs, including CI BOMs. The unchanged M44 receipt is buffered beside M71's unittest progress prefix in this run. Its complete valid JSON substring is decoded without modifying its contents; M71's new receipt is on a separate flushed line. This framing is recorded and does not replace actual receipt values with summaries.

Retained AP6/AP7 receipts still name only `d5b_local_admission.read_plan` and `d5b_rr5_source_preflight.checked_profile`. They use pinned sibling source and private file refs. AP6 records 10 ref calls; stable AP7 records 20 and 6 comparisons; mutation AP7 records 10 earlier calls, zero post comparisons, persistent rejection and its false post-transport flag. Production HTTPS remains false. The three integration methods were NotRun on the host and passed in retained CI; none supplies successor composition or Local qualification.

## 6. Preservation and other runs

The source comparison is exactly two Python modifications and one design addition, with zero deletions. Among 707 existing Tools blobs, only the two named files change; all 705 others retain exact modes/identities. All 121 workflow blobs and eight root entries outside Docs/Tools remain exact. Original S2 source evidence, accepted S1/compiler/adapter, the original 63-row matrix, ReturnRequired report and Local-owned records remain intact. All three production approval literals remain None.

The evidence child contains only the expected eleven documentation paths. Complete prior README/CURRENT_STATUS/WEB_TO_LOCAL bodies are retained as exact suffixes with zero deletions. It must preserve all nine root entries outside Docs and both Local-owned blobs. Post-push full-content/metadata readback is required and reported externally; independent rereview must recheck the containing evidence commit rather than treat it as tested source.

| Automatically triggered workflow | Run | Recorded conclusion |
|---|---|---|
| R03 D5-B successor S2 consumer/writer source-host (NO LOCAL EXECUTION) | [46639613341](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613341) | success |
| R03 D5-B future Local dry admission source-host (NO LOCAL EXECUTION) | [46639613362](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613362) | success |
| R03 L factory and receipt contracts | [46639613394](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613394) | cancelled |
| R03 K terminal observation host contracts | [46639613416](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613416) | cancelled |
| R03 Native B1 first error source/host qualification (not Unity) | [46639613425](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613425) | success |
| R03 K source-bound contracts | [46639613445](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613445) | cancelled |
| R03 independent-review terminal host contracts | [46639613495](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613495) | cancelled |

The four cancellations remain cancellations without an inferred cause or pass claim. The ancillary Native B1 source-host result does not qualify current D5 native/Unity/Player work. No manual CI dispatch or retry occurred.

## 7. Required rereview and remaining limits

Follow [INDEPENDENT_REVIEW_REQUEST.md](INDEPENDENT_REVIEW_REQUEST.md). Request inert source/AST/JSON/hash/Git/log review of S2-R01, its exact original data, terminal-zero consistency, missing-state controls, source/evidence identities and preservation. The expected new independent result is `PassSuccessorS2WriterSourceOnly` or `ReturnRequired`, with explicit adjudication of S2-R01. Internal source review found no material correction issue; it is Primary evidence and supplies no independent acceptance.

The next reviewer must not execute or import repository code/tests/counterexamples, dispatch CI, run physical fixtures or Local/Unity/native/Player operations, repin approvals or start S3. The Local record owner should add the requested source-only result preserving all previous bytes; Primary has left both records unchanged.

S3 dynamic source recapture/private initialization/closure/imports and S4 configuration/composition/AP5 compatibility/final descriptors/P-N01 remain later work. Production E/Q, revocation, independently qualified namespace/custody, current Mac/toolchain/live refs and explicit Local approval remain unresolved. Current D5 native/Unity/Player remain NotRun; zero real cells passed and all 18 NoCoverage; R03Accepted/H2Passed/ReadyForHumanReviewGate remain false. **Stop for independent S2 rereview.**
