# I4 Primary internal source-review disposition

## Status and review boundary

This is a **Primary internal review**, not the independent acceptance gate, a physical qualification, a Local authorization, or a release decision. The review read source and test text, the retained design/matrix/contract, and existing owner-produced test logs. It did not run project code, import the reviewed modules, run tests, perform Mac probes, contact production ref endpoints, or modify implementation files.

No remaining material correctness issue was identified in the bounded source/document scope below after the five contract corrections and the orchestrator corrections in the addendum. The pure assessor now reports declared-binding consistency only. Host, identity, namespace, and receipt observations retain their separate limits. All production and execution authority remains closed.

Reviewed workspace: `i4_workspace/source/hybridclr_demo/Tools/AssemblyShadow/R03IR/D5Local/`. The following are Git blob identities calculated from the local files at review time, not a claim about a subsequently published commit:

| File | Reviewed Git blob |
| --- | --- |
| `d5b_qualification_evidence_v1.py` | `500e4fe2163bc5f19afaee551a67fdb1d0a7ce13` |
| `test_d5b_qualification_evidence_v1.py` | `73268a49013705c1ea1052756700b28255541a54` |
| `d5b_qualification_host_v1.py` | `95274c17648433f6705f77343cf40dcba5b17a49` |
| `test_d5b_qualification_host_v1.py` | `1e801cc5cd83a7944287b21c491541fb05dadcb6` |
| `d5b_qualification_observations_v1.py` | `032e7d99e1f976653141b9222829b7faa27c4dbd` |
| `test_d5b_qualification_observations_v1.py` | `14976bbcf3a2aa55eb30182ce0c32d28c11ca3ba` |

Normative references read: `reference/DESIGN.md`, particularly the original-byte, attribution, interval, custody, and five-ref requirements; `reference/VERIFICATION_MATRIX.md`, M05/M15/M17/M20 and the obligation-owner table; `qualification_scope_review.md`; and retained `d5b_executable_admission_contract.py`, particularly the ordered constants and authorization validation. The retained executable-contract blob previously inspected was `c73d140bd0299c0e1b8243374c14c053ee875327`.

## Five findings and their corrections

| Internal finding | Counterexample in the first draft | Correction inspected in the current source | Disposition |
| --- | --- | --- | --- |
| Opaque stage reports appeared to receive semantic credit | A caller could pin a `Collected` observation whose four `Observed` reports were empty dictionaries or contained contradictory host facts. The draft's `completePointObservationRecord` positive check still passed. | `_observation` checks declaration shape and status coherence only. `assess_evidence` removes that semantic-looking positive check, returns `ConsistentDeclaredBindings_Unqualified`, declares `DeclaredBindingsOnly_CollectorStagePayloadsOpaque`, sets `suppliedStagePayloadsValidated=false` and `suppliedObservationStageStatus='ClaimsOnly'`, and lists host, five-identity, helper-payload and referenced-original-content domains as unchecked. Incomplete declared collection cannot receive the positive result. The selected typed namespace sample comparison remains explicit. | Resolved by a deliberate scope reduction, not by validating opaque payloads. The contradictory-host-payload regression asserts that scope. Actual helper semantics belong to the collector/leaf implementation and its separate evidence. |
| Expected review provenance and custodian independence were incomplete | Request expectations had no review origin. A custodian could equal the decision principal while all draft comparisons agreed. | Expected-origin validation, now in `_basis`, requires `reviewOrigin`, rejects reviewer equal to decision principal, and rejects custodian equal to controller, decision, or review principal. `_claims_schema` adds exact `reviewEvidence`; assessment joins its origin, review blob, operation digest, and observation blob to expected values. | Corrected. Matching principal/channel/record strings remain unauthenticated declarations. Tests cover each origin component, independent principals, missing review origin, and review/operation/observation mismatches. |
| Byte JSON parsing accepted alternate encodings | `json.loads(raw_bytes)` could accept UTF-16, UTF-32, or a UTF-8 BOM even though the input contract called for bounded original UTF-8. | `_parse` first decodes bytes with strict UTF-8 and then parses the text. The exact external Git blob check still precedes all parsing. | Corrected for the reported alternate-encoding cases. A matching pin cannot make UTF-16, UTF-32, or a UTF-8 BOM acceptable. |
| Custody-loss state could not be represented directly | Namespace claims described mechanism, coverage and a future loss policy but had no held/lost/unknown state or observed-loss fact. A policy promising denial did not describe whether loss had already occurred. | Namespace control and each of the five ref-control rows require `intervalState` in `Held/Lost/Unknown` and `custodyLossObserved`. Each positive check requires `Held` and no observed loss, separately from interval coverage and the namespace loss behavior. | Corrected. The tests exercise lost, unknown, and observed-loss cases for the namespace and all five refs. The evaluator still cannot establish whether the supplied state is true. |
| Collection required future review/subject hashes, creating a circular packet dependency | The earlier full request carried final `reviewGitBlob` and `decisionSubjectSha256`; the observation bound that full request; the real review/subject was then supposed to bind the resulting observation. A genuine review could not be produced in the stated acyclic order. Arbitrary reference-only fixtures hid the circularity, and the first operator draft required the late references before collection. | `_request` now accepts exactly seven pre-review fields. `_basis` is a distinct, later `R03D5BQualificationAssessmentBasisV1` original containing exact prior request/observation pins and late expectations/reference lists. Claims bind that basis. `assess_evidence` authenticates four original pins before parsing any input. An added fixture constructs and archives request, observation, fixture review, fixture subject, basis and claims in that order. | Corrected in the pure topology. Collection no longer needs or permits final review/decision fields. Review/subject originals remain unauthenticated fixtures and are not semantically validated by the assessor. The CLI and procedure must preserve this same order. |

