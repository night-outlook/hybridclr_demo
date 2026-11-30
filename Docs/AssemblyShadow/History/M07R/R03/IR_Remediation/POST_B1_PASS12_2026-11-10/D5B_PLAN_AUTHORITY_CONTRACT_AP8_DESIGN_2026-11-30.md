# D5-B AP8 — explicit plan authority semantic contract

Date: 2026-11-30 (America/Los_Angeles)  
Role: Primary Implementation Owner  
State: Source-only proposal; independent AP8 source review pending

## 1. Purpose and accepted baseline

The retained R5 plan mixes future target/custody requirements, unperformed evidence and explicitly closed authority. AP1 design §4.3 requires separately reviewed semantics for any new plan or adapter. An envelope literal cannot silently turn the closed legacy plan into execution authority.

AP8 adds a proposed adapter and a pure byte-level semantic compiler. It losslessly partitions the legacy plan and checks the adapter against independently coded rules. Two additional APIs check hypothetical operation intent and hypothetical completion claims. Actual adapter consumption and the complete authority decision remain unfinished; there is no AP8 runtime integration claim.

Starting feature HEAD: `f96282ccbcffc023b213997709ea42a7237b15c5`; tree `738f7c6a6d9ef6125ea4c240b98aac184ba16772`; branch `codex/assembly-shadow-r01b-h1`. The independent publication accepts AP7 as `PassPostConfigurationIdentityObservationSourceOnly`, with no material in-scope blocker or required Primary correction. AP7 tested source is `a91b31dc9dad371eb868873cad11e43ae24ce628`, Primary evidence child `5f1565a4c5f63c39dd1db15ed2a7904428467d81`.

All 23 accepted Python/configuration/test files and three retained AP6/AP6 R2/AP7 designs remain byte-identical. The machine evidence records their full inventory. Particularly, R5 writer `99746fe64976da313cbd0e1625f0fcc5a67bca62`, legacy plan `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9`, corrected AP6 `6965ba4a09c13a87efcaba7268e6bc636db2fca4`, and AP7 `a075b2f43b8d49ef81c168a86791c9c7043416cb` remain unchanged. All approved-envelope constants remain null.

The original AP6 ReturnRequired and D5B-AP6-IR-01 finding remain historical facts. AP6 R2 remains ClosedInCorrectedSource at `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3`, independently accepted in `d0bbfcb5b8cd09fc3721e836d2b7cd423484f4e3`. AP8 does not replace either decision.

## 2. Files and API

The three new source/data/test files are under `Tools/AssemblyShadow/R03IR/D5Local`:

- `d5b_plan_authority_contract.py`
- `d5b_plan_authority_adapter_v1.json`
- `test_d5b_plan_authority_contract.py`

This design and one mandatory workflow step complete the five-path source delta. No accepted caller imports the new module or consumes the adapter.

```python
compile_plan_contract(legacy_plan_raw, adapter_raw, expected_adapter_blob)
validate_operation_intent(legacy_plan_raw, adapter_raw, expected_adapter_blob,
                          intent_raw, expected_intent_blob)
validate_outcome_contract(legacy_plan_raw, adapter_raw, expected_adapter_blob,
                          outcome_raw, expected_outcome_blob)
```

Each API returns a frozen PlanAuthorityObservation containing canonical finite JSON bytes. Every report access returns a detached dictionary. Rejected carries detached rejection reports. These are trusted-process semantic observations, not unforgeable credentials; no downstream authority consumer is supplied.

Inputs must be original immutable bytes, at most 1 MiB each. The legacy blob is internally fixed. Adapter/claim pins are externally supplied exact lowercase 40-character Git SHA-1 identities. All supplied pins are checked before any JSON interpretation. A hash authenticates bytes, not policy: repinning a weakened adapter cannot make it valid. Equivalent formatting/key-order changes can conform with their new external pin; claims must bind that exact adapter blob.

