# AP8 Primary implementation report — plan authority contract

Date: 2026-11-30 (America/Los_Angeles)  
Result: **ImplementedAndVerified_PendingIndependentReview**  
Next: independent AP8 source review; no Local execution

## Outcome

AP8 addresses AP1 design §4.3 with a separate semantic contract for the closed legacy plan. The compiler preserves every legacy field while separating requirements, unperformed/historical evidence and nontransferable closed authority. A distinct adapter defines one hypothetical dry-receipt operation and the unresolved future authority obligations. Two validators check proposed intent and proposed completion claims. They accept original bytes and exact pins, not caller reports, execution modes or approval objects.

The legacy plan's fixed internal blob authenticates its full retained meaning. External adapter/claim pins authenticate original bytes before any JSON parsing. Independently coded exact typed rules reject repinned policy changes; equivalent formatting can conform only with its corresponding external identity. Successful output contains detached canonical observations. Proposed outcome fields stay nested: current authority, actual execution and evidence coverage never derive from hypothetical completion.

No accepted runner, helper, configuration consumer or approval pin changes. The new adapter is not part of accepted AP2/AP3/AP4 closure and is not consumed by the runner. Future use requires a separately reviewed successor publication, actual consumer integration/closure, frozen identities, later externally pinned Q, fresh physical/live-ref qualification and explicit user approval. The proposed output-file roster is not an exhaustive compatibility proof for the old writer's failure paths. No actual output is created or real receipt validated.

## Published-source identity and transport

Tested source **`6ecef5766809a1b2aebf74314931b565919ebbcb`**, tree `40a75e3d6b10eb037b95941df50c6467a09b5ef0`, is the sole child of accepted AP7 publication `f96282ccbcffc023b213997709ea42a7237b15c5`. The source delta is exactly five paths. The documentation commit containing this packet must be the sole child of that tested source with exactly the eight paths listed in the machine evidence. Its own SHA is deliberately not embedded in its contents. The externally verified documentation-child SHA is the latest demo HEAD for handoff; `6ecef5766809a1b2aebf74314931b565919ebbcb` remains the tested source pin. The other three source heads do not change.

Branch for all four repositories: `codex/assembly-shadow-r01b-h1`. Connector identity, branch and pull/push permission checks passed. Same-conversation four-repository write smoke proof was reused, with fresh eight-GET ref/commit readback; no new sibling mutation is claimed. The retained smoke branch is `codex/assembly-shadow-smoke-20261125-primary-r5-a6fad0`; cleanup is unavailable through exposed Connector capabilities. Smoke proof is transport readiness only.

## Exact source delta

| Path | Git blob |
|---|---|
| `.github/workflows/r03-b2-d5b-local-admission-source-host.yml` | `db525cef4208f4d4fdd89c96720ff8a9cd49d5fc` |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_DESIGN_2026-11-30.md` | `0e1c267a4382c24c0d13d7676f4e05cfaadc4f2c` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_adapter_v1.json` | `82c1832dad544f33f7213ffef371e1b2999a5dcc` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract.py` | `26dc13684c3a2cb44a67f28b306ba56f9ef7361c` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract.py` | `1acdbac75f19969e1c112aefd5ee2d5263601d50` |

## Validation

