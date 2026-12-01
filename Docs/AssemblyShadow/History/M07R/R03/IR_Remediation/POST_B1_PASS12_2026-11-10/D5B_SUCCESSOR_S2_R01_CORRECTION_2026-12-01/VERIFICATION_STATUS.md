# D5-B successor S2-R01 — correction verification status

Date: 2026-12-01 (America/Los_Angeles)  
Owner: Primary Implementation  
Status: Final corrected-source host and CI evidence reconciled; independent S2 rereview **Pending**  
Preserved original disposition: **ReturnRequired — S2-R01**  
Execution gate: **CLOSED_NO_LOCAL_EXECUTION**

## 1. Disposition and evidence boundaries

The final corrected-source record contains **259 passing host method executions** across four suites. Both required, unchanged CI workflows completed successfully at corrected source **T = `03e43cd6c5f276332fa7a4208c001f8a012770ed`**, tree **`9f4ce506579753d00b9e4f2c4453e2d9ef17f384`**: successor CI ran **165 methods**, and retained CI ran **315 methods**. Their **480 CI executions** include **39 shared V1 semantic methods**, yielding **441 distinct file-qualified CI methods**. Host and CI remain separate execution records; matrix rows and parameterized subcases are not additional methods. [Primary evidence][EVIDENCE] · [Host transcript][HOST] · [Successor transcript][CI_SUCCESSOR] · [Retained transcript][CI_RETAINED]

These are Primary source/fixture verification results. They do not issue `PassSuccessorS2WriterSourceOnly`, close the original independent finding by declaration, or authorize continuation to S3. The independent verdict for T remains **Pending**, under the [rereview request](INDEPENDENT_REVIEW_REQUEST.md). The original review, source, evidence and successful executions keep their original identities and scopes. [Preserved independent review, section 3][RETURN]

This status was prepared by inert AST/literal inspection, original-byte/hash comparison, and reconciliation of supplied JSON records and raw transcripts. No repository module or test was imported or executed to prepare this document. The host execution and CI executions described below are the already-recorded Primary runs. The host used Connector-derived exact-blob snapshots on Linux, not a Git checkout or a qualified Mac. Physical writer successes occurred only in disposable synthetic fixtures with the explicit boundaries in section 6.

## 2. Original finding, Primary reproduction and corrected rejection

The independent reviewer established S2-R01 by source and AST reasoning. The review's exact section 3.2 counterexample was **unexecuted by that reviewer**. Primary subsequently executed the original public `read_bound_plan` and `project_completion(None, exact original observations)` APIs at preserved baseline `459dd41049ddf94f317774cf7a40b0eb6eeda965`, whose writer blob is the original tested S2 blob `bac577a870b46c10ba6f2186836f14c3fc860b2f`. That later execution is separately recorded as `R03D5BS2R01PrimaryBaselineReproductionV1`, observed at `2026-12-01T11:35:51.817862+00:00`, in `PRIMARY_EVIDENCE.json.baselineReproduction`. [Original finding][RETURN] · [Primary evidence][EVIDENCE]

The baseline reproduction supplied no physical root, invoked no writer, and used no compiler, consumer or projection doubles. Its exact writer input states `outputCreated=false`, `creationOutcome=NotAttempted`, `candidateOwnership=NotAcquired`, `commitVisible=false`, `commitOutcome=NotCommitted`, `finalUnlinkAttempted=false`, `cleanupOutcome=NotNeeded`, and `writerReturnedSuccessfully=null`. The paired command input affirmatively records writer invocation, normal writer return, terminal command return, no build/launch, exit 0 and `WrittenAndFlushed` delivery. The original Python scalar/container types are preserved in M71; JSON detachment is not used to normalize its inputs. [Baseline reproduction and M71 receipt in Primary evidence][EVIDENCE] · [Frozen corrected tests][TESTS]