The old source blob observed during the initial review was `14c87a801f5e8986d2ff25a8c097f7543ac4329d`. **Its exact original bytes were not archived.** The review did not reconstruct or manufacture them, and there is no `internal_review_pre_fix_evidence.py` artifact. Consequently `evidence_contract_red.log` is an interim observed failure log, not a replayable original-code package or proof that a later reconstruction is that code.

The first RED log records 40 test methods, six failed subcases and one error across five regression methods. It predates later methods and the final correction set. Its assertion/error text can explain the first four findings, but it must not be presented as independently replayed red-source evidence. Final-source regressions and their exact source identities are the relevant reproducible material.

The fifth finding has a separate, preserved RED package: `pre_acyclic/d5b_qualification_evidence_v1.py` blob `386cb53e4ae6ceea94b7a8178b4bee9c06ccec6e`, paired with `pre_acyclic/test_d5b_qualification_evidence_v1.py` blob `a51a4d7dd91860edce6b8c77fcdf166ce7cdc4bb`. The reviewer independently hashed those archived local bytes and read `pre_acyclic/SOURCE_PINS.json`; the identities match. `evidence_contract_acyclic_red.log` records 45 methods, one failure and one error in the two ordering regressions, with 307 subtest rows. This is distinct from the unavailable exact source for the first four findings. The reviewer did not execute either archived RED package.

## Pure evidence contract: actual scope

`assess_evidence` accepts exactly four immutable byte originals with separately supplied expected Git blob strings: collection request, collector observation, later assessment basis, and claims. `_authenticate` checks the complete set's types, byte bounds and exact Git blob identities before `_parse` is called for any input. Hash equality establishes byte identity; the function neither authenticates who supplied a pin nor accepts a trust key, provider, callback, transport, preauthenticated actor, or execution authorization.

The seven-field collection request declares its schema/kind/scope, five ordered role/repository/ref/commit/tree/root rows, canonical locations, candidate basename and exact six-field target. It contains no final review, decision-subject or assessment-basis reference. The later basis binds the already collected request and observation, and declares expected decision/review/custody/clock origins, subject/review/operation references, the half-open validity interval, and the ten obligation/ten binding reference lists. Claims are compared to that basis and bind its original blob. The observed namespace projection carries parent and ordered ancestor path/device/inode identities, candidate basename and observed absence. None of these declarations alone establishes a real platform, a live ref, a held interval, or a real independent actor.

The permitted dependency order is collection request, observation, genuine review and subject, assessment basis, then claims/assessment. The original-hash regression archives six actual fixture byte strings in that order under `I4_ACYCLIC_ORIGINALS_V1`. It proves that constructing these hash references requires no future reference in collection; it does not authenticate the fixture review or decision or validate the contents of referenced originals for production.

The important boundaries are:

- A positive result means only `ConsistentDeclaredBindings_Unqualified`. All checks have supplied-original scope. Opaque host/AP5/helper reports are archived declarations in this assessor, including an `Observed` or `Collected` status.
- Decision subject, review and operation digests are compared as expected references. The assessor does not consume the referenced subject/review/operation originals. It therefore **does not semantically revalidate downstream review against a changed five-ref tuple, changed executable closure, changed envelope, or regenerated C/I**. If a caller coherently changes request, observation, basis and claims and supplies new outer pins, matching old subject/review digest strings do not prove that the referenced original covered the new inputs. `ReferencedOriginalContents` remains unchecked and `IndependentExecutableReview` remains unavailable.
- Obligation and binding values are exact keyed lists of references. Presence is `ReferencesOnly_Unverified`, never a parsed original or a satisfied production requirement. The internal `.inputProvided` checks establish nonempty reference lists only.
- Declared clock availability, monotonicity, issuance and `[notBeforeUnixMs, expiresUnixMs)` comparisons do not make time trusted. `trustedTimeAvailable` stays false even when every supplied comparison agrees.
- Refs permit declared exclusive control or an authoritative continuous record; endpoint-only or detection-only evidence is insufficient. Namespace control requires declared exclusion of both replacement windows. A record pin's presence never validates the mechanism, provider, record contents, interval, or administrative policy.
- All-positive claims leave `productionQualification=false`, `originAuthenticated=false`, actor/pin origins unauthenticated, physical and continuous qualification unavailable, all Local/execution gates closed, and all 18 real Player cells without coverage.

## Exact retained M15 roster

The new constants preserve the retained names and order. `requirement_inventory` supplies an owner, required-input description and verification stage for each obligation, but marks every production obligation unsatisfied and every referenced original unverified.

| # | Required obligation | Required binding |
| --- | --- | --- |
| 1 | `ReviewedSuccessorPublicationContract` | `fourSourceCommitsAndRefs` |
| 2 | `ExactFrozenFourSourceTupleAndDistinctRunner` | `runnerCommitAndRef` |
| 3 | `ReviewedAdapterExecutableImportConfigurationClosure` | `envelopeGitBlob` |
| 4 | `ActualAdapterConsumerIntegrationQualified` | `legacyPlanGitBlob` |
| 5 | `FreshPhysicalAndLiveRefQualification` | `adapterGitBlob` |
| 6 | `ControlledEvidenceNamespaceAndIndependentPhysicalCustody` | `executableImportConfigurationClosure` |
| 7 | `ExternallyPinnedQValidatedForExactTuple` | `operationAndOneUseOutput` |
| 8 | `CommittedIndependentExecutableAdmissionReview` | `userDecisionEvidence` |
| 9 | `ExplicitUserApprovalForExactTupleAndOperation` | `independentReviewEvidence` |
| 10 | `RevocationAndDriftRecheckedAtUse` | `externalQCommitAndRef` |

The two columns preserve separate ordered rosters; the row alignment is not a one-to-one semantic mapping.

The exact ordered non-substitutes are:

1. `LegacyPlanValidity`
2. `AdapterValidity`
3. `IntentConformance`
4. `ProposedOutcomeConformance`
5. `EnvelopeBlobMatch`
6. `ApprovalStrings`
7. `SourceOnlyObservations`
8. `HistoricalB1Evidence`

The all-required conjunction is preserved. None of these eight substitutes can satisfy a missing live requirement. The test compares all three lists to the retained adapter, and tests each missing/false/absent/mismatched obligation and binding entry.

## Counterexample coverage and remaining qualification duties

These are source-review observations and minimum review cases, not a statement that the reviewer executed them or that fixture success satisfies the matrix's physical obligations.