The actual source-host run passed **312 named methods in nine suites**. Exact-source CI passed **315 methods in 11 suites**, one successful job with **24 successful returned steps**, run [46384499070](https://github.com/night-outlook/hybridclr_demo/actions/runs/46384499070), job `141731312728`, attempt `1`. Counts and complete method identities were derived from AST and checked against actual logs. Mutation subtests are not counted as separate methods.

| Suite | Named methods | Source host | Exact-source CI |
|---|---:|---|---|
| R5 | 94 | Pass | Pass |
| AP1R2 | 22 | Pass | Pass |
| AP2 | 25 | Pass | Pass |
| AP3 | 20 | Pass | Pass |
| AP4 | 18 | Pass | Pass |
| AP5 | 31 | Pass | Pass |
| AP6Unit | 23 | Pass | Pass |
| AP7Unit | 40 | Pass | Pass |
| AP8Unit | 39 | Pass | Pass |
| AP6Integration | 1 | NotRun on host; required in CI | Pass |
| AP7Integration | 2 | NotRun on host; required in CI | Pass |

The host explicitly records both retained integration suites as NotRun because their pinned sibling checkouts are unavailable. CI executes their three required methods with actual accepted helpers/consumers. AP6 records 10 fixture file-ref queries; AP7 unchanged records 20; AP7 persistent post-consumer plan mutation records 10 earlier queries and zero post-stage queries before rejection. These test-only transports/mutation retain their scope; no production HTTPS or real Mac qualification is claimed. None consumes the AP8 adapter.

The AP8 tests exercise actual byte APIs without core/helper doubles, repinned semantic weakening, exact types/keys, strict finite JSON, all-pin-before-parse order, lossless reconstruction, detached observations, current-versus-proposed outcome separation, exact adapter-byte binding, no-I/O core auditing and explicit no-follow CLI inputs. The focused 39-method run, including its raw stdout/stderr, is embedded in machine evidence. Its initial unittest fixture-helper name collision was corrected before the passing capture; no production change was required.

Static verification checks both new Python files, the adapter JSON, all 12 Bash blocks and 17 mandatory configured steps. Removing only the added AP8 step restores the accepted workflow blob exactly. All 23 accepted source/config/test files and three retained designs are unchanged before/after host verification and in source publication. The retained unapproved-admission check returns status 2 / NotAuthorized and creates no output. Both approved-envelope constants remain null.

Raw host log: `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_PRIMARY_HOST_2026-11-30.log`; 67202bytes; SHA-256 `add42eceb61b157ba0622228357cac688ab0e3e78bcf9132d27bdd88b459ace0`. Raw CI log: `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_CI_46384499070_JOB_141731312728.log`; 207851bytes; SHA-256 `fc12213ae2df0bd83b04b4a308706c63944133e554b9550adc4a101608cab023`. The CI leading UTF-8 BOM is preserved. Normalization is only a parsing view. Returned other-workflow states are recorded separately without claiming AP8 qualification.

## Preserved decisions and authority

Accepted AP7 remains PassPostConfigurationIdentityObservationSourceOnly. Earlier accepted R5/AP1 R2/AP2/AP3/AP4/AP5/AP6 R2 decisions remain unchanged. Original AP6 ReturnRequired at `c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb` and independent publication `bf1eb9b0384bc83f20adc31948765208fefab7b1` remain historical. D5B-AP6-IR-01 remains ClosedInCorrectedSource at `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3`, independently accepted in `d0bbfcb5b8cd09fc3721e836d2b7cd423484f4e3`.

Independent AP8 source review remains Pending. Internal peer review found no material blocker in source/design but executed no code or tests and did not review tests. Primary reviewed the implementation/tests and recorded execution separately. The peer assessment is not independent acceptance.

Current WEB_TO_LOCAL is CLOSED_NO_LOCAL_EXECUTION; D5BLocalExecution and D5LocalValidation are NotAuthorized. Q is not created/validated, approved envelope is null, explicit user Local approval is absent, and R03Accepted/H2Passed/ReadyForHumanReviewGate are false. Runtime/native/Unity work remains NotRun and all 18 D5 Player cells remain NoCoverage. Recorded Mac paths are physically Unverified. This source host is a Connector-derived snapshot, not a four-repository Mac checkout.

The pure core assumes trusted Python -I -S -B and standard-library integrity; it is not a Python sandbox. Its CLI POSIX no-follow input observations do not establish continuous custody, simultaneous source state, output-inode ownership or later reads. The legacy demo source placeholder remains unresolved. Actual adapter consumption, successor publication/closure, Q, controlled namespace qualification and user approval remain later work.

## Repository tuples and next work

The following commits are tested source pins; the demo documentation child is the latest handoff HEAD according to the publication rule above. All paths are recorded intended Mac locations, physically unverified here.

| Repository | Recorded absolute path | Tested source commit |
|---|---|---|
| `night-outlook/hybridclr_demo` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` | `6ecef5766809a1b2aebf74314931b565919ebbcb` |
| `night-outlook/hybridclr` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` |
| `night-outlook/hybridclr_unity` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` |
| `night-outlook/il2cpp_plus` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` |

1. `Docs/AssemblyShadow/README.md`, then `Docs/AssemblyShadow/Plan/CURRENT_STATUS.md`.
2. `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md`, `LOCAL_VALIDATION.md` and `RETURN_TO_WEB.md`; distinguish historical Native B1 oneuse-12 focused PASS from current AP8 qualification.
3. Accepted AP7 independent review/evidence identified by baseline `f96282ccbcffc023b213997709ea42a7237b15c5`; retain AP6 ReturnRequired and AP6 R2 closure history.
4. `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_DESIGN_2026-11-30.md` and the five exact source files below.
5. `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_PRIMARY_REPORT_2026-11-30.md`, `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_PRIMARY_EVIDENCE_2026-11-30.json`, both raw logs, and `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_INDEPENDENT_REVIEW_REQUEST_2026-11-30.md`.

Use inert source/AST/byte/hash/log inspection. Establish exact source `6ecef5766809a1b2aebf74314931b565919ebbcb` and tree `40a75e3d6b10eb037b95941df50c6467a09b5ef0`, source parent `f96282ccbcffc023b213997709ea42a7237b15c5`, and the packet commit's sole-parent/exact-eight-document delta. Resolve the latest demo handoff HEAD to that documentation child from Connector metadata; use the three listed unchanged sibling heads. Check every source blob, all 23 protected files, three retained designs and the unchanged Local-owned records.

Review the complete byte-pin and semantic order; strict finite duplicate-free JSON and exact nested types/keys; every field in lossless legacy reconstruction; unresolved source template; immutable closed current authority; independently coded adapter rules; intent/outcome adapter-byte binding; separation of proposed completion from current facts; truthful partial progress and detached reports; no candidate/helper/core I/O or executable capability; and CLI input/path/options boundaries.

Reconcile actual AST method names with the host and CI raw logs, all required suite footers, source/checkout identities, workflow step preservation and all three exact retained integration receipts. Verify that host integrations are NotRun and that CI's retained real helpers, private file transports and AP7 test-only post-consumer mutation do not become AP8 consumer qualification or real Mac/HTTPS evidence. Review the proposed writer compatibility and successor publication/closure/Q obligations as unresolved limits.

Requested verdict: `PassPlanAuthorityContractSourceOnly` or `ReturnRequired`, with material findings tied to exact paths and evidence. A source-only Pass must not grant execution, validate Q, set approval constants, certify physical custody or promote runtime coverage. Do not execute submitted/predecessor code, run Local/Unity/native/Player validation, create a runner/Q, or trigger additional CI during this independent review. If evidence is insufficient, return the precise missing fact for Primary correction.

Publish the independent review/evidence under this history directory and update canonical review state within the reviewing role's ownership. LOCAL_VALIDATION.md and RETURN_TO_WEB.md remain Local Validation-owned; Primary has not edited them. Record no physical validation unless actually performed under a separately authorized future handoff.


## Rollback and bounded fixes

There is one source-only candidate. No runtime-dependent candidate choice is required for this semantic contract. On material findings, return to Primary; do not modify accepted pins, catalog/import/consumer definitions, source tuples, Q, historical receipts or approval constants in Local. A bounded removal of the three AP8 files, this design and the added workflow step can be proposed in a later commit with a new documentation record; preserve historical AP6/AP7 decisions. Source corrections require a new exact source commit and corresponding required evidence. No in-place edits to frozen evidence are permitted.