| Observation | Original Primary baseline reproduction | Corrected M71 host and CI observation |
| --- | --- | --- |
| Exact original no-output/normal-return pair | Accepted by the real projection | Raises `Rejected` |
| Original projection classification | `NoOutputCreatedByThisInvocationV2_NoExecutionAuthority` | No projection result is returned |
| Original output accounting | `outputCreated=false`, `oneUseOutputCount=0`, `requiresPhysicalReconciliation=false` | Incompatible facts reject before physical inspection |
| Full completion / authority | `completionEstablished=false`; authority remains closed | No authority is granted by rejection |
| Terminal-zero variant with `writerReturnObserved=null` | Not part of the original review counterexample or baseline reproduction | Also raises `Rejected` |
| Corrected rejection reason | Not applicable | `Observed normal writer return contradicts recorded writer state` for both variants |

The corrected M71 receipt has kind `R03D5BS2R01CompatibilityRegressionEvidenceV1`. Its exact original pair equals the baseline reproduction input; its binding identifies corrected writer blob `23735cb001113907a79b6a04804fd2c88fad2ee1`. Both observed rejection entries retain `writerReturnedSuccessfully=null`, `writerInvocationObserved=true`, `commandReturnObserved=true` and `exitCode=0`; `writerReturnObserved` is respectively true and null. The receipt records `rootNotCreated=true` and `fixtureDoubles=[]`. The extracted receipt equals the raw host and successor-CI JSON objects exactly and is embedded in `PRIMARY_EVIDENCE.json.ciSuccessor.correctionReceipt`. [Primary evidence][EVIDENCE] · [Host transcript][HOST] · [Successor transcript][CI_SUCCESSOR]

The guard applies to an affirmatively observed normal writer return, or an observed writer invocation followed by an observed terminal zero. It rejects known incompatible writer state without filling any missing positive observation. The recorded fault-specific pathname value `Uncertain` is distinct from absent pathname knowledge, `NotObserved`. Compatible `UnknownAfterMkdirAttempt`, `UnknownAfterWriterInvocation`, `UnknownAfterFinalUnlink`, `Unproven` and null observations remain incomplete. A full failure record containing an unknown enum may still reject because it also records a known failed return or precommit fact. [Frozen correction design, sections 2–4][DESIGN]

## 3. Exact corrected source and preservation

| Role | Exact identity |
| --- | --- |
| Repository / branch | `night-outlook/hybridclr_demo` / `codex/assembly-shadow-r01b-h1` |
| Corrected tested source T | `03e43cd6c5f276332fa7a4208c001f8a012770ed` |
| T tree | `9f4ce506579753d00b9e4f2c4453e2d9ef17f384` |
| T sole parent; preserved ReturnRequired publication P | `459dd41049ddf94f317774cf7a40b0eb6eeda965` |
| Original tested S2 source | `543668f3ec97c11b29268b7d590ccc98a86abcca` |
| Original S2 evidence child | `8bbc8a35433447f20078fec73a472b4125a3da8d` |

The P-to-T publication contains exactly the following three paths, each mode `100644`. The final host input identities and exact-source CI identify the same frozen writer and test bytes. [T commit][TCOMMIT] · [Primary evidence][EVIDENCE]

| Changed file | Bytes | Git blob | SHA-256 |
| --- | ---: | --- | --- |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py` | 92598 | `23735cb001113907a79b6a04804fd2c88fad2ee1` | `b697d33720edce757bde2717816f6de82bfce0b77750e768bd1e1f11518902f3` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py` | 149186 | `9173cf3d3da4882d57b51103811339d22fb92254` | `09a531cd808968a92799cc80d5cf0db87d4a49f034850d4dda2a4e4ee78737ee` |
| Correction packet `DESIGN.md` | 9033 | `cedc45d3cac844a9876942b329740e44428c13ca` | `bd5f95d4a00df77429ae78735e46b33e3b0dbdba70e35cebe81f53b2bb8656f8` |

The static gates identify `_validate_command_observation` as the only changed writer definition; all other writer definitions are AST-exact. Every original S2 method M01–M70 remains source-exact. All original `MATRIX_CASES` entries and `R5_SCENARIO_FAMILIES` mappings are preserved. M71–M75 add five methods and five mapping entries, giving 75 methods while retaining the same 44 mapped S2 portions. Both workflows remain unchanged. These static checks describe the narrow correction and preserved mappings; the complete repository preservation proof remains separately identifiable in the Primary evidence. [Primary evidence][EVIDENCE] · [Corrected writer][WRITER] · [Corrected tests][TESTS]