| Matrix area | Cases represented in the current pure tests/source | Duties still outside this assessor |
| --- | --- | --- |
| M05: decision, origin, review, time | Independently mutate subject, review, operation, principal, channel and record identity; distinguish reviewer/custodian/decision/controller; reject missing review provenance; check start equality, before-start, just-before-expiry and exact expiry; reject future issue, unavailable numeric time, regressing time, wrong machine/boot; no self-nominated key/provider slot. | Authenticate original decision/review origins through independently configured channels; validate actual subject/review contents and acyclic publication order; supply qualified current time and current authority state. |
| M15: all-required evidence | Check all four outer pins before parsing; exact schemas/types; malformed JSON, alternate encoding, duplicate/nonfinite values and bounds; ten obligations, ten bindings and eight non-substitutes; positive fixture and forged-positive authority cases stay closed; report views are detached. | Retrieve and validate each referenced original; independently qualify actual integration, physical inputs, origin, transport, custody and live controller facts. A list of digests alone is incomplete evidence. |
| M17: held namespace and exclusion | Parent/ancestor identity and candidate bindings; machine/boot/mutator/profile mismatches; detection-only/unknown mechanism; each exclusion flag; coverage gaps, omitted teardown coverage, missing record/profile reference; held/lost/unknown and observed loss. Observer tests cover a real disposable parent rename/replacement and relocated receipts. | Demonstrate exclusion throughout mkdir/open and post-final-sample relocation windows using a separately qualified mechanism. Prove relevant ancestor control and actual volume equivalence rules. Loss must stop further use and retain evidence through teardown/reconciliation. Matching samples do not meet this duty. |
| M20: exact five refs and all mutation routes | Separate ordered source/runner identities; source and runner refs/commits distinct; approval ref third and distinct; compare every ref's repository/ref/commit/tree; require `OrdinaryPublish`, `PrivilegedAdministration`, `RecoveryAndRestore`; reject endpoint/detection-only mechanisms, missing records, known intervening moves, lost/unknown control and interval gaps. Observer tests exercise actual disposable ref move-and-restore while keeping qualification false. | Authenticate production HTTPS and all administrative/recovery routes; exclude intervening changes or validate an authoritative continuous record before release; recheck each live ref at use. A changed H/A/E/C/I or qualification packet invalidates downstream evidence until exact new review/decision is established by the retained/future production gate. |

## Host leaf review

Inspected `_path`, `_directory`, `_executable`, `_capture_command`, `_query`, `observe_host`, and the corresponding host tests. No new material issue was identified within the stated point-observation scope.

`observe_host` has no runner, transport, command, approval or minimum-space override. It selects fixed absolute `ioreg`, `sysctl`, `xcodebuild` and `xcrun` metadata argument lists. Unity and selected clang bytes are read, not executed. Child processes receive a fixed environment, `/` working directory, closed stdin, closed inherited descriptors and a private process session. The capture loop bounds each stream's memory, preserves prefix-versus-complete digest scope, uses one command deadline for pipe capture and process wait, and kills the owned process group on failed capture before bounded reap. Missing tools and failure stages preserve progress without success promotion.

Executable reads require canonical no-follow single-link regular executable files, a size bound, matching descriptor/path fingerprints, and streamed hashing. Parent directories use no-follow descriptors and repeated identity comparisons. SDK/clang selections may resolve a tool-reported symlink, after which the resolved directory/file is validated. Platform, machine, boot, Unity bytes, free space and parent identity have explicit repeated samples.

Limits remain explicit: these are point observations; installed OS/tool/interpreter behavior is trusted; filesystem reads can block below the between-read hash deadline; subprocess construction is an OS operation outside the selector loop; metadata checks do not execute Unity, prove a Unity version, build native code, or establish continuous custody. The host test's successful Mac observations use named platform/tool/space doubles and real inert temporary files. Actual bounded-capture regressions launch disposable Python children only.

## Observer/helper and receipt review

Inspected `_read_installed`, `_helpers`, `_request`, `observe_identities`, `_namespace`, `_original_s`, `observe_locations`, `inspect_receipt`, their tests, and necessary direct retained loader/read/projection helpers. No new material issue was identified within that scope.

All nine declared helper/data inputs are captured through bounded no-follow reads and checked against fixed blobs before helper execution. Captured code executes in private modules. The retained AP5/AP2/compiler paths that reread helper files recheck their own fixed pins before executing those captured bytes. The V2 preflight alias is supplied from the captured pinned module and restored, as are temporary registrations and `sys.path`. This does not provide a Python sandbox or establish installed-distribution origin; the caller still needs a trusted interpreter and independently pinned installation. The process/import assumptions are serial, not a concurrency guarantee.

Identity observation invokes genuine retained AP5 and then joins every requested repository/ref/commit/tree/root row to its repeated checkout and remote reports. Location observation retains all six historical roles, strict original-S identity and raw-worktree checks, repeated protected-location/namespace samples and candidate collision detection. It does not create the candidate, adopt a collision, reset refs, run writers or mutate project products. Existing AP1/AP5 subprocess capture uses retained helper behavior; the host leaf's hard per-stream memory cap is not a new global resource guarantee for all retained Git commands.

Receipt inspection calls genuine bound-plan V2 projection with no invented writer or command observation. It retains actual original receipt bytes after matching the projection's file digests/lengths, validates the directory before and after projection/capture, and checks the roster. A relocated structurally valid receipt can remain inspectable while `declaredCandidateMatchesInspectionPath=false`; its writer creation, output count and command completion remain unknown. Top-level no-invocation facts are scoped to the qualification collector, and retained cell facts remain in the completion projection. No matching receipt bytes can establish a prior command's response delivery, successful return, original ownership, custody or future reuse permission.