The parser requires strict UTF-8 and a top-level object. It rejects duplicate keys at every depth, named non-finite constants, exponent conversion overflow, unpaired surrogates and unsupported structures. Recursive comparison requires exact key sets, types, values and ordered list membership; Boolean/integer aliases fail. An input is marked parsed only after its finite walk completes. All parsing finishes before semantic checks begin.

## 3. Lossless partition

| Normalized field | Exact source and meaning |
|---|---|
| legacyIdentity | Legacy schemaVersion, kind and branch. |
| sourceConstraintTemplate | Complete sourceAuthority, including unresolved demo placeholder. |
| targetRequirements | Complete target except actualUnityVersionObserved. Settings grant no invocation permission. |
| custodyRequirements | Complete custody requirements. |
| baselineEvidence | actualUnityVersionObserved plus complete producerScope, still unperformed/historical. |
| baselineAuthority | Complete legacy authorization and mode, without overlays. |
| conditionalOperation | Exact proposed operation constraints. |
| futureAuthorityRequirements | Exact unresolved obligations and required bindings. |
| proposedCompletionConstraints | Hypothetical postconditions, separate from outer current facts. |

The compiler reconstructs all nine legacy fields from the partition and compares the result with exact types. The fixed byte pin authenticates all values; identity, closed authorization and mode are additionally checked explicitly. The demo placeholder LATEST_PUSHED_HEAD_IN_SEPARATELY_APPROVED_ENVELOPE stays a template. It is never resolved to an execution tuple or fresh observation.

## 4. Conditional operation and claims

The distinct adapter kind is R03D5BPlanAuthorityContractProposalV1. Its only conditional operation is OneUseDryAdmissionReceiptOnly: read-only source/host inspection and at most one separately approved dry receipt output at an absent external canonical one-use root. Existing/uncertain output requires rejection and independent reconciliation; automatic retry is forbidden.

Proposed allowed product filenames are INCOMPLETE.json, ADMISSION.json, CELLS.json, POSTFLIGHT.json, MANIFEST.json, LOCAL_BATCH_STAGING.json and LOCAL_BATCH_RESULT.json. This is a proposed constraint, not a verified exhaustive inventory of current writer failure paths; future consumer integration must resolve compatibility explicitly. Source/historical mutation, Unity invocation, native build/link, Player launch and evidence promotion are forbidden. AP8 neither inspects an output path nor enforces future writes: it does not run admission or create output.

R03D5BDryAdmissionIntentProposalV1 binds the adapter, exactly one dry operation, fixed output policy/effects and closed current authorization. It contains no concrete output path, source tuple, runner, envelope or Q and cannot serve as the accepted R5 request.

R03D5BProposedDryAdmissionOutcomeV1 binds the adapter and describes DryAdmissionRecorded_NoUnityOrPlayer. Proposed postconditions are one dry output, runtimeEvidence=false, native/Unity NotRun, zero passed Player cells and exactly 18 ordered distinct D5-C01 through D5-C18 cells with NoCoverage/NotRun. D5 validation remains unauthorized and R03/H2/Human Review Gate false. Nested WEB_TO_LOCAL=CLOSED_AFTER_SINGLE_DRY_ADMISSION is hypothetical. The outer report remains CLOSED_NO_LOCAL_EXECUTION and outcomeActuallyObserved=false.

Extra fields, approval claims, executable selectors, omitted obligations, broadened effects, wrong cell order/counts/IDs and type aliases reject after repinning.

## 5. Future authority remains unresolved

The contract requires an AllRequired conjunction of reviewed successor publication, exact frozen four-source tuple/distinct runner, reviewed adapter executable/import/configuration closure, actual adapter-consumer integration qualification, fresh physical/live-ref qualification, controlled evidence namespace/independent physical custody, externally pinned Q for the exact tuple, committed independent executable review, explicit user approval for the exact tuple/operation, and revocation/drift rechecks at use.

Bindings must cover source and runner commits/refs, envelope/legacy/adapter blobs, closure, operation/output, user/review evidence and external Q commit/ref. Plan/adapter validity, hypothetical conformance, an envelope hash match, approval strings, source-only observations and historical B1 evidence are explicit non-substitutes. The compiler accepts no evidence purporting to satisfy these future obligations.

