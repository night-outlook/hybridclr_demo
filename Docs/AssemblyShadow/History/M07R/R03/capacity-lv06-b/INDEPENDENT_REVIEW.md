# R03-M07-VARIANT-CAPACITY-R01 — Independent source review

**ReturnRequired.** VC-IR-01 is open (material, scoped storage contract). The 17 GiB policy and live phase monitor use the intended limits, but the scoped boundary/settlement validator accepts already-retained control and run allocations above their separate fixed phase allowances. The higher cap must remain inactive pending correction and re-review. No passing REVIEW.json or RELEASE.json is published.

## Immutable source and scope

All four connector remote heads matched the handoff on codex/assembly-shadow-mainline. Commit objects and trees:

| Role | Commit | Tree |
|---|---|---|
| Approved decision checkpoint | 672b18b5a6e373fcc16a36b1804857ab0bb2f11f | f93fed937158490e6fbb9204928ce4a75ad6ab59 |
| Reviewed P7 | 8acfeab4332a636cf909c20054209ea6fa48ac7c | b905773fbc3dffd84dfd44b799080e74d9d6e5dd |
| Evidence H | 650ca9b15865eb105504e1847e492849b01e122c | a8f6657642a13cc34e172a380532264ea803ad98 |
| HybridCLR N3 | 44dac41db5a110623f9cac7754eb2d3969628023 | 94e49c03bc866f055bbc9b0e1103f6fed62ae3fc |
| Unity U | 948c0e3b4f8891481301770115e8ba4945eea6de | 2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa |
| IL2CPP V3 | ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe | 0d4213302a8a9704a299c6db7681abc37f688821 |

P7 has sole parent APPROVED and exactly the eight expected changed source/test paths; all eight returned blob IDs match PRIMARY_EVIDENCE.json. H has sole parent P7 and eight documentation-only changes. No native or managed runtime edit. The incoming packet contains only INDEPENDENT_REVIEW_REQUEST.md and PRIMARY_EVIDENCE.json. Read README, current WEB_TO_LOCAL, request, decision, primary evidence, storage policy and LV06 reports.

## Positive source conclusions

- The owner-approved option B is 17 GiB for one focused LV06 successor after the independent pass and later exact PI release, not 26 GiB executable capacity. Maintenance/space_policy.py cap_for/plan, modifier_space.py estimate/sample, and generic_space.py estimate/sample/_policy use the fixed named audit 1024/16, build 6144/640, Player 1024/512 MiB budgets. Default remains 16 GiB. No unrestricted numeric override. Both read-only scoped CLIs require the approved canonical Mac pool and convey no authorization. 64 GiB initial-free and 50 GiB remaining-at-peak floors remain.
- generic_space._Monitor (lines 72–144), check_progress and before_case retain the phase root identity, whole-pool and individual task charging, 256 MiB batch/link and 192 MiB packaging reserves, and full 512 MiB Player re-admission for each case; scoped roster is three. The real variant driver passes variant=True only after its scoped release/phase checks. VariantBinding.check_progress routes supervised_build.native's coordinating-thread compile batch/link checks and the packaging checkpoint to the same monitor. capture calls before_case for the three existing stimuli. Default/legacy call sites stay default. Samples are not reservations or hard limits on in-flight individual commands.
- variant_capacity.verify_release (lines 56–85) reads Git objects, checks HEAD, strict fixed option/scope/role/trial/roots and source/tree/review ancestry, eight-source delta and documentation-only source-to-review/review-to-release endpoint deltas, exact passing review record and unchanged record bytes. check_args fixes allowed phases and names. variant_native.workspace routes scoped calls through modifier_binding.check_inputs, which rechecks the release and the unchanged four-repository candidate pins; sources.local_pins checks canonical worktrees, origin, branches, clean status and committed build inputs. The old ancestry branch remains unchanged for historical and other roles; history rejects scoped selection. These are project record-binding conventions, not reviewer authentication, external lock enforcement or human approval.
- Historical trial, original package and N3/V3 replacement mapping remain as before. No artifact mutation is introduced. The exact archived LV06 closing-build.json blob 233b9eccb29c08c0704972d9cbeb70941216c1e7 is byte-identical at APPROVED, P7 and H. Independently counted 71 roots including the retained trial, with sum 16614498304 and matching whole-pool bytes. Free volume in closing-build is 84165980160. From settlement, 1168 MiB planned growth gives 17839235072 retained bytes and 414375936 headroom under 17 GiB. Default build deficit is 105717760 bytes. These are historical arithmetic, not live measurements. verify_snapshot checks prior root sizes and extra root names; allocation equality does not prove byte/inode identity, custody or continuous observation. No cleanup credit or historical retirement is allowed.

## VC-IR-01 — inconsistent fixed-phase settlement allowance

Material source defect. In variant_capacity.py lines 103–119, verify_snapshot validates all old allocation entries, restricts extra root names, enforces the audit root's 16 MiB bound, and enforces the whole pool's 17 GiB bound. It does not check the retained control root's 640 MiB or the run root's 512 MiB bound when those roots are present. In contrast generic_space.py lines 108–126 and monitor's final measure(0) enforce individual and aggregate phase growth.