## Operator and handoff requirements

Preserve original input bytes and their externally delivered pin provenance before parsing; do not replace an original with a reserialized copy and describe it as the same evidence. Record how each original and pin was acquired separately from the pure equality check. Keep actual collector outputs distinct from caller-supplied claims, and keep fixture substitutions explicit.

Do not present this assessment as verification of a referenced subject, review, Q, production endpoint, actual Mac, volume profile, continuous interval or authority transition. Qualification of those domains requires separately authorized observations and independently attributable original evidence. Unknown time, ambiguous origin, lost custody, unexplained ref movement or unverified permanent name history must remain unavailable to a later admission gate. Evidence inspection supplies no permission to retry, rename away a collision, restore/reset authority, delete a prior output or resume a spent session.

The handoff should retain the source-only boundary and closed Local gates. Exact final source, test, log and evidence-containing commit identities should be resolved by the publication owner; this review note does not stand in for independent source acceptance or authorize physical collection.

## Existing logs inspected, not rerun here

| Owner-produced log | Recorded result | Scope |
| --- | --- | --- |
| `evidence_contract_final.log` | 48 tests, 334 subtest rows, OK | Pure supplied-evidence fixtures, four-original validation and acyclic hash-order regressions |
| `HOST_LEAF_TESTS.log` | 27 tests, OK | Synthetic Mac metadata plus real inert file reads and disposable Python capture children |
| `observation_tests_final.log` | 15 tests, OK | Disposable Git/location/receipt fixtures with named historical-S and remote-transport substitutions |
| `COLLECTOR_TESTS.log` | 31 tests, OK | Collector composition, installed-byte/CLI cases, four-original basis joins and actual disposable whole composition |
| `evidence_contract_red.log` | 40 tests; six failed subcases, one error | Interim findings only; pre-fix exact source bytes unavailable |
| `evidence_contract_acyclic_red.log` | 45 tests, 307 subtest rows; one failure, one error | Fifth finding; exact source/test originals separately archived and hashed |

These counts were read from logs and do not constitute an additional execution or independent acceptance. Subsequent source changes require the publication owner to update exact pins and relevant evidence.

## Evidence-test presentation follow-up

The intermediate evidence test file was reread at blob `974ccd41c03ef0b48ca26588f15ab905fa00fc7f`, superseding the earlier presentation at `69e531c20bd6871575ad4313b132e907220c84a4`. The positive fixture is retained as `ARCHIVE_RECORD` and printed after the unittest summary; `CountedResult.addSubTest` records subtest rows separately from methods; the runner emits those counts and exits according to `wasSuccessful()`. The full test source and changed archive/runner sections were inspected. That intermediate presentation retained 43 methods. The final reviewed `73268a49013705c1ea1052756700b28255541a54` adds five acyclic/basis methods, adapts existing assertions to the separate basis, and emits both four-input and six-original hash-order fixture archives. No additional test execution was performed by this reviewer.

## Orchestrator and operator-document addendum

The following final local originals were inspected and their Git blobs computed after the acyclic correction. They add to the six-file leaf/contract table above:

| File | Reviewed Git blob |
| --- | --- |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_readonly_qualification_v1.py` | `0cd2350587baa355b2c0298f65759a8242dcc06b` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_readonly_qualification_v1.py` | `efa416c5f7219f5500d5ab3466be716faa78a075` |
| `D5B_POST_S4_I4_READONLY_QUALIFICATION_2026-12-03/IMPLEMENTATION.md` | `13041d923bcab4c4321e67c6ef178239d5666912` |
| `D5B_POST_S4_I4_READONLY_QUALIFICATION_2026-12-03/OPERATOR_PROCEDURE.md` | `bfe1b8ae0c1554a4acab02b4d2fb81dc29d7e16f` |

The two document paths in the table are relative to `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/`.

### Collector boundaries and correction disposition

The final collector captures all three fixed leaf originals and verifies both their expected Git blob and SHA-256 before executing any leaf or parsing the collection request. `_read_original` walks no-follow parent descriptors, checks bounded single-link regular bytes and repeated identities, and closes captured descriptors. `_leaves` uses private module slots, checks the expected closed authority, and restores the declared import-state containers/aliases. The same trusted serial-process, OS and installation assumptions described above remain; the loader is not a sandbox or proof of independent installation origin.