All 35 host source-manifest entries were reconciled to their byte counts, Git blobs and SHA-256 values. The host record states `sourceBytesUnchangedAfterTests=true`. Successor CI prints T and its tree and records 13 exact source/data identities matching the same files. Its three method inventories equal the corresponding host and frozen-source AST inventories. The evidence publication is a separate documentation child of T; this file invents no self commit SHA and transfers no test result to an unrelated source identity. [Primary evidence][EVIDENCE] · [Successor transcript][CI_SUCCESSOR]

## 4. Final host and exact-source CI executions

### 4.1 Final host record

The final host interval is `2026-12-01T11:44:53.630362+00:00` through `2026-12-01T11:45:10.090822+00:00`. The recorded interpreter is Python `3.12.14` at `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3`; platform `Linux-6.18.64-x86_64-with-glibc2.41`. The working directory is `/workspace/scratch/6a376458b719/s2r1_work/hybridclr_demo`. The S2 and semantic suites use `-I -S -B`; retained R5 uses its recorded `-B` invocation and is not described as isolated. Each command runs the indicated file under `Tools/AssemblyShadow/R03IR/D5Local/` with `-v`. [Primary evidence][EVIDENCE] · [Host transcript][HOST]

| Host suite | Methods | Flags | Exit / result | Individual log bytes | Individual log SHA-256 |
| --- | ---: | --- | --- | ---: | --- |
| `test_d5b_local_admission_v2.py` | 75 | `-I -S -B` | 0 / Passed | 24705 | `b37a2508f9e897a7b0125ba86ab8e0d19451a7cb67768014ab8c61788dfee485` |
| `test_d5b_plan_authority_contract_v2.py` | 51 | `-I -S -B` | 0 / Passed | 9768 | `e57b9e56230742bee1297afadff17c6a1f70c886736a3360b85b2a41d593a966` |
| `test_d5b_plan_authority_contract.py` | 39 | `-I -S -B` | 0 / Passed | 7535 | `d099d5d2531dc134f461365be1106e2ab8d4b84cbbbb7e70ccf97c6b60b3984d` |
| `test_d5b_local_admission.py` | 94 | `-B` | 0 / Passed | 13850 | `5ebe01c96296aa8a217c70b408289ddd2f67d5cb1c35146950f5f8e814d6353a` |

The four suites total **259 methods**. Every source inventory matches the corresponding verbose unittest method lines and recorded method list; each suite has one matching `Ran` footer, one successful `OK` and exit 0. Each individual log occurs exactly once in the combined transcript. `HOST_TESTS.log` is **65,850 bytes**, SHA-256 **`fd1048dc1236803779413d94945ec8298ffc5e01ae87680a58e8c620d3e28d0a`**. The earlier host run before final M71 receipt framing is retained as superseded evidence and is excluded from these final totals. [Primary evidence][EVIDENCE] · [Host transcript][HOST]

### 4.2 Required exact-source CI

