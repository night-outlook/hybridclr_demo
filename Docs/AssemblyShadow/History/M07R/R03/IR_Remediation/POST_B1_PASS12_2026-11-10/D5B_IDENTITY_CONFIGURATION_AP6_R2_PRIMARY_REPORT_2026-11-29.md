# D5-B AP6 R2 Primary Correction Report

Date: 2026-11-29 America/Los_Angeles. Capture timestamps remain recorded in UTC.

**Corrected-source status: ImplementedAndVerified_PendingIndependentAdjudication. Independent verdict: Pending.**

The original AP6 independent verdict remains **ReturnRequired** for source `c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb`, tree `a45681435483e4561917547f18f957e557002a9c`, published in `bf1eb9b0384bc83f20adc31948765208fefab7b1`. Its finding `D5B-AP6-IR-01` remains unchanged. For corrected source T_R2 `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3`, Primary reports **ImplementedAndVerified_PendingIndependentAdjudication** and **independentVerdict=Pending**. Primary implementation, tests and bounded peer review do not close the independent finding or assign an independent pass to corrected source.

## 1. Exact identities and preserved decisions

| Item | Record |
| --- | --- |
| R2 baseline / original independent publication | `bf1eb9b0384bc83f20adc31948765208fefab7b1` |
| Original AP6 source T | `c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb` |
| Original AP6 Primary packet | `519caa454f133f2461200d09f877c82532731c34` |
| Corrected source T_R2 | `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3` |
| Corrected source tree | `78801ffb44855638e2f26f4e738226b6d3a69d7a` |
| Branch | `codex/assembly-shadow-r01b-h1` |
| R2 source delta | One commit, exactly four paths |
| Preserved bytes | 17 accepted source/configuration/test blobs and 2 retained AP6 integration/design blobs |
| Focused Actions evidence | [Run 46351078976, job 141624505520](https://github.com/night-outlook/hybridclr_demo/actions/runs/46351078976/job/141624505520); attempt 1; one successful job and 21 successful returned steps |
| Required next verdict | `PassIdentityConfigurationCompositionSourceOnly` or `ReturnRequired` for exact corrected source |

AP5 remains `PassFiveIdentityObservationSourceOnly` for source `0dff80b0fffb37d8c13ff08ad955454a60dde5d6`, tree `d43a6ca553ad009b656b7691df89cf34f0508280`, with independent publication `943040c310808065751a26caf00c80e43d87f388`. AP4 `PassRunnerConfigurationBindingSourceOnly`, AP3 `PassRunnerImportBootstrapSourceOnly`, AP2 `PassRunnerArtifactClosureSourceOnly`, AP1 R2 `PassActivationPublicationProposalOnly`, `D5B-AP1-IR-01=ClosedInCorrectedSource`, and R5 `PassDryAdmissionSourceOnly` remain preserved in their accepted scopes.

The [original independent report](D5B_IDENTITY_CONFIGURATION_AP6_INDEPENDENT_REVIEW_2026-11-29.md) and its evidence remain records of the original source. The [R2 design](D5B_IDENTITY_CONFIGURATION_AP6_R2_DESIGN_2026-11-29.md), [re-review request](D5B_IDENTITY_CONFIGURATION_AP6_R2_INDEPENDENT_REVIEW_REQUEST_2026-11-29.md), [machine evidence](D5B_IDENTITY_CONFIGURATION_AP6_R2_PRIMARY_EVIDENCE_2026-11-29.json), [host transcript](D5B_IDENTITY_CONFIGURATION_AP6_R2_SOURCE_HOST_2026-11-29.log) and [CI transcript](D5B_IDENTITY_CONFIGURATION_AP6_R2_CI_46351078976_JOB_141624505520.log) describe this correction.

## 2. Finding, correction and retained boundary

`D5B-AP6-IR-01` identified a mismatch in the declared early finite-value contract. Pinned AP1 rejects named nonfinite constants, but default real-number conversion can produce a nonfinite parsed float. Original AP6 examined the shared C projection before stages; C-only data could escape that check. The independent finding was static and did not establish successful malformed composition, candidate initialization, consumer execution or authority escalation for this input class. **No predecessor AP6 reproduction was executed in this correction cycle.**

AP6 now checks the complete parsed C and I objects before either public observer. Its iterative walk visits dictionary values and list elements, checks exact floats with `math.isfinite`, and does not coerce arbitrary-precision integers. A role enters `finiteJSONProposalsValidated` only after its complete check succeeds. AP1 parsing, raw bytes, external pins and accepted helper pins remain unchanged. AP5 still performs complete identity schema validation on original I bytes. Ordinary finite closure schema/catalog/publication defects remain deferred to AP4 through its fresh AP2 chain after AP5.

The correction changes AP6’s observer, its unit test file, the workflow’s AP6 unit count and the new R2 design. The original 20 AP6 test method bodies and existing fixture prefix are preserved; three methods were added. Accepted AP1–AP5 helpers/configuration/tests, the AP6 integration and original AP6 design remain at their recorded byte pins.

Both original byte pins and the 1 MiB bound remain checked before interpretation. Installed helper bytes are authenticated before private initialization. Complete finite checks precede AP5 identity schema validation, the five-field shared relation (`sourcePins`, `sourceRef`, `runner`, `locations`, `authorization`), fixed AP1 sibling checking and both observer calls. C success followed by I failure records only `closure`; early numeric rejection leaves stage/comparison attempts empty. Finite checks do not certify schema validity or confer authority.

The retained sequence is relation → one AP5 observation → one AP4 configuration observation → comparison of prior observations. AP6 compares AP5’s final runner observation over 12 common fields and its complete final location map with AP2 observations captured before AP4 candidate initialization. AP4 may have completed real captured-byte consumers before a later comparison rejects. No second AP5 call, post-consumer checkout recheck, simultaneous snapshot, frozen refs or continuous/exclusive custody is established. Child observations and attempted/returned/completed progress retain their original scope.

Comparison scope remains `AP5AfterObservation_VersusAP2BeforeCandidateInitializationOnly`. AP6 accepts no supplied report, context, bundle, transport, callback, alternate helper pin or execution mode. Unchanged original bytes/pins go to exactly one AP5 and one AP4 call. Finite closure defects can preserve completed AP5 progress while AP4 rejects before candidate initialization.

## 3. Corrected-source verification

The source host passed 233 actual methods across seven suites: 210 retained methods plus 23 corrected AP6 unit methods. Required pinned-source integration is explicitly **NotRun** there. Exact corrected-source CI passed 234 actual methods across eight suites: those same 233 methods plus the unchanged required real integration method. Actual footers, method identities and exact source checkout/tree were checked against retained logs. AP6 unit orchestration uses an explicit AP5 double and real AP2/AP4 fixture paths. The separate required CI integration uses three actual fixed sibling sources, real AP5/AP4 observers and consumers, and ten real temporary bare-ref queries through test-private AP5 file transport. Production HTTPS is not qualified.

| Suite | Host methods | Host footer | CI methods | CI footer | Result |
| --- | ---: | --- | ---: | --- | --- |
| R5 | 94 | 0.112s | 94 | 0.186s | OK / OK |
| AP1R2 | 22 | 6.700s | 22 | 4.139s | OK / OK |
| AP2 | 25 | 10.809s | 25 | 6.661s | OK / OK |
| AP3 | 20 | 6.803s | 20 | 4.218s | OK / OK |
| AP4 | 18 | 6.827s | 18 | 4.146s | OK / OK |
| AP5 | 31 | 14.625s | 31 | 9.664s | OK / OK |
| AP6Unit | 23 | 16.531s | 23 | 10.577s | OK / OK |
| AP6Integration | NotRun | Pinned sibling checkouts unavailable | 1 | 2.570s | NotRun / OK; required |

Three added methods provide 19 recorded subcases, not 19 additional unittest methods:

- `test_21`: six named-constant cases across C and I, with guarded public observers and zero stage attempts.
- `test_22`: eight conversion-generated nonfinite cases across C and I, including C-only and nested dictionary/list positions, with zero stage attempts.
- `test_23`: five finite closure schema/catalog variants, including large exact integers, finite floats, underflow and nested values. They preserve exact raw bytes/pins and completed AP5 progress, then reject through real AP4 before candidate initialization or configuration consumers.

All AP6 execution recorded for R2 uses corrected code. The focused attempt passed 23 methods, retained before/after source digests and preserved the original 20 bodies; its exact small log is embedded in the machine evidence. Final host/CI gates retain accepted suites, original 20 AP6 methods and three new method identities. No runtime failure log against rejected AP6 is claimed.

The unchanged required integration cannot become a successful skip. Its exact V1 receipt records fixed sibling pins, distinct temporary source H and sole-child runner A, ten before/after file-ref calls, real public observers, and real `d5b_local_admission.read_plan` / `d5b_rr5_source_preflight.checked_profile` consumers. Fixture H/A differ from T_R2 and M_R2. `finiteJSONProposalsValidated` belongs to the R2 observer report; no extra field is invented in the retained integration receipt. Only AP5’s private remote subprocess transport is routed to temporary file remotes.

Both gate records retain old-wrapper exit 2, `NotAuthorized`, `outputCreated=false`, closed WEB-to-Local state and absence of an unapproved-envelope file. Approval constants remain `None`. Static gates confirm two changed Python ASTs, one retained integration AST, workflow YAML, nine Bash run blocks, helper/sibling pins, exact method inventories and unchanged bytes after validation.

## 4. Exact source and evidence custody

| Changed path | Git blob | Bytes |
| --- | --- | ---: |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py` | `6965ba4a09c13a87efcaba7268e6bc636db2fca4` | 19497 |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py` | `53f13c578795e1b1fd304f4a6b034848ea45f2d5` | 42941 |
| `.github/workflows/r03-b2-d5b-local-admission-source-host.yml` | `e5799ed238bd0ac07affefac7d5f2c33713ee298` | 11467 |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_IDENTITY_CONFIGURATION_AP6_R2_DESIGN_2026-11-29.md` | `feaa440e66ef1e87185a050118b703ebe1c487ed` | 11023 |

Source-host directory `/workspace/scratch/a6fad0908883/ap6r2_source` contains Connector-derived prepublication bytes and is not a Git checkout. Matching host digests, exact remote source readback and the four-path baseline comparison associate tested bytes with T_R2. They do not attest a historical physical host. A separate fresh remote readback matches full contents of all 17 accepted and 2 retained AP6 files to their baseline pins; that record is retained in machine evidence. No separate nineteen-file hash audit from inside the CI transcript is claimed.

| Environment | Tool role | Recorded executable / version |
| --- | --- | --- |
| Host | Python | `3.12.14` |
| Host | fixtureGit | `/usr/local/bin/git` — `git version 2.56.1` |
| Host | auditorGit | `/bin/git` — `git version 2.47.3` |
| Host | AP5FixtureGit | `/bin/git` — `git version 2.47.3` |
| Host | AP5ObserverGit | `/bin/git` — `git version 2.47.3` |
| Host | AP6IntegrationCloneAndRefGit | `/bin/git` — `git version 2.47.3` |
| Host | AP6ObserverGit | `/bin/git` — `git version 2.47.3` |
| CI | Python | `3.11.18` |
| CI | fixtureGit | `/usr/bin/git` — `git version 2.56.1` |
| CI | auditorGit | `/bin/git` — `git version 2.56.1` |
| CI | AP5FixtureGit | `/bin/git` — `git version 2.56.1` |
| CI | AP5ObserverGit | `/bin/git` — `git version 2.56.1` |
| CI | AP6IntegrationCloneAndRefGit | `/bin/git` — `git version 2.56.1` |
| CI | AP6ObserverGit | `/bin/git` — `git version 2.56.1` |

The full environment records distinguish ambient-path fixture Git from system-path Git used by AP5 fixtures/observers and integration clone/ref operations. Host integration entries describe source selection only because it was NotRun there. The host transcript is copied byte-for-byte. CI preserves the retained UTF-8 encoding of Connector-decoded text, including any BOM; this is not an original archive-byte attestation. Both logs retain byte count, SHA-256 and Git-blob identities. Other workflow metadata retains its stated retrieval limits and does not qualify AP6 R2.

Bounded internal peer review reports no remaining material issue in its assigned source scope. It inspected AP6 and necessary AP1/AP5/AP4→AP3/AP2 boundaries without executing tests/observer APIs, reproducing the predecessor, performing a full 17-file audit or supplying independent adjudication. The complete record is embedded in the evidence.

## 5. Four repositories and physical-state limits

| Repository | Branch | Corrected-source / sibling identity | Historical Mac path | Physical state |
| --- | --- | --- | --- | --- |
| `night-outlook/hybridclr_demo` | `codex/assembly-shadow-r01b-h1` | `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` | Unverified |
| `night-outlook/hybridclr` | `codex/assembly-shadow-r01b-h1` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` | Unverified |
| `night-outlook/hybridclr_unity` | `codex/assembly-shadow-r01b-h1` | `948c0e3b4f8891481301770115e8ba4945eea6de` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` | Unverified |
| `night-outlook/il2cpp_plus` | `codex/assembly-shadow-r01b-h1` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` | Unverified |

The demo row names T_R2; later feature-ref HEAD M_R2 must be recorded separately. No listed path, package, overlay, native output or build was inspected or requalified. Local-owned blobs remain `LOCAL_VALIDATION=cbc4141a1f79c16c920d1723a81c5507b87b7e5f` and `RETURN_TO_WEB=411948c65d0ab04a36ed0f43a8944b6c8291ed30`. Their latest Native B1 oneuse-12 focused PASS is historical, not AP6 R2 qualification.

The baseline records reused same-conversation operational smoke proof on `codex/assembly-shadow-smoke-20261125-primary-r5-a6fad0` with four ref and four commit-object GET readbacks. Exact original bases/commits and retrieval limits remain in machine evidence. This is operational proof only. No new smoke mutation occurs in this correction cycle; retained disposable refs are not production runner or approval refs.

## 6. Publication, next owner and stop point

CI qualifies exact corrected source T_R2 `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3`, tree `78801ffb44855638e2f26f4e738226b6d3a69d7a`. The containing documentation packet M_R2 is a separate, planned documentation/evidence-only sole child of T_R2 and is not this CI target. Its SHA is deliberately not guessed or embedded. Resolve M_R2 after publication and verify its exact eight-path documentation delta, ancestry, blobs and all four feature refs. That final readback is a subsequent gate, not a completed claim in this packet.

Assembly supplies five history files and three canonical prefixes. Root must prepend each prefix to the **complete exact baseline canonical suffix**, preserving original AP6 ReturnRequired history, AP5/earlier decisions and Local-owned records. Final publication changes exactly five history files plus README, CURRENT_STATUS and WEB_TO_LOCAL. The R2 design already belongs to T_R2’s source delta.

Final readback must verify M_R2’s sole parent T_R2, eight paths and their exact bytes, four corrected source files, both preservation sets, both Local-owned blobs, complete unchanged suffixes and all four feature refs. This packet marks that gate planned. Independent re-review must name exact T_R2/M_R2, adjudicate `D5B-AP6-IR-01` on corrected source, and publish a separate verdict/evidence record with its own readback. Primary stops after its final documentation readback, awaiting independent adjudication.

Production `APPROVED_EXECUTION_ENVELOPE_BLOB=None` and `APPROVED_LOCAL_HANDOFF_BLOB=None` remain unchanged. `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`; `D5BLocalExecution` and `D5LocalValidation` remain `NotAuthorized`. Explicit user Local approval, Q execution, production activation, native build, Unity and Player execution remain closed. `R03Accepted`, `H2Passed` and `ReadyForHumanReviewGate` remain false. Current real native/Unity/Player work is `NotRun`; zero real Player cells have passed and all 18 remain `NoCoverage`. Historical Mac paths remain physically `Unverified`. Child-fixture proposal pins confer no production approval.

Remaining limits include no semantic source/data admission, production five-checkout qualification, executable closure, future runtime binding, complete Git administrative custody, raw index-byte proof, standard-library identity proof or Python sandbox. Matching prior observations does not exclude change-and-restoration. Resource/output limits do not imply hard memory/network/global-time bounds or unconditional JSON delivery. Local/Mac validation, production integration, approval repinning, Q execution, evidence promotion and later milestones remain closed.