`collect` validates the original seven-field request before the first probe and invokes the fixed locations-before, host, identities and locations-after order. It compares concrete host target/machine/boot/Unity/parent facts, the exact five local/remote identity rows, the protected-location maps, original-S reports and full namespace samples across the appropriate stages. Failed comparisons retain the returned report and stop later stages. The public API accepts no report, callback, transport, leaf path or trust-root override.

`assess` and its CLI now require all four originals in request, observation, basis, claims order. The contract catalog points to `500e4fe2163bc5f19afaee551a67fdb1d0a7ce13`. Missing CLI basis arguments reject before probes. Focused tests check prohibited late fields in collection, wrong prior request/observation basis pins, wrong claims-to-basis binding and pin authentication before an intentionally malformed request can be parsed. The CLI's pure-assessment success exit still means only declared consistency and leaves authority closed.

Three additional bounded review points were corrected while the orchestrator was unpublished:

| Review point | Corrected behavior inspected |
| --- | --- |
| A current inspection-path mismatch was reported as `relocated=true`, inferring historical movement without evidence. | Reconciliation reports `inspectionPathDiffersFromDeclaredCandidate` and leaves `relocationHistory='Unknown'`. Both matching and mismatching structures retain unknown writer/command/delivery outcomes. A mismatch does not prove whether the files were moved, copied or originally created at the wrong location. |
| A missing-directory test expected a V2 completion projection even though the pinned observer rejected at its earlier directory sample. | Separate tests now cover an existing empty directory, where the genuine V2 projection fails, and a nonexistent directory, where no projection exists. Neither invents a projection or adopts/creates the directory. |
| A successful collection report could use the collector's 32 MiB report ceiling but exceed the assessor's 4 MiB original ceiling. | The successful collection path checks the canonical observation size against the contract's input bound before returning `Collected`. The regression preserves full completed/failed leaf reports without silently truncating an original. The larger diagnostic report ceiling still supports rejected progress evidence. |

The final test source includes a whole-collector case using genuine location/history/AP5 readers, actual temporary repositories and file refs, genuine host file-reading code, and explicit platform/tool/free-space doubles. Named private installed copies change the historical-S fixture pin and AP5 transport only; original private fixture source bytes, requested-versus-actual transports and resulting observation bytes are archived. These substitutions are plainly labeled. The fixture demonstrates composed disposable mechanisms and cross-stage joins; it does not qualify a Mac, production HTTPS, an independent actor, continuous custody or a real one-use operation.

The earlier 28-method collector log is a superseded pre-acyclic run. `COLLECTOR_TESTS.log` now records 31 methods passing after the four-original correction. The reviewer read that result and the changed tests without rerunning them.

### Document review

The final `IMPLEMENTATION.md` accurately distinguishes three installed leaves from four assessment originals, describes the seven-field collection request and separate post-observation basis, and explicitly leaves opaque stage payloads and referenced-original semantics unchecked by the pure API. It states that a later assessment is not an upstream original already covered by the earlier review. The described genuine collector observations, named fixture substitutions, 10/10/8 inventory, receipt semantics and V4 dependency boundary match the inspected implementation scope.

The final `OPERATOR_PROCEDURE.md` removes final review/subject/decision references from pre-review collection, constructs the later basis only after those real originals exist, and preserves the required acyclic order. It also distinguishes earlier separately authorized location/host inventory from full five-identity collection after a real distinct runner exists. It requires qualified production HTTPS and all five ordinary/privileged/recovery mutation routes, actual Mac/volume qualification, independent namespace exclusion through teardown, trusted time and authenticated decision/review channels. Point samples and fixture labels cannot satisfy those duties.

Both documents retain the current source-only handoff, `CLOSED_NO_LOCAL_EXECUTION`, unchanged approval literals and the separation of physical qualification, publication, executable review/decision and any one-use action. The implementation document reserves canonical README/CURRENT_STATUS/WEB_TO_LOCAL changes for the evidence child and preserves Local ownership of LOCAL_VALIDATION/RETURN_TO_WEB. It describes the 84-input preservation proof and complete remote-delta proof as publication evidence duties. This source review does not substitute for the publication owner's exact remote tree/preservation checks or the later independent review.

No remaining material issue was identified in this final orchestrator/document scope. Only this internal note was edited by the reviewer; no production source, remote ref, project execution or test run was performed during the review.
