# D5-B successor S2 — Primary implementation and review packet

Date: 2026-12-01 (America/Los_Angeles)  
Owner: Primary Implementation  
Implementation scope: closed V2 consumer, writer, entry, physical inspector and completion projection  
Independent S2 disposition: **Pending**  
Requested verdict: **PassSuccessorS2WriterSourceOnly** or **ReturnRequired**  
Execution gate: **CLOSED_NO_LOCAL_EXECUTION**

## 1. Outcome and exact subject

S2 implements genuine consumption of the pinned S1 compiler's normalized policy, revalidation of original immutable inputs before output preparation, explicit V2 products, and separate physical and command observations. Synthetic fixtures exercise the real compiler, consumer, writer and inspector. Production execute and preview remain closed before request reads or admission. The separately published S1 acceptance remains unchanged; this packet requests a new independent source review and records no S2 acceptance of its own. [Frozen design][DESIGN] · [Review request](INDEPENDENT_REVIEW_REQUEST.md)

| Identity | Exact value |
|---|---|
| Repository | `night-outlook/hybridclr_demo` |
| Branch | `codex/assembly-shadow-r01b-h1` |
| Tested/published S2 source T | `543668f3ec97c11b29268b7d590ccc98a86abcca` |
| T tree | `2161134bc27496a1986b0e761d64c1c9b3e974c0` |
| T's sole parent | `65b71bf557158a57f61ccd527f02e509d8166831` |
| Independent S1 review at that parent | `PassSuccessorS1ContractSourceOnly`; review tree `903c3f62339981d9fe778958853ded6f11d81596` |
| Accepted S1 tested source | `95bfc35af48637d305fe891824efcc2b23b201dd`, tree `52a13ec63b5268d292c36bce8bd875d0de151645` |
| S1 Primary evidence child | `65c85ed2e77f133627737ac5f62c76f496461530` |

Connector publication/readback records establish T, its tree, its sole parent, and the five-path delta below. The source and evidence publication have different roles. This packet is prepared for a **direct documentation-only child of T**, designated M by relationship; M's actual commit/tree must be obtained from publication Git metadata and the final remote handoff. These documents contain no invented evidence-child SHA or self-commit pin. M must retain T's source, tests, workflows, configuration and approval bytes unchanged. [T commit][TCOMMIT] · [Accepted S1 review][S1REVIEW] · [Primary evidence](PRIMARY_EVIDENCE.json)

## 2. Five-path source delta and preservation

These are the complete changed paths from T's sole parent to T; there are no other source-publication changes.