| Required workflow | Run / attempt | Job | Returned successful steps | Methods / suites | Recorded result |
| --- | --- | --- | ---: | --- | --- |
| `.github/workflows/r03-b2-d5b-successor-source-host.yml` | [46639613341](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613341) / 1 | [142615018494](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613341/job/142615018494) | 11 | 165 / 3 | completed / success |
| `.github/workflows/r03-b2-d5b-local-admission-source-host.yml` | [46639613362](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613362) / 1 | [142615017943](https://github.com/night-outlook/hybridclr_demo/actions/runs/46639613362/job/142615017943) | 24 | 315 / 11 | completed / success |

Both verified head SHAs equal T. Step counts count returned step objects, not the largest step number. Successor CI uses Python `3.11.18` and runs 39 V1 semantic + 51 S1 V2 semantic + 75 corrected S2 methods. All 75 S2 methods, including M71–M75, appear in the actual method lines and pass in both final host and CI records. The 11 retained suites reconcile as follows. [Primary evidence][EVIDENCE] · [Successor transcript][CI_SUCCESSOR] · [Retained transcript][CI_RETAINED]

| Retained CI suite | Methods |
| --- | ---: |
| `test_d5b_local_admission.py` | 94 |
| `test_d5b_activation_publication.py` | 22 |
| `test_d5b_runner_closure.py` | 25 |
| `test_d5b_runner_imports.py` | 20 |
| `test_d5b_runner_configuration.py` | 18 |
| `test_d5b_five_identity.py` | 31 |
| `test_d5b_identity_configuration.py` | 23 |
| `test_d5b_post_configuration_identity.py` | 40 |
| `test_d5b_plan_authority_contract.py` | 39 |
| `integration_d5b_identity_configuration.py` | 1 |
| `integration_d5b_post_configuration_identity.py` | 2 |

The CI method accounting is **165 + 315 = 480 executions**. The intersection consists only of the 39 identical file-qualified methods in `test_d5b_plan_authority_contract.py`; the union is **480 − 39 = 441 distinct methods**. This is fresh evidence for corrected T. Historical passes, host executions and fault subcases are not added to that union. Every suite inventory matches its frozen AST and raw method lines, its footer count and one `OK`; no failure/error footer is present. [Primary evidence][EVIDENCE]

| Raw CI transcript | Bytes | SHA-256 |
| --- | ---: | --- |
| `CI_SUCCESSOR.log` | 91326 | `1de1c6f52d775f4561cbe15f38e2f974b04676b62515081a37ec5ed3484c556d` |
| `CI_RETAINED.log` | 208841 | `283c654d0b9d6a1773c6ccf57dba0baacc4b70a3608b34cf4dc9083099e9d399` |

## 5. Focused correction mapping and preserved matrix

The [original 63-row verification matrix][MATRIX] remains byte-exact to the preserved baseline, with all 63 unique IDs and original status labels. The [prior S2 mapping][PRIOR_MAPPING] retains its 44 S2 portions, original M01–M70 ownership, retained-R5 scenario mapping and later-stage exclusions. Those historical tables and passes are not copied or relabeled here. The original independent review limits their behavioral adequacy for S2-R01 without changing which historical methods actually passed. [Preserved ReturnRequired finding][RETURN]

The following five additions belong to both **SC-07 — explicit completion projection** and **RA-03 — outcome projection preserves state distinctions**. They add coverage within two already-mapped portions; the mapped-portion count stays 44. Their exact literal mappings and named methods are in the [frozen corrected test file][TESTS]. The final host and successor-CI records include each method exactly once. [Primary evidence][EVIDENCE]

| Alias / exact method in `D5BLocalV2SourceOnly` | Focused assertion and controls | Matrix IDs | Final host / CI |
| --- | --- | --- | --- |
| M71 — `test_71_s2_r01_exact_no_output_and_observed_normal_return_reject_without_physical_root` | Exact review pair and adjacent terminal-zero/missing-return variant use genuine bound consumption and `project_completion(None, ...)`; both require the specific compatibility rejection. The emitted receipt records exact inputs, bindings, messages and the no-output check. | SC-07, RA-03 | Passed / Passed |
| M72 — `test_72_s2_r01_normal_return_rejects_adjacent_known_incompatible_writer_facts` | Nine internally admissible writer records pass writer-only controls, then reject when joined to normal-return or terminal-zero evidence: preexisting/no-output, collision, owned and unobserved-creation precommit states, failed cleanup, recorded cleanup error, cleanup not needed, path-identity fault, and known missing normal return. | SC-07, RA-03 | Passed / Passed |
| M73 — `test_73_s2_r01_genuine_success_requires_all_writer_and_physical_observations` | Actual writer/command/physical success completes only with all required observations. Removing physical inspection or either separate writer-return observation preserves the original remaining facts and leaves command completion unknown. Physical products are unchanged. | SC-07, RA-03 | Passed / Passed |
| M74 — `test_74_s2_r01_actual_no_output_denial_without_normal_return_stays_valid` | Actual closed production denial, without the approval fixture, remains a valid no-output result with writer success false or missing and no normal-return claim. It retains count zero, false command completion and closed authority. | SC-07, RA-03 | Passed / Passed |
| M75 — `test_75_s2_r01_compatible_unknowns_with_observed_normal_return_are_not_promoted` | Five compatible partial records cover wholly missing writer facts, unknown invocation outcome, unknown mkdir outcome, creation-only evidence, and unknown final-unlink outcome. Both command return-observation variants and actual physical inspection present/absent preserve the input facts, unknown completion and required reconciliation. | SC-07, RA-03 | Passed / Passed |

Existing M61 remains source-exact and passed again. It exercises a real completed writer followed by a response-flush failure: normal writer return can coexist with a nonzero command and failed delivery, while publication remains visible and completion remains unresolved. The new compatibility guard does not reject that valid distinction. All original 70 methods were rerun in the final 75-method suite; passing the correction does not promote any mixed-stage matrix row beyond its bounded S2 portion. [Corrected tests][TESTS] · [Host transcript][HOST] · [Successor transcript][CI_SUCCESSOR]

## 6. Genuine fixture receipts and reconciliation limits

The compiler, original-byte consumer, writer, physical inspector and completion projection remain genuine subject code. Positive writer fixtures use private test-owned module copies and disposable roots, with explicit `PrivateCopyApprovalFacts` and `SyntheticHostAndSourceObservations` boundaries. Precisely named fault fixtures retain actual preceding effects. Negative observation dictionaries are inputs to the real projection; no successful compiler, consumer, product, inspector, projection or CLI-response dictionary replaces the subject. M71 invokes no writer and records no fixture doubles. M74 exercises the actual closed production boundary. [Corrected tests][TESTS] · [Primary evidence][EVIDENCE]

| Raw receipt | Verified content | Host/CI comparison |
| --- | --- | --- |
| `R03D5BS2SyntheticWriterFixtureEvidenceV2` / M44 | Three attempted/completed compiler calls and three attempted/completed consumer calls in nested order; six ordered exclusive writes; real staging-to-final rename; five final files; four actual-byte manifest joins; genuine fresh structural inspection and closed authority. | Invariant fields agree. Disposable paths and path-dependent product hashes differ; each receipt's ledger independently matches its own inspector observations. |
| `R03D5BS2SyntheticUncertainFixtureEvidenceV2` / M60 | After-effect final-unlink fault; observed exit 2; owned created output and valid physical structure; publication unknown; `commandCompleted=false`; reconciliation required; retry and execution authority false. | Exact JSON object equality. |
| `R03D5BS2R01CompatibilityRegressionEvidenceV1` / M71 | Exact original pair, corrected contract binding, two observed compatibility rejections and `rootNotCreated=true`. | Exact JSON object equality; exact original input also agrees with the separate Primary baseline reproduction. |

The unchanged M44 print remains buffered. In both final merged transcripts its JSON starts after the **M71 unittest progress prefix**, while its own `testMethod` correctly identifies M44. Receipt reconciliation extracts the exact JSON substring, excluding only the surrounding log timestamp/progress text and optional `ok` suffix; it does not rewrite JSON content or attribute a receipt to the adjacent progress prefix. M71's new print supplies a leading newline and flushes, so its final receipt is separately framed. Raw logs and hashes remain unchanged. [Host transcript][HOST] · [Successor transcript][CI_SUCCESSOR] · [Primary evidence][EVIDENCE]

All three S2 receipts bind legacy plan `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9`, adapter `109b79368e6a4924e1f2c4bd70e8e35112c0b2eb`, compiler `8d19e67aaff8896cd98af4e5102fc2c265b83fd0` and corrected consumer source file `23735cb001113907a79b6a04804fd2c88fad2ee1`. The normalized-policy SHA-256 is `333d51e4b4a964b0ec4e007df834d06141323e11664149f2996554f39b09cb6d`; the operation-specification SHA-256 is `af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be`; canonicalization is `JSON_SortKeys_Compact_EnsureASCII_NoNewline`. `consumerExecutedCodeIdentityAuthenticated` remains false. A current source-file identity is not a completed S3 executable-closure qualification. [Primary evidence][EVIDENCE]

The retained three AP6/AP7 integrations passed in CI and were **NotRun on this host**. Their exact raw JSON receipts use the old consumers `d5b_local_admission.read_plan` and `d5b_rr5_source_preflight.checked_profile`, actual pinned sibling source and private file-ref transport. AP6 records ten file-ref calls; stable AP7 records twenty calls and six completed comparisons; persistent-mutation AP7 retains ten earlier calls and completed consumers before its post-identity rejection, with zero completed post comparisons. The mutation fixture's `privateAP5FileTransportOnly=false` remains false because it also uses the private AP4 mutation boundary; its ten earlier calls still record `actualTransport=file`. All three retain `productionHttpsExercised=false`. These retained passes supply no successor configuration/identity-consumption, production HTTPS or Local qualification. [Primary evidence][EVIDENCE] · [Retained transcript][CI_RETAINED]

## 7. Remaining gates and stopping point

| Boundary | Status after this correction evidence |
| --- | --- |
| Original independent S2 review | Preserved `ReturnRequired — S2-R01` at P |
| Independent rereview of corrected T | **Pending**; requested verdict is `PassSuccessorS2WriterSourceOnly` or `ReturnRequired` |
| Original matrix and S2 mapping | 63 original rows preserved; 44 S2 portions retained; five new methods map only to SC-07/RA-03 |
| Production approval literals | All three remain null: V2 and V1 `APPROVED_EXECUTION_ENVELOPE_BLOB`, and custody `APPROVED_LOCAL_HANDOFF_BLOB` |
| WEB_TO_LOCAL / Local execution | `CLOSED_NO_LOCAL_EXECUTION`; D5BLocalExecution and D5LocalValidation `NotAuthorized` |
| S3 publication/closure/import qualification | NotStarted; dynamic compiler/writer recapture and private initialization remain future obligations |
| S4 composition, unchanged-AP5 compatibility and final descriptors | NotRun; retained AP6/AP7 executions do not discharge successor obligations |
| P-N01 | Remains S4: malformed/non-finite material anywhere in complete original C/I, including unshared closure subtrees, must reject before either observer |
| Production E/Q, revocation, namespace and physical custody | Unestablished |
| Current Mac/toolchain/live-ref qualification | Unverified by these Linux source/fixture runs |
| Current D5 native, Unity and Player | NotRun; all 18 real D5 Player cells NoCoverage; zero passed |
| R03Accepted / H2Passed / ReadyForHumanReviewGate | false / false / false |

Stop for independent S2 source rereview after evidence publication and exact remote readback. This correction and its successful host/CI records do not authorize Local preview/admission/writer work, S3, or any stronger execution or acceptance claim. [Frozen correction design][DESIGN] · [Independent rereview request](INDEPENDENT_REVIEW_REQUEST.md)

[EVIDENCE]: PRIMARY_EVIDENCE.json
[HOST]: HOST_TESTS.log
[CI_SUCCESSOR]: CI_SUCCESSOR.log
[CI_RETAINED]: CI_RETAINED.log
[TCOMMIT]: https://github.com/night-outlook/hybridclr_demo/commit/03e43cd6c5f276332fa7a4208c001f8a012770ed
[DESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/DESIGN.md
[WRITER]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py
[TESTS]: https://github.com/night-outlook/hybridclr_demo/blob/03e43cd6c5f276332fa7a4208c001f8a012770ed/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py
[RETURN]: https://github.com/night-outlook/hybridclr_demo/blob/459dd41049ddf94f317774cf7a40b0eb6eeda965/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/INDEPENDENT_REVIEW.md
[MATRIX]: ../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md
[PRIOR_MAPPING]: ../D5B_SUCCESSOR_S2_WRITER_2026-12-01/VERIFICATION_STATUS.md