Independent exact-module synthetic probes reproduced two contradictions under normal Python and -O, with identical outputs in each mode. Each uses a synthetic 71-root roster totaling the historical allocation, unchanged protected entries, the fixed named roots, zero credit, sufficient free volume and consistent whole-pool allocation. A 1 KiB excess is used to respect allocated-KiB granularity.

| Root | Allowance bytes | Observed bytes | Live phase close | Scoped boundary |
|---|---:|---:|---|---|
| control | 671088640 | 671089664 | Refused: LV03 storage pressure | Accepted |
| run | 536870912 | 536871936 | Refused: LV03 storage pressure | Accepted |

Audit's 16 MiB boundary behaves correctly. All 18 independent planner/estimate edge comparisons agree; of nine boundary cases seven agree with the documented phase allowance, two do not. Both over-budget examples also fit the standalone Player estimate because that estimate checks whole-pool headroom and not prior task settlement.

This is a cross-phase accounting discrepancy, not a claim of an actual Mac overrun or a successful Player launch. variant_validation.execute obtains capacity.storage before and after each scoped phase; native build and play are separately monitored, whereas inspect/audit/replay are read-only. A phase that failed its storage close must remain blocked and its evidence preserved. A subsequent boundary result should not describe its over-budget retained root as a valid scoped settlement. The separate budget for each new phase and its successful prior settlement matter even when total retained allocation fits 17 GiB. Existing external orchestration is still required; a positive estimate does not itself authorize a launch.

Required correction: enforce the same fixed per-root limits in the scoped boundary/closeout check whenever the named roots exist; preserve the distinction between incomplete/failed retained artifacts and successfully settled phases; bind continuation to appropriate prior phase result in the later exact handoff. Do not delete or shrink any old artifact to make a check pass. Add synthetic regressions at exact bounds and +1 KiB for all three roots, failed phase close and later boundary, and scoped driver integration proving pressure stops further work. Keep fresh measurement, legacy/default scope, whole-pool accounting (not the sum of independently measured roots), and actual human/lock gates intact. A separate reviewed source revision is required. No implementation edit by IR.

## Independent tests and limitations

Container Linux Python 3.13.5, Git 2.47.3. The named PI sibling workspace was absent; direct Git transport failed DNS. Used immutable connector source reads and manually transferred the four policy modules and three test modules into a disposable review-only directory. All seven local files matched the exact Git blob IDs before counted reruns; release_trial import stand-in supplied only POOL. One legacy test transcription initially differed only in line wrapping, identified by comparing line fingerprints and corrected; initial run excluded, final exact-blob run counted. The test fixtures use synthetic Git repositories and temporary directories, not the real pool. No real release record published or activated.

| Test | Normal | Optimized |
|---|---:|---:|
| test_variant_capacity | 16/16 | 16/16 |
| test_modifier_space | 7/7 | 7/7 |
| Maintenance/test_space_policy | 4/4 | 4/4 |
| Total | 27/27 | 27/27 |

Both independent probes completed normally and with -O, outputs byte-identical by cmp. The new finding remains despite passing the existing regression tests. The original full suite, fixture-dependent test_generic_space, test_variant_native and test_variant_space, real variant_validation and modifier_binding integration, and Mac volume/filesystem checks were not rerun. Inspected their relevant source paths and existing test coverage; old driver tests primarily exercise default/legacy execution and synthetic command/receipt substitutions. No claim of fresh full 490-suite validation.

Reproduction: copy exact P7 blobs for Maintenance/space_policy.py, R03IR/modifier_space.py, generic_space.py, variant_capacity.py, test_variant_capacity.py, test_modifier_space.py and Maintenance/test_space_policy.py into an isolated directory, retaining Maintenance/ subdirectory and flattening R03IR files. Check git hash-object against the recorded blob IDs. For the isolated import only, release_trial.py contains a pathlib Path import and POOL set to the canonical recorded path. All live fixture measurements are replaced with temporary test paths/mocks. Copy the two IR probe scripts there. Run python3 -B -m unittest test_variant_capacity and test_modifier_space, and the respective -O invocations; cd Maintenance for test_space_policy. Execute python3 -B independent_probe.py and settlement_monitor_probe.py, repeat with -O, compare recorded JSON. No build or launch. Scripts and measured outputs are included, and stdout digests in INDEPENDENT_EVIDENCE.json bind the original runs.

## Stop state

Return to PI for VC-IR-01; do not publish passing REVIEW.json or RELEASE.json. 16 GiB default cap remains the only operative cap. The 17 GiB scope is not active; 26 GiB is future planning only. Preserve the 71 prior roots, LV06 records, earlier native/runtime evidence and all human review gates. No Local Validation, Unity, build, Player launch, historical retirement, cap activation or stage advancement. IR-R03-01 and IR-R03-02 remain High/open. H2 pending, M08A closed, X02 deferred, D5B/P01 BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. R03Accepted=false, H2Passed=false, ReadyForHumanReviewGate=false; buildAccepted=false and runtimeAcceptance=false. Independent Review stops here.
