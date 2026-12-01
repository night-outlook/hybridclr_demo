# D5-B successor S2 — bound consumer, closed writer and completion observations

Date: 2026-12-01 (America/Los_Angeles)  
Owner: Primary Implementation  
Scope: S2 source implementation; independent S2 source review required

## 1. Entry and boundaries

The published S1 independent verdict is **PassSuccessorS1ContractSourceOnly**, at review publication `65b71bf557158a57f61ccd527f02e509d8166831`, tree `903c3f62339981d9fe778958853ded6f11d81596`. It accepts tested S1 source `95bfc35af48637d305fe891824efcc2b23b201dd`, tree `52a13ec63b5268d292c36bce8bd875d0de151645`, with Primary evidence child `65c85ed2e77f133627737ac5f62c76f496461530`. The user's subsequent instruction to continue Primary Implementation opens S2 of the [accepted plan](../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md). It does not open S3, S4 or Local runtime execution.

The source publication containing this design is separate from its later evidence-only child. Resolve both exact identities from the subsequent Primary report and Git metadata; this design contains no self-commit or future-commit pin.

All four repositories use `codex/assembly-shadow-r01b-h1`. The demo entry source is the independent publication above. Unchanged siblings are hybridclr `c3c232023724cbad565b85e9b2c3beea8ce2789a`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de`, and il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. Recorded Mac directories remain physically Unverified.

## 2. Change and preservation boundary

S2 adds three files under Tools/AssemblyShadow/R03IR/D5Local:

- `d5b_local_admission_v2.py`: actual bound-plan consumer, closed writer, V2 product inspection and separate completion observations.
- `run_d5_local_v2.py`: separate closed entry.
- `test_d5b_local_admission_v2.py`: genuine compiler/writer/inspector fixtures and bounded faults.

Only the existing **successor** workflow, `.github/workflows/r03-b2-d5b-successor-source-host.yml`, changes. The retained workflow remains unchanged. This design is the remaining source-publication path.

All 704 existing Tools blobs retain their entry identities and modes. The 120 workflows other than the successor workflow retain their identities and modes. In particular, the R5 writer, old entry, legacy plan, AP8 V1 compiler/adapter/tests, S1 V2 compiler/adapter/tests, all accepted qualification helpers, and approval constants remain unchanged. The original preservation baseline remains `2c83dc916c5ef68a9f791b1fe612330a068f400f`. Historical acceptance and the original AP6 ReturnRequired / accepted R2 correction retain their exact scopes.

## 3. Original bytes and genuine consumption

The consumer accepts original immutable legacy-plan and adapter bytes plus the external adapter Git-blob identity. It invokes the real S1 compiler loaded from authenticated captured code bytes. The fixed compiler blob is `8d19e67aaff8896cd98af4e5102fc2c265b83fd0`; the fixed legacy blob is `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9`; the accepted adapter blob is `109b79368e6a4924e1f2c4bd70e8e35112c0b2eb`.

S1 retains responsibility for all-input-authentication-before-parsing, strict bounded finite JSON, exact complete schemas and types, lossless nine-field/77-leaf legacy preservation, independent adapter semantics and closed authority. S2 validates the complete relevant successful compiler observation and derives its operation from the actual normalized output. It does not run a compiler whose result is then discarded beside an unrelated operation dictionary.

Original input/code identities and semantic digests have different meanings. The policy digest uses S1's sorted-key, compact, ASCII-escaped JSON convention without a trailing newline. Neither a digest nor a detached report is an approval capability. Any self-source observation remains narrower than S3's future externally captured executable closure. Each S2 consumer call recaptures and authenticates the compiler file, executes those captured bytes, and reads the consumer file for a separately labeled source-file identity. S3/S4 must explicitly account for these recaptures and dynamic private initialization; S2 does not claim a once-captured executable graph or the ability to consume a bundle after its physical compiler file disappears or drifts.

The writer repeats real original-byte consumption before output preparation. A caller's previously successful report, mutable specification, supplied parsed approval, or remembered compiler result cannot skip that revalidation. Original bytes remain attached to the bound object; exposed reports/specifications are detached values.

## 4. Production remains closed

The new production approval constant is `APPROVED_EXECUTION_ENVELOPE_BLOB = None`. Existing production approval constants remain null. Execute mode denies before reading request/envelope paths or invoking admission. Preview is also unconditionally unavailable before request reads or admission; this makes the accepted plan's closed-entry boundary explicit while retaining the direct read-only semantic consumer API. Direct writer invocation encounters the closed approval boundary. There is no public approval setter, environment override, callback or operation dictionary that opens production execution.

S2 implements no production E/Q protocol. Proposal or approval-looking JSON cannot become an executable envelope merely by acquiring a matching blob hash. Positive tests operate only on private test-owned module copies and disposable filesystem roots, with explicitly doubled host/source/approval facts. The original-byte compiler, consumer, file writer and physical inspector remain actual code in those fixtures.

The real Mac/live-ref/toolchain/namespace qualification is not performed here. There are no native build, Unity invocation or Player launch paths in the new operation.

## 5. Lifecycle and publication ordering

| Set | Exact ordered members |
|---|---|
| Lifecycle names | INCOMPLETE.json, ADMISSION.json, CELLS.json, POSTFLIGHT.json, MANIFEST.json, LOCAL_BATCH_STAGING.json, LOCAL_BATCH_RESULT.json, FAILURE.json |
| Successful files | ADMISSION.json, CELLS.json, POSTFLIGHT.json, MANIFEST.json, LOCAL_BATCH_RESULT.json |
| Manifest members | ADMISSION.json, CELLS.json, POSTFLIGHT.json, LOCAL_BATCH_RESULT.json |

Names and roles derive from, or exactly match, the compiler-derived operation specification. No additional writer filename is permitted.

Retain the R5 algorithm's material ordering: prewrite observation; descriptor-bound parent; creation armed before mkdir; recorded creation before separate root open; initial INCOMPLETE marker; admission/cells/postflight; precommit byte ledger; anticipated final-receipt ledger entry; staged final bytes; parent close; ordinary rename; directory fsync while INCOMPLETE remains; final path check; final marker-unlink attempt; read-only final path check; root close.

Staging and final receipt use identical bytes. The anticipated final ledger row is an expected byte identity, not observation of a published final pathname. The manifest lists four distinct final members and excludes itself, markers and staging.

Publication is visible completion under separately qualified namespace custody. Ordinary rename does not provide a no-replace guarantee. The operation provides no cross-process namespace lock, power-loss durability guarantee, or directory fsync after the final marker removal.

After the final-unlink attempt, no receipt mutation, marker, repair, cleanup of products, reseal or retry is allowed. Read-only checks and descriptor closes may retain or add uncertainty. A final-unlink exception may follow an actual unlink; it cannot be reclassified as definite precommit failure.

## 6. Partial products and independent uncertainty

Creation, ownership, publication visibility, approved-path identity, cleanup completion, writer return and response delivery are independent observations.

A preexisting candidate is not owned. After creation is armed but before it is recorded, the candidate's creation and ownership remain uncertain; reopening a pathname cannot recover ownership. Recorded creation consumes the one-use name even when the root cannot be opened or the initial marker cannot be installed. Empty or partial created directories remain consumed.

FAILURE.json is optional and may itself be partial or unavailable. Diagnostics are attempted only before the final-unlink boundary and only through an already-owned descriptor. A missing diagnostic or empty/stale inventory does not prove an absent output or a successful outcome. No failure path adopts, overwrites or removes an unowned candidate.

Cleanup failures preserve earlier facts. Visible publication plus failed descriptor cleanup remains a visible publication with unresolved cleanup, not a report of absent output. Path relocation cannot become successful completion at the approved path.

## 7. Physical structure and command observations

The V2 inspector consumes actual captured product bytes through a bound directory descriptor. It verifies the exact five-file roster, complete V2 structures, four unique ledger entries, exact byte counts and SHA-256 values, admission/postflight/contract joins, eighteen ordered D5-C01 through D5-C18 NoCoverage/NotRun cells, and closed final semantics.

A marker, staging name, extra entry, symlink/nonregular entry, malformed file, conflicting binding or incorrect cell prevents structural acceptance. Marker presence vetoes success regardless of marker parseability. The unchanged V1 inspector must reject actual V2 products; semantic version rejection alone does not satisfy that check.

The structure observation is separate from a command outcome. Missing writer/invocation/return/delivery facts stay unknown; contradictory evidence rejects. A freshly sealed directory cannot establish successful command return, stdout flush, or permission. No post-unlink command-status file exists.

Response serialization/write/flush belongs outside the operation failure classifier. A stdout failure does not reset consumed or uncertain output to a no-output denial. One best-effort stderr diagnostic may preserve earlier facts; failure of both streams leaves an externally unresolved outcome. Retrying stdout or repairing immutable products is not permitted.

### 7.1 Selected interfaces and observation semantics

| Interface | Contract |
|---|---|
| `read_bound_plan(legacy_plan_raw=None, adapter_raw=None, *, expected_adapter_blob=None)` | Both explicit inputs must be supplied together as exact immutable bytes. Omitted inputs read the shipped pinned data. Returns an exact `BoundPlan` with original bytes and detached `report`, `operation_spec` and `bindings` properties. |
| `inspect(request, *, expect_output_present=False, bound_plan=None)` | Prospective read-only source/host/custody observation. Revalidates original contract bytes. Real Local use is not authorized by this source publication; positive writer tests explicitly double this boundary. |
| `seal_oneuse_dry_admission(approved_raw, admission, bound_plan=None)` | Encounters the production approval boundary first, then genuinely revalidates original bound inputs before output preparation. Private fixture copies double approval/host facts only. |
| `inspect_dry_receipt_structure(root, bound_plan=None)` | Genuinely revalidates the original contract, captures actual regular product bytes and validates complete V2 structure. Returns `R03D5BPhysicalStructureObservationV2`. |
| `project_completion(root, writer_observation=None, command_observation=None, bound_plan=None)` | Performs fresh physical inspection when a root is supplied; joins explicit writer/command observations and returns `R03D5BCompletionProjectionV2`. Supplied observations are consistency-checked facts, not independently authenticated external evidence or approval capabilities. |
| `approved_envelope(raw)` | Always rejects in this stage. A privately changed literal pin still cannot enable a proposal or approval-looking JSON schema. |
| `main(argv)` / new entry script | Production execute is denied by the null pin before reads. Preview is unconditionally unavailable before request reads or admission. No public override is exposed. |

The complete bound-consumer result has kind `R03D5BBoundPlanObservationV2`. Its completed call order is `read_bound_plan:attempted`, `compile_plan_contract:attempted`, `compile_plan_contract:completed`, `read_bound_plan:completed`. Child completion is recorded after full handoff validation. Rejection retains a detached bounded progress report; an invalid handoff never gains completed-consumer status.

Writer observations contain exactly: `schemaVersion`, `kind`, `candidate`, `outputCreated`, `creationOutcome`, `candidateOwnership`, `commitVisible`, `commitOutcome`, `finalUnlinkAttempted`, `outputPathIdentity`, `cleanupOutcome`, `cleanupErrors`, `writerReturnedSuccessfully`, and `retryAllowed`. Command observations contain exactly: `schemaVersion`, `kind`, `invocationObserved`, `writerInvocationObserved`, `writerReturnObserved`, `commandReturnObserved`, `noBuildOrLaunchObserved`, `exitCode`, and `responseDelivery`. Both use schema version 2 and distinct V2 kinds. Original Python observation types are validated before detachment; JSON serialization cannot normalize a tuple or dictionary subclass into an accepted schema.

For tri-state facts, null means missing observation, true/false means a recorded affirmative/negative fact. A recorded incompatible build/launch or contradictory writer/command fact rejects. Successful dry-command completion is true only when recorded writer creation, visible publication, path identity, cleanup and return join a fresh valid physical structure and separate invocation, successful terminal return, response write/flush and no-build/no-launch observations. A recorded nonzero terminal return gives false; missing evidence remains null. `completionEstablished` separately records whether the full completion qualification succeeded.

The physical inspector compares the **receipt-declared candidate** with the inspected path using `declaredCandidateMatchesInspectionPath`; it does not call that an independently approved path. A moved product may remain structurally valid while that comparison is false, and cannot establish successful completion at the declared candidate. Writer path observations remain separate.

### 7.2 Complete V2 product schemas

Every product has the common fields below. Exact key sets and scalar types are enforced for successful products, including their nested records. All JSON must meet the 1 MiB / 32-container / 4,096-node bounds, finite numeric/Unicode rules and duplicate-key rejection. Actual files must be stable, bounded, single-link regular files under the inspected descriptor; these point-in-time checks do not establish continuous custody.

| Common field | Required meaning/type |
|---|---|
| `schemaVersion` | Exact integer 2 |
| `kind` | The distinct kind assigned below |
| `candidate` | Recorded absolute one-use candidate string; joined across all products |
| `contractBindings` | Exact binding record defined below |
| `operation` | `OneUseDryAdmissionReceiptOnly`, derived from normalized policy |
| `runtimeEvidence` | false; dry evidence cannot promote runtime evidence |
| `D5LocalValidation` | `NotAuthorized` |
| `R03Accepted`, `H2Passed`, `ReadyForHumanReviewGate` | false |
| `executionAuthorityVerified`, `QValidated` | false |

The binding record contains exactly `legacyPlanGitBlob`, `adapterGitBlob`, `compilerGitBlob`, `consumerSourceFileGitBlob`, `consumerExecutedCodeIdentityAuthenticated`, `normalizedPolicySha256`, `operationSpecSha256`, and `digestCanonicalization`. Git identities are exact lower-case 40-character strings; semantic digests are exact 64-character SHA-256 strings. Values must match fresh original-byte consumption. Executed consumer identity remains unauthenticated (false), and canonicalization is `JSON_SortKeys_Compact_EnsureASCII_NoNewline`.

| Product | Kind | Fields in addition to common header |
|---|---|---|
| INCOMPLETE.json | `R03D5BUncommittedDryAdmissionV2` | `result=NotCommitted`; `retryAllowed=false` |
| ADMISSION.json | `R03D5BBoundAdmissionV2` | `result=ReadOnlyAdmissionBeforeAnyBuild`; `sourceAndHost`; original `approvalEnvelopeGitBlob` identity; `approvalEvidenceQualified=false` |
| CELLS.json | `R03D5BInitialNoCoverageCellsV2` | `cells`: exact eighteen ordered objects with only `id`, `result=NoCoverage`, `evidenceClass=NotRun`; fixed bounded-operation `reason` |
| POSTFLIGHT.json | `R03D5BBoundPostflightV2` | `result=ReadOnlyPostflightPassed_NotUnityValidation`; exact matching `sourceAndHost`; actual admission-byte `admissionSha256` |
| MANIFEST.json | `R03D5BDryAdmissionLedgerV2` | Four ordered `files` rows; `realPlayerEvidence=false`; `stagingIsExclusiveFinalIsOrdinaryRename=true`; `finalUnlinkIsLastMutation=true`; fixed `commitProtocol`; `publicationGuarantee=VisibleCompletionOnly`; `powerLossDurabilityGuaranteed=false` |
| LOCAL_BATCH_STAGING.json / LOCAL_BATCH_RESULT.json | `R03D5BDryAdmissionReceiptV2` | Identical final bytes, comprising the exact S1 completion constraints plus the additional final binding fields below |
| FAILURE.json | `R03D5BPartialOutputFailureV2` | `result=FailedAfterPartialOutput`; diagnostic `reason`; point-in-time `observedFiles`; `observedInventoryIsExhaustive=false`; `retryAllowed=false`. The file may be absent or incomplete and always vetoes success when present. |

Every manifest row has exactly `path`, `sha256`, and `bytes`, matched to actual captured bytes; the final-receipt row additionally has `expectedOnlyUntilAtomicCommit=true`. The four-member ordering is the normalized-policy ordering. The protocol string is `FsyncedIncompleteVeto_OrdinaryRename_FinalVisibleUnlink`.

The complete final receipt adds these S1 completion fields: `result`, `oneUseOutputCount`, `successfulFiles`, `manifestMembers`, `publication`, `physicalStructure`, `commandSuccess`, `nativeBuildAndLink`, `realUnityBuild`, `realPlayerCellsPassed`, `realPlayerCellsNoCoverage`, `WEB_TO_LOCAL`, and `cells`, with the already common closed runtime/validation/acceptance fields required to agree. Values are the unchanged S1 completion constraints: one conditional output, exact five/four rosters, visible-only publication, separate fresh inspection and command-observation requirements, zero passed/eighteen NoCoverage cells, build/Unity NotRun, and `CLOSED_AFTER_SINGLE_DRY_ADMISSION` as the conditional receipt's state. The current global source authority remains CLOSED_NO_LOCAL_EXECUTION.

Additional final fields are `sourcePins`, `unitySha256`, `historicalRootCount=6`, the actual `admissionSha256`, `cellsSha256`, and `postflightSha256`, `retryAllowed=false`, and `noInvocationScope=ThisBoundDryOperationOnly_NoClaimAboutUnrelatedProcesses`.

The exact `sourceAndHost` snapshot consists of `schemaVersion=2`, `kind=R03D5BRecordedSourceHostObservationV2`, `sourcePins`, `source`, `originalS`, `workspace`, `candidate`, `historicalRootCount`, `historicalRoots`, `custodyIdentity`, and `host`. It records stable observed fields rather than supplying missing values from requirements:

- `sourcePins` contains the four repository roles; fixed sibling identities must agree with the retained preflight. `source` contains only its fixed result and the same four `remoteHeads`.
- `historicalRoots` has exactly originalS, b1EvidenceBase, b1Oneuse12, b1NativeHostRaw, b1B2HostRaw, and b1Preflight. `originalS` contains exactly the matching recorded `path`.
- `custodyIdentity` contains `parent`, the six-role `history`, and four-role `sources`; every identity has exact nonnegative integer `device` and `inode`.
- `host` contains exactly `unityExecutable`, `unitySha256`, `platform`, `architecture`, `xcodeVersionOutput`, `macosSdkPath`, `macosClangPath`, and `xcodeLicenseChecked`. These are recorded source/host facts, not a new physical qualification.

Marker/diagnostic schemas define intended complete writes, but their partial bytes are never required to parse or validate before they veto success.

## 8. Verification and exit

All WL-01 through WL-20 are required, together with the S2 portions of SC-04 through SC-09, AC-01 through AC-06 / AC-08 through AC-10, and RA-03 through RA-10 / RA-12. The stage-specific status document preserves all 63 original matrix rows and distinguishes complete S2 fixture obligations from later configuration/closure/composition obligations. Retained R5 scenario families are audited explicitly; matrix rows and fault subcases are not counted as test methods.

Required evidence includes actual source method inventories, exact host and CI raw transcripts, explicit real fixture receipts, original input/compiler identities, preservation/delta proof and final remote readback. The new workflow runs the V1 semantic, S1 V2 semantic and S2 writer suites. The unchanged retained workflow supplies its own current-source evidence, including its three retained AP6/AP7 integrations; these use old consumers and do not qualify successor configuration/composition.

The separate evidence child requests an independent `PassSuccessorS2WriterSourceOnly` or `ReturnRequired` verdict. Stop after that handoff. S3 publication/closure/imports, S4 actual configuration/identity composition and P-N01, production E/Q, revocation and physical qualification remain unfinished.

WEB_TO_LOCAL remains CLOSED_NO_LOCAL_EXECUTION. D5BLocalExecution and D5LocalValidation remain NotAuthorized; real native/Unity/Player remain NotRun; all eighteen real D5 cells remain NoCoverage. R03Accepted, H2Passed and ReadyForHumanReviewGate remain false.