AP1 permits only writer literal substitution and added proposal envelope in H to A; it pins the R5 writer. A new adapter inherited from H could fit that delta while remaining unconsumed. AP2 fixes six catalog files including the legacy plan, and AP4 invokes precisely two retained configuration consumers. AP8 does not extend those catalogs, alter pins, replace consumers or suppress checks.

Actual use needs a separately reviewed successor publication/closure/consumer design, then frozen H-prime, E(H-prime), A-prime, later closure and external Q in dependency order. E cannot self-reference A or Q. Any record binding A follows A; neither H nor A advances merely to publish Q. AP8 does not complete that future sequence.

## 6. Truthful reports and process boundary

Success results are PlanAuthorityContractValidated_NoExecutionAuthority, OperationIntentConformsToPlan_NoExecutionAuthority and ProposedOutcomeConformsToPlan_NoExecutionAuthority. Rejection is PlanAuthorityContractRejected_NoExecutionAuthority.

Progress records verified pins, fully parsed inputs and completed semantics in order: legacyPlanIdentity, adapterContract, legacyPartition, optional operationIntent/proposedOutcome. A later semantic claim rejection retains completed compilation with its claim flag false. Malformed JSON rejects before semantics. Only validated claims are retained in proposedIntent/proposedOutcome.

All outcomes hardcode current authority: envelope null; executable review pending; explicit user Local approval, D5-B execution and D5 validation unauthorized; WEB_TO_LOCAL closed; R03Accepted/H2Passed/ReadyForHumanReviewGate false; native/Player permissions false. Q is unvalidated; no receipt/request is created; no accepted adapter consumer exists; runtime NotRun and all18 Player cells NoCoverage.

Core operations are standard-library bytes/data only: no filesystem, Git, network, host tool, helper/candidate initialization or accepted observer/consumer/writer call. Trusted Python -I -S -B is required; it is not a sandbox or interpreter/standard-library attestation. The pure core has no POSIX gate. CLI reading requires POSIX and checks explicit absolute canonical-parent inputs with no-follow descriptors, single-link non-executable regular-file bounds and before/after identity. That establishes no continuous custody, simultaneous filesystem state, current Mac qualification or owned evidence-output inode.

CLI options are --legacy-plan, --adapter, --expected-adapter-blob and mutually exclusive --intent/--outcome with their matching pin. No execute/approve/mode option exists. It prints a report and returns 0 for semantic conformance or 2 for rejection/argument error. It writes no file.

## 7. Verification and next checkpoint

The new unit suite calls actual AP8 APIs without observation doubles. It covers valid compiler/claim forms, repinned semantic changes, partition reconstruction, strict JSON/types, ordered obligations/cells, adapter binding, immutable inputs, detached reports, truthful progress and CLI input/argument closure. Actual named-method counts are recorded after execution.

The host run retains eight unit suites plus AP8 and explicitly marks both integration suites NotRun. Published-source CI also retains the AP6 one-method and AP7 two-method real-helper integrations using separately pinned siblings. Their private file-transport and AP7 test-only post-consumer mutation scope remains unchanged. Those integrations validate retained behavior; they do not consume the adapter. All16 prior configured workflow steps remain exact; one unconditional AP8 suite is added. Every Bash block is parsed; required suites may not be skipped or optional. Evidence records exact source blobs, commands, method inventory and raw logs.

Internal peer review is implementation support, not independent AP8 acceptance. The next checkpoint is independent source review of the exact source commit and documentation-only evidence child. No Local execution is authorized. Material findings return to Primary with their exact source/evidence; retain historical findings.

Rollback is a later bounded removal of the three added source/data/test files, this design and the added workflow step, with a documentation record; never rewrite AP6/AP7 historical decisions. No runtime switch or activated alternate candidate is needed.

Recorded Mac locations remain /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/{hybridclr_demo,hybridclr,hybridclr_unity,il2cpp_plus}; physically unverified here. Q, independent executable admission, current Mac qualification, actual successor adapter integration, explicit user Local approval and the Human Review Gate remain open requirements.
