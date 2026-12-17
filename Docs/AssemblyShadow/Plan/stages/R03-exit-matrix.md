# R03 supported claims and evidence delta · 2026-12-16

**H2 round 1 · Failed · 2026-12-16**. The [owner decision](../../History/M07R/H2/2026-12-16-round-1/H2-Decision.json) supersedes the earlier readiness recommendation and the pending verdict in the [review report](../../History/M07R/H2/2026-12-16-round-1/H2-GateReview.md). PI owns H2-01 calling convention, H2-02 boxing source, H2-03 generic ClassSize and H2-04 current dispatch evidence. Retest affected paths and obtain independent review before returning to H2. R03 is unaccepted. M08A and X02 stay closed.

## Historical H2 submission before round 1
## H2 review handoff

The [human gate](../HUMAN_REVIEW_GATES.md) requires explicit initiation and a recorded decision by the owner. No H2 result, release approval or permission to begin M08A is implied. The PI readiness decision uses conservative V1 (D1=A) and observational performance (D2=A). Compared with H1, structural expansion moves to X02, logical method identity is separated from slots and tokens, and installation-relative closure is separated from target load order. No CPU or RSS risk acceptance follows.

**Reviewed source snapshot** on macOS arm64, Unity 2022.3.62f2. This handoff changes documentation only.