| Path | Change | Git blob at T |
|---|---|---|
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py` | Added | `bac577a870b46c10ba6f2186836f14c3fc860b2f` |
| `Tools/AssemblyShadow/R03IR/D5Local/run_d5_local_v2.py` | Added | `a84d459bd183fdd3b4100ed34103c23d5628cd13` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py` | Added | `1ceae84d7399d616f77b6f8dc26ca42bea10e23c` |
| `.github/workflows/r03-b2-d5b-successor-source-host.yml` | Modified | `85bf71fae9c31f3556e58ecf4fdc3e1683a7d2cd` |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/DESIGN.md` | Added | `59ba0dfee792f132b42808794d62549271f90387` |

Fresh readback matches all five submitted source contents. The preservation record retains all **704 existing Tools blobs**, with three additions, and **120 of the 121 existing `.github` blobs**, with the successor workflow as the sole modification. The seven root entries outside Docs, Tools and `.github` are unchanged. The retained R5 writer/entry/plan, AP8 V1 compiler/adapter/tests, accepted S1 V2 compiler/adapter/tests, accepted qualification helpers and retained workflow retain their prior bytes and modes. The original preservation baseline remains `2c83dc916c5ef68a9f791b1fe612330a068f400f`. Historical AP6 ReturnRequired and its accepted R2 correction retain their original identities and scopes. [Frozen design, section 2][DESIGN] · [Primary evidence](PRIMARY_EVIDENCE.json)

Sibling source heads remain `c3c232023724cbad565b85e9b2c3beea8ce2789a` for hybridclr, `948c0e3b4f8891481301770115e8ba4945eea6de` for hybridclr_unity, and `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` for il2cpp_plus on the same branch. Recorded Mac paths remain physically Unverified. No production runner, envelope, closure, Q or live output location is selected by this packet.

## 3. Actual host and exact-source CI evidence

The final host collector records **254 actual named method executions**, all with exit code 0, against Connector-derived exact-blob snapshots matching T. The environment was Linux x86_64, Python 3.12.14; it was neither a Git checkout nor a Mac qualification. The collector ran from 2026-12-01T10:04:25.445699+00:00 through 2026-12-01T10:04:44.947886+00:00 and verified that the recorded source bytes were unchanged afterward. [Primary evidence](PRIMARY_EVIDENCE.json) · [Host transcript](HOST_TESTS.log)

| Executed suite | Actual methods | Recorded outcome |
|---|---:|---|
| `test_d5b_local_admission_v2.py` | 70 | Passed; exit 0 |
| `test_d5b_plan_authority_contract_v2.py` | 51 | Passed; exit 0 |
| `test_d5b_plan_authority_contract.py` | 39 | Passed; exit 0 |
| `test_d5b_local_admission.py` | 94 | Passed; exit 0 |
| **Host total** | **254** | **Four completed suites** |

The combined host transcript has 62,798 bytes and SHA-256 `ba96ac2d80892476aa9f75d938bf91ac025ed3fb1e722cf9e937e9d5aa5e4e05`. The machine evidence carries complete method identities, original commands, timestamps, individual raw-log hashes and source/data identities. Matrix rows, mutation/fault subcases, eighteen cells and historical method totals are not added to this count. The three retained AP6/AP7 integration methods were **not run on this host**; their current evidence comes from the separate exact-T CI run below. Successor configuration/identity integration remains NotRun.

Both required CI runs are now verified at exact head T, attempt 1, completed/success, with every returned job step successful. The counts below come from actual method inventories and raw logs. Step counts use returned step objects, not the largest step number. [Primary evidence](PRIMARY_EVIDENCE.json)

| Workflow evidence | Run / job | Actual methods | Suites | Returned successful steps |
|---|---|---:|---:|---:|
| Successor | [46623742682 / 142559925914][CIS] | 160 = 39 V1 + 51 S1 V2 + 70 S2 | 3 | 11 |
| Unchanged retained workflow | [46623742905 / 142559926739][CIR] | 315 | 11 | 24 |

The two CI workflows contain **475 method executions**, **436 distinct methods** and exactly **39 shared V1 methods**. The 254 host executions remain a separate evidence record. The current retained CI supplies all three retained AP6/AP7 integration method receipts; their old `read_plan` / `checked_profile` consumers do not qualify successor consumption or configuration/identity composition. Their private fixture transport does not qualify production HTTPS.

| Raw CI transcript | Bytes | SHA-256 |
|---|---:|---|
| [CI_SUCCESSOR.log](CI_SUCCESSOR.log) | 87,567 | `d0f2471ed247136665bd2ca98b490cdcd0fd616eda0b67df8c731de7e6b8950c` |
| [CI_RETAINED.log](CI_RETAINED.log) | 208,844 | `6e26d0e2eaa9b4fd91cf38f315122b12c27fdf986fc03ff6fee41c7e9837b20c` |

The final [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) records the verified exact-head metadata, returned steps, complete method inventories, raw-log identities, real success/uncertain S2 fixture observations and retained integration receipts. The independent reviewer must reconcile those records with the immutable source and raw transcripts. These are Primary-verified results awaiting independent S2 disposition; an older S1 run or workflow definition is not substituted for them.

## 4. Genuine and doubled fixture boundaries

The S2 fixtures use the actual pinned compiler source (`8d19e67aaff8896cd98af4e5102fc2c265b83fd0`), original legacy plan (`5c0ab7a6d788ebd5adf57f1fddc567ba700632e9`), original adapter and external adapter pin (`109b79368e6a4924e1f2c4bd70e8e35112c0b2eb`), `read_bound_plan`, writer, exclusive file I/O, ledger, staging/rename/unlink path, V2 inspector and command response handler. Positive output exists only in disposable test-owned directories. The untouched V1 inspector is also applied to actual V2 writer products and rejects them. [Frozen tests][TESTS] · [Frozen design, sections 3–7][DESIGN]

Host/source/approval observations are explicitly doubled in private test-owned module copies. Bounded faults interrupt the genuine filesystem or response path before/after its effect; forwarding instrumentation observes real compiler and writer calls. Genuine compiler/inspector results are deliberately altered at identified handoffs only for rejection tests. No fabricated successful semantic/compiler/physical result substitutes for the positive path. The evidence distinguishes actual five-file/four-ledger products from empty/partial/uncertain roots and distinguishes structure from writer return, command return and response delivery.

The source preserves R5's visible-publication order, optional diagnostics and no mutation after the final-unlink attempt. It claims no no-replace rename, cross-process lock or power-loss durability. Both retained production approval literals and the new writer's approval literal remain null; test doubles supply no user approval or Local permission.

## 5. Limits, later obligations and stop

Each S2 consumer call recaptures and authenticates the physical compiler file, executes those captured bytes in a private module, and records the consumer's current source-file hash with `consumerExecutedCodeIdentityAuthenticated=false`. Original contract data can remain captured without reopening changed data files, but this is **not** a once-captured executable graph. The parent/child projection join rejects differing recaptured bindings. S3/S4 must account for these recaptures and dynamic private initialization in the reviewed closure/import/configuration design; S2 does not promise operation after the compiler file disappears or drifts. [Frozen design, sections 3 and 7][DESIGN]

The accepted plan still assigns proposal publication/closure/imports to S3 and genuine configuration/identity composition, unchanged-AP5 compatibility, final descriptor regeneration and affected-stage reruns to S4. **P-N01 remains an S4 obligation:** malformed/non-finite values anywhere in complete original C/I, including unshared closure subtrees, must reject before either observer while preserving closed serializable output and truthful progress. S2 finite parsing, fixture passes and retained integration evidence do not discharge that composer obligation. [Accepted plan][PLAN] · [Accepted S1 review, Q10][S1REVIEW]

The requested next action is the bounded independent review described in [INDEPENDENT_REVIEW_REQUEST.md](INDEPENDENT_REVIEW_REQUEST.md). It is an inert source/AST/JSON/hash/log/Git review, with no repository execution, test run, CI dispatch/retry, Local action or S3 implementation. Stop after the independent disposition and its exact publication readback; later implementation requires the accepted stage gate and subsequent user continuation.

WEB_TO_LOCAL remains **CLOSED_NO_LOCAL_EXECUTION**. D5BLocalExecution and D5LocalValidation remain **NotAuthorized**. Production E/Q, approval/revocation and independent physical/namespace custody remain unestablished. Current D5 native/Unity/Player work remains NotRun; zero real D5 cells are passed and all eighteen remain NoCoverage. R03Accepted, H2Passed and ReadyForHumanReviewGate remain false. Trusted Python and standard-library behavior are assumptions; neither the isolated test process nor inert review is interpreter attestation or a sandbox.

[TCOMMIT]: https://github.com/night-outlook/hybridclr_demo/commit/543668f3ec97c11b29268b7d590ccc98a86abcca
[DESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/DESIGN.md
[TESTS]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py
[S1REVIEW]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S1_CONTRACT_2026-11-30/INDEPENDENT_REVIEW.md
[PLAN]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md
[CIS]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742682/job/142559925914
[CIR]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742905/job/142559926739