- hybridclr_demo `39b2b15259e28e51c59d9f5984d89b1659113f44`
- hybridclr `44dac41db5a110623f9cac7754eb2d3969628023`
- hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de`
- il2cpp_plus `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe`

Controlled installation 475ea1f5-bffc-4064-9130-7ae4ea5c64b2 settlement SHA-256 `0a23eabafed57e65497233c722fb3970aba9257424e66bad616fee87ebe41072` is recorded under maintenance/pi-59-a49f6f6b-1e77-44b0-acfc-f186e9db892b. IR d311ee31 reconciled IR-59-03. Use changes.json below plus `git diff --name-status 4965624b4 39b2b1525` for the reviewed follow-up. The measured archive SHA-256 is `86afb069b1ffdda754a1112ea29adeb6c9f4365bfae2b5a88c38331ffec5cc23`. P05 controls SHA-256 is `d88aadc0b56e18ae4b2e3e115b45d9c36a70c48c9a2043d3a4a4ff45835744f4`.

**Independent records** in the local coordination directory

- `RESULTS/2a350919-128d-4bc1-98ce-73cb7767f0a5.json` SHA-256 `6d74a20177c7bc8e01d1e8b3ab31383ac440d5bf732ee2078eda697687ada055`
- `RESULTS/0eefe0da-c0be-47a9-9678-e6ceedf1a125.json` SHA-256 `e6c88af7386c2c815d14ff9a14ef03ad81d1ea350f66845f152acb6fc73d56cd`

LV recommended final independent review and did not grant H2 readiness. IR completed that separate review in design, plan, implementation and evidence order with PASS_BOUNDED_R03 and no in-scope blockers. PI accepts the readiness recommendation with the exclusions in this matrix. The 90 measured launches plus four additional P05 launches exclude the failed relocation. Its early startup had already succeeded before the later path lookup failed. Never deliver a relocated fixture without validating the matching capsule and path set. Same-length stale or mixed bytes remain untested live. Require an explicit human H2 pass or documented pass with explicit deferred risk before M08A.

## Frozen observations

Start from the [build and process table](R03-witness.md#live-installation-and-player-observations). Coordination paths below are relative to the shared maintenance directory. Use each plan revision and suite UUID, including earlier diagnostic pins. The resource project uses demo 8ac200632eb1eef7b9634198a8a85d084aafdeb2. Its resource-project.json contains all four source pins. The frozen role uses its own reference.json.

| Effective role | Evidence | Supported observation | Limit |
|---|---|---|---|
| Release ON with and without probe | pi-59-d703c9f9-d2fa-4133-b564-be52066a6464/cohorts.json | C01–C10 twice and four PC requests per profile | PC isolation and warm certificates only on instrumented rows |
| Debug ON | Same ledger plus terminal-debug below | D01–03 and distinct baseline-owner terminal code 21 | Separate app builds |
| Reference | pi-59-066e0632-6fbe-472b-a69a-e4b1de175681/cohorts.json, reference 512d6c48 → 4446e1ef | R01–05, late layout failure, old slot lookup, reversal and target cycle | Frozen comparator reconstruction with current driver |
| OFF probe disabled | Both ledgers, off-load 7ff58152 → 2adc3e70 | O01, plain and modified M07 ordinary loads, Disabled and reflected AOT 1 → 2 | Ordinary metadata cases do not count modifiers |
| Release terminal | Additional ledger, 905a3ddf → 8d3d3838 | Old baseline 21, resolution 13 and actual Unity first-frame exception | Diagnostic VM and preopened observer |
| Debug terminal | Additional ledger, 9f046c42 → 6811aae8 | Old baseline 21 on reference VM | Narrow Debug control |
| Captured and paired | IR 423a7929, b83bf9b3 | Captured 15, paired 0/19, preserved field and AOT counter on failure | Count reflection into AOT only. Direct AOT calls and arbitrary already-running code have no denial claim |
| Resources | pi-59-32e3e4fe-4667-40e2-8cd2-d8078b17a37c/public/runs.json | afdb72a4 → fc44a0a6, 14 M07 including 704/705 and OFF, 4 positive and 6 negative startups, 12 R00 with 72 untimed M06 checks | Both original signatures failed on ScriptingAssemblies.json. Only distinct strictly verified copies ran. 10,027 shared inputs. No production performance claim |

## Integrated exit review

Read the measured replacement section below with this table. RC1–RC5 were independently reviewed within V1. No scope decision here approves an unproved behavior. The provenance and terminal findings are closed for the measured roles by IR 48d372bb. LV fcec4cdd reconciled all 90 launches and withheld stage readiness pending this crosswalk. Both receipts precede the four additional P05 controls.

### Evidence keys and change impact

- **New** means records.zip under the measured index, addressed by jobs.json observation UUID and case. Release 069052af → 04248b04 has probes. 009ba342 → 10e2ffbd does not. Use job.source for generation, packages.json for the graph and final native digests, and each measured.json for the complete signed file set. Match PID to launch, mappings, raw, observed and exit in each focused directory. Resource command numbers are separate from case IDs.
- **Retained** means the [committed R03 records](../../History/M07R/R03/) identified below. The coordination directory `maintenance/pi-59-dd0f7df4-ce05-436e-a778-a7f9fb1d499b` contains frozen.json with 59 file hashes, editor.json with the 755 XML passes and XML digest, changes.json and two 87-test logs. From Tools/AssemblyShadow/R03IR run Python unittest -v on the modules in tests.json with R03_HOST_OBJECTS=1, -B and separately -B -O. These are offline checks.
- **Impact**. From H/B/J/K sources to 4965624b4's tuple, the package stayed at 948c0e3b4. VM 1268dd417 → ba2dd0d2e changes the logical method contract, the representability test in AssemblyShadowTypeResolver.cpp and an observer test. HybridCLR c3c232023 → 44dac41db changes six metadata files listed in changes.json. Preserve layout and dispatch observations at their tested pins. Carry forward plain method results only with the definition guard, current C03/D02 and LV03/LV04 counterexamples below. Never carry forward the old M07 modifier success. Demo changes since b6fbf8165 through the measured review were confined to maintenance and docs. This follow-up adds the P05 driver and review notes only.

### RC1 · layout

| Inputs | Editor and physical check | Disposition |
|---|---|---|
| L01/02/04/08/16 | R03EvolutionContractCases.cs:37–58 and NativeLayoutAdmissionValidator reject. Retained layout-c44f1415b368/matrix.json K00–04 all Validate 16, generation 0. K04 observes the module only | New C02/D01 reject before publication. Reference R02 fails late. No reference append or public append permission |
| L05/06/07/09/12/13/17 | Reject value and open generic growth, removal, reordering, interface, offset and constraint changes. New C08–10 cover interface, kind and removal | Other variants retain Editor refusal only. No independent new Player per refused Editor variant |
| L03/14/15 | Needs native proof for primitive append, packing and class size. AssemblyShadowTypeResolver.cpp:620–689 checks readiness and fields before publication | C07 and PC-C07 accept the exact private primitive append and return 41 twice. No general packing or class-size approval |
| L10/11/18/19/20 | Static, visibility and method-only changes do not prove allocation. Added type lacks an old layout. Analysis does not load the type | At 527–585 and 699–766 native checks initialized owner, readiness, fields, component and parent identity. J05 existing allocation prevents commit. No reuse of an unknown allocation certificate |
| Inherited, embedded, interop and unknown | Parent mismatch rejects and differing parents recurse. Embedded value growth is excluded at 473–474. PureInterpreterEligibility.cs:67–108,226–262 records unknown resources, unresolved bases and native exposure. Marshaling size alone cannot certify heap allocation | Static classification or refusal only. Unknown stays NeedsProof. No runtime extension for inheritance, interop, embedded growth or unproven shapes. X02 deferred |

### RC2 · resource identity

M07Probe.cs:201–269,335–342 checks baseline, GUID, closures, receipt and bundle bytes. New T07-01/04/06/09 cover P01 prefab, API, scene and messages. T07-02 covers nested P02 aliases. T07-03/05/07/08/10/11 cover P03 closure, ScriptableObject, additive scene, SerializeReference, cache and catalog. T07-12/13 returned 704/705. T07-14 covers OFF. Keep seven bundles, five P05 requirements and restored settings at the 32e3e4fe public receipts. Minimal rebuild is unproved. P05-DllOnly, P14 and P15 are Editor refusals in M07EditorValidation.cs:114.

**Additional live P05 controls** are in `maintenance/pi-59-91ffee1b-a2be-4efd-9bcc-f2f7f86f980f/public`. Match controls.zip to hash.json. The original relocation attempt b7b946b4 failed AdoptEarlyTransaction because the capsule still named the original inputs. It is excluded. In 96b6df81, executed.py rebased the copied paths and the fixture digest while retaining expected P05 bundle hashes. The same fe06a88c app passed the relocated control with 705. Replacing seven bundles with baseline bytes, replacing just one and omitting one yielded three exit-1 refusals on additive-scene.bundle. R01EarlyStartup.cs:84,574–600 rejected length, length and missing file respectively before configure with zero operations and initializer events. These test the named early handoff only. The committed driver adds the same result checks applied offline. Reproduce under the PI parent lock with module resource_negatives15 and the measured suite directory.

### RC3 · logical identity and terminal behavior

- Retained layout-c44f1415b368/roles.json H00–02 exercised retained reflection and virtual slot 4 → 5 at 42. H03/04 refused old raw owners at 15/21. New C03 and D02 versus reference R03 distinguish logical remap from slot lookup. C04/D03 test the separate execution guard.
- Retained dispatch-f5dbec97a65a/matrix.json J00–01 saved constructed List, interface slots 11/4, repeated Array.Empty and active Keep. J02 active Func returned 42 before stale binding failed 15 and later invocation was denied. J03/04 direct and saved pointer produced DivideByZeroException with active Keep frame 0. J05 prebinding failed at commit. No general persistence guarantee or survival of a prebound delegate across commit.
- See [method controls](R03-H2-evidence.md#rc3-native-methods), contracts-17ae69d6c450/method-matrix.json and the corrected generic-m-cff60f7962a9/matrix.json. Same-key incompatibility, byref, constraints and distinct keys stay separate. RequireRepresentableDefinition rejects decorated or unproved shapes before reuse. LV03's 20 direct and 20 nested controls cover both cache orders. W00–09 in caller-switch-373ebf540c68/matrix.json at current runtime pins test consistent callers, including 47 → 53 → 59, and reject reversed or absent providers at 13/14. No adaptation of obsolete instance IL.
- Use the measured terminal and interruption records below, including the B1 limitation. Authentication of V2, direct AOT interception, full shutdown, unbounded diagnostic consistency and crash recovery are NoCoverage. Refuse unsupported delivery before installation. A terminal process has no permission to resume business work.

### RC4 · closure and roles

[Graph reconciliation](R03-H2-evidence.md#graph-and-visibility-follow-up) binds 14 production graph cases to results digest 20489a2430e127aa5139c400c40d6821cd8ab0d48c76ccc40237d1e9be329266. Version two includes A and B against installation even when only B differs from version one. Removed edges retain safety dependents without imposing target order. Both ordinary consumers reject. NormalHotUpdate is not a Shadow baseline. Retained contracts-17ae69d6c450/cumulative-matrix.json G00–02 returned 42 at generation 1 and G03–04 returned 41 at generation 0, with the [derived A distinction](R03-H2-evidence.md#rc4-cumulative-versions). Use W02 and W06–09 for materialized consumer and order checks. New C05/R04 reverse direction and C06/R05 exercise a real cycle. Resource integration.checked covers P01–05 order and empty return. The graph-only ordinary refusals are not live loads.

### RC5 · selected regression and rollback

| Impact | Evidence and boundary |
|---|---|
| M00–02 | New three-image samples, signed identity, baseline and active object checks, manifests and RC4. No retroactive historical H M01 claim |
| M03–05 | New c445a29f classInventory records 3,367 rows each. B04 reader/active/generation 0/0/0 versus B05 1/1/1. Prepublication and postpublication failures remain distinct. C03/C07 and PC equivalents report 10,000 warm allocations each. Use producerFence and layouts only at 069052af. No probe-off certificates. Editor FreshHomogeneousCapacityMatchesEachNativeBucketBoundary and StressCountsExposeTheSharedBoundedCapacity plus live oversize 23, mismatch 24 and four Validate 15 refusals cover selected limits |
| M06–07 | New 12 R00 runs include 72 untimed statics, delegates and exceptions checks. See RC2 for actual resource and startup scope. Four prior failed warm certificates remain failed. Full legacy regression, arbitrary interleavings, production performance and expansion are unapproved |

**Rollback**. Withhold a package on seal, graph, identity, capacity or receipt mismatch. Keep the last verified baseline paired with its original resource receipt and settings. Discard only registered derived scratch under V2. Use a fresh process with verified baseline inputs after terminal failure. Do not overwrite the held originals or deploy either original resource app. To undo evidence tooling, revert the scoped demo changes listed in changes.json and this follow-up on a clean branch in reverse order. Preserve the local receipts and paused files. No runtime rollback or production installation is performed by this review.

## Measured replacement cohort

The coordination index `maintenance/pi-59-1d689c92-4f71-4b69-bb24-9a2fc4822a48` holds jobs, packages, clock exceptions, runs, test logs and compressed records. Check digest.json before inspecting the ZIP. The archive omits executables, object bytes and stimulus DLLs. With the retained local pool, run `python3 -B -O -m Tools.AssemblyShadow.Maintenance.TerminalEvidence.verify_cohort15 INDEX_DIRECTORY` to repeat the file and process joins. The index is local evidence, not part of a Git checkout.

- RC1, RC3 and RC4 use the frozen case definitions above. The 54 focused launches include the reference, release, debug, OFF, paired, instrumented and publication roles. For historical layout and admission scope see [the K series](R03-H2-evidence.md#scope) and the 755 selected Editor results. No coverage expansion to X02, untested callers or arbitrary persistent handles.
- RC2 and RC5 use suite 25ae7e6a. 32 ON and 4 OFF launches include 14 M07, four early successes, six expected early refusals and 12 R00. All 36 share 10,027 verified input hashes. OFF uses the preserved graph. ON is an explicit derivation from it with role-specific arguments. Neither original signature failure is rescinded. Use resource_suite15 with TASK players ON_BUILD_ID OFF_BUILD_ID under the PI lock for measured inputs.
- IR-R03-01 replacement scope is the new native builds from retained Unity generation. Ten packages each used 283 objects and two PCH actions. Two used 425 objects and two PCH actions. The 3,704 actions include contemporaneous dependency records, output hashes and subsequent link selections with 288 archive members per package. The final nested and bundle signatures were checked before use and rechecked. Samples cover three mapped paths per process. Original Unity reads, the missing original ON graph and continuous residency remain unknown. OFF action 424 has a wall-clock reversal of 2.049999 seconds. Its exit and log, product, dependency and link checks passed. Do not infer duration or ordering from that clock. Future records add a monotonic timestamp.
- IR-R03-02 covers the named reflected, VM and callback sites. The initializer control succeeds with 0 and permits the reflected AOT counter to advance. Failure 19 preserves the published field at 5 and AOT count at 1. Captured 15 and initializer 19 end in state 9. The preopened B1 first-error sample is distinct from authenticated V2 transport. See AssemblyShadow.cpp at 556–567 for first-error freezing. General diagnostics at 1968 enumerate transaction, ordinary and use data. Execution diagnostics at 2133 use at most 1,024 tracked classes but also traverse image metadata. Neither API has a demonstrated global byte, latency or coherent VM epoch bound. Only the sampled fields and counter relations are credited.
- The separate c445a29f control records B00, B04, B00, B05, B00 in sequence.json. Five distinct processes reached states 6, 8, 6, 9, 6. Each controlled exception (20) was followed by a fresh positive startup with verified inputs. This establishes fresh eligibility under these cuts only. It does not establish crash recovery, arbitrary power loss, successful business work in a failed process or direct AOT interception.
- RC6 includes IR 48d372bb and LV fcec4cdd on this cohort. Normal and optimized Python each passed 58 offline tests. Test success alone cannot authorize H2.
